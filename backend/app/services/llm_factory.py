from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from app.config import settings


def _require_api_key() -> str:
    if not settings.gemini_api_key or settings.gemini_api_key == "your_google_gemini_api_key_here":
        raise ValueError("GEMINI_API_KEY is not configured in backend/.env")
    return settings.gemini_api_key


def get_chat_model(temperature: float = 0.3) -> ChatGoogleGenerativeAI:
    """Create a configured Gemini chat model instance."""
    api_key = _require_api_key()
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=api_key,
        temperature=temperature,
    )


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Create a configured Gemini embeddings model instance."""
    api_key = _require_api_key()
    return GoogleGenerativeAIEmbeddings(
        model=settings.gemini_embedding_model,
        google_api_key=api_key,
    )
