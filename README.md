# BLANC: Remote India AI Tutor

**An optimized, low-bandwidth, and cost-efficient RAG application designed for rural education.**

Personalized AI tutors are revolutionizing education, but they are expensive to run. In rural India, where internet is spotty and computing power is low, students cannot afford high-latency, high-cost queries to massive models like GPT-4 for every question. 

**BLANC** is an intelligent tutoring system capable of ingesting entire state-board textbooks and providing personalized, curriculum-aligned answers. It optimizes for the lowest cost per query and minimal data transfer using a custom **Aggressive Context Pruning** engine.

---

## 🚀 The Core Innovation: Aggressive Context Pruning
To meet the constraints of low bandwidth and high cost-efficiency, BLANC does not blindly send retrieved textbook chunks to the LLM. 

1. **Mathematical Distance Thresholding:** When a student asks a question, ChromaDB fetches the top potential matches. BLANC evaluates the semantic L2 distance of each chunk.
2. **Hard Pruning:** If a chunk's distance exceeds `1.5` (indicating low relevance), it is physically stripped from the payload before it ever touches the internet.
3. **Bandwidth Savings:** This reduces the data payload sent to the cloud by up to 98%, drastically cutting API costs and dropping latency to milliseconds.

## ✨ Key Features
* **Live "Proof" Dashboard:** The UI features a real-time metrics dashboard that calculates the exact number of words and data saved by pruning the context on every query, proving the cost reduction to the user.
* **Zero-Cost Edge Caching:** Exact-match repeat questions are served instantly from local memory, costing ₹0.00 and 0 KB of data transfer.
* **Strict Factual Extraction:** The LLM is heavily constrained via prompt engineering to act strictly as a data extractor, preventing hallucinations and conversational fluff. Answers are derived *only* from the uploaded textbook.

## 🛠️ Tech Stack
* **Frontend:** Streamlit
* **Vector Database:** ChromaDB (Local, Persistent)
* **LLM:** Meta Llama 3.1 (8B) via Groq API (for ultra-low latency & cost)
* **PDF Processing:** PyPDF2

---

## 💻 How to Run Locally

Follow these steps to run the application on your own machine.

**1. Clone the repository and open the folder:**
```bash
git clone https://github.com/vaishnavigundeti12/ai_tutor_project.git
cd ai_tutor_project
```

**2. Install all required dependencies:**
Make sure you have a `requirements.txt` file in your folder containing: `streamlit`, `PyPDF2`, `chromadb`, `python-dotenv`, and `groq`.
```bash
pip install -r requirements.txt
```

**3. Set up your API Key:**
Create a hidden file named `.env` in the root folder of the project. Open it and paste in your Groq API key exactly like this:
```text
GROQ_API_KEY=gsk_your_api_key_here.
```

**4. Run the Application:**
Launch the Streamlit server to open the UI in your browser:
```bash
streamlit run app.py
```