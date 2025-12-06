"""
Case ORM model
"""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, String
from sqlalchemy.sql import func

from app.db.base import Base


class CaseModel(Base):  # type: ignore[misc]
    """Case database model"""

    __tablename__ = "cases"

    case_id = Column(String, primary_key=True, index=True)
    status = Column(String, nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    data = Column(JSON, default=dict)
    timestamp = Column(DateTime, default=datetime.utcnow, server_default=func.now())
    processing_time = Column(Float, nullable=True)
    source = Column(String, nullable=True)
    input_data = Column(JSON, default=dict)
    case_metadata = Column(JSON, default=dict)
