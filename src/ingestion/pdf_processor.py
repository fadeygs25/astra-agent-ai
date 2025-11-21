"""PDF processing - Extract text and data from PDFs"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import logging

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logging.warning("pdfplumber not available, PDF processing will be limited")

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

from ..models.schemas import StandardizedInput, InputSource
from datetime import datetime

logger = logging.getLogger(__name__)


class PDFProcessor:
    """PDF processor"""
    
    def __init__(self):
        if not PDFPLUMBER_AVAILABLE and not PYPDF2_AVAILABLE:
            raise ImportError("Neither pdfplumber nor PyPDF2 is available. Please install one.")
    
    def process_pdf(
        self,
        pdf_path: str,
        case_id: Optional[str] = None
    ) -> Optional[StandardizedInput]:
        """Process PDF file and convert to standardized format"""
        try:
            path = Path(pdf_path)
            if not path.exists():
                logger.error(f"PDF file not found: {pdf_path}")
                return None
            
            # Extract text
            text = self._extract_text(pdf_path)
            
            # Extract tables (if pdfplumber available)
            tables = []
            if PDFPLUMBER_AVAILABLE:
                tables = self._extract_tables(pdf_path)
            
            # Create case ID if not provided
            if not case_id:
                case_id = f"pdf_{path.stem}_{int(datetime.now().timestamp())}"
            
            # Create standardized input
            return StandardizedInput(
                case_id=case_id,
                source=InputSource.PDF,
                timestamp=datetime.now(),
                input_data={
                    "text": text,
                    "tables": tables,
                    "file_path": str(pdf_path),
                    "file_name": path.name,
                    "file_size": path.stat().st_size
                },
                metadata={
                    "pages": self._get_page_count(pdf_path),
                    "processed_at": datetime.now().isoformat()
                }
            )
        
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            return None
    
    def _extract_text(self, pdf_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        
        # Try pdfplumber first (better for tables)
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                return text.strip()
            except Exception as e:
                logger.warning(f"pdfplumber extraction failed: {e}, trying PyPDF2")
        
        # Fallback to PyPDF2
        if PYPDF2_AVAILABLE:
            try:
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
                return text.strip()
            except Exception as e:
                logger.error(f"PyPDF2 extraction failed: {e}")
        
        return text.strip()
    
    def _extract_tables(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract tables from PDF (requires pdfplumber)"""
        if not PDFPLUMBER_AVAILABLE:
            return []
        
        tables = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    for table in page_tables:
                        tables.append({
                            "page": page_num + 1,
                            "data": table
                        })
        except Exception as e:
            logger.error(f"Error extracting tables: {e}")
        
        return tables
    
    def _get_page_count(self, pdf_path: str) -> int:
        """Get number of pages in PDF"""
        try:
            if PDFPLUMBER_AVAILABLE:
                with pdfplumber.open(pdf_path) as pdf:
                    return len(pdf.pages)
            elif PYPDF2_AVAILABLE:
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    return len(reader.pages)
        except Exception as e:
            logger.error(f"Error getting page count: {e}")
        
        return 0

