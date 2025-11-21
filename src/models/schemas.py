"""Data schemas and models"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


class CaseStatus(str, Enum):
    """Case status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    EXCEPTION = "exception"
    RESOLVED = "resolved"


class ExceptionType(str, Enum):
    """Exception types"""
    LOW_CONFIDENCE = "low_confidence"
    VALIDATION_FAILURE = "validation_failure"
    RULE_VIOLATION = "rule_violation"
    PROCESSING_ERROR = "processing_error"
    MANUAL_FLAG = "manual_flag"


class ExceptionSeverity(str, Enum):
    """Exception severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InputSource(str, Enum):
    """Input source types"""
    EMAIL = "email"
    WEBHOOK = "webhook"
    PDF = "pdf"
    API = "api"


class StandardizedInput(BaseModel):
    """Standardized input format"""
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
    """Output schema for agent results"""
    case_id: str = Field(..., description="Case identifier")
    status: CaseStatus = Field(..., description="Processing status")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    data: Dict[str, Any] = Field(..., description="Processed data")
    timestamp: datetime = Field(default_factory=datetime.now)
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")
    
    @validator('status')
    def validate_status(cls, v):
        if not isinstance(v, CaseStatus):
            raise ValueError('Status must be a valid CaseStatus')
        return v
    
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


class Exception(BaseModel):
    """Exception model"""
    exception_id: str = Field(..., description="Unique exception identifier")
    case_id: str = Field(..., description="Associated case ID")
    exception_type: ExceptionType = Field(..., description="Exception type")
    severity: ExceptionSeverity = Field(..., description="Severity level")
    message: str = Field(..., description="Exception message")
    details: Dict[str, Any] = Field(default_factory=dict, description="Exception details")
    status: str = Field(default="open", description="Exception status: open, in_review, resolved, dismissed")
    assigned_to: Optional[str] = Field(None, description="Assigned reviewer")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = Field(None)
    resolution: Optional[str] = Field(None)
    resolution_notes: Optional[str] = Field(None)


class TaskPlan(BaseModel):
    """Task execution plan"""
    task_id: str = Field(..., description="Task identifier")
    sub_tasks: List[Dict[str, Any]] = Field(..., description="List of sub-tasks")
    dependencies: List[str] = Field(default_factory=list, description="Task dependencies")
    estimated_time: Optional[float] = Field(None, description="Estimated time in seconds")


class RAGResult(BaseModel):
    """RAG retrieval result"""
    answer: str = Field(..., description="Generated answer")
    citations: List[Dict[str, Any]] = Field(..., description="Source citations")
    sources: List[str] = Field(..., description="Unique source identifiers")
    retrieval_score: Optional[float] = Field(None, description="Retrieval relevance score")

