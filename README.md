# 🤖 AuraTech Enterprise AI Customer Support Chatbot

An enterprise-grade AI Customer Support Assistant built with **FastAPI**, **Groq LLM (`openai/gpt-oss-120b`)**, and a responsive **Glassmorphism UI**. Designed to automate high-volume customer queries with multi-turn conversation memory, strict error handling, and production-ready security.

---

## 🎯 Business Problem & Solution
Enterprises handle thousands of repetitive support inquiries daily (account resets, billing invoices, API rate limits, SLA policies), causing delayed response times and support bottlenecks.  
This application solves that by providing an intelligent, context-aware AI support agent capable of resolving routine queries immediately while politely escalating complex cases.

---

## ✨ Key Features
- **AI Chat Engine (Groq LPU):** Powered by `openai/gpt-oss-120b` for ultra-low-latency, accurate enterprise support responses.
- **Conversation Memory:** Maintains multi-turn session history across both backend session storage and frontend state fallback (serverless-ready).
- **Enterprise AI Persona:** Configured with a dedicated system prompt enforcing polite communication, structured troubleshooting steps, and escalation rules.
- **Robust Error Handling:** Gracefully handles empty messages, missing/invalid API keys, rate limits (`429`), and network errors with clear UI alerts.
- **Secure API Management:** Uses `.env` via `python-dotenv` with `.env.example` and `.gitignore` included so secrets never leak to GitHub.
- **One-Click Deployment:** Pre-configured with `vercel.json` for seamless Vercel hosting.

---

## 📁 Project Structure
```text
enterprise-ai-chatbot/
├── app.py                  # FastAPI backend, Groq integration & session memory
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Prevents .env and cache files from being pushed
├── vercel.json             # Vercel deployment configuration
├── README.md               # Project documentation
├── templates/
│   └── index.html          # Main chat interface
└── static/
    ├── style.css           # Glassmorphism styling & responsive layout
    └── script.js           # Client-side state, markdown formatting & API calls
```

---

## 🚀 Local Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/enterprise-ai-chatbot.git
   cd enterprise-ai-chatbot
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy `.env.example` to `.env` and insert your Groq API key:
   ```bash
   cp .env.example .env
   ```
   Edit `.env`:
   ```env
   GROQ_API_KEY=gsk_your_actual_groq_api_key
   ```

5. **Run the application:**
   ```bash
   uvicorn app:app --reload
   ```
   Open your browser at `http://127.0.0.1:8000`.

---

## 🌐 Deploying to Vercel
1. Push this folder to a GitHub repository.
2. Import the repository into [Vercel](https://vercel.com).
3. In Vercel **Project Settings → Environment Variables**, add:
   - **Name:** `GROQ_API_KEY`
   - **Value:** `your_actual_groq_api_key`
4. Click **Deploy**.

---

## 📸 Screenshots
<img width="767" height="531" alt="image" src="https://github.com/user-attachments/assets/10a82ce0-bbb1-4051-8396-28549a7bc7c3" />


## 🧪 Tests and CI/CD

Install the development dependencies and run the test suite locally:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

GitHub Actions runs the tests on pushes, pull requests, and manual workflow
dispatches. A successful push to `main` triggers a production deployment to
Vercel. Add these repository Actions secrets to enable deployment:

- `VERCEL_TOKEN`
- `VERCEL_ORG_ID`
- `VERCEL_PROJECT_ID`
