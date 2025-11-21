"""Ingestion manager - Orchestrates all ingestion sources"""

from typing import List, Optional, Dict, Any
import logging

from ..models.schemas import StandardizedInput, InputSource
from .email_ingestion import EmailIngestion
from .webhook_ingestion import WebhookIngestion
from .pdf_processor import PDFProcessor
from ..config.settings import settings

logger = logging.getLogger(__name__)


class IngestionManager:
    """Manages all ingestion sources"""
    
    def __init__(self):
        self.email_ingestion: Optional[EmailIngestion] = None
        self.webhook_ingestion: Optional[WebhookIngestion] = None
        self.pdf_processor = PDFProcessor()
        
        # Initialize email ingestion if configured
        if settings.EMAIL_IMAP_SERVER and settings.EMAIL_USER and settings.EMAIL_PASSWORD:
            self.email_ingestion = EmailIngestion(
                imap_server=settings.EMAIL_IMAP_SERVER,
                imap_port=settings.EMAIL_IMAP_PORT,
                user=settings.EMAIL_USER,
                password=settings.EMAIL_PASSWORD,
                folder=settings.EMAIL_FOLDER
            )
        
        # Initialize webhook ingestion if configured
        if settings.WEBHOOK_SECRET:
            self.webhook_ingestion = WebhookIngestion(secret=settings.WEBHOOK_SECRET)
    
    def ingest_from_email(self, limit: int = 10) -> List[StandardizedInput]:
        """Ingest from email"""
        if not self.email_ingestion:
            logger.warning("Email ingestion not configured")
            return []
        
        try:
            return self.email_ingestion.fetch_unread_emails(limit=limit)
        except Exception as e:
            logger.error(f"Error ingesting from email: {e}")
            return []
    
    def ingest_from_webhook(
        self,
        payload: Dict[str, Any],
        headers: Dict[str, str]
    ) -> Optional[StandardizedInput]:
        """Ingest from webhook"""
        if not self.webhook_ingestion:
            logger.warning("Webhook ingestion not configured")
            return None
        
        try:
            return self.webhook_ingestion.process_webhook(payload, headers)
        except Exception as e:
            logger.error(f"Error ingesting from webhook: {e}")
            return None
    
    def ingest_from_pdf(self, pdf_path: str, case_id: Optional[str] = None) -> Optional[StandardizedInput]:
        """Ingest from PDF"""
        try:
            return self.pdf_processor.process_pdf(pdf_path, case_id)
        except Exception as e:
            logger.error(f"Error ingesting from PDF: {e}")
            return None
    
    def process_input(self, input_data: StandardizedInput) -> StandardizedInput:
        """Process and validate standardized input"""
        # Add any preprocessing here
        # For now, just return as-is
        return input_data

