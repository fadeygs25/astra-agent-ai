import logging
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.schemas import StandardizedInput

from .email_ingestion import EmailIngestion
from .pdf_processor import PDFProcessor
from .webhook_ingestion import WebhookIngestion

logger = logging.getLogger(__name__)


class IngestionManager:

    def __init__(self) -> None:
        self.email_ingestion: Optional[EmailIngestion] = None
        self.webhook_ingestion: Optional[WebhookIngestion] = None
        self.pdf_processor: PDFProcessor = PDFProcessor()

        if settings.EMAIL_IMAP_SERVER and settings.EMAIL_USER and settings.EMAIL_PASSWORD:
            self.email_ingestion = EmailIngestion(
                imap_server=settings.EMAIL_IMAP_SERVER,
                imap_port=settings.EMAIL_IMAP_PORT,
                user=settings.EMAIL_USER,
                password=settings.EMAIL_PASSWORD,
                folder=settings.EMAIL_FOLDER,
            )

        if settings.WEBHOOK_SECRET:
            self.webhook_ingestion = WebhookIngestion(secret=settings.WEBHOOK_SECRET)

    def ingest_from_email(self, limit: int = 10) -> List[StandardizedInput]:

        if not self.email_ingestion:
            logger.warning("Email ingestion not configured")
            return []

        try:
            return self.email_ingestion.fetch_unread_emails(limit=limit)
        except Exception as e:
            logger.error(f"Error ingesting from email: {e}")
            return []

    def ingest_from_webhook(
        self, payload: Dict[str, Any], headers: Dict[str, str]
    ) -> Optional[StandardizedInput]:

        if not self.webhook_ingestion:
            logger.warning("Webhook ingestion not configured")
            return None

        try:
            return self.webhook_ingestion.process_webhook(payload, headers)
        except Exception as e:
            logger.error(f"Error ingesting from webhook: {e}")
            return None

    def ingest_from_pdf(
        self, pdf_path: str, case_id: Optional[str] = None
    ) -> Optional[StandardizedInput]:

        try:
            return self.pdf_processor.process_pdf(pdf_path, case_id)
        except Exception as e:
            logger.error(f"Error ingesting from PDF: {e}")
            return None

    def process_input(self, input_data: StandardizedInput) -> StandardizedInput:

        return input_data
