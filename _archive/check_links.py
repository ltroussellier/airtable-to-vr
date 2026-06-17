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
    
    # Find the main table and examine its linked fields
    for table in schema.tables:
        if table.id == main_table_id:
            print(f"Main table: {table.name} ({table.id})")
            print("\nLinked fields:")
            print("=" * 60)
            
            for field in table.fields:
                if field.type == 'multipleRecordLinks':
                    linked_table_id = getattr(field.options, 'linked_table_id', 'unknown')
                    
                    # Find the linked table name
                    linked_table_name = "unknown"
                    for t in schema.tables:
                        if t.id == linked_table_id:
                            linked_table_name = t.name
                            break
                    
                    print(f"Field: '{field.name}'")
                    print(f"  -> Links to: {linked_table_name} ({linked_table_id})")
                    print("-" * 40)
            break

if __name__ == "__main__":
    main()