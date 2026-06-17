#!/usr/bin/env python3
"""
Analyze all JSON files in the branded_variable_json directory and extract
the first 10 unique values for each key to create a summary.
"""

import json
import os
from collections import defaultdict
from pathlib import Path


def analyze_json_files(json_dir: str) -> dict:
    """Analyze all JSON files and collect unique values for each key."""
    
    # Dictionary to store unique values for each key
    key_values = defaultdict(set)
    
    # Count total files processed
    total_files = 0
    
    # Walk through all JSON files
    json_path = Path(json_dir)
    for json_file in json_path.glob("*.json"):
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            total_files += 1
            
            # Extract values for each key
            for key, value in data.items():
                if isinstance(value, list):
                    # For lists, add each item as a string representation
                    key_values[key].add(str(value))
                else:
                    # For other types, add as string
                    key_values[key].add(str(value))
                    
        except Exception as e:
            print(f"Error processing {json_file}: {e}")
            continue
    
    # Convert sets to sorted lists, keeping only first 10
    result = {}
    for key, values in key_values.items():
        sorted_values = sorted(list(values))
        result[key] = sorted_values[:10]  # First 10 values
    
    result["_metadata"] = {
        "total_files_analyzed": total_files,
        "total_unique_keys": len(key_values)
    }
    
    return result


def generate_markdown_report(analysis_data: dict, output_file: str):
    """Generate a markdown report from the analysis data."""
    
    lines = []
    
    # Header
    lines.extend([
        "# ESGVoc JSON Files - Possible Values Summary",
        "",
        "This document summarizes the possible values found in the ESGVoc branded variable JSON files.",
        f"Analysis covers **{analysis_data['_metadata']['total_files_analyzed']} JSON files** ",
        f"with **{analysis_data['_metadata']['total_unique_keys']} unique keys**.",
        "",
        "For each key, up to 10 unique values are shown (sorted alphabetically).",
        "",
        "---",
        ""
    ])
    
    # Process each key (except metadata)
    for key in sorted(analysis_data.keys()):
        if key == "_metadata":
            continue
            
        values = analysis_data[key]
        
        lines.extend([
            f"## `{key}`",
            "",
            f"**Found in:** {len(values)} unique value(s)",
            ""
        ])
        
        # Add values as a list
        for i, value in enumerate(values, 1):
            # Truncate very long values
            display_value = value[:100] + "..." if len(value) > 100 else value
            lines.append(f"{i}. `{display_value}`")
        
        lines.extend(["", "---", ""])
    
    # Write to file
    with open(output_file, 'w') as f:
        f.write("\n".join(lines))
    
    print(f"✅ Report generated: {output_file}")


def main():
    """Main function to run the analysis."""
    
    # Paths
    json_dir = "./V4_output/branded_variable_json"
    output_file = "./V4_output/possiblevalues.md"
    
    print("🔍 Analyzing ESGVoc JSON files...")
    print(f"   Directory: {json_dir}")
    print(f"   Output: {output_file}")
    print()
    
    # Check if directory exists
    if not os.path.exists(json_dir):
        print(f"❌ Directory not found: {json_dir}")
        return 1
    
    # Analyze files
    analysis_data = analyze_json_files(json_dir)
    
    # Generate report
    generate_markdown_report(analysis_data, output_file)
    
    print()
    print("📊 Analysis Summary:")
    print(f"   Files processed: {analysis_data['_metadata']['total_files_analyzed']}")
    print(f"   Unique keys found: {analysis_data['_metadata']['total_unique_keys']}")
    
    return 0


if __name__ == "__main__":
    exit(main())