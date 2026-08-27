import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./sentradns.db"
    JWT_SECRET_KEY: str = "default_insecure_secret_for_dev_only"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_MINUTES: int = 1440
    CORS_ALLOWED_ORIGINS: str = "http://localhost:5173"
    
    PHISHTANK_API_KEY: Optional[str] = None
    GOOGLE_SAFE_BROWSING_API_KEY: Optional[str] = None
    GOOGLE_CLIENT_ID: Optional[str] = None
    
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SLACK_WEBHOOK_URL: Optional[str] = None
    
    ADMIN_EMAIL: str = "admin@sentradns.local"
    ADMIN_PASSWORD: str = "adminpassword"
    
    DNS_ENABLED: bool = True
    DNS_HOST: str = "127.0.0.1"
    DNS_PORT: int = 5353
    UPSTREAM_DNS: str = "8.8.8.8"
    UPSTREAM_DNS_PORT: int = 53
    DNS_TIMEOUT: float = 3.0
    DNS_RULE_ENGINE_TIMEOUT: float = 3.0
    DNS_FAIL_MODE: str = "ALLOWED"
    DNS_BLOCK_RESPONSE: str = "NXDOMAIN"
    DNS_CACHE_ENABLED: bool = True
    DNS_CACHE_TTL: int = 60
    DNS_CACHE_MAX_SIZE: int = 10000
    DNS_MAX_CONCURRENCY: int = 50
    DNS_MAX_PACKET_SIZE: int = 512

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()

def get_cors_origins() -> List[str]:
    return [origin.strip() for origin in settings.CORS_ALLOWED_ORIGINS.split(",") if origin.strip()]
