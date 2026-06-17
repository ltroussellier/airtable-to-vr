"""
V5 Airtable to Variable Registry Processor.

Key fix: Proper resolution of linked fields (realm, cf_standard_name)
that were showing Airtable record IDs in V4.
"""

from .models import BrandedVariable, BrandedVariableCollection, QueryHelper
from .v5_processor import V5DataProcessor

__all__ = [
    "BrandedVariable",
    "BrandedVariableCollection",
    "QueryHelper",
    "V5DataProcessor",
]
