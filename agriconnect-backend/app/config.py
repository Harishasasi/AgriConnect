from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List
import json


class Settings(BaseSettings):
    # ─── App ─────────────────────────────────────────────────
    APP_NAME: str = "AgriConnect API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    CORS_ORIGINS: str = ""

    @property
    def cors_origins_list(self) -> List[str]:
        raw = self.CORS_ORIGINS.strip()
        if not raw:
            return []
        if raw.startswith("["):
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return [str(o).strip() for o in parsed if str(o).strip()]
            except ValueError:
                pass
        return [o.strip() for o in raw.split(",") if o.strip()]

    # ─── Database ────────────────────────────────────────────
    DATABASE_URL: str

    # ─── Redis ───────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379"

    # ─── JWT ─────────────────────────────────────────────────
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # ─── Razorpay ────────────────────────────────────────────
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""

    # ─── Cloudinary ──────────────────────────────────────────
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    # ─── Google Maps ─────────────────────────────────────────
    GOOGLE_MAPS_API_KEY: str = ""

    # ─── Firebase ────────────────────────────────────────────
    FIREBASE_CREDENTIALS_JSON: str = ""

    # ─── SMS OTP ─────────────────────────────────────────────
    MSG91_API_KEY: str = ""
    MSG91_TEMPLATE_ID: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
