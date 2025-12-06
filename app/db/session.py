"""
Database session management
"""

from typing import Any, Generator, cast

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


def build_database_url() -> str:
    """
    Build database URL from PostgreSQL variables
    Falls back to SQLite if PostgreSQL is not configured
    """
    # Build from PostgreSQL variables if at least host and username are provided
    if settings.POSTGRES_HOST and settings.POSTGRES_USERNAME:
        database = settings.POSTGRES_DATABASE if settings.POSTGRES_DATABASE else "astra_agent"
        return (
            f"postgresql://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}"
            f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{database}"
        )

    # Default to SQLite
    return "sqlite:///./data/astra_agent.db"


# Get database URL (built from individual PostgreSQL variables)
database_url = build_database_url()

# Configure engine based on database type
connect_args: dict[str, Any]
if "sqlite" in database_url:
    # SQLite specific settings
    connect_args = cast(dict[str, Any], {"check_same_thread": False})
elif "postgresql" in database_url:
    # PostgreSQL specific settings
    connect_args = cast(
        dict[str, Any],
        {
            "connect_timeout": 10,
            "application_name": settings.APP_NAME,
        },
    )
else:
    connect_args = {}

# Create engine with appropriate pool settings for PostgreSQL
pool_kwargs = {}
if "postgresql" in database_url:
    pool_kwargs = {
        "pool_size": 5,
        "max_overflow": 10,
        "pool_pre_ping": True,  # Verify connections before using
    }

engine = create_engine(
    database_url,
    connect_args=connect_args,
    echo=settings.ENVIRONMENT == "development",
    **pool_kwargs,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session
    Usage in FastAPI:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
