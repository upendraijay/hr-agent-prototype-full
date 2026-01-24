from __future__ import annotations

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.core.logging import configure_logging
from app.core.settings import settings
from app.auth.routes import router as auth_router
from app.api.routes import router as api_router

configure_logging()

app = FastAPI(title="HR Agent Prototype")

# Used to store OAuth state securely during login
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret)

app.include_router(auth_router)
app.include_router(api_router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
