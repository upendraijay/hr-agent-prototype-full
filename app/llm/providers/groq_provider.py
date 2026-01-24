import os
from app.core.settings import settings


class GroqProvider:
    name = "groq"

    def get_model(self):
        if not settings.api_key:
            raise RuntimeError("API_KEY is not set")

        os.environ["GROQ_API_KEY"] = settings.api_key

        from langchain_groq import ChatGroq

        return ChatGroq(
            model=settings.model or "llama-3.1-70b-versatile",
            temperature=settings.temperature,
            timeout=settings.timeout_seconds,
        )
