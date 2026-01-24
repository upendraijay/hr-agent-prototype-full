from __future__ import annotations

from typing import Any, Dict, Optional
from sqlalchemy.orm import Session

from app.core.security import encrypt_json, decrypt_json
from app.storage.models import SessionToken


class SessionRepo:
    def __init__(self, db: Session):
        self.db = db

    def upsert(self, session_id: str, user_sub: str, tokens: Dict[str, Any]) -> None:
        enc = encrypt_json(tokens)
        row = self.db.get(SessionToken, session_id)
        if row:
            row.user_sub = user_sub
            row.tokens_enc = enc
        else:
            self.db.add(SessionToken(session_id=session_id, user_sub=user_sub, tokens_enc=enc))
        self.db.commit()

    def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        row = self.db.get(SessionToken, session_id)
        if not row:
            return None
        return decrypt_json(row.tokens_enc)

    def delete(self, session_id: str) -> None:
        row = self.db.get(SessionToken, session_id)
        if row:
            self.db.delete(row)
            self.db.commit()