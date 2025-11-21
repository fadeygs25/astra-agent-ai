"""Schema guard - Validate output schema"""

from typing import Dict, Any, Tuple, Optional, List
import logging
from pydantic import ValidationError

from ..models.schemas import OutputSchema
from ..config.settings import settings

logger = logging.getLogger(__name__)


class SchemaGuard:
    """Schema validation guard"""
    
    def __init__(self):
        self.schema = OutputSchema
    
    def validate(self, output: Dict[str, Any]) -> Tuple[bool, Optional[str], Optional[List[str]]]:
        """
        Validate output against schema
        
        Returns:
            (is_valid, error_message, validation_errors)
        """
        if not settings.SCHEMA_VALIDATION_ENABLED:
            return True, None, None
        
        try:
            self.schema(**output)
            return True, None, None
        except ValidationError as e:
            errors = [f"{err['loc']}: {err['msg']}" for err in e.errors()]
            error_msg = "; ".join(errors)
            logger.warning(f"Schema validation failed: {error_msg}")
            return False, error_msg, errors
    
    def validate_types(self, output: Dict[str, Any], schema: Dict[str, type]) -> Tuple[bool, List[str]]:
        """Validate data types"""
        errors = []
        
        for field, expected_type in schema.items():
            if field not in output:
                errors.append(f"Missing field: {field}")
                continue
            
            actual_type = type(output[field])
            if not isinstance(output[field], expected_type):
                errors.append(
                    f"Field {field}: expected {expected_type.__name__}, got {actual_type.__name__}"
                )
        
        return len(errors) == 0, errors

