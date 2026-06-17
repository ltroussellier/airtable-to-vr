"""
Main demonstration script for V2 flattened BrandedVariable approach.

This script shows how to use the V2 implementation to convert hierarchical
data to flattened structure and demonstrates the query capabilities.
"""

import os
import sys
from pathlib import Path
from ingestion import process_hierarchical_file


def main():
    """Main demonstration function."""
    print("=== V2 Flattened BrandedVariable Implementation ===\n")
    
    # Input and output paths
    input_file = "../V1/example_hierarchical.json"
    output_dir = "./esgvoc_output"
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        print("Please ensure the V1 example file exists.")
        return 1
    
    try:
        # Process the hierarchical file
        collection = process_hierarchical_file(
            input_file=input_file,
            output_dir=output_dir,
            show_demo=True,
            generate_report=True
        )
        
        print("=== Additional Query Examples ===\n")
        
        # Show some additional query capabilities
        query = collection.query
        
        # Example 1: Find all surface temperature variables
        print("Surface temperature variables (containing 'surface' or 'h2m'):")
        surface_vars = [
            var for var in collection.variables 
            if 'surface' in var.description.lower() or var.vertical_label == 'h2m'
        ]
        for var in surface_vars:
            print(f"  - {var.id}: {var.description}")
        print()
        
        # Example 2: Show CMIP6 compound names (if available)
        print("CMIP6 Compound Names:")
        cmip6_examples = [var for var in collection.variables if var.cmip6_compound_name]
        if cmip6_examples:
            for var in cmip6_examples[:3]:  # Show first 3 examples
                print(f"  - {var.id}: {var.cmip6_compound_name}")
            if len(cmip6_examples) > 3:
                print(f"  ... and {len(cmip6_examples) - 3} more with CMIP6 compound names")
        else:
            print("  No CMIP6 compound names available in this dataset")
        print()
        
        # Example 3: Group by temporal label
        print("Variables grouped by temporal label:")
        temporal_groups = {}
        for var in collection.variables:
            temporal = var.temporal_label
            if temporal not in temporal_groups:
                temporal_groups[temporal] = []
            temporal_groups[temporal].append(var)
        
        for temporal_label, vars_list in temporal_groups.items():
            print(f"  {temporal_label}: {len(vars_list)} variable(s)")
            for var in vars_list[:2]:  # Show first 2 examples
                print(f"    - {var.id}")
            if len(vars_list) > 2:
                print(f"    ... and {len(vars_list) - 2} more")
        print()
        
        # Example 4: Statistics
        print("=== Collection Statistics ===")
        print(f"Total branded variables: {len(collection.variables)}")
        print(f"Unique CF standard names: {len(query.get_all_cf_standard_names())}")
        print(f"Unique temporal labels: {len(set(var.temporal_label for var in collection.variables))}")
        print(f"Unique vertical labels: {len(set(var.vertical_label for var in collection.variables))}")
        print(f"Unique realms: {len(set(var.realm for var in collection.variables))}")
        print(f"CMIP6 compound names: {len(set(var.cmip6_compound_name for var in collection.variables if var.cmip6_compound_name))}")
        print()
        
        print("✅ V2 implementation completed successfully!")
        print(f"📁 Output files available in: {os.path.abspath(output_dir)}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error during processing: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())