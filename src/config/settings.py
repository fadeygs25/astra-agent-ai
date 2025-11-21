"""Application settings and configuration"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "astra-agent-ai"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    
    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "openai"  # openai or anthropic
    LLM_MODEL: str = "gpt-4"
    
    # Embeddings
    EMBEDDING_MODEL: str = "text-embedding-ada-002"
    EMBEDDING_PROVIDER: str = "openai"
    
    # Vector Database
    VECTOR_DB_PATH: str = "./data/vector_db"
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    
    # Ingestion
    EMAIL_IMAP_SERVER: Optional[str] = None
    EMAIL_IMAP_PORT: int = 993
    EMAIL_USER: Optional[str] = None
    EMAIL_PASSWORD: Optional[str] = None
    EMAIL_FOLDER: str = "INBOX"
    
    WEBHOOK_SECRET: Optional[str] = None
    WEBHOOK_PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./data/astra_agent.db"
    
    # Guardrails
    PII_DETECTION_ENABLED: bool = True
    RULE_ENGINE_ENABLED: bool = True
    SCHEMA_VALIDATION_ENABLED: bool = True
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/astra_agent.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

