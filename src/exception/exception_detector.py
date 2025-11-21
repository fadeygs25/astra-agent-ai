"""Exception detection"""

from typing import Dict, Any, List, Optional
import logging

from ..models.schemas import Exception, ExceptionType, ExceptionSeverity
from ..config.settings import settings

logger = logging.getLogger(__name__)


class ExceptionDetector:
    """Exception detector"""
    
    def __init__(self, confidence_threshold: float = 0.8):
        self.confidence_threshold = confidence_threshold
    
    def detect(
        self,
        case_data: Dict[str, Any],
        output_data: Optional[Dict[str, Any]] = None,
        validation_result: Optional[Dict[str, Any]] = None
    ) -> List[Exception]:
        """Detect exceptions in case"""
        exceptions = []
        
        # Check confidence
        confidence = output_data.get("confidence", 0) if output_data else 0
        if confidence < self.confidence_threshold:
            exceptions.append(
                Exception(
                    exception_id=f"exc_{hash(str(case_data))}",
                    case_id=case_data.get("case_id", "unknown"),
                    exception_type=ExceptionType.LOW_CONFIDENCE,
                    severity=ExceptionSeverity.MEDIUM,
                    message=f"Confidence {confidence} below threshold {self.confidence_threshold}",
                    details={"confidence": confidence, "threshold": self.confidence_threshold}
                )
            )
        
        # Check validation
        if validation_result and not validation_result.get("overall_valid", True):
            exceptions.append(
                Exception(
                    exception_id=f"exc_{hash(str(case_data))}_validation",
                    case_id=case_data.get("case_id", "unknown"),
                    exception_type=ExceptionType.VALIDATION_FAILURE,
                    severity=ExceptionSeverity.HIGH,
                    message="Schema validation failed",
                    details={
                        "errors": validation_result.get("errors", []),
                        "issues": validation_result.get("issues", [])
                    }
                )
            )
        
        # Check for processing errors
        if output_data and "error" in output_data.get("data", {}):
            exceptions.append(
                Exception(
                    exception_id=f"exc_{hash(str(case_data))}_error",
                    case_id=case_data.get("case_id", "unknown"),
                    exception_type=ExceptionType.PROCESSING_ERROR,
                    severity=ExceptionSeverity.HIGH,
                    message="Processing error occurred",
                    details={"error": output_data["data"]["error"]}
                )
            )
        
        return exceptions

