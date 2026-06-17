#!/usr/bin/env python3
"""
Duplicate Variables Analysis Script

This script analyzes the duplicate variable IDs and categorizes them by the types of differences found.
It provides an organized view of why variables have the same ID but different content.
"""

import json
from collections import defaultdict
from pathlib import Path

def analyze_duplicates():
    """Analyze duplicate variables and categorize by difference types."""
    
    # Load the duplicate data
    duplicate_file = Path("duplicate_variable_ids.json")
    if not duplicate_file.exists():
        print("❌ duplicate_variable_ids.json not found. Run airtable_to_vr.py first.")
        return
    
    with open(duplicate_file, 'r') as f:
        data = json.load(f)
    
    duplicates = data['duplicates']
    
    print("🔍 DUPLICATE VARIABLES ANALYSIS")
    print("=" * 60)
    print(f"Total duplicates found: {len(duplicates)}")
    print()
    
    # Categorize duplicates by difference types
    categories = defaultdict(list)
    
    for duplicate in duplicates:
        differences = duplicate['differences']
        diff_fields = set(differences.keys())
        
        # Create a category key based on which fields differ
        category_key = tuple(sorted(diff_fields))
        categories[category_key].append(duplicate)
    
    # Analyze each category
    print("📊 CATEGORIES BY DIFFERENCE TYPE")
    print("=" * 60)
    
    for i, (diff_fields, items) in enumerate(sorted(categories.items(), key=lambda x: len(x[1]), reverse=True), 1):
        print(f"\n{i}. CATEGORY: {' + '.join(diff_fields)} differences")
        print(f"   Count: {len(items)} duplicates")
        print(f"   Fields that differ: {', '.join(diff_fields)}")
        
        # Show detailed analysis for this category
        if 'cmip6_compound_name' in diff_fields:
            analyze_cmip6_differences(items)
        
        # Show first few examples
        print("   Examples:")
        for j, item in enumerate(items[:5]):  # Show first 5 examples
            print(f"     {j+1}. ID: {item['duplicate_id']}")
            for field in diff_fields:
                diff = item['differences'][field]
                orig = diff['original_value']
                dupl = diff['duplicate_value']
                # Truncate long values
                orig_short = str(orig)[:50] + "..." if len(str(orig)) > 50 else str(orig)
                dupl_short = str(dupl)[:50] + "..." if len(str(dupl)) > 50 else str(dupl)
                print(f"        {field}: '{orig_short}' → '{dupl_short}'")
        
        if len(items) > 5:
            print(f"     ... and {len(items) - 5} more")
        print()

def analyze_cmip6_differences(items):
    """Analyze CMIP6 compound name differences in detail."""
    
    # Extract patterns from CMIP6 compound names
    patterns = defaultdict(list)
    
    for item in items:
        if 'cmip6_compound_name' in item['differences']:
            diff = item['differences']['cmip6_compound_name']
            orig = diff['original_value']
            dupl = diff['duplicate_value']
            
            # Extract table names (part before the dot)
            orig_table = orig.split('.')[0] if '.' in orig else orig
            dupl_table = dupl.split('.')[0] if '.' in dupl else dupl
            
            pattern = f"{orig_table} → {dupl_table}"
            patterns[pattern].append({
                'id': item['duplicate_id'],
                'original': orig,
                'duplicate': dupl
            })
    
    print("   CMIP6 Table/Frequency Patterns:")
    for pattern, examples in sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"     {pattern}: {len(examples)} cases")
        for ex in examples[:3]:  # Show first 3 examples
            print(f"       - {ex['id']}: {ex['original']} → {ex['duplicate']}")
        if len(examples) > 3:
            print(f"       ... and {len(examples) - 3} more")

def detailed_field_analysis():
    """Provide detailed analysis of all fields that can differ."""
    
    with open("duplicate_variable_ids.json", 'r') as f:
        data = json.load(f)
    
    duplicates = data['duplicates']
    
    # Count occurrences of each field difference
    field_counts = defaultdict(int)
    field_examples = defaultdict(list)
    
    for duplicate in duplicates:
        for field, diff in duplicate['differences'].items():
            field_counts[field] += 1
            if len(field_examples[field]) < 5:  # Keep first 5 examples
                field_examples[field].append({
                    'id': duplicate['duplicate_id'],
                    'original': diff['original_value'],
                    'duplicate': diff['duplicate_value']
                })
    
    print("\n📋 DETAILED FIELD ANALYSIS")
    print("=" * 60)
    
    for field, count in sorted(field_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"\n🔸 {field.upper()}")
        print(f"   Occurrences: {count}")
        print("   Examples:")
        
        for i, example in enumerate(field_examples[field]):
            orig = str(example['original'])[:80] + "..." if len(str(example['original'])) > 80 else str(example['original'])
            dupl = str(example['duplicate'])[:80] + "..." if len(str(example['duplicate'])) > 80 else str(example['duplicate'])
            print(f"     {i+1}. {example['id']}")
            print(f"        Original:  {repr(orig)}")
            print(f"        Duplicate: {repr(dupl)}")

def summary_by_variable_type():
    """Analyze duplicates by variable root name patterns."""
    
    with open("duplicate_variable_ids.json", 'r') as f:
        data = json.load(f)
    
    duplicates = data['duplicates']
    
    # Group by variable root name
    by_variable = defaultdict(list)
    
    for duplicate in duplicates:
        # Extract variable root name from ID
        var_id = duplicate['duplicate_id']
        root_name = var_id.split('_')[0]  # Everything before first underscore
        by_variable[root_name].append(duplicate)
    
    print("\n🌳 DUPLICATES BY VARIABLE TYPE")
    print("=" * 60)
    
    for var_name, var_duplicates in sorted(by_variable.items(), key=lambda x: len(x[1]), reverse=True)[:10]:
        print(f"\n{var_name}: {len(var_duplicates)} duplicates")
        
        # Analyze common difference patterns for this variable
        diff_patterns = defaultdict(int)
        for dup in var_duplicates:
            pattern = tuple(sorted(dup['differences'].keys()))
            diff_patterns[pattern] += 1
        
        print("   Common difference patterns:")
        for pattern, count in sorted(diff_patterns.items(), key=lambda x: x[1], reverse=True):
            print(f"     {' + '.join(pattern)}: {count} cases")

if __name__ == "__main__":
    analyze_duplicates()
    detailed_field_analysis()
    summary_by_variable_type()
    
    print("\n✅ Analysis complete!")
    print("This analysis shows why variables have the same ID despite being different.")
    print("The main causes are different CMIP6 tables/frequencies and regional variations.")