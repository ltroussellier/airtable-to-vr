"""
Main script for Airtable to Variable Registry Base JSONs conversion.

This script demonstrates the conversion process from hierarchical JSON
to ESGVoc format using Option 2 (Structured Mapping).
"""

import json
from pathlib import Path
from models import TransformedData
from ingestion import (
    load_hierarchical_json,
    export_to_esgvoc_option2,
    export_hierarchical_json,
    get_export_statistics
)


def create_example_data() -> dict:
    """Create example hierarchical data for demonstration."""
    return {
        "standard_name": {
            "air_temperature": {
                "units": "K",
                "sn_status": "approved",
                "variable_root_name": {
                    "ta": {
                        "var_def_qualifier": "",
                        "branding_suffix": {
                            "tavg-p19-hxy-air": {
                                "brand_description": "Air temperature on 19 pressure levels",
                                "bn_status": "accepted",
                                "dimensions": ["longitude", "latitude", "plev19", "time"],
                                "cell_methods": "time: mean",
                                "cell_measures": "",
                                "history": "",
                                "temporal_label": "tavg",
                                "vertical_label": "p19",
                                "horizontal_label": "hxy",
                                "area_label": "air",
                                "realm": "atmos"
                            },
                            "tpt-p19-hxy-air": {
                                "brand_description": "Air temperature point values on 19 pressure levels",
                                "bn_status": "accepted",
                                "dimensions": ["longitude", "latitude", "plev19", "time"],
                                "cell_methods": "",
                                "cell_measures": "",
                                "history": "",
                                "temporal_label": "tpt",
                                "vertical_label": "p19",
                                "horizontal_label": "hxy",
                                "area_label": "air",
                                "realm": "atmos"
                            }
                        }
                    },
                    "tas": {
                        "var_def_qualifier": "",
                        "branding_suffix": {
                            "tavg-h2m-hxy-u": {
                                "brand_description": "Temperature at surface",
                                "bn_status": "accepted",
                                "dimensions": ["longitude", "latitude", "time", "height2m"],
                                "cell_methods": "area: time: mean",
                                "cell_measures": "",
                                "history": "",
                                "temporal_label": "tavg",
                                "vertical_label": "h2m",
                                "horizontal_label": "hxy",
                                "area_label": "u",
                                "realm": "atmos"
                            }
                        }
                    },
                    "tasmax": {
                        "var_def_qualifier": "",
                        "branding_suffix": {
                            "tstat-h2m-hxy-u": {
                                "brand_description": "Maximum temperature at surface",
                                "bn_status": "accepted",
                                "dimensions": ["longitude", "latitude", "time", "height2m"],
                                "cell_methods": "area: time: maximum",
                                "cell_measures": "",
                                "history": "",
                                "temporal_label": "tstat",
                                "vertical_label": "h2m",
                                "horizontal_label": "hxy",
                                "area_label": "u",
                                "realm": "atmos"
                            }
                        }
                    }
                }
            },
            "cloud_area_fraction": {
                "units": "1",
                "sn_status": "approved",
                "variable_root_name": {
                    "clt": {
                        "var_def_qualifier": "",
                        "branding_suffix": {
                            "tavg-z0-hxy-x": {
                                "brand_description": "Total cloud fraction",
                                "bn_status": "accepted",
                                "dimensions": ["longitude", "latitude", "time"],
                                "cell_methods": "area: time: mean",
                                "cell_measures": "",
                                "history": "",
                                "temporal_label": "tavg",
                                "vertical_label": "z0",
                                "horizontal_label": "hxy",
                                "area_label": "x",
                                "realm": "atmos"
                            }
                        }
                    }
                }
            }
        }
    }


def demonstrate_conversion():
    """Demonstrate the full conversion process."""
    print("=== Airtable to Variable Registry Base JSONs Converter ===")
    print("Implementing Option 2: Structured Mapping")
    print()
    
    # Create example data
    example_data = create_example_data()
    
    # Save example as hierarchical JSON
    example_file = Path("example_hierarchical.json")
    with open(example_file, 'w') as f:
        json.dump(example_data, f, indent=2)
    
    print(f"✓ Created example hierarchical JSON: {example_file}")
    
    # Load data
    transformed_data = TransformedData.from_json_data(example_data)
    print("✓ Loaded data into TransformedData model")
    
    # Show statistics
    stats = get_export_statistics(transformed_data)
    print(f"\n--- Export Statistics ---")
    print(f"CF Standard Names: {stats['cf_standard_names']}")
    print(f"Variable Roots: {stats['variable_roots']}")
    print(f"Branded Variables: {stats['branded_variables']}")
    print(f"Temporal Labels: {stats['temporal_labels']}")
    print(f"Vertical Labels: {stats['vertical_labels']}")
    print(f"Horizontal Labels: {stats['horizontal_labels']}")
    print(f"Area Labels: {stats['area_labels']}")
    
    # Export to ESGVoc format
    output_dir = Path("esgvoc_output")
    export_to_esgvoc_option2(transformed_data, output_dir)
    print(f"\n✓ Exported ESGVoc files to: {output_dir}")
    
    # List generated files
    print("\n--- Generated ESGVoc Files ---")
    for subdir in ["variable_registry", "branded_variable", "temporal_label", 
                   "vertical_label", "horizontal_label", "area_label"]:
        subdir_path = output_dir / subdir
        if subdir_path.exists():
            files = list(subdir_path.glob("*.json"))
            print(f"{subdir}/: {len(files)} files")
            for file in sorted(files):
                print(f"  - {file.name}")
    
    # Demonstrate model usage
    print("\n--- Model Usage Examples ---")
    
    # Find a branded variable
    lookup_key = "ta_tavg-p19-hxy-air"
    branded_var = transformed_data.find_branded_variable(lookup_key)
    if branded_var:
        print(f"Found branded variable '{lookup_key}':")
        print(f"  Description: {branded_var.brand_description}")
        print(f"  Dimensions: {branded_var.dimensions}")
        print(f"  Realm: {branded_var.realm}")
    
    # Reverse lookup
    cf_name = transformed_data.find_cf_standard_name(lookup_key)
    if cf_name:
        print(f"  CF Standard Name: {cf_name}")
    
    # Get all branded variables
    all_branded = transformed_data.get_branded_variables()
    print(f"\nTotal branded variables in data: {len(all_branded)}")
    
    print("\n=== Conversion Complete ===")


def convert_file(input_file: Path, output_dir: Path):
    """
    Convert a specific hierarchical JSON file to ESGVoc format.
    
    Args:
        input_file: Path to input hierarchical JSON file
        output_dir: Directory to write ESGVoc output files
    """
    print(f"Converting {input_file} to ESGVoc format...")
    
    # Load and convert
    transformed_data = load_hierarchical_json(input_file)
    export_to_esgvoc_option2(transformed_data, output_dir)
    
    # Show statistics
    stats = get_export_statistics(transformed_data)
    print(f"Converted {stats['branded_variables']} branded variables")
    print(f"Output written to: {output_dir}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) == 1:
        # No arguments - run demonstration
        demonstrate_conversion()
    elif len(sys.argv) == 3:
        # Two arguments - convert specific file
        input_file = Path(sys.argv[1])
        output_dir = Path(sys.argv[2])
        
        if not input_file.exists():
            print(f"Error: Input file {input_file} does not exist")
            sys.exit(1)
        
        convert_file(input_file, output_dir)
    else:
        print("Usage:")
        print(f"  {sys.argv[0]}                    # Run demonstration")
        print(f"  {sys.argv[0]} <input.json> <output_dir>  # Convert specific file")
        sys.exit(1)