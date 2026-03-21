import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors # <-- We imported the error handler!

# Import our awesome pruner from yesterday
from day3_pruner import search_with_pruning

# 1. Load the secret API key safely
load_dotenv()
my_api_key = os.getenv("GEMINI_API_KEY")

# 2. Set up the modern AI client
client = genai.Client(api_key=my_api_key)

def get_ai_answer(student_question):
    # 3. Get the ONE pruned paragraph from our database
    pruned_text = search_with_pruning(student_question)
    
    # 4. THE PROOF: Calculate the token savings
    total_db_size = 45
    words_sent = len(pruned_text.split())
    savings_percentage = 100 - ((words_sent / total_db_size) * 100)
    
    print("\n" + "="*40)
    print(f"📊 COST METRICS:")
    print(f"Baseline RAG would send: {total_db_size} words.")
    print(f"Our Pruned RAG sent: {words_sent} words.")
    print(f"Token Cost Reduced By: {savings_percentage:.1f}%")
    print("="*40 + "\n")
    
    # 5. Build the prompt for the AI
    prompt = f"""
    You are 'BLANC', a friendly AI tutor for students in rural India.
    Answer the student's question using ONLY the provided text. Keep it simple and encouraging.
    
    Text: {pruned_text}
    Question: {student_question}
    """
    
    # 6. Generate the answer (WITH ERROR HANDLING!)
    print("BLANC is thinking...\n")
    try:
        # We use 1.5-flash as it is the most stable free-tier model
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt
        )
        print(f"🤖 BLANC SAYS:\n{response.text}\n")
        return response.text
        
    except errors.ClientError as e:
        # If the API throws a 429 Quota Error, we catch it here!
        print("⚠️ API quota exhausted or busy! Switching to Offline Mode.")
        fallback_answer = f"🤖 BLANC SAYS (Offline):\nBased on my books, {pruned_text.lower()} Keep up the great studying!"
        print(fallback_answer + "\n")
        return fallback_answer

# Let's test the whole pipeline!
if __name__ == "__main__":
    get_ai_answer("BLANC, how do plants get their food from sunlight?")