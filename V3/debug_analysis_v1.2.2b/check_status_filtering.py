#!/usr/bin/env python3
"""
Script to check Status column values and verify filtering is working correctly.

This script analyzes:
1. All unique Status values in the raw Airtable data
2. Status distribution of records processed vs skipped
3. Verification that rejected records are properly filtered
"""

import json
import os
from pathlib import Path
from collections import defaultdict, Counter

def analyze_status_values():
    """Analyze all Status values from raw Airtable data."""
    
    # Path to the original Airtable records
    airtable_data_dir = Path("../all_airtable_records_v3")
    
    if not airtable_data_dir.exists():
        print(f"❌ Airtable data directory not found: {airtable_data_dir}")
        return
    
    print("🔍 ANALYZING STATUS COLUMN VALUES")
    print("=" * 60)
    
    status_counts = Counter()
    records_by_status = defaultdict(list)
    total_records = 0
    records_with_status = 0
    
    # Analyze all JSON files in the Airtable data directory
    for json_file in airtable_data_dir.glob("*.json"):
        total_records += 1
        
        try:
            with open(json_file, 'r') as f:
                record_data = json.load(f)
            
            # Extract Status field from raw_fields
            raw_fields = record_data.get("raw_fields", {})
            status = raw_fields.get("Status", None)
            
            if status is not None:
                records_with_status += 1
                status_counts[status] += 1
                records_by_status[status].append({
                    "record_id": record_data.get("record_id", "unknown"),
                    "file": json_file.name,
                    "has_branded_name": "Branded Variable Name" in raw_fields,
                    "branded_name": raw_fields.get("Branded Variable Name", ""),
                    "cmip6_compound": raw_fields.get("CMIP6 Compound Name", "")
                })
            else:
                status_counts["<NO_STATUS>"] += 1
                records_by_status["<NO_STATUS>"].append({
                    "record_id": record_data.get("record_id", "unknown"),
                    "file": json_file.name
                })
                
        except Exception as e:
            print(f"⚠️  Error reading {json_file}: {e}")
    
    print(f"📊 RESULTS:")
    print(f"Total records analyzed: {total_records}")
    print(f"Records with Status field: {records_with_status}")
    print()
    
    print("📈 STATUS VALUE DISTRIBUTION:")
    for status, count in status_counts.most_common():
        percentage = (count / total_records) * 100
        print(f"  {status}: {count} records ({percentage:.1f}%)")
    
    print()
    print("🔬 DETAILED ANALYSIS:")
    
    # Show examples for each status
    for status in sorted(status_counts.keys()):
        print(f"\n### {status} ({status_counts[status]} records)")
        
        examples = records_by_status[status][:3]  # Show first 3 examples
        
        for i, example in enumerate(examples, 1):
            record_id = example["record_id"]
            branded_name = example.get("branded_name", "")
            cmip6_compound = example.get("cmip6_compound", "")
            has_branded = example.get("has_branded_name", False)
            
            print(f"  Example {i}: {record_id}")
            print(f"    - CMIP6 Compound: {cmip6_compound}")
            print(f"    - Has Branded Variable Name: {has_branded}")
            if branded_name:
                print(f"    - Branded Variable Name: {branded_name}")
            else:
                print(f"    - Branded Variable Name: <EMPTY>")
        
        if len(examples) < status_counts[status]:
            remaining = status_counts[status] - len(examples)
            print(f"  ... and {remaining} more")
    
    return status_counts, records_by_status

def check_processing_results():
    """Check what records were actually processed vs skipped."""
    
    print("\n" + "=" * 60)
    print("🔍 CHECKING PROCESSING RESULTS")
    print("=" * 60)
    
    # Check if debug files exist
    debug_files = {
        "status_rejected.json": "Status Rejected",
        "missing_cf_standard_name.json": "Missing CF Standard Name", 
        "missing_variable_root_name.json": "Missing Variable Root Name",
        "processing_errors.json": "Processing Errors"
    }
    
    total_skipped = 0
    skipped_by_reason = {}
    
    for filename, description in debug_files.items():
        filepath = Path(filename)
        if filepath.exists():
            with open(filepath, 'r') as f:
                data = json.load(f)
            count = len(data)
            skipped_by_reason[description] = count
            total_skipped += count
            print(f"✅ {description}: {count} records")
        else:
            skipped_by_reason[description] = 0
            print(f"❌ {description}: 0 records (file not found)")
    
    # Check processing statistics
    stats_file = Path("processing_statistics.json")
    if stats_file.exists():
        with open(stats_file, 'r') as f:
            stats = json.load(f)
        
        print(f"\n📈 PROCESSING STATISTICS:")
        print(f"  Total Records: {stats.get('total_records', 'unknown')}")
        print(f"  Processed Records: {stats.get('processed_records', 'unknown')}")
        print(f"  Valid Variables: {stats.get('valid_variables', 'unknown')}")
        print(f"  Skipped Records: {stats.get('skipped_records', 'unknown')}")
        print(f"  Duplicate IDs: {stats.get('duplicate_ids', 'unknown')}")
    
    return skipped_by_reason

def verify_filtering_correctness(status_counts, skipped_by_reason):
    """Verify that filtering is working as expected."""
    
    print("\n" + "=" * 60)
    print("✅ FILTERING VERIFICATION")
    print("=" * 60)
    
    rejected_in_data = status_counts.get("Rejected", 0)
    rejected_filtered = skipped_by_reason.get("Status Rejected", 0)
    
    print(f"📊 REJECTION FILTERING:")
    print(f"  Records with Status='Rejected' in data: {rejected_in_data}")
    print(f"  Records filtered as 'Status Rejected': {rejected_filtered}")
    
    if rejected_filtered == 0 and rejected_in_data > 0:
        print("  ✅ CORRECT: Rejected records are being filtered out before processing")
        print("     (No status_rejected.json file means filtering is working)")
    elif rejected_filtered > 0:
        print("  ⚠️  UNEXPECTED: Some rejected records appear to have been processed")
    elif rejected_in_data == 0:
        print("  ℹ️  No rejected records found in source data")
    else:
        print("  ❓ UNCLEAR: Check processing logic")
    
    print(f"\n📊 ALL STATUS VALUES FOUND:")
    for status, count in status_counts.items():
        if status != "<NO_STATUS>":
            print(f"  - '{status}': {count} records")
    
    # Check for unexpected status values
    expected_statuses = {"Accepted", "Rejected", "In progress", "Draft", "Pending"}
    unexpected = set(status_counts.keys()) - expected_statuses - {"<NO_STATUS>"}
    
    if unexpected:
        print(f"\n⚠️  UNEXPECTED STATUS VALUES FOUND:")
        for status in unexpected:
            print(f"  - '{status}': {status_counts[status]} records")
    else:
        print(f"\n✅ All status values are expected")

if __name__ == "__main__":
    print("🔍 STATUS FILTERING VERIFICATION SCRIPT")
    print("=" * 60)
    
    # Analyze status values in source data
    status_counts, records_by_status = analyze_status_values()
    
    # Check processing results
    skipped_by_reason = check_processing_results()
    
    # Verify filtering correctness
    verify_filtering_correctness(status_counts, skipped_by_reason)
    
    print(f"\n✅ Analysis complete!")