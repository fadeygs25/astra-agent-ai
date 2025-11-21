from typing import Dict, Any, Optional
import logging

from .pii_detector import PIIDetector
from .rule_engine import RuleEngine
from .schema_guard import SchemaGuard
from ..config.settings import settings

logger = logging.getLogger(__name__)

class GuardrailsPipeline:

    def __init__(
        self,
        pii_detector: PIIDetector = None,
        rule_engine: RuleEngine = None,
        schema_guard: SchemaGuard = None
    ):
        self.pii_detector = pii_detector or PIIDetector()
        self.rule_engine = rule_engine or RuleEngine()
        self.schema_guard = schema_guard or SchemaGuard()

    def process_input(
        self,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process input data through PII detection and masking"""
        results = {
            "pii_detected": False,
            "pii_entities": [],
            "pii_masked": False,
            "masked_input": None
        }

        if settings.PII_DETECTION_ENABLED:
            input_text = self._extract_text_from_input(input_data)
            pii_entities = self.pii_detector.detect(input_text)
            
            if pii_entities:
                results["pii_detected"] = True
                results["pii_entities"] = pii_entities
                masked_input = self.pii_detector.mask(input_text, pii_entities)
                results["pii_masked"] = True
                results["masked_input"] = masked_input
                logger.info(f"PII detected and masked: {len(pii_entities)} entities")
            else:
                results["masked_input"] = input_text

        return results

    def process_output(
        self,
        output_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process output data through rule evaluation and schema validation"""
        results = {
            "rule_evaluation": None,
            "schema_valid": False,
            "schema_errors": [],
            "approved": False,
            "requires_approval": False,
            "requires_escalation": False
        }

        if settings.RULE_ENGINE_ENABLED:
            rule_result = self.rule_engine.evaluate(output_data)
            results["rule_evaluation"] = rule_result
            
            action = rule_result.get("action", "pending")
            if action == "approve":
                results["approved"] = True
            elif action == "reject":
                results["approved"] = False
                results["requires_approval"] = True
            elif action == "escalate":
                results["requires_escalation"] = True
                results["requires_approval"] = True
            
            logger.debug(f"Rule evaluation: {action}")

        if settings.SCHEMA_VALIDATION_ENABLED:
            schema_valid, schema_error, schema_errors = self.schema_guard.validate(output_data)
            results["schema_valid"] = schema_valid
            if not schema_valid:
                results["schema_errors"] = schema_errors or []
                results["requires_approval"] = True
                logger.warning(f"Schema validation failed: {schema_error}")
            else:
                logger.debug("Schema validation passed")

        if (results["schema_valid"] and
            results["rule_evaluation"] and
            results["rule_evaluation"]["action"] == "approve"):
            results["approved"] = True
            results["requires_approval"] = False

        return results

    def process(
        self,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process both input and output through guardrails pipeline"""
        input_results = self.process_input(input_data)
        output_results = self.process_output(output_data)

        return {
            "input": input_results,
            "output": output_results,
            "overall_approved": output_results.get("approved", False),
            "requires_manual_review": output_results.get("requires_approval", False) or 
                                     output_results.get("requires_escalation", False)
        }

    def _extract_text_from_input(self, input_data: Dict[str, Any]) -> str:
        """Extract text content from input data for PII detection"""
        text_parts = []
        
        text_fields = ["body", "content", "message", "text", "description", "subject", "email"]
        
        for field in text_fields:
            if field in input_data and isinstance(input_data[field], str):
                text_parts.append(input_data[field])
        
        if "input_data" in input_data:
            for field in text_fields:
                if field in input_data["input_data"] and isinstance(input_data["input_data"][field], str):
                    text_parts.append(input_data["input_data"][field])
        
        if not text_parts:
            text_parts.append(str(input_data))
        
        return " ".join(text_parts)