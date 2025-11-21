"""Email ingestion - Process emails from IMAP/POP3"""

import imaplib
import email
from email.header import decode_header
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from ..models.schemas import StandardizedInput, InputSource

logger = logging.getLogger(__name__)


class EmailIngestion:
    """Email ingestion handler"""
    
    def __init__(
        self,
        imap_server: str,
        imap_port: int,
        user: str,
        password: str,
        folder: str = "INBOX"
    ):
        self.imap_server = imap_server
        self.imap_port = imap_port
        self.user = user
        self.password = password
        self.folder = folder
        self.mail = None
    
    def connect(self) -> bool:
        """Connect to email server"""
        try:
            self.mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.mail.login(self.user, self.password)
            self.mail.select(self.folder)
            logger.info(f"Connected to email server: {self.imap_server}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to email server: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from email server"""
        if self.mail:
            try:
                self.mail.close()
                self.mail.logout()
            except Exception as e:
                logger.error(f"Error disconnecting: {e}")
    
    def fetch_unread_emails(self, limit: int = 10) -> List[StandardizedInput]:
        """Fetch unread emails and convert to standardized format"""
        if not self.mail:
            if not self.connect():
                return []
        
        try:
            # Search for unread emails
            status, messages = self.mail.search(None, 'UNSEEN')
            if status != 'OK':
                logger.warning("No unread emails found")
                return []
            
            email_ids = messages[0].split()
            if not email_ids:
                return []
            
            # Limit results
            email_ids = email_ids[:limit]
            
            standardized_inputs = []
            for email_id in email_ids:
                try:
                    standardized = self._process_email(email_id)
                    if standardized:
                        standardized_inputs.append(standardized)
                except Exception as e:
                    logger.error(f"Error processing email {email_id}: {e}")
                    continue
            
            return standardized_inputs
        
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def _process_email(self, email_id: bytes) -> Optional[StandardizedInput]:
        """Process a single email"""
        try:
            # Fetch email
            status, msg_data = self.mail.fetch(email_id, '(RFC822)')
            if status != 'OK':
                return None
            
            email_body = msg_data[0][1]
            email_message = email.message_from_bytes(email_body)
            
            # Extract subject
            subject = self._decode_header(email_message["Subject"])
            
            # Extract body
            body = self._extract_body(email_message)
            
            # Extract attachments
            attachments = self._extract_attachments(email_message)
            
            # Extract metadata
            sender = email_message["From"]
            date = email_message["Date"]
            message_id = email_message["Message-ID"]
            
            # Create standardized input
            case_id = f"email_{email_id.decode()}_{int(datetime.now().timestamp())}"
            
            return StandardizedInput(
                case_id=case_id,
                source=InputSource.EMAIL,
                timestamp=datetime.now(),
                input_data={
                    "subject": subject or "",
                    "body": body,
                    "attachments": attachments
                },
                metadata={
                    "sender": sender,
                    "date": date,
                    "message_id": message_id,
                    "email_id": email_id.decode()
                }
            )
        
        except Exception as e:
            logger.error(f"Error processing email: {e}")
            return None
    
    def _decode_header(self, header: Optional[str]) -> str:
        """Decode email header"""
        if not header:
            return ""
        
        try:
            decoded_parts = decode_header(header)
            decoded_string = ""
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    if encoding:
                        decoded_string += part.decode(encoding)
                    else:
                        decoded_string += part.decode('utf-8', errors='ignore')
                else:
                    decoded_string += part
            return decoded_string
        except Exception as e:
            logger.error(f"Error decoding header: {e}")
            return str(header)
    
    def _extract_body(self, email_message) -> str:
        """Extract email body"""
        body = ""
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        body += part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    except Exception:
                        pass
        else:
            try:
                body = email_message.get_payload(decode=True).decode('utf-8', errors='ignore')
            except Exception:
                body = str(email_message.get_payload())
        
        return body
    
    def _extract_attachments(self, email_message) -> List[Dict[str, Any]]:
        """Extract email attachments"""
        attachments = []
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_disposition = str(part.get("Content-Disposition"))
                
                if "attachment" in content_disposition:
                    filename = part.get_filename()
                    if filename:
                        attachments.append({
                            "filename": filename,
                            "content_type": part.get_content_type(),
                            "size": len(part.get_payload(decode=True)) if part.get_payload(decode=True) else 0
                        })
        
        return attachments

