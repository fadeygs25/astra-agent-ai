from typing import Any, Generator, cast

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


def build_database_url() -> str:
    if settings.POSTGRES_HOST and settings.POSTGRES_USERNAME:
        database = settings.POSTGRES_DATABASE if settings.POSTGRES_DATABASE else "astra_agent"
        return (
            f"postgresql://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}"
            f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{database}"
        )

    return "sqlite:///./data/astra_agent.db"


database_url = build_database_url()

connect_args: dict[str, Any]
if "sqlite" in database_url:
    connect_args = cast(dict[str, Any], {"check_same_thread": False})
elif "postgresql" in database_url:
    connect_args = cast(
        dict[str, Any],
        {
            "connect_timeout": 10,
            "application_name": settings.APP_NAME,
        },
    )
else:
    connect_args = {}

pool_kwargs = {}
if "postgresql" in database_url:
    pool_kwargs = {
        "pool_size": 5,
        "max_overflow": 10,
        "pool_pre_ping": True,
    }

engine = create_engine(
    database_url,
    connect_args=connect_args,
    echo=settings.ENVIRONMENT == "development",
    **pool_kwargs,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
