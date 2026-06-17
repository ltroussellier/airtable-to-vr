#!/usr/bin/env python3
"""
Test script to verify Status filtering fix
"""
import os
import sys
import json
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

def test_status_filtering():
    """Test if Status filtering is working correctly after the fix."""
    
    print("🔧 TESTING STATUS FILTERING FIX")
    print("=" * 60)
    
    try:
        from airtable_processor import AirtableProcessor
        from debug_analysis import DebugAnalyzer
        
        # Create processor (debug analyzer is created automatically)
        processor = AirtableProcessor('1.2.2b', verbose=False, enable_debug=True)
        
        print("📊 Processing records with fixed Status filtering...")
        collection = processor.process_records()
        
        if collection:
            print(f"✅ Processing completed successfully!")
            print(f"   Valid variables: {len(collection.variables)}")
        else:
            print("❌ Processing failed!")
            return False
            
        # Check if status_rejected.json was created (it should be now!)
        status_rejected_file = Path("status_rejected.json")
        if status_rejected_file.exists():
            with open(status_rejected_file) as f:
                rejected_data = json.load(f)
            print(f"✅ Found {len(rejected_data)} rejected records in status_rejected.json")
            
            # Show a few examples
            print("\n📋 SAMPLE REJECTED RECORDS:")
            for i, record in enumerate(rejected_data[:3]):
                record_id = record.get("record_id", "unknown")
                cmip6_compound = record.get("raw_fields", {}).get("CMIP6 Compound Name", "unknown")
                variable_root = record.get("raw_fields", {}).get("Variable Root Name", "unknown")
                print(f"  {i+1}. {record_id} - {variable_root} ({cmip6_compound})")
            
            if len(rejected_data) > 3:
                print(f"     ... and {len(rejected_data) - 3} more")
                
        else:
            print("❌ No status_rejected.json file found - filtering may still not be working")
            return False
            
        print(f"\n✅ STATUS FILTERING FIX VERIFICATION COMPLETE!")
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_status_filtering()
    if success:
        print("\n🎉 Status filtering fix appears to be working!")
    else:
        print("\n💥 Status filtering fix needs more investigation")