import json
import os
from pprint import pprint
from typing import Any, Dict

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
    else:
        base_id = os.getenv("BASE_ID")  # base db airtable (update this when ready)
        table_id = os.getenv("TABLE_ID")  # Variable Table

    if base_id is not None and table_id is not None:
        return base_id, table_id
    else:
        raise Exception


def get_linked_table_mappings(base_id: str, main_table_id: str) -> Dict[str, str]:
    """Get mapping of field names to their linked table IDs"""
    base = api.base(base_id)
    schema = base.schema()

    field_to_table_mapping = {}

    # Find the main table and examine its linked fields
    for table in schema.tables:
        if table.id == main_table_id:
            print(f"Main table: {table.name} ({table.id})")
            print("Linked fields:")
            print("=" * 60)

            for field in table.fields:
                if field.type == "multipleRecordLinks":
                    linked_table_id = getattr(field.options, "linked_table_id", None)
                    if linked_table_id:
                        field_to_table_mapping[field.name] = linked_table_id

                        # Find the linked table name for debugging
                        linked_table_name = "unknown"
                        for t in schema.tables:
                            if t.id == linked_table_id:
                                linked_table_name = t.name
                                break

                        print(
                            f"Field: '{field.name}' -> {linked_table_name} ({linked_table_id})"
                        )
            break

    print("=" * 60)
    return field_to_table_mapping


def resolve_linked_field(table, record_ids: list, field_name: str = None) -> str:
    """Resolve a linked field to get the actual value"""
    if not record_ids:
        return ""

    try:
        # Get the linked record
        linked_record = table.get(record_ids[0])
        fields = linked_record.get("fields", {})

        # If specific field requested, return it
        if field_name and field_name in fields:
            return fields[field_name]

        # Otherwise try common field names
        return (
            fields.get("Name")
            or fields.get("Title")
            or fields.get("Label")
            or fields.get("CF Standard Name")
            or fields.get("Units")
            or list(fields.values())[0]
            if fields
            else record_ids[0]
        )
    except Exception as e:
        print(f"Error resolving linked field: {e}")
        return record_ids[0]


def transform_api_data(
    api_row: Dict[str, Any], tables: Dict[str, Any], field_mappings: Dict[str, str]
):
    """Transform API row data with resolved linked fields"""
    fields = api_row.get("fields", {})

    # Resolve linked fields dynamically
    def resolve_field_by_name(field_name: str, specific_field: str = None) -> str:
        field_value = fields.get(field_name)
        if not field_value or not isinstance(field_value, list):
            return ""

        # Check if the field value is already resolved (not a record ID)
        # Record IDs start with "rec", if it doesn't, it's likely already the value
        if not field_value[0].startswith("rec"):
            return field_value[0]

        # Check if we have a direct mapping for this field
        if field_name in tables:
            return resolve_linked_field(tables[field_name], field_value, specific_field)

        # Handle computed fields like "CF Standard Name (from Physical Parameter)"
        # These reference the Physical Parameter table
        if "Physical Parameter" in field_name and "Physical Parameter" in tables:
            return resolve_linked_field(
                tables["Physical Parameter"], field_value, specific_field
            )

        # Return original value if can't resolve
        return field_value[0] if field_value else ""

    # Resolve specific fields
    cf_standard_name = resolve_field_by_name(
        "CF Standard Name (from Physical Parameter)", "CF Standard Name"
    )
    if not cf_standard_name:
        # Fallback: try the direct Physical Parameter field
        cf_standard_name = resolve_field_by_name(
            "Physical Parameter", "CF Standard Name"
        )

    units = resolve_field_by_name("Units (from Physical Parameter)", "Units")
    if not units:
        # Fallback: try the direct Physical Parameter field
        units = resolve_field_by_name("Physical Parameter", "Units")

    cell_methods = resolve_field_by_name("Cell Methods")
    cell_measures = resolve_field_by_name("Cell Measures")

    # Extract realm from Modelling Realm - Primary - get the ID instead of name
    realm = resolve_field_by_name("Modelling Realm - Primary", "id")
    if not realm:
        # Fallback: try other potential realm field names, still using ID
        realm = ""
        raise Exception
    # Convert to lowercase if we got an ID
    if realm:
        realm = realm.lower()

    # Extract other fields
    cmip6_compound = fields.get("CMIP6 Compound Name", "")
    variable_root = cmip6_compound.split(".")[-1] if cmip6_compound else ""

    branded_name = fields.get("Branded Variable Name", "")
    branding_suffix = branded_name.split("_")[-1] if "_" in branded_name else ""

    dimensions_str = fields.get("Dimensions", "")
    dimensions = (
        [dim.strip() for dim in dimensions_str.split(",")] if dimensions_str else []
    )

    # Build the nested structure
    result = {
        "standard_name": {
            cf_standard_name: {
                "units": units,
                "sn_status": "approved",
                "variable_root_name": {
                    variable_root: {
                        "var_def_qualifier": "",
                        "branding_suffix": {
                            branding_suffix: {
                                "brand_description": fields.get("Description", ""),
                                "bn_status": "accepted",
                                "dimensions": dimensions,
                                "cell_methods": cell_methods,
                                "cell_measures": cell_measures,
                                "history": f"{fields.get('createdTime', '')}: registered",
                                "temporal_label": branding_suffix.split("-")[0]
                                if "-" in branding_suffix
                                else "",
                                "vertical_label": branding_suffix.split("-")[1]
                                if len(branding_suffix.split("-")) > 1
                                else "",
                                "horizontal_label": branding_suffix.split("-")[2]
                                if len(branding_suffix.split("-")) > 2
                                else "",
                                "area_label": branding_suffix.split("-")[3]
                                if len(branding_suffix.split("-")) > 3
                                else "",
                                "realm": realm,
                            }
                        },
                    }
                },
            }
        }
    }

    return result


