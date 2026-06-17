"""
Airtable to Variable Registry (V2) - Direct flattened structure generation.

This module generates flattened BrandedVariable structures directly from Airtable
without creating intermediate hierarchical JSON files. Based on dynamic_resolver.py
but outputs individual ESGVoc-compatible JSON files instead.
"""

import json
import os
from typing import Any, Dict, List
from pathlib import Path
from dotenv import load_dotenv
from pyairtable import Api

from models import BrandedVariable, BrandedVariableCollection

# Load environment variables
load_dotenv()
api = Api(os.getenv("AIRTABLE_API_KEY"))


def get_base_and_table_id_from_version(version: str) -> tuple:
    """Get Airtable base and table IDs for a specific version."""
    # the web link to access the db is : https://airtable.com/{base_id}/{table_id}/{view_id}

    base_id, table_id = None, None
    if version == "1.2.1":
        base_id = "appWckZq1gtWMbO9d"  # base db airtable (update this when ready)
        table_id = "tblpo5L8maBIGlM1B"  # Variable Table

    if version == "1.2.2b":
        base_id = "appTHWrVDMDAS3fBA"
        table_id = "tblTLr91kMNaQTiCQ"

    if base_id is not None and table_id is not None:
        return base_id, table_id
    else:
        raise Exception(f"Unknown version: {version}")


def get_linked_table_mappings(base_id: str, main_table_id: str) -> Dict[str, str]:
    """Get mapping of field names to their linked table IDs."""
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
    """Resolve a linked field to get the actual value."""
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


def resolve_linked_field_cached(
    linked_data_cache: Dict[str, Dict],
    table_name: str,
    record_ids: list,
    field_name: str = None,
) -> str:
    """Resolve a linked field using cached data instead of API calls."""
    if not record_ids or table_name not in linked_data_cache:
        return ""

    try:
        record_id = record_ids[0]
        if record_id not in linked_data_cache[table_name]:
            return ""

        linked_record = linked_data_cache[table_name][record_id]
        fields = linked_record.get("fields", {})

        # If specific field requested, return it
        if field_name and field_name in fields:
            return str(fields[field_name])

        # Otherwise try common field names
        result = (
            fields.get("Name")
            or fields.get("Title")
            or fields.get("Label")
            or fields.get("CF Standard Name")
            or fields.get("Units")
            or (list(fields.values())[0] if fields else None)
        )

        return str(result) if result is not None else record_id
    except Exception as e:
        print(f"Error resolving cached linked field: {e}")
        return record_ids[0]


