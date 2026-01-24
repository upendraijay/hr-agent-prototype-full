from __future__ import annotations

from app.core.settings import settings
from app.llm.base import ChatModelProvider

from app.llm.providers.openai_provider import OpenAIProvider
from app.llm.providers.anthropic_provider import AnthropicProvider
from app.llm.providers.groq_provider import GroqProvider


_PROVIDERS: dict[str, ChatModelProvider] = {
    OpenAIProvider.name: OpenAIProvider(),
    AnthropicProvider.name: AnthropicProvider(),
    GroqProvider.name: GroqProvider(),
}


def get_chat_model():
    """
    Returns the provider-specific LangChain chat model.
    Agent calls ONLY this function.
    """
    provider_name = (settings.llm_provider).lower()
    if provider_name not in _PROVIDERS:
        raise ValueError(
            f"Unsupported LLM_PROVIDER='{settings.llm_provider}'. "
            f"Valid: {list(_PROVIDERS.keys())}"
        )
    return _PROVIDERS[provider_name].get_model()
