from pydantic_settings import BaseSettings
from pathlib import Path
import os

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./medic_form.db"
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "change-me")
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # File encryption (Fernet key, base64 urlsafe 32 bytes)
    FILE_ENC_KEY: str = os.environ.get("FILE_ENC_KEY", "")

    UPLOAD_DIR: Path = Path("uploads")

settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)