def resolve_airtable_record_cached(
    api_row: Dict[str, Any],
    linked_data_cache: Dict[str, Dict],
    field_mappings: Dict[str, str],
) -> tuple[str, str, str, str, str]:
    """
    Resolve linked fields from an Airtable record using cached data.

    Returns:
        tuple: (cf_standard_name, units, realm, cell_methods, cell_measures)
    """
    fields = api_row.get("fields", {})

    # Resolve linked fields dynamically using cache
    def resolve_field_by_name_cached(
        field_name: str, specific_field: str = None
    ) -> str:
        field_value = fields.get(field_name)
        if not field_value:
            return ""

        # Handle both list and string values
        if isinstance(field_value, list):
            if not field_value:
                return ""
            # Check if the field value is already resolved (not a record ID)
            if not field_value[0].startswith("rec"):
                return str(field_value[0])
        else:
            # If it's already a string, return it
            return str(field_value)

        # Map field names to their actual linked table names
        table_mapping = {
            "CF Standard Name (from Physical Parameter)": "Physical Parameter",
            "Units (from Physical Parameter)": "Physical Parameter",
            "Physical Parameter": "Physical Parameter",
            "Modelling Realm - Primary": "Modelling Realm - Primary",
            "Cell Methods": "Cell Methods",
            "Cell Measures": "Cell Measures",
        }

        # Check if we have cached data for this field
        table_name = table_mapping.get(field_name, field_name)
        if table_name in linked_data_cache:
            result = resolve_linked_field_cached(
                linked_data_cache, table_name, field_value, specific_field
            )
            if (
                field_name == "CF Standard Name (from Physical Parameter)"
                and result
                and result.startswith("rec")
            ):
                print(
                    f"🐛 DEBUG: Failed to resolve {field_name} -> {table_name} for value {field_value}, got: {result}"
                )
            return result

        # Return original value if can't resolve
        return str(field_value[0]) if field_value else ""

    # Resolve CF standard name - Physical Parameter field contains the record ID
    physical_param_value = fields.get("Physical Parameter")
    cf_standard_name = ""

    if (
        physical_param_value
        and isinstance(physical_param_value, list)
        and physical_param_value
    ):
        record_id = physical_param_value[0]
        if (
            "Physical Parameter" in linked_data_cache
            and record_id in linked_data_cache["Physical Parameter"]
        ):
            linked_record = linked_data_cache["Physical Parameter"][record_id]
            linked_fields = linked_record.get("fields", {})
            cf_field_value = linked_fields.get("CF Standard Name", "")

            # Check if CF Standard Name is itself a linked field (list of record IDs)
            if isinstance(cf_field_value, list) and cf_field_value:
                # This means CF Standard Name in Physical Parameter table is also a linked field
                # Try to resolve from CF Standards table
                cf_record_id = cf_field_value[0]
                if (
                    "CF Standards" in linked_data_cache
                    and cf_record_id in linked_data_cache["CF Standards"]
                ):
                    cf_standards_record = linked_data_cache["CF Standards"][
                        cf_record_id
                    ]
                    cf_standards_fields = cf_standards_record.get("fields", {})
                    # Try common field names for the actual CF standard name
                    cf_standard_name = (
                        cf_standards_fields.get("Name")
                        or cf_standards_fields.get("Title")
                        or cf_standards_fields.get("CF Standard Name")
                        or cf_standards_fields.get("Standard Name")
                        or str(cf_record_id)  # fallback to record ID
                    )
                    print(
                        f"  📊 CF Standards record {cf_record_id} fields: {list(cf_standards_fields.keys())}"
                    )
                    print(f"  📊 Resolved name: {cf_standard_name}")
                    print(
                        f"🔍 Resolved CF standard name from CF Standards table: {cf_record_id} -> {cf_standard_name}"
                    )
                else:
                    # Fallback: use record ID as CF standard name (temporary solution)
                    cf_standard_name = str(cf_record_id)
                    print(f"⚠️  Using record ID as CF standard name: {cf_record_id}")
            else:
                cf_standard_name = str(cf_field_value) if cf_field_value else ""

    # Debug: if cf_standard_name is still a list or starts with rec, ensure it's properly converted to string
    if isinstance(cf_standard_name, list):
        print(f"🐛 ERROR: cf_standard_name is still a list: {cf_standard_name}")
        cf_standard_name = str(cf_standard_name[0]) if cf_standard_name else ""
    elif cf_standard_name and str(cf_standard_name).startswith("rec"):
        # This is a record ID that we're using as fallback - keep it as string
        cf_standard_name = str(cf_standard_name)

    # Resolve units - same Physical Parameter record
    units = ""
    if (
        physical_param_value
        and isinstance(physical_param_value, list)
        and physical_param_value
    ):
        record_id = physical_param_value[0]
        if (
            "Physical Parameter" in linked_data_cache
            and record_id in linked_data_cache["Physical Parameter"]
        ):
            linked_record = linked_data_cache["Physical Parameter"][record_id]
            linked_fields = linked_record.get("fields", {})
            units = linked_fields.get("Units", "")

    # Extract realm from Modelling Realm - Primary - get the ID instead of name
    realm = resolve_field_by_name_cached("Modelling Realm - Primary", "id")
    if not realm:
        # Fallback: try other potential realm field names, still using ID
        realm = ""
        # Note: In original code this raises an exception, but we'll handle it gracefully
        print(f"Warning: Could not resolve realm for record")

    # Convert to lowercase if we got an ID
    if realm:
        realm = realm.lower()

    # Resolve cell_methods and cell_measures (these are also linked fields)
    cell_methods = resolve_field_by_name_cached("Cell Methods")
    cell_measures = resolve_field_by_name_cached("Cell Measures")

    return cf_standard_name, units, realm, cell_methods, cell_measures


