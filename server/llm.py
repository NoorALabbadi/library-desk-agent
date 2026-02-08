import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
def get_llm() -> ChatGoogleGenerativeAI:
    provider = os.getenv("LLM_PROVIDER", "gemini")
    if provider != "gemini":
        raise ValueError("This project is configured for Gemini right now.")

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY in .env")

    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        temperature=0,
    )