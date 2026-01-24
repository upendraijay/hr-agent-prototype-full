from __future__ import annotations

from typing import Protocol, Any


class ChatModelProvider(Protocol):
    """
    Contract each provider must follow.
    Returns a LangChain ChatModel object that supports tool calling.
    """
    name: str

    def get_model(self) -> Any:
        ...