def resolve_airtable_record(
    api_row: Dict[str, Any], tables: Dict[str, Any], field_mappings: Dict[str, str]
) -> tuple[str, str, str, str, str]:
    """
    Resolve linked fields from an Airtable record to get CF standard name, units, realm, cell_methods, and cell_measures.

    Returns:
        tuple: (cf_standard_name, units, realm, cell_methods, cell_measures)
    """
    fields = api_row.get("fields", {})

    # Resolve linked fields dynamically
    def resolve_field_by_name(field_name: str, specific_field: str = None) -> str:
        field_value = fields.get(field_name)
        if not field_value or not isinstance(field_value, list):
            return ""

        # Check if the field value is already resolved (not a record ID)
        if not field_value[0].startswith("rec"):
            return field_value[0]

        # Check if we have a direct mapping for this field
        if field_name in tables:
            return resolve_linked_field(tables[field_name], field_value, specific_field)

        # Handle computed fields like "CF Standard Name (from Physical Parameter)"
        if "Physical Parameter" in field_name and "Physical Parameter" in tables:
            return resolve_linked_field(
                tables["Physical Parameter"], field_value, specific_field
            )

        # Return original value if can't resolve
        return field_value[0] if field_value else ""

    # Resolve CF standard name
    cf_standard_name = resolve_field_by_name(
        "CF Standard Name (from Physical Parameter)", "CF Standard Name"
    )
    if not cf_standard_name:
        # Fallback: try the direct Physical Parameter field
        cf_standard_name = resolve_field_by_name(
            "Physical Parameter", "CF Standard Name"
        )

    # Resolve units
    units = resolve_field_by_name("Units (from Physical Parameter)", "Units")
    if not units:
        # Fallback: try the direct Physical Parameter field
        units = resolve_field_by_name("Physical Parameter", "Units")

    # Extract realm from Modelling Realm - Primary - get the ID instead of name
    realm = resolve_field_by_name("Modelling Realm - Primary", "id")
    if not realm:
        # Fallback: try other potential realm field names, still using ID
        realm = ""
        # Note: In original code this raises an exception, but we'll handle it gracefully
        print(f"Warning: Could not resolve realm for record")

    # Convert to lowercase if we got an ID
    if realm:
        realm = realm.lower()

    # Resolve cell_methods and cell_measures (these are also linked fields)
    cell_methods = resolve_field_by_name("Cell Methods")
    cell_measures = resolve_field_by_name("Cell Measures")

    return cf_standard_name, units, realm, cell_methods, cell_measures


def create_branded_variable_from_airtable_cached(
    api_row: Dict[str, Any],
    linked_data_cache: Dict[str, Dict],
    field_mappings: Dict[str, str],
) -> BrandedVariable:
    """
    Create a BrandedVariable directly from an Airtable record using cached data.

    This bypasses individual API calls by using pre-fetched linked table data.
    """
    fields = api_row.get("fields", {})

    # Resolve linked fields using cache
    cf_standard_name, units, realm, cell_methods, cell_measures = (
        resolve_airtable_record_cached(api_row, linked_data_cache, field_mappings)
    )

    # Debug: ensure cf_standard_name is a string
    if isinstance(cf_standard_name, list):
        print(f"🐛 ERROR: cf_standard_name is still a list: {cf_standard_name}")
        cf_standard_name = str(cf_standard_name[0]) if cf_standard_name else ""

    # Override the cell_methods and cell_measures in fields with resolved values
    fields_copy = fields.copy()
    fields_copy["Cell Methods"] = cell_methods
    fields_copy["Cell Measures"] = cell_measures

    # Create BrandedVariable using the new factory method
    return BrandedVariable.from_airtable_record(
        record_fields=fields_copy,
        cf_standard_name=cf_standard_name,
        cf_units=units,
        realm=realm,
    )


def create_branded_variable_from_airtable(
    api_row: Dict[str, Any], tables: Dict[str, Any], field_mappings: Dict[str, str]
) -> BrandedVariable:
    """
    Create a BrandedVariable directly from an Airtable record.

    This bypasses the hierarchical structure and creates the flattened object directly.
    """
    fields = api_row.get("fields", {})

    # Resolve linked fields
    cf_standard_name, units, realm, cell_methods, cell_measures = (
        resolve_airtable_record(api_row, tables, field_mappings)
    )

    # Override the cell_methods and cell_measures in fields with resolved values
    fields_copy = fields.copy()
    fields_copy["Cell Methods"] = cell_methods
    fields_copy["Cell Measures"] = cell_measures

    # Create BrandedVariable using the new factory method
    return BrandedVariable.from_airtable_record(
        record_fields=fields_copy,
        cf_standard_name=cf_standard_name,
        cf_units=units,
        realm=realm,
    )


