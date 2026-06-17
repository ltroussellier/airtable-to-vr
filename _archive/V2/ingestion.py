"""
Data ingestion module for V2 flattened BrandedVariable approach.

This module provides functionality to convert hierarchical JSON data
into the flattened BrandedVariable structure and export to ESGVoc format.
"""

import json
import os
from typing import Dict, Any, List
from pathlib import Path

from models import BrandedVariable, BrandedVariableCollection


def load_hierarchical_json(file_path: str) -> Dict[str, Any]:
    """Load hierarchical JSON data from file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def convert_hierarchical_to_flattened(json_data: Dict[str, Any]) -> BrandedVariableCollection:
    """
    Convert hierarchical JSON structure to flattened BrandedVariable collection.
    
    Args:
        json_data: Hierarchical JSON data in the format from V1
        
    Returns:
        BrandedVariableCollection with all variables flattened
    """
    return BrandedVariableCollection.from_hierarchical_json(json_data)


def export_to_esgvoc_structure(
    collection: BrandedVariableCollection, 
    output_dir: str,
    add_context: bool = True
) -> None:
    """
    Export BrandedVariableCollection to ESGVoc directory structure.
    
    Args:
        collection: Collection of branded variables
        output_dir: Output directory path
        add_context: Whether to add @context field for JSON-LD
    """
    # Create output directory structure
    branded_var_dir = Path(output_dir) / "branded_variable"
    branded_var_dir.mkdir(parents=True, exist_ok=True)
    
    # Export each variable as individual JSON file
    for variable in collection.variables:
        # Prepare ESGVoc-compatible data
        esgvoc_data = variable.model_dump()
        
        if add_context:
            # Add JSON-LD context at the beginning
            esgvoc_data = {
                "@context": "000_context.jsonld",
                **esgvoc_data
            }
        
        # Write to file
        filename = f"{variable.id}.json"
        file_path = branded_var_dir / filename
        
        with open(file_path, 'w') as f:
            json.dump(esgvoc_data, f, indent=2)
        
        print(f"Exported: {filename}")


def generate_summary_report(collection: BrandedVariableCollection) -> Dict[str, Any]:
    """
    Generate a summary report of the flattened collection.
    
    Args:
        collection: Collection to analyze
        
    Returns:
        Dictionary with summary statistics
    """
    query = collection.query
    
    # Basic statistics
    total_variables = len(collection.variables)
    cf_standard_names = query.get_all_cf_standard_names()
    
    # Detailed breakdown
    cf_breakdown = {}
    for cf_name in cf_standard_names:
        variables = query.get_by_standard_name(cf_name)
        variable_roots = query.get_variable_roots_for_cf(cf_name)
        
        cf_breakdown[cf_name] = {
            "total_variables": len(variables),
            "variable_roots": variable_roots,
            "root_breakdown": {
                root: len(query.get_by_variable_root(cf_name, root))
                for root in variable_roots
            }
        }
    
    # Label statistics
    temporal_labels = set(var.temporal_label for var in collection.variables)
    vertical_labels = set(var.vertical_label for var in collection.variables)
    horizontal_labels = set(var.horizontal_label for var in collection.variables)
    area_labels = set(var.area_label for var in collection.variables)
    
    return {
        "total_variables": total_variables,
        "total_cf_standard_names": len(cf_standard_names),
        "cf_standard_names": cf_standard_names,
        "cf_breakdown": cf_breakdown,
        "label_statistics": {
            "temporal_labels": sorted(temporal_labels),
            "vertical_labels": sorted(vertical_labels),
            "horizontal_labels": sorted(horizontal_labels),
            "area_labels": sorted(area_labels)
        }
    }


def demonstrate_query_capabilities(collection: BrandedVariableCollection) -> None:
    """
    Demonstrate the query capabilities of the flattened structure.
    
    This shows how the flattened approach can simulate Option 2's structured queries.
    """
    query = collection.query
    
    print("=== V2 Flattened Structure Query Demonstration ===\n")
    
    # 1. Get all CF standard names
    print("1. All CF Standard Names:")
    for cf_name in query.get_all_cf_standard_names():
        print(f"   - {cf_name}")
    print()
    
    # 2. Get all variables for air_temperature
    print("2. All variables for 'air_temperature':")
    air_temp_vars = query.get_by_standard_name("air_temperature")
    for var in air_temp_vars:
        print(f"   - {var.id} ({var.description})")
    print()
    
    # 3. Group by variable root (simulating Option 2 structure)
    print("3. Air temperature variables grouped by variable root:")
    grouped = query.group_by_variable_root("air_temperature")
    for root_name, variables in grouped.items():
        print(f"   Variable root '{root_name}':")
        for var in variables:
            print(f"     - {var.id}")
    print()
    
    # 4. Get temporal variations of 'ta' variable root
    print("4. Temporal variations of 'ta' variable root:")
    ta_variations = query.get_temporal_variations("air_temperature", "ta")
    for var in ta_variations:
        print(f"   - {var.id} (temporal: {var.temporal_label})")
    print()
    
    # 5. Find variable by label combination
    print("5. Find variable with labels (tavg, p19, hxy, air):")
    found_var = query.find_by_labels("tavg", "p19", "hxy", "air")
    if found_var:
        print(f"   Found: {found_var.id} - {found_var.description}")
    else:
        print("   Not found")
    print()
    
    # 6. Reverse lookup
    print("6. Reverse lookup examples:")
    test_keys = ["ta_tavg-p19-hxy-air", "tas_tavg-h2m-hxy-u", "unknown_key"]
    for key in test_keys:
        cf_name = query.find_cf_standard_name(key)
        print(f"   {key} -> {cf_name if cf_name else 'Not found'}")
    print()


def process_hierarchical_file(
    input_file: str,
    output_dir: str,
    show_demo: bool = True,
    generate_report: bool = True
) -> BrandedVariableCollection:
    """
    Complete processing pipeline: load hierarchical JSON, convert to flattened, and export.
    
    Args:
        input_file: Path to hierarchical JSON file
        output_dir: Directory to export ESGVoc files
        show_demo: Whether to show query demonstration
        generate_report: Whether to generate and display summary report
        
    Returns:
        The processed BrandedVariableCollection
    """
    print(f"Processing: {input_file}")
    print(f"Output directory: {output_dir}\n")
    
    # Load and convert
    json_data = load_hierarchical_json(input_file)
    collection = convert_hierarchical_to_flattened(json_data)
    
    print(f"Converted {len(collection.variables)} branded variables to flattened structure")
    
    # Export to ESGVoc format
    export_to_esgvoc_structure(collection, output_dir)
    print(f"Exported to: {output_dir}/branded_variable/")
    print()
    
    # Generate summary report
    if generate_report:
        report = generate_summary_report(collection)
        print("=== Summary Report ===")
        print(f"Total Variables: {report['total_variables']}")
        print(f"CF Standard Names: {report['total_cf_standard_names']}")
        print("\nBreakdown by CF Standard Name:")
        for cf_name, details in report['cf_breakdown'].items():
            print(f"  {cf_name}: {details['total_variables']} variables")
            for root, count in details['root_breakdown'].items():
                print(f"    - {root}: {count} variable(s)")
        print()
    
    # Demonstrate query capabilities
    if show_demo:
        demonstrate_query_capabilities(collection)
    
    return collection


if __name__ == "__main__":
    # Example usage
    input_file = "../V1/example_hierarchical.json"
    output_dir = "./esgvoc_output"
    
    if os.path.exists(input_file):
        collection = process_hierarchical_file(input_file, output_dir)
    else:
        print(f"Input file not found: {input_file}")
        print("Please provide a valid hierarchical JSON file path.")