"""
Exception ORM model
"""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, String, Text
from sqlalchemy.sql import func

from app.db.base import Base


class ExceptionModel(Base):  # type: ignore[misc]
    """Exception database model"""

    __tablename__ = "exceptions"

    exception_id = Column(String, primary_key=True, index=True)
    case_id = Column(String, index=True, nullable=False)
    exception_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    details = Column(JSON, default=dict)
    status = Column(String, default="open", index=True)
    assigned_to = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, server_default=func.now()
    )
    resolved_at = Column(DateTime, nullable=True)
    resolution = Column(Text, nullable=True)
    resolution_notes = Column(Text, nullable=True)