def fetch_and_process_airtable_data(
    version: str = "1.2.1",
) -> BrandedVariableCollection:
    """
    Fetch data from Airtable and create a BrandedVariableCollection directly.

    Args:
        version: Airtable version to use

    Returns:
        BrandedVariableCollection with all variables from Airtable
    """
    print(f"Fetching data from Airtable version {version}")

    # Get Airtable connection details
    base_id, table_id = get_base_and_table_id_from_version(version)
    main_table = api.table(base_id, table_id)

    # Get field mappings and create table connections
    field_mappings = get_linked_table_mappings(base_id, table_id)
    tables = {}

    # Pre-fetch all linked table data to avoid individual API calls
    print("Pre-fetching linked table data...")
    linked_data_cache = {}
    for field_name, table_id_linked in field_mappings.items():
        table = api.table(base_id, table_id_linked)
        tables[field_name] = table
        # Cache all records from linked tables
        linked_data_cache[field_name] = {record["id"]: record for record in table.all()}
        print(f"Cached {len(linked_data_cache[field_name])} records from {field_name}")

        # Debug: check if Physical Parameter table has CF Standard Name field
        if field_name == "Physical Parameter" and linked_data_cache[field_name]:
            sample_record = next(iter(linked_data_cache[field_name].values()))
            sample_fields = sample_record.get("fields", {})
            print(f"  Sample Physical Parameter fields: {list(sample_fields.keys())}")

            # Check if CF Standard Name is a linked field
            cf_field = sample_fields.get("CF Standard Name")
            if isinstance(cf_field, list):
                print(f"  ⚠️  CF Standard Name is a linked field: {cf_field}")
                # We need to find and cache the CF Standards table
                # Try to find the CF Standards table by checking all base tables
                try:
                    # Manually try common CF Standards table IDs or names
                    # First, let's try to find it by examining the linked record ID
                    sample_cf_record_id = cf_field[0]
                    print(f"  🔍 Sample CF record ID: {sample_cf_record_id}")

                    # Try to deduce the table by making a direct API call with the record ID
                    # We can try common table names that might contain CF standards
                    possible_table_names = [
                        "CF Standards",
                        "CF Standard Names",
                        "Physical Parameters CF Standards",
                        "CF Conventions",
                        "Climate Forecast Standards",
                        "Standards",
                    ]

                    cf_standards_found = False

                    # Check each table one by one to see if it contains CF standard names
                    print(
                        f"  🔍 Searching for table containing CF record {sample_cf_record_id}..."
                    )
                    for field, table_id in field_mappings.items():
                        try:
                            print(f"    Testing table: {field} ({table_id})")
                            test_table = api.table(base_id, table_id)

                            # Try to fetch the sample record to see if it exists in this table
                            try:
                                test_record = test_table.get(sample_cf_record_id)
                                if test_record:
                                    print(
                                        f"  ✅ Found CF record {sample_cf_record_id} in table: {field} ({table_id})"
                                    )

                                    # Check if this looks like a real CF Standards table
                                    test_fields = test_record.get("fields", {})
                                    print(
                                        f"    Record fields: {list(test_fields.keys())}"
                                    )

                                    # Cache this table as CF Standards
                                    linked_data_cache["CF Standards"] = {
                                        record["id"]: record
                                        for record in test_table.all()
                                    }
                                    print(
                                        f"  ✅ Cached {len(linked_data_cache['CF Standards'])} CF Standards records from {field}"
                                    )
                                    cf_standards_found = True
                                    break
                            except Exception as e:
                                print(f"    Record not found in {field}: {e}")
                                continue
                        except Exception as e:
                            print(f"    Error testing table {field}: {e}")
                            continue

                    if not cf_standards_found:
                        print(
                            f"  ❌ Could not find CF Standards table containing record {sample_cf_record_id}"
                        )
                    else:
                        # Debug: show sample records from CF Standards table
                        if "CF Standards" in linked_data_cache:
                            sample_cf_records = list(
                                linked_data_cache["CF Standards"].keys()
                            )[:5]
                            print(
                                f"  📋 Sample CF Standards record IDs: {sample_cf_records}"
                            )
                            if sample_cf_records:
                                sample_record = linked_data_cache["CF Standards"][
                                    sample_cf_records[0]
                                ]
                                sample_fields = sample_record.get("fields", {})
                                print(
                                    f"  📋 Sample CF Standards fields: {list(sample_fields.keys())}"
                                )

                except Exception as e:
                    print(f"  ❌ Failed to cache CF Standards table: {e}")

    # Fetch all records
    records = main_table.all()
    total_records = len(records)
    print(f"Total records in table: {total_records}")
    print("=" * 60)

    # Process records into BrandedVariable objects
    variables = []
    processed_count = 0
    skipped_count = 0
    missing_cf_count = 0
    missing_root_count = 0
    error_count = 0

    # Detailed tracking for debugging
    missing_cf_records = []
    missing_root_records = []
    error_records = []

    for record in records:
        processed_count += 1
        record_id = record.get("id", f"record_{processed_count}")

        try:
            branded_var = create_branded_variable_from_airtable_cached(
                record, linked_data_cache, field_mappings
            )

            # Track specific reasons for skipping with record details
            if not branded_var.cf_standard_name:
                missing_cf_count += 1
                record_name = record.get("fields", {}).get(
                    "Variable Root Name", "Unknown"
                )
                missing_cf_records.append(
                    {
                        "id": record_id,
                        "name": record_name,
                        "cf_value": branded_var.cf_standard_name,
                        "fields": list(record.get("fields", {}).keys()),
                    }
                )
                print(
                    f"❌ SKIPPED record {processed_count} ({record_name}): missing cf_standard_name (got: '{branded_var.cf_standard_name}')"
                )
                continue

            if not branded_var.variable_root_name:
                missing_root_count += 1
                record_name = record.get("fields", {}).get(
                    "Variable Root Name", "Unknown"
                )
                missing_root_records.append(
                    {
                        "id": record_id,
                        "name": record_name,
                        "root_value": branded_var.variable_root_name,
                        "fields": list(record.get("fields", {}).keys()),
                    }
                )
                print(
                    f"❌ SKIPPED record {processed_count} ({record_name}): missing variable_root_name (got: '{branded_var.variable_root_name}')"
                )
                continue

            # Note: We're now accepting record IDs as valid CF standard names since we can't resolve them further

            variables.append(branded_var)

            # Progress update every 100 records
            if processed_count % 100 == 0:
                print(
                    f"✅ Progress: {processed_count}/{total_records} records processed, {len(variables)} valid"
                )

        except Exception as e:
            error_count += 1
            record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
            error_records.append(
                {
                    "id": record_id,
                    "name": record_name,
                    "error": str(e),
                    "fields": list(record.get("fields", {}).keys()),
                }
            )
            print(f"❌ ERROR processing record {processed_count} ({record_name}): {e}")
            continue

    skipped_count = missing_cf_count + missing_root_count + error_count

    print(f"\nProcessing Summary:")
    print(f"Total records in table: {total_records}")
    print(f"Records processed: {processed_count}")
    print(f"Records skipped: {skipped_count}")
    print(f"  - Missing CF standard name: {missing_cf_count}")
    print(f"  - Missing variable root name: {missing_root_count}")
    print(f"  - Processing errors: {error_count}")
    print(f"Valid branded variables: {len(variables)}")

    # Export detailed tracking to files for analysis
    import json

    debug_dir = "./debug_skipped_records"
    import os

    os.makedirs(debug_dir, exist_ok=True)

    if missing_cf_records:
        with open(f"{debug_dir}/missing_cf_standard_name.json", "w") as f:
            json.dump(missing_cf_records, f, indent=2)
        print(
            f"📁 Exported {len(missing_cf_records)} records missing CF standard name to {debug_dir}/missing_cf_standard_name.json"
        )

    if missing_root_records:
        with open(f"{debug_dir}/missing_variable_root_name.json", "w") as f:
            json.dump(missing_root_records, f, indent=2)
        print(
            f"📁 Exported {len(missing_root_records)} records missing variable root name to {debug_dir}/missing_variable_root_name.json"
        )

    if error_records:
        with open(f"{debug_dir}/processing_errors.json", "w") as f:
            json.dump(error_records, f, indent=2)
        print(
            f"📁 Exported {len(error_records)} records with processing errors to {debug_dir}/processing_errors.json"
        )

    return BrandedVariableCollection(variables=variables)


