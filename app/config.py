from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional, List


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str
    
    # Sarvam AI (Best Hindi TTS)
    sarvam_api_key: str = ""
    
    # AWS Polly
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    
    # Supabase
    supabase_url: str
    supabase_key: str
    supabase_service_key: str
    
    # Firebase
    firebase_credentials_path: Optional[str] = "./firebase-credentials.json"
    firebase_credentials_json: Optional[str] = None  # JSON string for deployment
    
    # JWT
    jwt_secret: str = "your-super-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # App
    app_name: str = "AI Companion"
    debug: bool = False
    environment: str = "development"
    
    # CORS
    cors_origins: List[str] = ["*"]
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    rate_limit_per_day: int = 1000
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra env vars


@lru_cache()
def get_settings():
    return Settings()
