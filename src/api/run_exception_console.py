#!/usr/bin/env python3
"""
Run Exception Console API server
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from api.exception_console_app import main

if __name__ == "__main__":
    main()