def export_all_records_as_json(
    version: str = "1.2.1", output_dir: str = "./all_airtable_records"
) -> None:
    """
    Export ALL records from Airtable as JSON files, including invalid ones.
    This creates one JSON file per record regardless of validation status.
    """
    print(f"Exporting ALL records from Airtable version {version} as JSON...")

    # Get Airtable connection details
    base_id, table_id = get_base_and_table_id_from_version(version)
    main_table = api.table(base_id, table_id)

    # Get field mappings and create table connections
    field_mappings = get_linked_table_mappings(base_id, table_id)

    # Pre-fetch all linked table data
    linked_data_cache = {}
    for field_name, table_id_linked in field_mappings.items():
        table = api.table(base_id, table_id_linked)
        linked_data_cache[field_name] = {record["id"]: record for record in table.all()}

    # Fetch all records
    records = main_table.all()
    total_records = len(records)
    print(f"Exporting {total_records} records...")

    # Create output directory
    import os

    os.makedirs(output_dir, exist_ok=True)

    exported_count = 0

    for i, record in enumerate(records, 1):
        try:
            # Try to create BrandedVariable to get resolved data
            try:
                branded_var = create_branded_variable_from_airtable_cached(
                    record, linked_data_cache, field_mappings
                )
                record_data = {
                    "record_id": record.get("id"),
                    "status": "valid"
                    if branded_var.cf_standard_name and branded_var.variable_root_name
                    else "invalid",
                    "validation_issues": [],
                    "raw_fields": record.get("fields", {}),
                    "resolved_data": {
                        "cf_standard_name": branded_var.cf_standard_name,
                        "variable_root_name": branded_var.variable_root_name,
                        "units": getattr(branded_var, "units", ""),
                        "realm": getattr(branded_var, "realm", ""),
                        "cell_methods": getattr(branded_var, "cell_methods", ""),
                        "cell_measures": getattr(branded_var, "cell_measures", ""),
                    },
                }

                # Check for validation issues
                if not branded_var.cf_standard_name:
                    record_data["validation_issues"].append("missing_cf_standard_name")
                if not branded_var.variable_root_name:
                    record_data["validation_issues"].append(
                        "missing_variable_root_name"
                    )

            except Exception as e:
                record_data = {
                    "record_id": record.get("id"),
                    "status": "error",
                    "validation_issues": [f"processing_error: {str(e)}"],
                    "raw_fields": record.get("fields", {}),
                    "resolved_data": {},
                }

            # Create filename based on variable root name or record ID
            variable_name = record.get("fields", {}).get(
                "Variable Root Name", f"record_{record.get('id', i)}"
            )
            # Sanitize filename
            safe_name = "".join(
                c for c in variable_name if c.isalnum() or c in ("-", "_")
            ).strip()
            if not safe_name:
                safe_name = f"record_{i}"

            filename = f"{output_dir}/{safe_name}.json"

            # Handle duplicate filenames
            counter = 1
            original_filename = filename
            while os.path.exists(filename):
                base_name = original_filename.replace(".json", "")
                filename = f"{base_name}_{counter}.json"
                counter += 1

            # Write JSON file
            import json

            with open(filename, "w") as f:
                json.dump(record_data, f, indent=2)

            exported_count += 1

            if i % 100 == 0:
                print(f"Exported {i}/{total_records} records...")

        except Exception as e:
            print(f"Failed to export record {i}: {e}")
            continue

    print(f"✅ Exported {exported_count} records to {output_dir}/")
    return output_dir


