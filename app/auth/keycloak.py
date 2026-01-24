from __future__ import annotations

from urllib.parse import urlencode
from app.core.settings import settings

import urllib.parse
from typing import Any, Dict
import base64
import json

import httpx

from app.core.settings import settings


def _internal_base() -> str:
    return str(settings.keycloak_internal_url).rstrip("/")


def _public_base() -> str:
    return str(settings.keycloak_public_url).rstrip("/")


def issuer_internal() -> str:
    return f"{_internal_base()}/realms/{settings.keycloak_realm}"


def issuer_public() -> str:
    return f"{_public_base()}/realms/{settings.keycloak_realm}"


async def discovery() -> Dict[str, Any]:
    url = f"{issuer_internal()}/.well-known/openid-configuration"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.json()


def build_authorize_url(state: str) -> str:
    # Use PUBLIC issuer so the browser can reach it.
    auth_endpoint = f"{issuer_public()}/protocol/openid-connect/auth"
    params = {
        "client_id": settings.keycloak_client_id,
        "response_type": "code",
        "scope": "openid profile email",
        "redirect_uri": settings.keycloak_redirect_uri,
        "state": state,
    }
    return f"{auth_endpoint}?{urllib.parse.urlencode(params)}"


async def exchange_code_for_tokens(code: str) -> Dict[str, Any]:
    token_endpoint = f"{issuer_internal()}/protocol/openid-connect/token"
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.keycloak_redirect_uri,
        "client_id": settings.keycloak_client_id,
        "client_secret": settings.keycloak_client_secret,
    }
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(token_endpoint, data=data)
        r.raise_for_status()
        return r.json()


def decode_jwt_no_verify(jwt: str) -> dict:
    """
    Decode JWT payload WITHOUT signature verification.
    Safe for local prototype. In production, verify using Keycloak JWKS.
    """
    try:
        parts = jwt.split(".")
        if len(parts) != 3:
            return {}
        payload_b64 = parts[1] + "==="
        payload = base64.urlsafe_b64decode(payload_b64.encode())
        return json.loads(payload.decode())
    except Exception:
        return {}


def build_logout_url(id_token_hint: str | None = None) -> str:
    end_session = f"{issuer_public()}/protocol/openid-connect/logout"
    params = {"post_logout_redirect_uri": "http://localhost:8000/"}
    if id_token_hint:
        params["id_token_hint"] = id_token_hint
    return f"{end_session}?{urllib.parse.urlencode(params)}"


def build_logout_url(id_token: str | None) -> str:
    base = (
        f"{settings.keycloak_public_url}/realms/{settings.keycloak_realm}"
        f"/protocol/openid-connect/logout"
    )

    params = {"post_logout_redirect_uri": "http://localhost:8000/docs"}
    if id_token:
        params["id_token_hint"] = id_token

    return f"{base}?{urlencode(params)}"


