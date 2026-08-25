from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Porter Income & Expense Tracker API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = ""

    # PostgreSQL Database (Neon)
    DATABASE_URL: str = "postgresql://neondb_owner:npg_6vVe8cwHhMnJ@ep-cool-hall-azqsrhe5-pooler.c-3.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

    # JWT Authentication
    SECRET_KEY: str = "porter-tracker-super-secret-jwt-key-for-local-dev-change-in-prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day default

    # Email & OTP
    RESEND_API_KEY: str = ""
    EMAIL_FROM: str = "onboarding@resend.dev"
    OTP_EXPIRE_MINUTES: int = 10

    # Firebase Storage & Firestore Configuration
    FIREBASE_CREDENTIALS_PATH: str = ""
    FIREBASE_STORAGE_BUCKET: str = ""

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        "*",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
