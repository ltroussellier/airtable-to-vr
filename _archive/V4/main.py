#!/usr/bin/env python3
"""
Main entry point for V4 Data Processing.

This script processes v1.2.1b data from Airtable and generates:
1. BrandedVariable JSON files with V4 model (including positive_direction and positive fields)
2. Comprehensive report covering status filtering, duplicates, and processing results
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from v4_processor import main as processor_main


if __name__ == "__main__":
    sys.exit(processor_main())