from __future__ import annotations

from typing import Optional, Union
import uuid
import time

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.agent.hr_agent import HRAgent
from app.api.deps import require_user_uid
from app.core.settings import settings

router = APIRouter()
agent = HRAgent()


class CompletionRequest(BaseModel):
    """
    Public API request shape.

    NOTE: We intentionally do NOT accept 'user' or 'model' from clients.
    The authenticated user is derived from the cookie/session dependency,
    and the model is taken from server configuration (settings).
    """
    prompt: Union[str, list[str]]
    max_tokens: int = 256
    temperature: float = 0.2


@router.post("/v1/completions")
async def completions(
    req: CompletionRequest,
    auth_uid: str = Depends(require_user_uid),
):
    """
    Creates a completion.

    - The authenticated user (auth_uid) is derived via dependency.
    - The model is taken from settings (server-side configuration).
    """
    # Normalize prompt (OpenAI allows list or str)
    prompt = req.prompt[0] if isinstance(req.prompt, list) else req.prompt

    # Use the authenticated user id only (no user override from request)
    uid = auth_uid

    # Let the agent produce the answer. Agent uses the globally-configured LLM.
    start_ts = time.time()
    text = await agent.answer(prompt=prompt, uid=uid)
    elapsed = time.time() - start_ts

    # Build an OpenAI-compatible response; include the server-configured model name
    model_name = getattr(settings, "model", None) or getattr(settings, "openai_compat_model", "unknown")

    response = {
        "id": f"cmpl-{uuid.uuid4().hex}",
        "model": model_name,
        "text": text,
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": len(text.split()),
            "total_tokens": len(text.split()),
        },
        "meta": {
            "time_seconds": round(elapsed, 3),
            "user_id": uid,
        },
    }

    return response
