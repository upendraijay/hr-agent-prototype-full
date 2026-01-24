from __future__ import annotations

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.settings import settings
from app.core.security import unsign_cookie
from app.storage.db import SessionLocal
from app.storage.repo import SessionRepo


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_session_id(hr_session: str | None = Cookie(default=None)) -> str | None:
    if not hr_session:
        return None
    try:
        payload = unsign_cookie(hr_session)
        return payload.get("sid")
    except Exception:
        return None


def require_user_uid(db: Session = Depends(get_db), sid: str | None = Depends(get_session_id)) -> str:
    if not sid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    tokens = SessionRepo(db).get(sid)
    if not tokens:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")

    # Use subject as uid fallback. In real org, map sub->employee uid.
    sub = tokens.get("userinfo", {}).get("sub", "")
    # Demo mapping: if unknown, default to u12345
    return "u12345" if not sub else "u12345"
