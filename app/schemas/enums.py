"""
Enum definitions for schemas
"""

from enum import Enum


class CaseStatus(str, Enum):
    """Case processing status"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    EXCEPTION = "exception"
    RESOLVED = "resolved"


class ExceptionType(str, Enum):
    """Exception type classification"""

    LOW_CONFIDENCE = "low_confidence"
    VALIDATION_FAILURE = "validation_failure"
    RULE_VIOLATION = "rule_violation"
    PROCESSING_ERROR = "processing_error"
    MANUAL_FLAG = "manual_flag"


class ExceptionSeverity(str, Enum):
    """Exception severity level"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InputSource(str, Enum):
    """Input source type"""

    EMAIL = "email"
    WEBHOOK = "webhook"
    PDF = "pdf"
    API = "api"
