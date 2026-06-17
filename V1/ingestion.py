"""
Data ingestion and export functions for Variable Registry.

Handles conversion from hierarchical JSON to ESGVoc format
using Option 2 (Structured Mapping) approach.
"""

import json
from pathlib import Path
from typing import Dict, List, Set
from models import (
    TransformedData, 
    VariableCFDD, 
    RootVariableDD, 
    BrandedVariable,
    TemporalLabel,
    VerticalLabel,
    HorizontalLabel,
    AreaLabel
)


def load_hierarchical_json(file_path: Path) -> TransformedData:
    """
    Load hierarchical JSON data and convert to TransformedData model.
    
    Args:
        file_path: Path to the JSON file containing hierarchical data
        
    Returns:
        TransformedData instance
    """
    with open(file_path, 'r') as f:
        json_data = json.load(f)
    
    return TransformedData.from_json_data(json_data)


def export_to_esgvoc_option2(transformed_data: TransformedData, output_dir: Path) -> None:
    """
    Export TransformedData to ESGVoc format using Option 2 (Structured Mapping).
    
    Args:
        transformed_data: The hierarchical data to export
        output_dir: Directory to write the ESGVoc JSON files
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (output_dir / "variable_registry").mkdir(exist_ok=True)
    (output_dir / "branded_variable").mkdir(exist_ok=True)
    (output_dir / "temporal_label").mkdir(exist_ok=True)
    (output_dir / "vertical_label").mkdir(exist_ok=True)
    (output_dir / "horizontal_label").mkdir(exist_ok=True)
    (output_dir / "area_label").mkdir(exist_ok=True)
    
    # Collect all labels for deduplication
    temporal_labels: Set[str] = set()
    vertical_labels: Set[str] = set()
    horizontal_labels: Set[str] = set()
    area_labels: Set[str] = set()
    
    # Process each CF standard name
    for cf_name, std_name in transformed_data.standard_name.items():
        # Create variable roots for this registry
        variable_roots = []
        
        for var_root_name, var_root in std_name.variable_root_name.items():
            # Collect branded variable IDs for this root
            branded_var_ids = []
            
            for suffix_name, suffix in var_root.branding_suffix.items():
                branded_var_id = f"{var_root_name}_{suffix_name}"
                branded_var_ids.append(branded_var_id)
                
                # Create individual branded variable file
                branded_var = BrandedVariable(
                    id=branded_var_id,
                    drs_name=branded_var_id,
                    cf_standard_name=cf_name,
                    variable_root_name=var_root_name,
                    branding_suffix_name=suffix_name,
                    description=suffix.brand_description,
                    dimensions=suffix.dimensions,
                    cell_methods=suffix.cell_methods,
                    temporal_label_id=suffix.temporal_label,
                    vertical_label_id=suffix.vertical_label,
                    horizontal_label_id=suffix.horizontal_label,
                    area_label_id=suffix.area_label,
                    realm=suffix.realm
                )
                
                # Write branded variable file
                _write_esgvoc_json(
                    branded_var.dict(),
                    output_dir / "branded_variable" / f"{branded_var_id}.json"
                )
                
                # Collect labels
                temporal_labels.add(suffix.temporal_label)
                vertical_labels.add(suffix.vertical_label)
                horizontal_labels.add(suffix.horizontal_label)
                area_labels.add(suffix.area_label)
            
            # Create variable root reference
            root_ref = RootVariableDD(
                variable_root_name=var_root_name,
                var_def_qualifier=var_root.var_def_qualifier,
                branded_variables=branded_var_ids
            )
            variable_roots.append(root_ref)
        
        # Create variable registry
        registry = VariableCFDD(
            id=cf_name,
            drs_name=cf_name,
            cf_standard_name=cf_name,
            units=std_name.units,
            sn_status=std_name.sn_status,
            variable_roots=variable_roots,
            description=f"{cf_name.replace('_', ' ').title()} registry"
        )
        
        # Write registry file
        _write_esgvoc_json(
            registry.dict(),
            output_dir / "variable_registry" / f"{cf_name}.json"
        )
    
    # Create label files
    _create_temporal_labels(temporal_labels, output_dir / "temporal_label")
    _create_vertical_labels(vertical_labels, output_dir / "vertical_label")
    _create_horizontal_labels(horizontal_labels, output_dir / "horizontal_label")
    _create_area_labels(area_labels, output_dir / "area_label")


def _write_esgvoc_json(data: dict, file_path: Path) -> None:
    """Write a JSON file with ESGVoc context."""
    with open(file_path, 'w') as f:
        json.dump({
            "@context": "000_context.jsonld",
            **data
        }, f, indent=2)


def _create_temporal_labels(labels: Set[str], output_dir: Path) -> None:
    """Create temporal label files."""
    for label in labels:
        temp_label = TemporalLabel(
            id=label,
            drs_name=label,
            description=f"Temporal label: {label}",
            label=label
        )
        _write_esgvoc_json(
            temp_label.dict(),
            output_dir / f"{label}.json"
        )


def _create_vertical_labels(labels: Set[str], output_dir: Path) -> None:
    """Create vertical label files."""
    for label in labels:
        vert_label = VerticalLabel(
            id=label,
            regex=f"^{label}$",
            description=f"Vertical label: {label}"
        )
        _write_esgvoc_json(
            vert_label.dict(),
            output_dir / f"{label}.json"
        )


def _create_horizontal_labels(labels: Set[str], output_dir: Path) -> None:
    """Create horizontal label files."""
    for label in labels:
        horiz_label = HorizontalLabel(
            id=label,
            drs_name=label,
            description=f"Horizontal label: {label}",
            label=label
        )
        _write_esgvoc_json(
            horiz_label.dict(),
            output_dir / f"{label}.json"
        )


def _create_area_labels(labels: Set[str], output_dir: Path) -> None:
    """Create area label files."""
    for label in labels:
        area_label = AreaLabel(
            id=label,
            drs_name=label,
            description=f"Area label: {label}",
            label=label
        )
        _write_esgvoc_json(
            area_label.dict(),
            output_dir / f"{label}.json"
        )


def export_hierarchical_json(transformed_data: TransformedData, output_file: Path) -> None:
    """
    Export TransformedData back to hierarchical JSON format.
    
    Args:
        transformed_data: The data to export
        output_file: Path to write the JSON file
    """
    with open(output_file, 'w') as f:
        json.dump(transformed_data.dict(), f, indent=2)


def get_export_statistics(transformed_data: TransformedData) -> Dict[str, int]:
    """
    Get statistics about the data to be exported.
    
    Args:
        transformed_data: The data to analyze
        
    Returns:
        Dictionary with counts of various elements
    """
    stats = {
        'cf_standard_names': len(transformed_data.standard_name),
        'variable_roots': 0,
        'branded_variables': 0,
        'temporal_labels': set(),
        'vertical_labels': set(),
        'horizontal_labels': set(),
        'area_labels': set()
    }
    
    for cf_name, std_name in transformed_data.standard_name.items():
        stats['variable_roots'] += len(std_name.variable_root_name)
        
        for var_root_name, var_root in std_name.variable_root_name.items():
            stats['branded_variables'] += len(var_root.branding_suffix)
            
            for suffix_name, suffix in var_root.branding_suffix.items():
                stats['temporal_labels'].add(suffix.temporal_label)
                stats['vertical_labels'].add(suffix.vertical_label)
                stats['horizontal_labels'].add(suffix.horizontal_label)
                stats['area_labels'].add(suffix.area_label)
    
    # Convert sets to counts
    stats['temporal_labels'] = len(stats['temporal_labels'])
    stats['vertical_labels'] = len(stats['vertical_labels'])
    stats['horizontal_labels'] = len(stats['horizontal_labels'])
    stats['area_labels'] = len(stats['area_labels'])
    
    return stats