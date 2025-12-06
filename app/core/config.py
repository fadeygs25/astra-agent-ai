from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings and configuration"""

    APP_NAME: str = "astra-agent-ai"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"

    # API Configuration
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: Optional[str] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4"

    # Embedding Configuration
    EMBEDDING_MODEL: str = "text-embedding-ada-002"
    EMBEDDING_PROVIDER: str = "openai"

    # Vector DB Configuration
    VECTOR_DB_PATH: str = "./data/vector_db"
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"

    # Email Configuration
    EMAIL_IMAP_SERVER: Optional[str] = None
    EMAIL_IMAP_PORT: int = 993
    EMAIL_USER: Optional[str] = None
    EMAIL_PASSWORD: Optional[str] = None
    EMAIL_FOLDER: str = "INBOX"

    # Webhook Configuration
    WEBHOOK_SECRET: Optional[str] = None
    WEBHOOK_PORT: int = 8000

    # Database Configuration
    # Use individual PostgreSQL variables to build DATABASE_URL
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USERNAME: str = "root"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DATABASE: str = "astra_agent"

    # Guardrails Configuration
    PII_DETECTION_ENABLED: bool = True
    RULE_ENGINE_ENABLED: bool = True
    SCHEMA_VALIDATION_ENABLED: bool = True

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/astra_agent.log"

    # CORS Configuration
    BACKEND_CORS_ORIGINS: list[str] = ["*"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
