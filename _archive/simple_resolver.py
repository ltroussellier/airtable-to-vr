import os
from typing import Dict, Any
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
            fields.get('Name') or 
            fields.get('Title') or 
            fields.get('Label') or
            fields.get('CF Standard Name') or
            fields.get('Units') or
            list(fields.values())[0] if fields else record_ids[0]
        )
    except Exception as e:
        print(f"Error resolving linked field: {e}")
        return record_ids[0]


def transform_api_data(api_row: Dict[str, Any], base_id: str):
    """Transform API row data with resolved linked fields"""
    fields = api_row.get("fields", {})
    
    # Create table connections for linked fields using modern API
    physical_param_table = api.table(base_id, "tblk7sOBod0st0B7f")  # Physical Parameter
    cell_methods_table = api.table(base_id, "tbljH6pVfVBryqWYq")    # Cell Methods
    cell_measures_table = api.table(base_id, "tblRe4FLwhEHNC65G")   # Cell Measures
    
    # Resolve linked fields
    cf_standard_name = ""
    units = ""
    
    if fields.get("CF Standard Name (from Physical Parameter)"):
        cf_standard_name = resolve_linked_field(
            physical_param_table, 
            fields["CF Standard Name (from Physical Parameter)"], 
            "CF Standard Name"
        )
    
    if fields.get("Units (from Physical Parameter)"):
        units = resolve_linked_field(
            physical_param_table, 
            fields["Units (from Physical Parameter)"], 
            "Units"
        )
    
    cell_methods = ""
    if fields.get("Cell Methods"):
        cell_methods = resolve_linked_field(cell_methods_table, fields["Cell Methods"])
    
    cell_measures = ""
    if fields.get("Cell Measures"):
        cell_measures = resolve_linked_field(cell_measures_table, fields["Cell Measures"])
    
    # Extract other fields
    cmip6_compound = fields.get("CMIP6 Compound Name", "")
    variable_root = cmip6_compound.split(".")[-1] if cmip6_compound else ""
    
    branded_name = fields.get("Branded Variable Name", "")
    branding_suffix = branded_name.split("_")[-1] if "_" in branded_name else ""
    
    dimensions_str = fields.get("Dimensions", "")
    dimensions = [dim.strip() for dim in dimensions_str.split(",")] if dimensions_str else []
    
    # Build the nested structure
    result = {
        "standard_name": {
            cf_standard_name: {
                "units": units,
                "sn_status": "approved",
                "variable_root_name": {
                    variable_root: {
                        "var_def_qualifier": "",
                        "cell_methods": cell_methods,
                        "branding_suffix": {
                            branding_suffix: {
                                "brand_description": fields.get("Description", ""),
                                "bn_status": "accepted",
                                "dimensions": dimensions,
                                "cell_methods": cell_methods,
                                "cell_measures": cell_measures,
                                "history": f"{fields.get('createdTime', '')}: registered",
                                "temporal_label": branding_suffix.split("-")[0] if "-" in branding_suffix else "",
                                "vertical_label": branding_suffix.split("-")[1] if len(branding_suffix.split("-")) > 1 else "",
                                "horizontal_label": branding_suffix.split("-")[2] if len(branding_suffix.split("-")) > 2 else "",
                                "area_label": branding_suffix.split("-")[3] if len(branding_suffix.split("-")) > 3 else "",
                            }
                        },
                    }
                },
            }
        }
    }
    
    return result


def main():
    base_id, table_id = get_base_and_table_id_from_version("1.2.1")
    main_table = api.table(base_id, table_id)
    
    # Get all records
    records = main_table.all()
    
    for record in records:
        transformed = transform_api_data(record, base_id)
        print(transformed)
        break  # Just process first record for testing


if __name__ == "__main__":
    main()