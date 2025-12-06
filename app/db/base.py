"""
Base declarative for SQLAlchemy models
"""

from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()  # type: ignore[misc]

# Import all models here so Alembic can detect them
from app.models import case, exception  # noqa
