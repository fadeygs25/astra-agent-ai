"""
Base declarative for SQLAlchemy models
"""

from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Import all models here so Alembic can detect them
from app.models import exception, case  # noqa
