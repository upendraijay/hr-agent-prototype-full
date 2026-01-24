from __future__ import annotations

import secrets
import time

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.auth.keycloak import (
    build_authorize_url,
    build_logout_url,
    decode_jwt_no_verify,
    exchange_code_for_tokens,
)
from app.core.security import sign_cookie, unsign_cookie
from app.core.settings import settings
from app.storage.db import SessionLocal, engine
from app.storage.models import Base
from app.storage.repo import SessionRepo

router = APIRouter(prefix="/auth", tags=["auth"])

# Ensure DB tables exist
Base.metadata.create_all(bind=engine)


@router.get("/login", include_in_schema=False)
async def login(request: Request):
    if not settings.require_auth:
        return JSONResponse({"message": "Auth disabled (REQUIRE_AUTH=false)."})
    state = secrets.token_urlsafe(24)
    request.session["oauth_state"] = state
    return RedirectResponse(build_authorize_url(state))


@router.get("/callback",include_in_schema=False)
async def callback(request: Request, code: str | None = None, state: str | None = None):
    if not settings.require_auth:
        return JSONResponse({"message": "Auth disabled (REQUIRE_AUTH=false)."})

    expected = request.session.get("oauth_state")
    if not code or not state or not expected or state != expected:
        return JSONResponse({"error": "Invalid OAuth state"}, status_code=400)

    token = await exchange_code_for_tokens(code)

    # Keycloak may return 401 for /userinfo in some setups; prefer id_token claims.
    claims = decode_jwt_no_verify(token.get("id_token", ""))
    userinfo = {
        "sub": claims.get("sub"),
        "email": claims.get("email"),
        "preferred_username": claims.get("preferred_username"),
        "name": claims.get("name"),
    }

    # Create server-side session id
    sid = secrets.token_hex(24)

    # Store encrypted token server-side
    db = SessionLocal()
    try:
        repo = SessionRepo(db)
        repo.upsert(
            session_id=sid,
            user_sub=userinfo.get("sub", "unknown") or "unknown",
            tokens={
                "token": {
                    "access_token": token.get("access_token"),
                    "refresh_token": token.get("refresh_token"),
                    "id_token": token.get("id_token"),
                    "expires_in": token.get("expires_in"),
                    "obtained_at": int(time.time()),
                },
                "userinfo": userinfo,
            },
        )
    finally:
        db.close()

    cookie_value = sign_cookie({"sid": sid})
    resp = RedirectResponse(url="/docs")
    resp.set_cookie(
        key="hr_session",
        value=cookie_value,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=60 * 60 * 8,
    )
    return resp


@router.get("/logout", include_in_schema=False)
async def logout(request: Request):
    from app.core.security import unsign_cookie

    sid = None
    raw = request.cookies.get("hr_session")
    if raw:
        try:
            sid = unsign_cookie(raw).get("sid")
        except Exception:
            sid = None

    id_token = None
    if sid:
        db = SessionLocal()
        try:
            repo = SessionRepo(db)
            sess = repo.get(sid)  # decrypted dict from tokens_enc

            # sess structure:
            # {"token": {..., "id_token": ...}, "userinfo": {...}}
            if isinstance(sess, dict):
                token_block = sess.get("token")
                if isinstance(token_block, dict):
                    id_token = token_block.get("id_token")

            repo.delete(sid)
        finally:
            db.close()

    resp = RedirectResponse(url=build_logout_url(id_token))
    resp.delete_cookie("hr_session", path="/")
    return resp
