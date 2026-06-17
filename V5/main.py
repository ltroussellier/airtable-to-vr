#!/usr/bin/env python3
"""
Main entry point for V5 Data Processing.

This script processes data from Airtable and generates:
1. BrandedVariable JSON files with properly resolved linked fields
2. Comprehensive report covering the processing results

Key fix in V5: Proper resolution of linked fields (realm, cf_standard_name)
that were showing Airtable record IDs in V4.
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from v5_processor import main as processor_main


if __name__ == "__main__":
    sys.exit(processor_main())
