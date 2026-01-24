import os
from app.core.settings import settings


class AnthropicProvider:
    name = "anthropic"

    def get_model(self):
        if not settings.api_key:
            raise RuntimeError("API_KEY is not set")

        os.environ["ANTHROPIC_API_KEY"] = settings.api_key

        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.model or "claude-3-5-sonnet-latest",
            temperature=settings.temperature,
            timeout=settings.timeout_seconds,
        )
