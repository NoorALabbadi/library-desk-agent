import uuid
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .storage import save_message, load_messages, list_sessions
from .agent import agent_reply

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"

app = FastAPI(title="Library Desk Agent")

# Serve the frontend
if APP_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(APP_DIR)), name="static")

    @app.get("/")
    def home():
        return FileResponse(str(APP_DIR / "index.html"))


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/sessions")
def sessions():
    return {"sessions": list_sessions()}


@app.get("/messages/{session_id}")
def get_messages(session_id: str):
    return {"messages": load_messages(session_id)}


@app.post("/chat")
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # store user message
    save_message(session_id, "user", req.message)

    # agent reply
    assistant_text = agent_reply(session_id, req.message)

    # store assistant message
    save_message(session_id, "assistant", assistant_text)

    return {"session_id": session_id, "reply": assistant_text, "messages": load_messages(session_id)}