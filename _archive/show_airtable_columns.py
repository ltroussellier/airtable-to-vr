#!/usr/bin/env python3
"""
Simple script to show all available columns in the Airtable.
"""

import json
import os
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()
api = Api(os.getenv("AIRTABLE_API_KEY"))


def get_base_and_table_id_from_version(version: str) -> tuple:
    base_id, table_id = None, None
    if version == "1.2.1":
        base_id = "appWckZq1gtWMbO9d"  # base db airtable (update this when ready)
        table_id = "tblpo5L8maBIGlM1B"  # Variable Table

    if base_id is not None and table_id is not None:
        return base_id, table_id
    else:
        raise Exception("No valid base/table found for version")


def show_all_columns():
    """Show all available columns in the Airtable."""
    print("🔍 AIRTABLE COLUMN INSPECTOR")
    print("=" * 60)
    
    try:
        base_id, table_id = get_base_and_table_id_from_version("1.2.1")
        main_table = api.table(base_id, table_id)
        
        print(f"📊 Base ID: {base_id}")
        print(f"📋 Table ID: {table_id}")
        print()
        
        # Get first record to see all available fields
        records = main_table.all(max_records=1)
        
        if not records:
            print("❌ No records found in the table!")
            return
            
        first_record = records[0]
        fields = first_record.get("fields", {})
        
        print(f"📈 Total columns found: {len(fields)}")
        print()
        
        # Show all columns
        print("📝 ALL AVAILABLE COLUMNS:")
        print("-" * 60)
        for i, field_name in enumerate(sorted(fields.keys()), 1):
            field_value = fields.get(field_name)
            field_type = type(field_value).__name__
            
            # Truncate long values for display
            if isinstance(field_value, str) and len(field_value) > 50:
                display_value = field_value[:47] + "..."
            elif isinstance(field_value, list) and len(field_value) > 3:
                display_value = f"[{len(field_value)} items]"
            else:
                display_value = str(field_value)
            
            print(f"{i:3d}. '{field_name}' ({field_type})")
            print(f"     Value: {display_value}")
            print()
        
        # Highlight columns containing "realm"
        realm_columns = [name for name in fields.keys() if "realm" in name.lower()]
        if realm_columns:
            print("🌍 COLUMNS CONTAINING 'REALM':")
            print("-" * 60)
            for i, column_name in enumerate(realm_columns, 1):
                field_value = fields.get(column_name)
                print(f"{i}. '{column_name}'")
                print(f"   Value: {field_value}")
                print(f"   Type: {type(field_value).__name__}")
                print()
        else:
            print("⚠️  No columns found containing 'realm'!")
            print()
        
        # Highlight columns containing "variable"
        variable_columns = [name for name in fields.keys() if "variable" in name.lower()]
        if variable_columns:
            print("📋 COLUMNS CONTAINING 'VARIABLE':")
            print("-" * 60)
            for i, column_name in enumerate(variable_columns, 1):
                field_value = fields.get(column_name)
                print(f"{i}. '{column_name}'")
                print(f"   Value: {field_value}")
                print(f"   Type: {type(field_value).__name__}")
                print()
        
        # Show some commonly used columns
        common_columns = [
            "CMIP6 Compound Name",
            "Branded Variable Name", 
            "Description",
            "Cell Methods",
            "Cell Measures",
            "Dimensions"
        ]
        
        print("🔗 COMMONLY USED COLUMNS:")
        print("-" * 60)
        for column_name in common_columns:
            if column_name in fields:
                field_value = fields.get(column_name)
                print(f"✅ '{column_name}': {field_value}")
            else:
                print(f"❌ '{column_name}': NOT FOUND")
        print()
        
        # Search suggestions
        print("💡 SEARCH SUGGESTIONS:")
        print("-" * 60)
        print("Looking for realm-related columns? Try searching for:")
        keywords = ["realm", "domain", "component", "model", "grid", "primary"]
        for keyword in keywords:
            matching = [name for name in fields.keys() if keyword.lower() in name.lower()]
            if matching:
                print(f"  '{keyword}': {matching}")
        
    except Exception as e:
        print(f"❌ Error accessing Airtable: {e}")
        print("Check your AIRTABLE_API_KEY and network connection.")


if __name__ == "__main__":
    show_all_columns()