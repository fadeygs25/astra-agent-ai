from typing import Dict, Any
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

    def process(
        self,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any]
    ) -> Dict[str, Any]:

        results = {
            "pii_detected": False,
            "pii_masked": False,
            "rule_evaluation": None,
            "schema_valid": False,
            "approved": False
        }

        if settings.PII_DETECTION_ENABLED:

            input_text = str(input_data)
            pii_entities = self.pii_detector.detect(input_text)
            if pii_entities:
                results["pii_detected"] = True
                masked_input = self.pii_detector.mask(input_text, pii_entities)
                results["pii_masked"] = True
                logger.info(f"PII detected and masked: {len(pii_entities)} entities")

        if settings.RULE_ENGINE_ENABLED:
            rule_result = self.rule_engine.evaluate(output_data)
            results["rule_evaluation"] = rule_result
            logger.debug(f"Rule evaluation: {rule_result['action']}")

        if settings.SCHEMA_VALIDATION_ENABLED:
            schema_valid, schema_error, schema_errors = self.schema_guard.validate(output_data)
            results["schema_valid"] = schema_valid
            if not schema_valid:
                results["schema_errors"] = schema_errors
                logger.warning(f"Schema validation failed: {schema_error}")

        if (results["schema_valid"] and
            results["rule_evaluation"] and
            results["rule_evaluation"]["action"] == "approve"):
            results["approved"] = True

        return results