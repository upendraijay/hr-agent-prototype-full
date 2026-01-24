from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")

    require_auth: bool = Field(default=True, alias="REQUIRE_AUTH")

    keycloak_internal_url: str = Field(default="http://keycloak:8080", alias="KEYCLOAK_INTERNAL_URL")
    keycloak_public_url: str = Field(default="http://localhost:8080", alias="KEYCLOAK_PUBLIC_URL")
    keycloak_realm: str = Field(default="hr", alias="KEYCLOAK_REALM")
    keycloak_client_id: str = Field(default="hr-agent", alias="KEYCLOAK_CLIENT_ID")
    keycloak_client_secret: str = Field(default="", alias="KEYCLOAK_CLIENT_SECRET")
    keycloak_redirect_uri: str = Field(default="http://localhost:8000/auth/callback", alias="KEYCLOAK_REDIRECT_URI")

    session_secret: str = Field(default="change-me", alias="SESSION_SECRET")
    token_enc_key: str = Field(default="", alias="TOKEN_ENC_KEY")

    cookie_secure: bool = Field(default=False, alias="COOKIE_SECURE")
    cookie_samesite: str = Field(default="lax", alias="COOKIE_SAMESITE")

    llm_provider: str = Field(default="GROQ", alias="LLM_PROVIDER")
    api_key: str = Field(default="", alias="API_KEY")
    model: str = Field(default="", alias="MODEL")
    temperature: float = Field(default=0.2, alias="TEMPERATURE")
    timeout_seconds: int = Field(default=30, alias="TIMEOUT_SECONDS")

    github_oauth_client_id: str = Field(default="", alias="GITHUB_OAUTH_CLIENT_ID")
    github_oauth_client_secret: str = Field(default="", alias="GITHUB_OAUTH_CLIENT_SECRET")


settings = Settings()