def export_collection_to_esgvoc(
    collection: BrandedVariableCollection, output_dir: str = "./esgvoc_output_v2"
) -> None:
    """
    Export the BrandedVariableCollection to ESGVoc format.

    Args:
        collection: Collection to export
        output_dir: Output directory for ESGVoc files
    """
    print(f"\nExporting {len(collection.variables)} variables to {output_dir}")

    # Create output directory
    branded_var_dir = Path(output_dir) / "branded_variable"
    branded_var_dir.mkdir(parents=True, exist_ok=True)

    # Export each variable and track duplicates
    exported_count = 0
    failed_count = 0
    seen_ids = {}
    duplicate_vars = []

    for i, variable in enumerate(collection.variables, 1):
        try:
            variable_id = variable.id

            # Track duplicates
            if variable_id in seen_ids:
                # This is a duplicate - perform detailed comparison
                original_var_obj = seen_ids[variable_id]["variable_object"]
                current_var_obj = variable

                # Get full data for both variables
                original_data = original_var_obj.model_dump()
                current_data = current_var_obj.model_dump()

                # Find differences between the two variables
                differences = {}
                all_fields = set(original_data.keys()) | set(current_data.keys())

                for field in all_fields:
                    original_value = original_data.get(field)
                    current_value = current_data.get(field)

                    if original_value != current_value:
                        differences[field] = {
                            "original_value": original_value,
                            "duplicate_value": current_value,
                        }

                duplicate_vars.append(
                    {
                        "duplicate_id": variable_id,
                        "original_index": seen_ids[variable_id]["index"],
                        "duplicate_index": i,
                        "differences": differences,
                        "original_variable_complete": original_data,
                        "duplicate_variable_complete": current_data,
                        "note": "This variable will overwrite the previous one with the same ID",
                    }
                )
            else:
                # First time seeing this ID
                seen_ids[variable_id] = {
                    "index": i,
                    "variable_root_name": getattr(
                        variable, "variable_root_name", "unknown"
                    ),
                    "cf_standard_name": getattr(
                        variable, "cf_standard_name", "unknown"
                    ),
                    "cmip6_compound_name": getattr(
                        variable, "cmip6_compound_name", "unknown"
                    ),
                    "variable_object": variable,
                }

            # Create ESGVoc-compatible JSON
            esgvoc_data = {"@context": "000_context.jsonld", **variable.model_dump()}

            # Write to file (this will overwrite if duplicate ID)
            filename = f"{variable_id}.json"
            file_path = branded_var_dir / filename

            with open(file_path, "w") as f:
                json.dump(esgvoc_data, f, indent=2)

            exported_count += 1

        except Exception as e:
            failed_count += 1
            print(
                f"❌ FAILED to export variable {i} (ID: {getattr(variable, 'id', 'unknown')}): {e}"
            )
            print(
                f"   Variable root name: {getattr(variable, 'variable_root_name', 'unknown')}"
            )
            print(
                f"   CF standard name: {getattr(variable, 'cf_standard_name', 'unknown')}"
            )
            continue

    print(f"✅ Exported {exported_count} branded variable files")
    if failed_count > 0:
        print(f"❌ Failed to export {failed_count} variable files")

    # Verify actual file count
    actual_file_count = len(list(branded_var_dir.glob("*.json")))
    print(f"📁 Output directory: {branded_var_dir}")
    print(f"📊 Actual files in directory: {actual_file_count}")
    if exported_count != actual_file_count:
        print(
            f"⚠️  WARNING: Expected {exported_count} files but found {actual_file_count} files!"
        )
        print(
            f"   This suggests {exported_count - actual_file_count} files were overwritten due to duplicate IDs"
        )

    # Export duplicate analysis to debug file
    if duplicate_vars:
        import os

        debug_dir = "./debug_skipped_records"
        os.makedirs(debug_dir, exist_ok=True)

        duplicate_analysis = {
            "summary": {
                "total_variables": len(collection.variables),
                "unique_variable_ids": len(seen_ids),
                "duplicate_count": len(duplicate_vars),
                "files_overwritten": len(duplicate_vars),
            },
            "duplicates": duplicate_vars,
        }

        import json

        with open(f"{debug_dir}/duplicate_variable_ids.json", "w") as f:
            json.dump(duplicate_analysis, f, indent=2)

        print(
            f"📁 Exported {len(duplicate_vars)} duplicate variable ID details to {debug_dir}/duplicate_variable_ids.json"
        )
        print(
            f"🔍 Found {len(duplicate_vars)} variables with duplicate IDs that overwrote previous files"
        )


