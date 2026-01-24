import os
from app.core.settings import settings


class OpenAIProvider:
    name = "openai"

    def get_model(self):
        if not settings.api_key:
            raise RuntimeError("API_KEY is not set")

        os.environ["OPENAI_API_KEY"] = settings.api_key

        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.model or "gpt-4o-mini",
            temperature=settings.temperature,
            timeout=settings.timeout_seconds,
        )
