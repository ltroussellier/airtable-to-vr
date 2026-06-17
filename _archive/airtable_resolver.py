import os
from typing import Dict, Any, List
from dotenv import load_dotenv
from pyairtable import Api

# Load environment variables
load_dotenv()
api = Api(os.getenv("AIRTABLE_API_KEY"))


def get_base_and_table_id_from_version(version: str) -> tuple:
    base_id, table_id = None, None
    if version == "1.2.1":
        base_id = "appWckZq1gtWMbO9d"  # A copy of the public one in LT AirTable account
        table_id = "tblpo5L8maBIGlM1B"
    else:
        base_id = os.getenv("BASE_ID")
        table_id = os.getenv("TABLE_ID")

    if base_id is not None and table_id is not None:
        return base_id, table_id
    else:
        raise Exception


class AirtableResolver:
    def __init__(self, base_id: str):
        self.base_id = base_id
        self.base = api.base(base_id)
        self.schema = self.base.schema()
        self.table_cache = {}
        self.record_cache = {}
        self.field_mappings = {}
        self._build_field_mappings()

    def _build_field_mappings(self):
        """Build a mapping of field names to linked table IDs"""
        for table in self.schema.tables:
            self.field_mappings[table.id] = {}
            for field in table.fields:
                if field.type == "multipleRecordLinks":
                    linked_table_id = (
                        field.options.linked_table_id
                        if hasattr(field.options, "linked_table_id")
                        else None
                    )
                    if linked_table_id:
                        self.field_mappings[table.id][field.name] = linked_table_id
                        print(
                            f"DEBUG: Field '{field.name}' in table {table.id} links to table {linked_table_id}"
                        )

    def get_table_id_by_name(self, table_name: str) -> str:
        """Get table ID from table name using schema"""
        for table in self.schema.tables:
            if table.name == table_name:
                return table.id
        raise ValueError(f"Table '{table_name}' not found")

    def get_linked_field_table(self, main_table_id: str, field_name: str) -> str:
        """Get the linked table ID for a given field"""
        return self.field_mappings.get(main_table_id, {}).get(field_name)

    def guess_table_from_field_name(self, field_name: str) -> str:
        """Try to guess the table ID from field name patterns"""
        # Map field names to likely table names based on your schema
        field_to_table_mapping = {
            "CF Standard Name (from Physical Parameter)": "tblk7sOBod0st0B7f",  # Physical Parameter table
            "Units (from Physical Parameter)": "tblk7sOBod0st0B7f",  # Physical Parameter table
        }

        return field_to_table_mapping.get(field_name)

    def resolve_linked_records(
        self, record_ids: List[str], table_id: str, field_to_extract: str = None
    ) -> List[str]:
        """Resolve linked record IDs to actual values"""
        if not record_ids:
            return []

        print(f"DEBUG: Resolving {len(record_ids)} records from table {table_id}")

        # Cache table records to avoid repeated API calls
        if table_id not in self.table_cache:
            print(f"DEBUG: Loading table {table_id} into cache")
            table = api.table(self.base_id, table_id)
            records = table.all()
            self.table_cache[table_id] = {record["id"]: record for record in records}
            print(f"DEBUG: Cached {len(records)} records from table {table_id}")

        resolved_values = []
        for record_id in record_ids:
            if record_id in self.table_cache[table_id]:
                record = self.table_cache[table_id][record_id]
                fields = record.get("fields", {})

                if field_to_extract and field_to_extract in fields:
                    resolved_values.append(fields[field_to_extract])
                else:
                    # Try common field names for the display value
                    display_value = (
                        fields.get("Name")
                        or fields.get("Title")
                        or fields.get("Label")
                        or fields.get("Standard Name")
                        or fields.get("CF Standard Name")
                        or fields.get(list(fields.keys())[0])
                        if fields
                        else record_id
                    )
                    resolved_values.append(display_value)
                    print(f"DEBUG: Resolved {record_id} to '{display_value}'")
            else:
                print(f"DEBUG: Record {record_id} not found in table {table_id}")
                resolved_values.append(record_id)

        return resolved_values


def transform_api_data(
    api_row: Dict[str, Any], resolver: AirtableResolver, main_table_id: str
):
    """
    Transform API row data into the desired JSON structure with resolved linked fields.
    """
    fields = api_row.get("fields", {})

    # Resolve linked fields
    def resolve_field(field_name: str, extract_field: str = None) -> str:
        field_value = fields.get(field_name)
        print(f"DEBUG: Processing field '{field_name}' with value: {field_value}")

        if isinstance(field_value, list) and field_value:
            # Check if this is a direct linked field
            linked_table_id = resolver.get_linked_field_table(main_table_id, field_name)
            print(
                f"DEBUG: Found linked table ID: {linked_table_id} for field '{field_name}'"
            )

            if linked_table_id:
                resolved = resolver.resolve_linked_records(
                    field_value, linked_table_id, extract_field
                )
                return resolved[0] if resolved else ""
            else:
                # Check if field values look like record IDs (start with "rec")
                if all(
                    isinstance(val, str) and val.startswith("rec")
                    for val in field_value
                ):
                    print(
                        f"DEBUG: Field '{field_name}' contains record IDs, attempting to resolve from related tables"
                    )

                    # Try to find the table by looking at field naming patterns
                    table_id = resolver.guess_table_from_field_name(field_name)
                    if table_id:
                        print(
                            f"DEBUG: Guessed table ID: {table_id} for field '{field_name}'"
                        )
                        resolved = resolver.resolve_linked_records(
                            field_value, table_id, extract_field
                        )
                        return resolved[0] if resolved else ""

                print(
                    f"DEBUG: No linked table found for field '{field_name}', returning original value"
                )
                return field_value[0] if field_value else ""

        return (
            field_value[0]
            if isinstance(field_value, list) and field_value
            else field_value or ""
        )

    # Extract standard name from CF Standard Name field
    cf_standard_name = resolve_field("CF Standard Name (from Physical Parameter)")

    # Extract units
    units = resolve_field("Units (from Physical Parameter)")

    # Extract variable root name from CMIP6 Compound Name
    cmip6_compound = fields.get("CMIP6 Compound Name", "")
    variable_root = cmip6_compound.split(".")[-1] if cmip6_compound else ""

    # Extract branding suffix from Branded Variable Name
    branded_name = fields.get("Branded Variable Name", "")
    branding_suffix = branded_name.split("_")[-1] if "_" in branded_name else ""

    # Extract dimensions
    dimensions_str = fields.get("Dimensions", "")
    dimensions = (
        [dim.strip() for dim in dimensions_str.split(",")] if dimensions_str else []
    )

    # Extract cell methods and measures (resolve linked fields)
    cell_methods = resolve_field("Cell Methods")
    cell_measures = resolve_field("Cell Measures")

    # Build the nested structure
    result = {
        "standard_name": {
            cf_standard_name: {
                "units": units,
                "sn_status": "approved",  # Default value
                "variable_root_name": {
                    variable_root: {
                        "var_def_qualifier": "",
                        "cell_methods": cell_methods,
                        "branding_suffix": {
                            branding_suffix: {
                                "brand_description": fields.get("Description", ""),
                                "bn_status": "accepted",  # Default value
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
    resolver = AirtableResolver(base_id)
    table = api.table(base_id, table_id)

    records = table.all()
    for record in records:
        record_json = transform_api_data(record, resolver, table_id)
        print(record_json)
        break


if __name__ == "__main__":
    main()

