from __future__ import annotations

import base64
import json
from typing import Any, Dict

from cryptography.fernet import Fernet
from itsdangerous import URLSafeSerializer

from app.core.settings import settings


def _fernet() -> Fernet:
    if not settings.token_enc_key or settings.token_enc_key == "REPLACE_WITH_FERNET_KEY":
        raise RuntimeError("TOKEN_ENC_KEY is not set. Generate a Fernet key and set TOKEN_ENC_KEY in .env")
    return Fernet(settings.token_enc_key.encode("utf-8"))


def encrypt_json(data: Dict[str, Any]) -> str:
    token = _fernet().encrypt(json.dumps(data).encode("utf-8"))
    return token.decode("utf-8")


def decrypt_json(ciphertext: str) -> Dict[str, Any]:
    raw = _fernet().decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    return json.loads(raw)


def cookie_signer() -> URLSafeSerializer:
    if not settings.session_secret or settings.session_secret == "change-me":
        raise RuntimeError("SESSION_SECRET is not set. Set SESSION_SECRET in .env")
    return URLSafeSerializer(settings.session_secret, salt="hr-agent-cookie")


def sign_cookie(payload: Dict[str, Any]) -> str:
    return cookie_signer().dumps(payload)


def unsign_cookie(value: str) -> Dict[str, Any]:
    return cookie_signer().loads(value)
