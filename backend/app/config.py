import os
import secrets
import warnings
from datetime import timedelta


class Config:
    ENV = os.getenv("FLASK_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_urlsafe(48)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or secrets.token_urlsafe(48)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", "15"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES_DAYS", "7"))
    )
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    GOOGLE_ALLOWED_EMAIL_DOMAINS = {
        domain.strip().lower().lstrip("@")
        for domain in os.getenv("GOOGLE_ALLOWED_EMAIL_DOMAINS", "").split(",")
        if domain.strip()
    }
    AI_MODE = os.getenv("AI_MODE", "mock").lower()
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", str(5 * 1024 * 1024)))
    UPLOAD_ALLOWED_EXTENSIONS = set(
        os.getenv("UPLOAD_ALLOWED_EXTENSIONS", "jpg,jpeg,png,pdf").split(",")
    )
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    if not os.getenv("SECRET_KEY") or not os.getenv("JWT_SECRET_KEY"):
        warnings.warn(
            "Development fallback secrets are in use. Set SECRET_KEY and JWT_SECRET_KEY.",
            RuntimeWarning,
        )

    @classmethod
    def validate(cls, config):
        if config.get("ENV", "development") == "production":
            if str(config.get("SECRET_KEY", "")).startswith("development-only"):
                raise RuntimeError("SECRET_KEY must be configured in production")
            if str(config.get("JWT_SECRET_KEY", "")).startswith("development-only"):
                raise RuntimeError("JWT_SECRET_KEY must be configured in production")
