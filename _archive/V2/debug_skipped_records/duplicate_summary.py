#!/usr/bin/env python3
"""
Quick Summary of Duplicate Analysis

This script provides a concise summary of why variables have duplicate IDs.
"""

import json
from collections import defaultdict

def main():
    with open('duplicate_variable_ids.json', 'r') as f:
        data = json.load(f)
    
    print("🔍 DUPLICATE VARIABLES SUMMARY")
    print("=" * 50)
    print(f"Total Variables: {data['summary']['total_variables']}")
    print(f"Unique IDs: {data['summary']['unique_variable_ids']}")
    print(f"Duplicates: {data['summary']['duplicate_count']}")
    print(f"Files Overwritten: {data['summary']['files_overwritten']}")
    print()
    
    # Main causes analysis
    causes = defaultdict(int)
    examples = defaultdict(list)
    
    for dup in data['duplicates']:
        differences = set(dup['differences'].keys())
        
        if 'cmip6_compound_name' in differences:
            if len(differences) == 1:
                cause = "Different CMIP6 tables/frequencies only"
            elif 'description' in differences and len(differences) == 2:
                cause = "Different CMIP6 tables + descriptions"
            elif 'dimensions' in differences:
                cause = "Different regions (Antarctica vs Greenland)"
            elif 'realm' in differences:
                cause = "Different scientific realms"
            else:
                cause = "CMIP6 table + other differences"
        else:
            cause = "Other differences"
        
        causes[cause] += 1
        if len(examples[cause]) < 3:
            examples[cause].append(dup['duplicate_id'])
    
    print("📊 MAIN CAUSES OF DUPLICATES")
    print("-" * 50)
    for cause, count in sorted(causes.items(), key=lambda x: x[1], reverse=True):
        print(f"{cause}: {count} cases")
        print(f"  Examples: {', '.join(examples[cause])}")
        print()
    
    # Most common table transitions
    table_transitions = defaultdict(int)
    for dup in data['duplicates']:
        if 'cmip6_compound_name' in dup['differences']:
            orig = dup['differences']['cmip6_compound_name']['original_value']
            dupl = dup['differences']['cmip6_compound_name']['duplicate_value']
            
            orig_table = orig.split('.')[0] if '.' in orig else orig
            dupl_table = dupl.split('.')[0] if '.' in dupl else dupl
            
            transition = f"{orig_table} → {dupl_table}"
            table_transitions[transition] += 1
    
    print("🔄 TOP CMIP6 TABLE/FREQUENCY TRANSITIONS")
    print("-" * 50)
    for transition, count in sorted(table_transitions.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"{transition}: {count} cases")

if __name__ == "__main__":
    main()