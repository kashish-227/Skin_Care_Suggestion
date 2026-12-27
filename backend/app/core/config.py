from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, field_validator

_BASE_DIR = Path(__file__).resolve().parent.parent.parent
_ENV_FILE = _BASE_DIR / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(_ENV_FILE if _ENV_FILE.exists() else ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    # Core
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    PROJECT_NAME: str = "SkinMatch AI"
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://skinmatch_user:skinmatch_secret_password@127.0.0.1:5435/skinmatch_db"
    DATABASE_SYNC_URL: Optional[str] = "postgresql+psycopg2://skinmatch_user:skinmatch_secret_password@127.0.0.1:5435/skinmatch_db"

    # Redis
    REDIS_URL: str = "redis://:skinmatch_redis_secret@localhost:6379/0"

    # Qdrant
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: Optional[str] = None

    # MinIO / S3
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "skinmatch_minio_admin"
    S3_SECRET_KEY: str = "skinmatch_minio_password123"
    S3_BUCKET_NAME: str = "skinmatch-media"
    S3_REGION: str = "us-east-1"
    S3_SECURE: bool = False

    # Security & JWT
    SECRET_KEY: str = "skinmatch-development-insecure-secret-key-change-in-prod-xyz-987654321"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # AI Models
    GOOGLE_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.5-flash"

    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    DEFAULT_LLM_PROVIDER: str = "gemini"

    # External APIs
    TAVILY_API_KEY: Optional[str] = None

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]


settings = Settings()

