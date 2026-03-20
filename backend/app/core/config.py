"""
Core configuration for Evara backend
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Evara"
    DEBUG: bool = True
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    
    # JWT
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Payment - bKash
    BKASH_BASE_URL: str = "https://tokenized.sandbox.bkash.com"
    BKASH_APP_KEY: str = ""
    BKASH_APP_SECRET: str = ""
    BKASH_USERNAME: str = ""
    BKASH_PASSWORD: str = ""
    
    # Payment - Nagad
    NAGAD_BASE_URL: str = "https://api.sandbox.nagad.com.bd"
    NAGAD_MERCHANT_ID: str = ""
    NAGAD_API_KEY: str = ""
    
    # Payment - Rocket
    ROCKET_BASE_URL: str = "https://api.sandbox.dutchbanglabank.com"
    ROCKET_MERCHANT_ID: str = ""
    ROCKET_API_KEY: str = ""
    
    # Commission
    DEFAULT_COMMISSION_PERCENT: float = 5.0
    PRO_COMMISSION_PERCENT: float = 3.0
    PREMIUM_COMMISSION_PERCENT: float = 0.0
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/webp"
    
    # Storage
    STORAGE_BUCKET_NAME: str = "event-images"
    
    # Redis (optional for caching)
    REDIS_URL: str = "redis://localhost:6379"
    
    # Email (optional)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    
    # FCM (optional for push notifications)
    FCM_SERVER_KEY: str = ""
    
    # Bangladesh specific
    BDT_TO_USD_RATE: float = 110.0
    DEFAULT_TIMEZONE: str = "Asia/Dhaka"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
