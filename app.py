import streamlit as st
import PyPDF2
import chromadb
import os
from dotenv import load_dotenv
from groq import Groq

# --- 1. SETUP & CONFIGURATION ---
load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Fix for Streamlit SQLite/ChromaDB tenant error
try:
    chromadb.api.client.SharedSystemClient.clear_system_cache()
except Exception:
    pass

db_path = os.path.join(os.getcwd(), "local_db")
chroma_client = chromadb.PersistentClient(path=db_path)
collection = chroma_client.get_or_create_collection(name="india_board_books")

# --- 2. SESSION STATE MEMORY ---
if "messages" not in st.session_state:
    st.session_state.messages = [] 
if "qa_cache" not in st.session_state:
    st.session_state.qa_cache = {} 
if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False
if "total_pdf_words" not in st.session_state:
    st.session_state.total_pdf_words = 0

# --- 3. UI: THE SIDEBAR (PDF INGESTION) ---
with st.sidebar:
    st.header("📚 Upload State Board Textbook")
    st.caption("Optimized for low-bandwidth environments.")
    uploaded_file = st.file_uploader("Upload a PDF chapter", type="pdf")
    
    if uploaded_file and not st.session_state.pdf_processed:
        with st.spinner("Ingesting and Chunking Textbook..."):
            reader = PyPDF2.PdfReader(uploaded_file)
            pdf_text = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pdf_text += text + "\n"
            
            words = pdf_text.split()
            st.session_state.total_pdf_words = len(words)
            
            # Chunking Logic
            chunk_size = 250 # Smaller chunks for tighter pruning
            overlap = 40      
            paragraphs = []
            
            for i in range(0, len(words), chunk_size - overlap):
                chunk = " ".join(words[i:i + chunk_size])
                if len(chunk) > 20: 
                    paragraphs.append(chunk)
            
            if paragraphs:
                ids = [f"chunk_{i}" for i in range(len(paragraphs))]
                collection.upsert(
                    documents=paragraphs,
                    ids=ids
                )
            
            st.session_state.pdf_processed = True
            st.success("Textbook ready for low-latency queries!")

# --- 4. MAIN CHAT INTERFACE ---
st.title("BLANC : Remote India AI Tutor")
st.markdown("**Core Tech:** *Llama 3.1 via Groq + Aggressive Context Pruning*")

# Display Cost Analytics Dashboard for Judges
if st.session_state.total_pdf_words > 0:
    st.divider()
    st.caption("📊 COST & DATA OPTIMIZATION METRICS")
    col1, col2, col3 = st.columns(3)
    col1.metric("Baseline Textbook Size", f"{st.session_state.total_pdf_words} words")
    col2.metric("Target Context Size", "< 300 words")
    col3.metric("Cost Reduction Goal", "~95% cheaper")
    st.divider()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 5. THE CORE LOGIC & CONTEXT PRUNING ---
if student_question := st.chat_input("Ask a question about the curriculum..."):
    
    st.chat_message("user").markdown(student_question)
    st.session_state.messages.append({"role": "user", "content": student_question})
    
    # Check the Zero-Cost Local Cache First
    if student_question in st.session_state.qa_cache:
        st.info("⚡ Exact match found in Local Cache. (Data Transfer: 0 KB | Cost: $0.00)")
        answer = st.session_state.qa_cache[student_question]
        with st.chat_message("assistant"):
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()
        
    else:
        with st.spinner("Pruning context to save bandwidth..."):
            
            # Request chunks and their mathematical similarity distance
            results = collection.query(
                query_texts=[student_question], 
                n_results=4,
                include=["documents", "distances"]
            )
            
            # 🔥 THE CONTEXT PRUNING ALGORITHM 🔥
            valid_chunks = []
            if results["documents"] and results["distances"]:
                for i, doc in enumerate(results["documents"][0]):
                    distance = results["distances"][0][i]
                    # ChromaDB L2 distance: Lower is better. 
                    # If distance is > 1.5, it's irrelevant filler. Strip it.
                    if distance < 1.5: 
                        valid_chunks.append(doc)
            
            # Only send the tightly pruned chunks to the cloud
            if valid_chunks:
                pruned_text = " ".join(valid_chunks)
            else:
                pruned_text = "No relevant text found in the textbook to answer this."

            pruned_word_count = len(pruned_text.split())
            
            # Calculate metrics for the judges
            if st.session_state.total_pdf_words > 0:
                data_saved_pct = 100 - ((pruned_word_count / st.session_state.total_pdf_words) * 100)
            else:
                data_saved_pct = 0
                
            st.success(f"✂️ Context Pruned! Sent only {pruned_word_count} words instead of {st.session_state.total_pdf_words}. Bandwidth saved: {data_saved_pct:.2f}%")

        system_prompt = "You are a highly precise text-extraction engine for students in rural India. Your ONLY job is to find the answer to the question within the provided textbook text. Output ONLY the factual answer. Do not write lengthy explanations. If the answer cannot be found in the provided text, reply EXACTLY with: 'I couldn't find the exact answer in the uploaded textbook chapters.' Do not try to guess."
        user_prompt = f"Textbook Content: {pruned_text}\n\nQuestion: {student_question}"
            
        with st.chat_message("assistant"):
            try:
                # Ask Groq (Llama 3.1)
                stream = groq_client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    stream=True
                )
                
                def stream_generator():
                    for chunk in stream:
                        if chunk.choices[0].delta.content: 
                            yield chunk.choices[0].delta.content
                
                answer = st.write_stream(stream_generator())
                st.session_state.qa_cache[student_question] = answer
                
            except Exception as e:
                answer = f"🚨 Network Error (Check Connection): {e}"
                st.error(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})