"""
Case-related Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime

from app.schemas.enums import CaseStatus, InputSource


class StandardizedInput(BaseModel):
    """Standardized input schema for case processing"""
    case_id: str = Field(..., description="Unique case identifier")
    source: InputSource = Field(..., description="Input source type")
    timestamp: datetime = Field(default_factory=datetime.now)
    input_data: Dict[str, Any] = Field(..., description="Raw input data")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "case_123",
                "source": "email",
                "timestamp": "2024-01-01T00:00:00Z",
                "input_data": {
                    "subject": "Claim Request",
                    "body": "I need to file a claim...",
                    "attachments": []
                },
                "metadata": {
                    "sender": "user@example.com",
                    "received_at": "2024-01-01T00:00:00Z"
                }
            }
        }


class OutputSchema(BaseModel):
    """Output schema for processed cases"""
    case_id: str = Field(..., description="Case identifier")
    status: CaseStatus = Field(..., description="Processing status")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    data: Dict[str, Any] = Field(..., description="Processed data")
    timestamp: datetime = Field(default_factory=datetime.now)
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")

    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "case_123",
                "status": "completed",
                "confidence": 0.95,
                "data": {
                    "extracted_fields": {},
                    "decision": "approved"
                },
                "timestamp": "2024-01-01T00:00:00Z",
                "processing_time": 2.5
            }
        }