def generate_summary_report(collection: BrandedVariableCollection) -> Dict[str, Any]:
    """Generate a comprehensive summary report of the collection."""
    query = collection.query

    # Basic statistics
    total_variables = len(collection.variables)
    cf_standard_names = query.get_all_cf_standard_names()

    # CMIP6 compound name statistics
    cmip6_compounds = set(
        var.cmip6_compound_name
        for var in collection.variables
        if var.cmip6_compound_name
    )

    # Detailed breakdown by CF standard name
    cf_breakdown = {}
    for cf_name in cf_standard_names:
        variables = query.get_by_standard_name(cf_name)
        variable_roots = query.get_variable_roots_for_cf(cf_name)

        cf_breakdown[cf_name] = {
            "total_variables": len(variables),
            "variable_roots": variable_roots,
            "root_breakdown": {
                root: len(query.get_by_variable_root(cf_name, root))
                for root in variable_roots
            },
        }

    # Label statistics
    temporal_labels = set(
        var.temporal_label for var in collection.variables if var.temporal_label
    )
    vertical_labels = set(
        var.vertical_label for var in collection.variables if var.vertical_label
    )
    horizontal_labels = set(
        var.horizontal_label for var in collection.variables if var.horizontal_label
    )
    area_labels = set(var.area_label for var in collection.variables if var.area_label)
    realms = set(var.realm for var in collection.variables if var.realm)

    return {
        "total_variables": total_variables,
        "total_cf_standard_names": len(cf_standard_names),
        "total_cmip6_compounds": len(cmip6_compounds),
        "cf_standard_names": sorted(cf_standard_names),
        "cf_breakdown": cf_breakdown,
        "label_statistics": {
            "temporal_labels": sorted(temporal_labels),
            "vertical_labels": sorted(vertical_labels),
            "horizontal_labels": sorted(horizontal_labels),
            "area_labels": sorted(area_labels),
            "realms": sorted(realms),
        },
        "cmip6_compounds_sample": sorted(list(cmip6_compounds))[
            :10
        ],  # First 10 examples
    }


