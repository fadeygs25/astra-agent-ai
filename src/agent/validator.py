from typing import Dict, Any, List, Tuple, Optional
import logging
from pydantic import ValidationError

from ..models.schemas import OutputSchema

logger = logging.getLogger(__name__)

class Validator:

    def __init__(self):
        self.schema_validator = OutputSchema

    def validate_output(self, output: Dict[str, Any]) -> Tuple[bool, Optional[str], Optional[List[str]]]:

        try:

            validated = self.schema_validator(**output)
            return True, None, None

        except ValidationError as e:
            errors = [f"{err['loc']}: {err['msg']}" for err in e.errors()]
            error_msg = "; ".join(errors)
            logger.warning(f"Schema validation failed: {error_msg}")
            return False, error_msg, errors

    def validate_business_rules(self, output: Dict[str, Any]) -> Tuple[bool, List[str]]:

        errors = []

        status = output.get("status")
        valid_statuses = ["pending", "processing", "completed", "exception", "resolved"]
        if status not in valid_statuses:
            errors.append(f"Invalid status: {status}. Must be one of {valid_statuses}")

        if status == "completed":
            confidence = output.get("confidence", 0)
            if confidence < 0.8:
                errors.append(f"Confidence {confidence} too low for completed status (minimum 0.8)")

        data = output.get("data", {})
        if not isinstance(data, dict):
            errors.append("Data must be a dictionary")

        return len(errors) == 0, errors

    def validate_data_quality(self, output: Dict[str, Any]) -> Tuple[bool, List[str]]:

        issues = []

        data = output.get("data", {})

        if isinstance(data, dict):
            for key, value in data.items():
                if value is None or (isinstance(value, str) and value.strip() == ""):
                    issues.append(f"Empty value for {key}")

        return len(issues) == 0, issues

    def validate_all(
        self,
        output: Dict[str, Any]
    ) -> Dict[str, Any]:

        result = {
            "schema_valid": False,
            "business_rules_valid": False,
            "data_quality_valid": False,
            "overall_valid": False,
            "errors": [],
            "issues": []
        }

        schema_valid, schema_error, schema_errors = self.validate_output(output)
        result["schema_valid"] = schema_valid
        if schema_errors:
            result["errors"].extend(schema_errors)

        rules_valid, rule_errors = self.validate_business_rules(output)
        result["business_rules_valid"] = rules_valid
        if rule_errors:
            result["errors"].extend(rule_errors)

        quality_valid, quality_issues = self.validate_data_quality(output)
        result["data_quality_valid"] = quality_valid
        if quality_issues:
            result["issues"].extend(quality_issues)

        result["overall_valid"] = (
            schema_valid and
            rules_valid and
            quality_valid
        )

        return result
