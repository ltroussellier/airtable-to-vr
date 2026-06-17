import os
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()
api = Api(os.getenv("AIRTABLE_API_KEY"))

def get_base_and_table_id_from_version(version: str) -> tuple:
    base_id, table_id = None, None
    if version == "1.2.1":
        base_id = "appWckZq1gtWMbO9d"
        table_id = "tblpo5L8maBIGlM1B"

    if base_id is not None and table_id is not None:
        return base_id, table_id
    else:
        raise Exception

def main():
    base_id, main_table_id = get_base_and_table_id_from_version("1.2.1")
    base = api.base(base_id)
    schema = base.schema()
    
    print("Available tables in the base:")
    print("=" * 50)
    
    for table in schema.tables:
        print(f"Table Name: {table.name}")
        print(f"Table ID: {table.id}")
        print("-" * 30)
        
        # Show some field names to help identify the right tables
        print("Fields:")
        for field in table.fields[:10]:  # Show first 10 fields
            field_type = getattr(field, 'type', 'unknown')
            print(f"  - {field.name} ({field_type})")
        
        if len(table.fields) > 10:
            print(f"  ... and {len(table.fields) - 10} more fields")
        
        print("=" * 50)

if __name__ == "__main__":
    main()