def main():
    """Main function to demonstrate the V2 direct Airtable-to-flattened workflow."""
    print("=== V2 Direct Airtable to Flattened BrandedVariable ===\n")

    try:
        # Fetch and process data from Airtable
        collection = fetch_and_process_airtable_data()

        # Export to ESGVoc format
        export_collection_to_esgvoc(collection)

        # Also export ALL records (including invalid ones) for debugging
        print("\n" + "=" * 60)
        print("EXPORTING ALL RECORDS (including invalid ones)...")
        export_all_records_as_json(version="1.2.1", output_dir="./all_airtable_records")

        # Generate and display summary report
        report = generate_summary_report(collection)

        print("\n=== Summary Report ===")
        print(f"Total Variables: {report['total_variables']}")
        print(f"CF Standard Names: {report['total_cf_standard_names']}")
        print(f"CMIP6 Compound Names: {report['total_cmip6_compounds']}")
        print(f"Realms: {', '.join(report['label_statistics']['realms'])}")

        print("\nBreakdown by CF Standard Name (top 5):")
        for i, (cf_name, details) in enumerate(
            sorted(
                report["cf_breakdown"].items(),
                key=lambda x: x[1]["total_variables"],
                reverse=True,
            )[:5]
        ):
            print(f"  {i + 1}. {cf_name}: {details['total_variables']} variables")
            for root, count in details["root_breakdown"].items():
                print(f"     - {root}: {count} variable(s)")

        print(f"\nSample CMIP6 Compound Names:")
        for compound in report["cmip6_compounds_sample"]:
            print(f"  - {compound}")

        print(f"\nLabel Statistics:")
        print(
            f"  Temporal: {len(report['label_statistics']['temporal_labels'])} unique"
        )
        print(
            f"  Vertical: {len(report['label_statistics']['vertical_labels'])} unique"
        )
        print(
            f"  Horizontal: {len(report['label_statistics']['horizontal_labels'])} unique"
        )
        print(f"  Area: {len(report['label_statistics']['area_labels'])} unique")

        print("\n✅ V2 Direct Airtable processing completed successfully!")

        return collection

    except Exception as e:
        print(f"❌ Error during processing: {e}")
        import traceback

        traceback.print_exc()
        return None


if __name__ == "__main__":
    collection = main()

