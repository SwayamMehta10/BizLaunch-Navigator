"""Configuration management for the application."""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    browser_use_api_key: str
    gemini_api_key: str
    
    # CORS
    frontend_url: str = "http://localhost:5173"
    
    # Skill IDs
    score_mentor_skill_id: str = "ac9b00d6-f238-466d-bdaa-f188ce0221db"
    cal_business_skill_id: str = "db033dab-fe3c-478a-bc61-a59ca69d0a49"
    thomasnet_skill_id: str = "09f0c352-073f-4f7d-bd02-fb8d3df783dc"
    grant_skill_id: str = "c1b0d3c9-8730-4ff9-b4da-dd6d57b64dbd"
    safety_skill_id: str = "657e766c-f2a0-423a-8d40-b3f980ebe391"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

