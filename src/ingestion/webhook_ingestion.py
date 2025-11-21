"""Webhook ingestion - Process webhook requests"""

from typing import Dict, Any, Optional
from datetime import datetime
import logging
import hashlib
import hmac

from ..models.schemas import StandardizedInput, InputSource

logger = logging.getLogger(__name__)


class WebhookIngestion:
    """Webhook ingestion handler"""
    
    def __init__(self, secret: Optional[str] = None):
        self.secret = secret
    
    def verify_signature(self, payload: bytes, signature: str) -> bool:
        """Verify webhook signature"""
        if not self.secret:
            logger.warning("No webhook secret configured, skipping verification")
            return True
        
        try:
            expected_signature = hmac.new(
                self.secret.encode(),
                payload,
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            logger.error(f"Error verifying signature: {e}")
            return False
    
    def process_webhook(
        self,
        payload: Dict[str, Any],
        headers: Dict[str, str],
        verify: bool = True
    ) -> Optional[StandardizedInput]:
        """Process webhook payload and convert to standardized format"""
        try:
            # Verify signature if enabled
            if verify and self.secret:
                signature = headers.get("X-Signature") or headers.get("X-Hub-Signature-256", "").replace("sha256=", "")
                if not self.verify_signature(str(payload).encode(), signature):
                    logger.warning("Invalid webhook signature")
                    return None
            
            # Extract data
            case_id = payload.get("case_id") or f"webhook_{int(datetime.now().timestamp())}"
            
            # Create standardized input
            return StandardizedInput(
                case_id=case_id,
                source=InputSource.WEBHOOK,
                timestamp=datetime.now(),
                input_data=payload.get("data", payload),
                metadata={
                    "headers": headers,
                    "event_type": payload.get("event_type", "unknown"),
                    "source": payload.get("source", "unknown")
                }
            )
        
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            return None

