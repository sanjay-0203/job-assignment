from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Contract Intelligence API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/contracts"
    
    # Vector Database (for RAG)
    VECTOR_DB_URL: str = "postgresql://user:password@localhost:5432/vectors"
    
    # LLM Service
    LLM_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4"
    
    # Storage
    STORAGE_PATH: str = "./storage"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()