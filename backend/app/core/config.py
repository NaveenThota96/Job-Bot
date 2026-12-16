from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
from typing import List, Optional
import os


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "JobBot Pro"
    
    DATABASE_URL: str = "sqlite+aiosqlite:///./jobbot.db"
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",
        "http://localhost:3001",
    ]
    
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    NVIDIA_API_KEY: Optional[str] = os.getenv("NVIDIA_API_KEY")
    NVIDIA_BASE_URL: str = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    NVIDIA_MODEL: str = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3-ultra-550b-a55b")
    OPENROUTER_API_KEY: Optional[str] = os.getenv("OPENROUTER_API_KEY")
    
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    LINKEDIN_EMAIL: Optional[str] = os.getenv("LINKEDIN_EMAIL")
    LINKEDIN_PASSWORD: Optional[str] = os.getenv("LINKEDIN_PASSWORD")
    INDEED_EMAIL: Optional[str] = os.getenv("INDEED_EMAIL")
    INDEED_PASSWORD: Optional[str] = os.getenv("INDEED_PASSWORD")
    NAUKRI_EMAIL: Optional[str] = os.getenv("NAUKRI_EMAIL")
    NAUKRI_PASSWORD: Optional[str] = os.getenv("NAUKRI_PASSWORD")
    INTERNSHALA_EMAIL: Optional[str] = os.getenv("INTERNSHALA_EMAIL")
    INTERNSHALA_PASSWORD: Optional[str] = os.getenv("INTERNSHALA_PASSWORD")
    
    PLAYWRIGHT_HEADLESS: bool = True
    DAILY_APPLICATION_LIMIT: int = 50
    
    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()