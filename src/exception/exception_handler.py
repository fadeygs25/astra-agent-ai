"""Exception handler"""

from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from .exception_detector import ExceptionDetector
from ..models.schemas import Exception, ExceptionType

logger = logging.getLogger(__name__)


class ExceptionHandler:
    """Exception handler"""
    
    def __init__(self, detector: Optional[ExceptionDetector] = None):
        self.detector = detector or ExceptionDetector()
        self.exceptions: Dict[str, Exception] = {}  # In-memory storage
    
    def detect_and_store(
        self,
        case_data: Dict[str, Any],
        output_data: Optional[Dict[str, Any]] = None,
        validation_result: Optional[Dict[str, Any]] = None
    ) -> List[Exception]:
        """Detect exceptions and store them"""
        exceptions = self.detector.detect(case_data, output_data, validation_result)
        
        for exc in exceptions:
            self.exceptions[exc.exception_id] = exc
            logger.info(f"Exception detected: {exc.exception_id} - {exc.message}")
        
        return exceptions
    
    def get_exception(self, exception_id: str) -> Optional[Exception]:
        """Get exception by ID"""
        return self.exceptions.get(exception_id)
    
    def get_exceptions(
        self,
        case_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[Exception]:
        """Get exceptions with filters"""
        results = list(self.exceptions.values())
        
        if case_id:
            results = [e for e in results if e.case_id == case_id]
        
        if status:
            results = [e for e in results if e.status == status]
        
        # Sort by created_at (newest first)
        results.sort(key=lambda x: x.created_at, reverse=True)
        
        return results[:limit]
    
    def assign_exception(self, exception_id: str, assignee: str) -> Optional[Exception]:
        """Assign exception to reviewer"""
        exc = self.exceptions.get(exception_id)
        if exc:
            exc.assigned_to = assignee
            exc.status = "assigned"
            exc.updated_at = datetime.now()
            logger.info(f"Exception {exception_id} assigned to {assignee}")
        return exc
    
    def resolve_exception(
        self,
        exception_id: str,
        resolution: str,
        notes: Optional[str] = None
    ) -> Optional[Exception]:
        """Resolve exception"""
        exc = self.exceptions.get(exception_id)
        if exc:
            exc.status = "resolved"
            exc.resolution = resolution
            exc.resolution_notes = notes
            exc.resolved_at = datetime.now()
            exc.updated_at = datetime.now()
            logger.info(f"Exception {exception_id} resolved: {resolution}")
        return exc

