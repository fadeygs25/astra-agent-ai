"""
Exception-related Pydantic schemas
"""

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from app.schemas.enums import ExceptionSeverity, ExceptionType


class Exception(BaseModel):
    """Exception schema"""

    exception_id: str = Field(..., description="Unique exception identifier")
    case_id: str = Field(..., description="Associated case ID")
    exception_type: ExceptionType = Field(..., description="Exception type")
    severity: ExceptionSeverity = Field(..., description="Severity level")
    message: str = Field(..., description="Exception message")
    details: Dict[str, Any] = Field(default_factory=dict, description="Exception details")
    status: str = Field(
        default="open", description="Exception status: open, in_review, resolved, dismissed"
    )
    assigned_to: Optional[str] = Field(default=None, description="Assigned reviewer")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = Field(default=None)
    resolution: Optional[str] = Field(default=None)
    resolution_notes: Optional[str] = Field(default=None)
