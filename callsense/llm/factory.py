from langchain_openai import ChatOpenAI
from callsense.config import get_settings


def get_llm():
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return ChatOpenAI(
        model=settings.openai_model,
        temperature=0,
        timeout=settings.request_timeout,
    )
