from enum import Enum


class CaseStatus(str, Enum):

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    EXCEPTION = "exception"
    RESOLVED = "resolved"


class ExceptionType(str, Enum):

    LOW_CONFIDENCE = "low_confidence"
    VALIDATION_FAILURE = "validation_failure"
    RULE_VIOLATION = "rule_violation"
    PROCESSING_ERROR = "processing_error"
    MANUAL_FLAG = "manual_flag"


class ExceptionSeverity(str, Enum):

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InputSource(str, Enum):

    EMAIL = "email"
    WEBHOOK = "webhook"
    PDF = "pdf"
    API = "api"
