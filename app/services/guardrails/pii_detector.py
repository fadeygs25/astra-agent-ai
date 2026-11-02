import logging
import re
from typing import Any, Dict, List, Optional

try:
    from presidio_analyzer import AnalyzerEngine
    from presidio_anonymizer import AnonymizerEngine

    PRESIDIO_AVAILABLE = True
except ImportError:
    PRESIDIO_AVAILABLE = False
    logging.warning("Presidio not available, using basic PII detection")

from app.core.config import settings

logger = logging.getLogger(__name__)


class PIIDetector:

    def __init__(self):
        self.analyzer = None
        self.anonymizer = None

        if PRESIDIO_AVAILABLE and settings.PII_DETECTION_ENABLED:
            try:
                self.analyzer = AnalyzerEngine()
                self.anonymizer = AnonymizerEngine()
                logger.info("Presidio PII detector initialized")
            except Exception as e:
                logger.error(f"Error initializing Presidio: {e}")

    def detect(self, text: str) -> List[Dict[str, Any]]:

        if not settings.PII_DETECTION_ENABLED:
            return []

        try:
            if self.analyzer:

                results = self.analyzer.analyze(text=text, language="en")
                detected = [
                    {
                        "entity_type": result.entity_type,
                        "start": result.start,
                        "end": result.end,
                        "score": result.score,
                        "text": text[result.start : result.end],
                    }
                    for result in results
                ]
                for basic_ent in self._basic_detection(text):
                    if not any(
                        not (basic_ent["end"] <= d["start"] or basic_ent["start"] >= d["end"])
                        for d in detected
                    ):
                        detected.append(basic_ent)
                return detected
            else:

                return self._basic_detection(text)

        except Exception as e:
            logger.error(f"Error detecting PII: {e}")
            return []

    def mask(self, text: str, pii_entities: Optional[List[Dict[str, Any]]] = None) -> str:

        if not settings.PII_DETECTION_ENABLED:
            return text

        try:
            if not pii_entities:
                pii_entities = self.detect(text)

            if not pii_entities:
                return text

            if self.anonymizer:

                analyzer_results = self._convert_to_presidio_results(pii_entities, text)
                anonymized = self.anonymizer.anonymize(text=text, analyzer_results=analyzer_results)
                return str(anonymized.text)
            else:

                return self._basic_masking(text, pii_entities)

        except Exception as e:
            logger.error(f"Error masking PII: {e}")
            return text

    def _basic_detection(self, text: str) -> List[Dict[str, Any]]:

        entities = []

        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        for match in re.finditer(email_pattern, text):
            entities.append(
                {
                    "entity_type": "EMAIL_ADDRESS",
                    "start": match.start(),
                    "end": match.end(),
                    "score": 0.9,
                    "text": match.group(),
                }
            )

        phone_pattern = r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"
        for match in re.finditer(phone_pattern, text):
            entities.append(
                {
                    "entity_type": "PHONE_NUMBER",
                    "start": match.start(),
                    "end": match.end(),
                    "score": 0.8,
                    "text": match.group(),
                }
            )

        ssn_pattern = r"\b\d{3}-\d{2}-\d{4}\b"
        for match in re.finditer(ssn_pattern, text):
            entities.append(
                {
                    "entity_type": "SSN",
                    "start": match.start(),
                    "end": match.end(),
                    "score": 0.95,
                    "text": match.group(),
                }
            )

        return entities

    def _basic_masking(self, text: str, entities: List[Dict[str, Any]]) -> str:

        masked_text = text

        sorted_entities = sorted(entities, key=lambda x: x["start"], reverse=True)

        for entity in sorted_entities:
            start = entity["start"]
            end = entity["end"]
            entity_type = entity["entity_type"]

            if entity_type == "EMAIL_ADDRESS":
                mask = "[EMAIL]"
            elif entity_type == "PHONE_NUMBER":
                mask = "[PHONE]"
            elif entity_type == "SSN":
                mask = "[SSN]"
            else:
                mask = "[REDACTED]"

            masked_text = masked_text[:start] + mask + masked_text[end:]

        return masked_text

    def _convert_to_presidio_results(self, entities: List[Dict[str, Any]], text: str):
        """Convert our entity format to Presidio's RecognizerResult format"""
        from presidio_analyzer import RecognizerResult

        results = []
        for entity in entities:
            result = RecognizerResult(
                entity_type=entity["entity_type"],
                start=entity["start"],
                end=entity["end"],
                score=entity.get("score", 0.9),
            )
            results.append(result)
        return results
