"""
Logger utility - kept for backward compatibility
Note: Use app.core.logging.setup_logging() instead
"""
import logging
import sys
from pathlib import Path
from app.core.config import settings

def setup_logging():
    """Setup logging - kept for backward compatibility"""
    log_file = Path(settings.LOG_FILE)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)
