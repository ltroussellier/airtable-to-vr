#!/usr/bin/env python3
"""
Script to find records with empty branding suffixes and show their CMIP6 Compound Names
for easy lookup in Airtable.
"""

import json
from pathlib import Path

def analyze_empty_branding_variables():
    """Find variables with empty branding suffixes and show their CMIP6 compound names."""
    
    duplicate_file = Path("duplicate_variable_ids.json")
    if not duplicate_file.exists():
        print("❌ duplicate_variable_ids.json not found.")
        return
    
    with open(duplicate_file, 'r') as f:
        data = json.load(f)
    
    print("🔍 VARIABLES WITH EMPTY BRANDING SUFFIXES")
    print("=" * 80)
    print("These variables can be found in Airtable using their CMIP6 Compound Names:")
    print()
    
    empty_branding_vars = []
    
    # Find all variables with empty branding suffix (ending with just _)
    for dup in data.get('duplicates', []):
        if dup['duplicate_id'].endswith('_') and not dup['duplicate_id'].endswith('__'):
            # Check if this is really an empty suffix case
            original = dup.get('original_variable_complete', {})
            duplicate = dup.get('duplicate_variable_complete', {})
            
            for var_data in [original, duplicate]:
                if var_data and var_data.get('branding_suffix_name') == "":
                    var_info = {
                        'variable_id': var_data.get('id', ''),
                        'variable_root': var_data.get('variable_root_name', ''),
                        'cmip6_compound': var_data.get('cmip6_compound_name', ''),
                        'description': var_data.get('description', ''),
                        'status': var_data.get('bn_status', '')
                    }
                    
                    # Avoid duplicates
                    if not any(v['variable_id'] == var_info['variable_id'] and 
                             v['cmip6_compound'] == var_info['cmip6_compound'] 
                             for v in empty_branding_vars):
                        empty_branding_vars.append(var_info)
    
    # Sort by variable root name for easier reading
    empty_branding_vars.sort(key=lambda x: x['variable_root'])
    
    print(f"📊 Found {len(empty_branding_vars)} unique variables with empty branding suffixes")
    print()
    
    # Group by variable root name
    grouped_vars = {}
    for var in empty_branding_vars:
        root = var['variable_root']
        if root not in grouped_vars:
            grouped_vars[root] = []
        grouped_vars[root].append(var)
    
    print("📋 VARIABLES BY ROOT NAME:")
    print()
    
    for root_name in sorted(grouped_vars.keys()):
        vars_for_root = grouped_vars[root_name]
        print(f"## {root_name}_ ({len(vars_for_root)} instances)")
        
        for i, var in enumerate(vars_for_root[:5], 1):  # Show max 5 per root
            cmip6 = var['cmip6_compound']
            description = var['description'][:100] + "..." if len(var['description']) > 100 else var['description']
            print(f"  {i}. CMIP6 Compound: `{cmip6}`")
            print(f"     Description: {description.strip()}")
            print()
        
        if len(vars_for_root) > 5:
            remaining = len(vars_for_root) - 5
            print(f"     ... and {remaining} more instances")
            print()
    
    print("🔍 TOP 20 FOR QUICK AIRTABLE LOOKUP:")
    print("-" * 80)
    print("Search for these CMIP6 Compound Names in Airtable:")
    print()
    
    for i, var in enumerate(empty_branding_vars[:20], 1):
        root = var['variable_root']
        compound = var['cmip6_compound']
        print(f"{i:2d}. {root}_ → Search: '{compound}'")
    
    if len(empty_branding_vars) > 20:
        remaining = len(empty_branding_vars) - 20
        print(f"    ... and {remaining} more")
    
    print()
    print("💡 INVESTIGATION TIPS:")
    print("1. In Airtable, filter by 'CMIP6 Compound Name' column")
    print("2. Search for the exact compound names listed above")
    print("3. Check the 'Branded Variable Name' field - it should be empty or incomplete")
    print("4. Check the 'Status' field - these should be 'CMIP6 CMOR variable' or 'New'")
    
    return empty_branding_vars

if __name__ == "__main__":
    analyze_empty_branding_variables()