def main():
    base_id, table_id = get_base_and_table_id_from_version("")
    main_table = api.table(base_id, table_id)

    # Get field mappings once
    field_mappings = get_linked_table_mappings(base_id, table_id)

    # Create table connections once
    tables = {}
    for field_name, table_id_linked in field_mappings.items():
        tables[field_name] = api.table(base_id, table_id_linked)

    # Create output directory if it doesn't exist
    output_dir = "standard_names_output"
    os.makedirs(output_dir, exist_ok=True)

    # Keep track of processed standard names
    processed_files = {}

    # Get all records
    records = main_table.all()
    total_records = len(records)
    processed_count = 0

    print(f"Total records in table: {total_records}")
    print("=" * 60)

    for record in records:
        processed_count += 1
        # print("RECORD", record)
        # print("TABLES", tables)
        # print("FIELDS_MAP", field_mappings)
        transformed = transform_api_data(record, tables, field_mappings)

        # Extract the standard name (first key in the nested structure)
        standard_name = list(transformed["standard_name"].keys())[0]

        if not standard_name:  # Skip if no standard name
            continue

        # Create safe filename (replace invalid characters)
        safe_filename = "".join(
            c for c in standard_name if c.isalnum() or c in (" ", "-", "_")
        ).rstrip()
        safe_filename = safe_filename.replace(" ", "_")
        filename = f"{safe_filename}.json"
        filepath = os.path.join(output_dir, filename)

        # Check if file already exists
        if os.path.exists(filepath):
            # Load existing data
            with open(filepath, "r") as f:
                existing_data = json.load(f)

            # Merge the new data - add to the variable_root_name
            existing_standard_data = existing_data["standard_name"][standard_name]
            new_standard_data = transformed["standard_name"][standard_name]

            # Merge variable_root_name dictionaries
            existing_standard_data["variable_root_name"].update(
                new_standard_data["variable_root_name"]
            )

            # Save updated data
            with open(filepath, "w") as f:
                json.dump(existing_data, f, indent=2)

            print(f"Updated existing file: {filename}")
        else:
            # Create new file
            with open(filepath, "w") as f:
                json.dump(transformed, f, indent=2)

            print(f"Created new file: {filename}")

        processed_files[standard_name] = filename

        # Progress update every 100 records
        if processed_count % 100 == 0:
            print(f"Progress: {processed_count}/{total_records} records processed")

    print(f"\nFinal Summary:")
    print(f"Total records in table: {total_records}")
    print(f"Records processed: {processed_count}")
    print(f"Unique standard names: {len(processed_files)}")
    print(f"JSON files created: {len(processed_files)}")
    print(f"Output directory: '{output_dir}'")


if __name__ == "__main__":
    main()
