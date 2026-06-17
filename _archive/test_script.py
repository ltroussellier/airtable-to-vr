#!/usr/bin/env python3
"""
Test script to load JSON files from standard_names_output directory
into Pydantic models and pretty print them.
"""

import json
import random
from pathlib import Path
from pydantic_models import TransformedData, BrandedVariableDD


def load_and_test_json_file(json_file_path: Path):
    """Load a JSON file and create a Pydantic model instance."""
    print(f"Loading: {json_file_path.name}")
    print("=" * 50)
    
    try:
        # Load JSON data
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Create Pydantic model instance using the new method
        model = TransformedData.from_json_data(data)
        
        # Pretty print the model data
        print("✅ Successfully loaded into Pydantic model!")
        print("\nModel data:")
        print(json.dumps(model.model_dump(), indent=2))
        
        # Display structured information
        print("\n📊 Structured Information:")
        for std_name, std_data in model.standard_name.items():
            print(f"\n🏷️  Standard Name: {std_name}")
            print(f"   Units: {std_data.units}")
            print(f"   Status: {std_data.sn_status}")
            
            for var_root, var_data in std_data.variable_root_name.items():
                print(f"\n   📋 Variable Root: {var_root}")
                print(f"      Qualifier: {var_data.var_def_qualifier}")
                
                for brand_suffix, brand_data in var_data.branding_suffix.items():
                    print(f"\n      🔖 Branding Suffix: {brand_suffix}")
                    print(f"         Description: {brand_data.brand_description.strip()}")
                    print(f"         Status: {brand_data.bn_status}")
                    print(f"         Dimensions: {', '.join(brand_data.dimensions)}")
                    print(f"         Cell Methods: {brand_data.cell_methods}")
                    print(f"         Temporal Label: {brand_data.temporal_label}")
                    print(f"         Vertical Label: {brand_data.vertical_label}")
                    print(f"         Horizontal Label: {brand_data.horizontal_label}")
                    print(f"         Area Label: {brand_data.area_label}")
                    print(f"         Realm: {brand_data.realm}")
        
        # Demonstrate BrandedVariableDD usage
        print(f"\n{'='*60}")
        print("🏷️  BRANDED VARIABLES (BrandedVariableDD Models):")
        print(f"{'='*60}")
        branded_vars = model.get_branded_variables()
        for i, branded_var in enumerate(branded_vars, 1):
            print(f"\n#{i} Variable: {branded_var.variable_root_name} -> {branded_var.branding_suffix_name}")
            print(f"    📝 Description: {branded_var.brand_description.strip()}")
            print(f"    📊 Dimensions: {', '.join(branded_var.dimensions)}")
            print(f"    🏷️  Labels:")
            print(f"        ⏰ Temporal: {branded_var.temporal_label}")
            print(f"        📏 Vertical: {branded_var.vertical_label}")
            print(f"        🗺️  Horizontal: {branded_var.horizontal_label}")
            print(f"        📍 Area: {branded_var.area_label}")
            print(f"        🌍 Realm: {branded_var.realm}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error loading {json_file_path.name}: {e}")
        return False


def main():
    """Main function to test loading JSON files."""
    # Get the standard_names_output directory
    output_dir = Path("standard_names_output")
    
    if not output_dir.exists():
        print("❌ standard_names_output directory not found!")
        return
    
    # Get all JSON files
    json_files = list(output_dir.glob("*.json"))
    
    if not json_files:
        print("❌ No JSON files found in standard_names_output directory!")
        return
    
    print(f"Found {len(json_files)} JSON files")
    
    # Test with a random file
    test_file = random.choice(json_files)
    print(f"\n🎲 Randomly selected file for testing: {test_file.name}")
    print()
    
    success = load_and_test_json_file(test_file)
    
    if success:
        print(f"\n✅ Test completed successfully!")
        print(f"\nTo test other files, you can run:")
        print(f"python test_script.py")
        print(f"\nOr modify the script to test specific files:")
        for i, file in enumerate(json_files[:5]):  # Show first 5 files as examples
            print(f"  - {file.name}")
        if len(json_files) > 5:
            print(f"  ... and {len(json_files) - 5} more files")
    else:
        print(f"\n❌ Test failed!")


if __name__ == "__main__":
    main()