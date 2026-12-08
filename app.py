import os
from typing import List, Dict
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq, APIError, AuthenticationError, RateLimitError

# Load environment variables from .env
load_dotenv()

app = FastAPI(title="Enterprise AI Customer Support Chatbot")

# Mount static directory and templates (using relative paths for Vercel & local compatibility)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Enterprise AI Persona (System Prompt)
SYSTEM_PROMPT = """You are a senior Enterprise Customer Support AI Assistant for AuraTech Solutions.
Your responsibilities:
1. Greet customers warmly, communicate politely, and maintain an empathetic, solution-oriented tone.
2. Provide clear, structured, and accurate answers regarding billing, technical troubleshooting, account access, product onboarding, and service policies.
3. Ask concise clarifying questions when a customer's issue lacks details.
4. Keep responses crisp, well-formatted, and easy to read (use bullet points for multi-step troubleshooting).
5. If a query requires human intervention (e.g., legal disputes, custom enterprise SLAs, or refund approvals over $500), acknowledge the issue and offer to escalate to a Tier-2 Support Specialist."""

# In-memory session store (maps session_id -> list of message dicts)
# Note: In serverless environments like Vercel, frontend also sends history as fallback
conversation_sessions: Dict[str, List[Dict[str, str]]] = {}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"
    history: List[ChatMessage] = []

def get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError("GROQ_API_KEY is missing or not configured in the .env file.")
    return Groq(api_key=api_key)

@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/chat")
async def chat_endpoint(payload: ChatRequest):
    user_message = payload.message.strip()
    
    # 1. Error Handling: Empty message check
    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty. Please enter a query.")

    # 2. Initialize or retrieve session memory
    session_id = payload.session_id
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
        # Hydrate from client history if server state restarted (serverless support)
        for msg in payload.history[-10:]:
            if msg.role in ("user", "assistant") and msg.content.strip():
                conversation_sessions[session_id].append({"role": msg.role, "content": msg.content})

    # Append current user message
    conversation_sessions[session_id].append({"role": "user", "content": user_message})

    # Keep context window manageable (System prompt + last 16 messages)
    if len(conversation_sessions[session_id]) > 17:
        conversation_sessions[session_id] = [conversation_sessions[session_id][0]] + conversation_sessions[session_id][-16:]

    try:
        # 3. Validate API Key & Call Groq LLM
        client = get_groq_client()
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=conversation_sessions[session_id],
            temperature=0.4,
            max_tokens=1024,
            top_p=0.9,
        )
        
        assistant_reply = completion.choices[0].message.content.strip()
        
        # Save AI response to conversation memory
        conversation_sessions[session_id].append({"role": "assistant", "content": assistant_reply})
        
        return JSONResponse(content={
            "reply": assistant_reply,
            "session_id": session_id,
            "model": "openai/gpt-oss-120b"
        })

    except ValueError as ve:
        # Missing API key error
        conversation_sessions[session_id].pop()  # Rollback unsent message
        raise HTTPException(status_code=500, detail=str(ve))
    except AuthenticationError:
        conversation_sessions[session_id].pop()
        raise HTTPException(status_code=401, detail="Invalid Groq API Key. Please check your .env configuration.")
    except RateLimitError:
        conversation_sessions[session_id].pop()
        raise HTTPException(status_code=429, detail="AI service is currently experiencing high traffic. Please try again in a few seconds.")
    except APIError as ae:
        conversation_sessions[session_id].pop()
        raise HTTPException(status_code=502, detail=f"Groq API Error: {str(ae)}")
    except Exception as e:
        conversation_sessions[session_id].pop()
        raise HTTPException(status_code=500, detail=f"Unexpected server error: {str(e)}")

@app.post("/api/reset")
async def reset_session(payload: dict):
    session_id = payload.get("session_id", "default_session")
    conversation_sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return {"status": "cleared", "message": "Conversation memory has been reset."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
