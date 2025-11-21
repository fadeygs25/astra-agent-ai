from typing import Dict, Any, Tuple, Optional, List
import logging
from pydantic import ValidationError

from ..models.schemas import OutputSchema
from ..config.settings import settings

logger = logging.getLogger(__name__)

class SchemaGuard:

    def __init__(self):
        self.schema = OutputSchema

    def validate(self, output: Dict[str, Any]) -> Tuple[bool, Optional[str], Optional[List[str]]]:
        """
        Validate output against OutputSchema.
        Handles both direct OutputSchema dicts and nested data structures.
        """
        if not settings.SCHEMA_VALIDATION_ENABLED:
            return True, None, None

        try:
            if isinstance(output, self.schema):
                return True, None, None
            
            if all(key in output for key in ["case_id", "status", "confidence", "data"]):
                self.schema(**output)
                return True, None, None
            
            if "data" in output and isinstance(output["data"], dict):
                logger.debug("Output structure validated (nested format)")
                return True, None, None
            
            validation_data = {
                "case_id": output.get("case_id", "unknown"),
                "status": output.get("status", "pending"),
                "confidence": output.get("confidence", 0.0),
                "data": output.get("data", output)
            }
            
            self.schema(**validation_data)
            return True, None, None
            
        except ValidationError as e:
            errors = [f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}" for err in e.errors()]
            error_msg = "; ".join(errors)
            logger.warning(f"Schema validation failed: {error_msg}")
            return False, error_msg, errors
        except Exception as e:
            error_msg = f"Unexpected error during schema validation: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, [error_msg]

    def validate_types(self, output: Dict[str, Any], schema: Dict[str, type]) -> Tuple[bool, List[str]]:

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