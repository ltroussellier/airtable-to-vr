"""
V1 - Airtable to Variable Registry Base JSONs Converter

This package implements Option 2 (Structured Mapping) from the ESGVoc integration
analysis for converting hierarchical Airtable data to ESGVoc format.

Key components:
- models.py: Pydantic data models for hierarchical and ESGVoc structures
- ingestion.py: Data loading and export functions
- main.py: Command-line interface and demonstration script

The package converts from:
- Hierarchical JSON (CF standard name → variable root → branding suffix)

To ESGVoc format with:
- VariableCFDD (variable registries)
- RootVariableDD (variable root references)  
- BrandedVariable (individual branded variables)
- Label objects (temporal, vertical, horizontal, area)
"""

from .models import (
    # Hierarchical models
    BrandingSuffix,
    VariableRoot,
    BrandedVariableDD,
    StandardName,
    TransformedData,
    
    # ESGVoc models (Option 2)
    RootVariableDD,
    VariableCFDD,
    BrandedVariable,
    TemporalLabel,
    VerticalLabel,
    HorizontalLabel,
    AreaLabel
)

from .ingestion import (
    load_hierarchical_json,
    export_to_esgvoc_option2,
    export_hierarchical_json,
    get_export_statistics
)

__version__ = "1.0.0"
__all__ = [
    # Hierarchical models
    "BrandingSuffix",
    "VariableRoot", 
    "BrandedVariableDD",
    "StandardName",
    "TransformedData",
    
    # ESGVoc models
    "RootVariableDD",
    "VariableCFDD", 
    "BrandedVariable",
    "TemporalLabel",
    "VerticalLabel",
    "HorizontalLabel",
    "AreaLabel",
    
    # Functions
    "load_hierarchical_json",
    "export_to_esgvoc_option2",
    "export_hierarchical_json", 
    "get_export_statistics"
]