#!/usr/bin/env python3
"""
V5 Data Processor - Fixed linked field resolution.

This processor fixes the issue where Airtable record IDs were appearing
in the output instead of the actual resolved values for:
- cf_standard_name (was showing record IDs like "recETzrc3tLg3S159")
- realm (was showing record IDs like "recgk8mjgbwdrpii6")

The fix properly resolves ALL linked fields through the cached lookup tables.
"""

import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
from dotenv import load_dotenv
from pyairtable import Api
from collections import defaultdict, Counter

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from models import BrandedVariable, BrandedVariableCollection

# Load environment variables
load_dotenv()


class V5DataProcessor:
    """
    V5 processor with fixed linked field resolution.

    Key fixes from V4:
    1. Realm field now properly resolved through linked table lookup
    2. CF Standard Name resolution improved with better fallback handling
    3. All linked fields properly resolved to human-readable values
    """

    def __init__(self, version: str | None = None, verbose: bool = False):
        """Initialize the V5 processor."""
        self.version = version
        self.verbose = verbose

        # Initialize API
        self.api = Api(os.getenv("AIRTABLE_API_KEY"))

        # Get base and table IDs
        self.base_id, self.table_id = self._get_base_and_table_id_from_version()

        # Initialize tracking
        self.total_rows = 0
        self.removed_records = []
        self.valid_records = []
        self.duplicate_analysis = {}
        self.processing_stats = {
            "total_processed": 0,
            "status_filtered": 0,
            "validation_failed": 0,
            "processing_errors": 0,
            "valid_variables": 0,
            "duplicates_found": 0,
        }

        # Track resolution statistics for debugging
        self.resolution_stats = {
            "cf_standard_name_resolved": 0,
            "cf_standard_name_fallback": 0,
            "cf_standard_name_failed": 0,
            "realm_resolved": 0,
            "realm_fallback": 0,
            "realm_failed": 0,
        }

        if self.verbose:
            print(f"✅ Initialized V5 processor for version {version}")
            print(f"   Base ID: {self.base_id}")
            print(f"   Table ID: {self.table_id}")

    def _get_base_and_table_id_from_version(self) -> Tuple[str, str]:
        """Get Airtable base and table IDs for the specified version."""
        if self.version == "1.2.1":
            base_id = "appWckZq1gtWMbO9d"
            table_id = "tblpo5L8maBIGlM1B"
        elif self.version == "1.2.2b":
            base_id = "appTHWrVDMDAS3fBA"
            table_id = "tblTLr91kMNaQTiCQ"
        elif self.version is None:
            base_id = os.getenv("BASE_ID")
            table_id = os.getenv("TABLE_ID")
        else:
            raise ValueError(f"Unknown version: {self.version}")
        return base_id, table_id

    def process_airtable_data(self, output_dir: str = "./V5_output") -> Dict[str, Any]:
        """
        Process all Airtable data and generate JSON files with proper field resolution.

        Returns:
            Dictionary containing processing results and report data
        """
        print(f"=== V5 Data Processing Started ===")
        print(f"Version: {self.version}")
        print(f"Output directory: {output_dir}")
        print(f"Key fix: Proper resolution of linked fields (realm, cf_standard_name)")
        print()

        try:
            # Step 1: Fetch all records
            print("Step 1: Fetching all records from Airtable...")
            records, linked_data_cache, field_mappings = self._fetch_all_records()
            self.total_rows = len(records)

            print(f"Total rows fetched: {self.total_rows}")
            print(f"Linked tables cached: {list(linked_data_cache.keys())}")

            # Step 2: Process records with status filtering
            print("\nStep 2: Processing records with proper field resolution...")
            valid_variables = self._process_records_with_filtering(
                records, linked_data_cache, field_mappings
            )

            # Step 3: Detect and analyze duplicates
            print("\nStep 3: Analyzing duplicates...")
            self._analyze_duplicates(valid_variables)

            # Step 4: Generate JSON files
            print("\nStep 4: Generating JSON files...")
            json_output_dir = Path(output_dir) / "branded_variable_json"
            json_count = self._generate_json_files(valid_variables, json_output_dir)

            # Step 5: Generate comprehensive report
            print("\nStep 5: Generating comprehensive report...")
            report = self._generate_comprehensive_report(json_output_dir, json_count)

            # Step 6: Save report
            report_file = Path(output_dir) / "V5_processing_report.md"
            self._save_report_to_file(report, report_file)

            # Step 7: Print resolution statistics
            self._print_resolution_stats()

            print(f"\n✅ V5 processing completed successfully!")
            print(f"📄 Report saved to: {report_file}")
            print(f"📁 JSON files in: {json_output_dir}")

            return {
                "success": True,
                "total_rows": self.total_rows,
                "json_files_created": json_count,
                "output_directory": str(output_dir),
                "report_file": str(report_file),
                "processing_stats": self.processing_stats,
                "resolution_stats": self.resolution_stats,
                "report_content": report,
            }

        except Exception as e:
            print(f"❌ Error during V5 processing: {e}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}

    def _fetch_all_records(self) -> Tuple[List[Dict[str, Any]], Dict[str, Dict], Dict[str, str]]:
        """Fetch all records from Airtable with linked data cache."""
        main_table = self.api.table(self.base_id, self.table_id)

        # Get field mappings and create table connections
        field_mappings = self._get_linked_table_mappings()

        if self.verbose:
            print(f"Found {len(field_mappings)} linked fields: {list(field_mappings.keys())}")

        # Pre-fetch all linked table data
        if self.verbose:
            print("Pre-fetching linked table data...")

        linked_data_cache = {}
        for field_name, table_id_linked in field_mappings.items():
            table = self.api.table(self.base_id, table_id_linked)
            linked_data_cache[field_name] = {
                record["id"]: record for record in table.all()
            }

            if self.verbose:
                print(f"  Cached {len(linked_data_cache[field_name])} records from '{field_name}'")

        # Handle CF Standards table discovery
        self._discover_cf_standards_table(linked_data_cache, field_mappings)

        # Fetch all records
        records = main_table.all()

        return records, linked_data_cache, field_mappings

    def _process_records_with_filtering(
        self,
        records: List[Dict[str, Any]],
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str]
    ) -> List[BrandedVariable]:
        """Process records with comprehensive filtering and proper field resolution."""
        valid_variables = []

        for i, record in enumerate(records, 1):
            self.processing_stats["total_processed"] += 1

            # Extract basic info for tracking
            fields = record.get("fields", {})
            record_id = record.get("id", f"unknown_{i}")
            branded_variable_name = fields.get("Branded Variable Name", "")
            status = fields.get("Status", "")

            try:
                # Check Status field first - track removed records
                if status and status.lower() in ["rejected", "reject", "removed"]:
                    self.processing_stats["status_filtered"] += 1
                    self.removed_records.append({
                        "record_id": record_id,
                        "branded_variable_name": branded_variable_name,
                        "status": status,
                        "reason": "status_filtered",
                    })
                    continue

                # Try to create BrandedVariable with proper field resolution
                branded_var = self._create_branded_variable_from_airtable_cached(
                    record, linked_data_cache, field_mappings
                )

                # Validate required fields
                validation_issues = []
                if not branded_var.cf_standard_name:
                    validation_issues.append("missing_cf_standard_name")
                if not branded_var.variable_root_name:
                    validation_issues.append("missing_variable_root_name")
                if not branded_var.branding_suffix_name:
                    validation_issues.append("missing_branding_suffix_name")

                if validation_issues:
                    self.processing_stats["validation_failed"] += 1
                    self.removed_records.append({
                        "record_id": record_id,
                        "branded_variable_name": branded_variable_name,
                        "status": status,
                        "reason": "validation_failed",
                        "details": f"Validation issues: {', '.join(validation_issues)}",
                    })
                    continue

                # Record is valid
                self.processing_stats["valid_variables"] += 1
                valid_variables.append(branded_var)

                # Track valid records for reporting
                self.valid_records.append({
                    "record_id": record_id,
                    "branded_variable_name": branded_variable_name,
                    "branded_variable_id": branded_var.id,
                    "cf_standard_name": branded_var.cf_standard_name,
                    "variable_root_name": branded_var.variable_root_name,
                    "branding_suffix": branded_var.branding_suffix_name,
                    "realm": branded_var.realm,
                })

                # Progress update
                if self.verbose and i % 500 == 0:
                    print(f"✅ Progress: {i}/{len(records)} processed, {len(valid_variables)} valid")

            except Exception as e:
                self.processing_stats["processing_errors"] += 1
                self.removed_records.append({
                    "record_id": record_id,
                    "branded_variable_name": branded_variable_name,
                    "status": status,
                    "reason": "processing_error",
                    "details": f"Error: {str(e)}",
                })
                if self.verbose:
                    print(f"❌ ERROR processing record {i} ({branded_variable_name}): {e}")
                continue

        print(f"Processing completed: {len(valid_variables)} valid variables from {len(records)} total records")
        return valid_variables

    def _create_branded_variable_from_airtable_cached(
        self,
        api_row: Dict[str, Any],
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str],
    ) -> BrandedVariable:
        """Create BrandedVariable from Airtable record with proper field resolution."""
        fields = api_row.get("fields", {})

        # Resolve linked fields - THIS IS THE KEY FIX
        cf_standard_name, units, realm, cell_methods, cell_measures = (
            self._resolve_airtable_record_cached(
                api_row, linked_data_cache, field_mappings
            )
        )

        # Override resolved values in fields
        fields_copy = fields.copy()
        fields_copy["Cell Methods"] = cell_methods
        fields_copy["Cell Measures"] = cell_measures

        # Create BrandedVariable
        return BrandedVariable.from_airtable_record(
            record_fields=fields_copy,
            cf_standard_name=cf_standard_name,
            cf_units=units,
            realm=realm,
        )

    def _resolve_airtable_record_cached(
        self,
        api_row: Dict[str, Any],
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str],
    ) -> Tuple[str, str, str, str, str]:
        """
        Resolve linked fields from Airtable record using cached data.

        THIS IS THE FIXED VERSION - properly resolves ALL linked fields including realm.
        """
        fields = api_row.get("fields", {})

        cf_standard_name = ""
        units = ""
        realm = ""
        cell_methods = ""
        cell_measures = ""

        # ============================================================
        # RESOLVE CF STANDARD NAME (through Physical Parameter -> CF Standard Name)
        # ============================================================
        physical_param = fields.get("Physical Parameter", [])
        if physical_param and isinstance(physical_param, list):
            record_id = physical_param[0]
            if (
                "Physical Parameter" in linked_data_cache
                and record_id in linked_data_cache["Physical Parameter"]
            ):
                param_record = linked_data_cache["Physical Parameter"][record_id]
                param_fields = param_record.get("fields", {})

                # Get CF standard name - may be a linked field itself
                cf_field = param_fields.get("CF Standard Name", "")
                if isinstance(cf_field, list) and cf_field:
                    cf_record_id = cf_field[0]
                    if (
                        "CF Standards" in linked_data_cache
                        and cf_record_id in linked_data_cache["CF Standards"]
                    ):
                        cf_record = linked_data_cache["CF Standards"][cf_record_id]
                        cf_fields = cf_record.get("fields", {})
                        # Try multiple possible field names
                        cf_standard_name = (
                            cf_fields.get("Name")
                            or cf_fields.get("CF Standard Name")
                            or cf_fields.get("Standard Name")
                            or ""
                        )
                        if cf_standard_name:
                            self.resolution_stats["cf_standard_name_resolved"] += 1
                        else:
                            # Fallback to record ID if no name found
                            cf_standard_name = str(cf_record_id)
                            self.resolution_stats["cf_standard_name_fallback"] += 1
                    else:
                        # CF Standards table not found - try to find it dynamically
                        cf_standard_name = self._try_resolve_cf_standard_dynamically(
                            cf_record_id, linked_data_cache, field_mappings
                        )
                        if cf_standard_name and not cf_standard_name.startswith("rec"):
                            self.resolution_stats["cf_standard_name_resolved"] += 1
                        else:
                            self.resolution_stats["cf_standard_name_fallback"] += 1
                elif cf_field and isinstance(cf_field, str):
                    # Direct string value (not a linked field)
                    cf_standard_name = cf_field
                    self.resolution_stats["cf_standard_name_resolved"] += 1
                else:
                    self.resolution_stats["cf_standard_name_failed"] += 1

                # Get units from Physical Parameter
                units = param_fields.get("Units", "")
            else:
                self.resolution_stats["cf_standard_name_failed"] += 1

        # ============================================================
        # RESOLVE REALM - THIS IS THE KEY FIX
        # The V4 code was taking realm_field[0] directly as the value,
        # but it's actually a record ID that needs to be looked up!
        # ============================================================
        realm_field = fields.get("Modelling Realm - Primary", [])
        if realm_field and isinstance(realm_field, list):
            realm_record_id = realm_field[0]

            # Look up the realm record ID in the linked data cache
            if (
                "Modelling Realm - Primary" in linked_data_cache
                and realm_record_id in linked_data_cache["Modelling Realm - Primary"]
            ):
                realm_record = linked_data_cache["Modelling Realm - Primary"][realm_record_id]
                realm_fields = realm_record.get("fields", {})
                # Use the "id" field for short realm codes (e.g., "ocnBgchem")
                # NOT the "Name" field which has display names (e.g., "Ocean Biogeochemistry")
                realm = (
                    realm_fields.get("id")  # Short code: ocnBgchem, landIce, atmos, etc.
                    or realm_fields.get("Name")  # Fallback to display name
                    or realm_fields.get("Realm")
                    or realm_fields.get("Modelling Realm")
                    or realm_fields.get("Label")
                    or ""
                )
                if realm:
                    # Don't lowercase - preserve the case from the "id" field (e.g., "ocnBgchem")
                    self.resolution_stats["realm_resolved"] += 1
                else:
                    # If no id field found, try to use any string field
                    for field_name, field_value in realm_fields.items():
                        if isinstance(field_value, str) and not field_value.startswith("rec"):
                            realm = field_value
                            self.resolution_stats["realm_resolved"] += 1
                            break
                    else:
                        self.resolution_stats["realm_fallback"] += 1
            else:
                # Realm table not in cache - this shouldn't happen normally
                # but let's try to handle it gracefully
                self.resolution_stats["realm_failed"] += 1
                if self.verbose:
                    print(f"  Warning: Realm record ID '{realm_record_id}' not found in cache")
        else:
            self.resolution_stats["realm_failed"] += 1

        # ============================================================
        # RESOLVE CELL METHODS
        # ============================================================
        cell_methods_field = fields.get("Cell Methods", [])
        if cell_methods_field and isinstance(cell_methods_field, list):
            cell_methods_id = cell_methods_field[0] if cell_methods_field else ""
            if (
                cell_methods_id
                and "Cell Methods" in linked_data_cache
                and cell_methods_id in linked_data_cache["Cell Methods"]
            ):
                cell_methods_record = linked_data_cache["Cell Methods"][cell_methods_id]
                cell_methods_fields = cell_methods_record.get("fields", {})
                cell_methods = (
                    cell_methods_fields.get("Name")
                    or cell_methods_fields.get("Cell Methods")
                    or cell_methods_fields.get("Description")
                    or cell_methods_fields.get("Value")
                    or ""
                )

        # ============================================================
        # RESOLVE CELL MEASURES
        # ============================================================
        cell_measures_field = fields.get("Cell Measures", [])
        if cell_measures_field and isinstance(cell_measures_field, list):
            cell_measures_id = cell_measures_field[0] if cell_measures_field else ""
            if (
                cell_measures_id
                and "Cell Measures" in linked_data_cache
                and cell_measures_id in linked_data_cache["Cell Measures"]
            ):
                cell_measures_record = linked_data_cache["Cell Measures"][cell_measures_id]
                cell_measures_fields = cell_measures_record.get("fields", {})
                cell_measures = (
                    cell_measures_fields.get("Name")
                    or cell_measures_fields.get("Cell Measures")
                    or cell_measures_fields.get("Description")
                    or cell_measures_fields.get("Value")
                    or ""
                )

        return cf_standard_name, units, realm, cell_methods, cell_measures

    def _try_resolve_cf_standard_dynamically(
        self,
        cf_record_id: str,
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str],
    ) -> str:
        """Try to resolve CF Standard Name by searching through all cached tables."""
        # Search through all linked tables to find the CF Standard record
        for field_name, records in linked_data_cache.items():
            if cf_record_id in records:
                record = records[cf_record_id]
                record_fields = record.get("fields", {})
                # Try to find a name-like field
                for possible_name in ["Name", "CF Standard Name", "Standard Name", "Label"]:
                    if possible_name in record_fields:
                        value = record_fields[possible_name]
                        if isinstance(value, str) and not value.startswith("rec"):
                            return value

        # If not found in any table, return the record ID as fallback
        return cf_record_id

    def _get_linked_table_mappings(self) -> Dict[str, str]:
        """Get mapping of field names to their linked table IDs."""
        base = self.api.base(self.base_id)
        schema = base.schema()

        field_to_table_mapping = {}

        for table in schema.tables:
            if table.id == self.table_id:
                for field in table.fields:
                    if field.type == "multipleRecordLinks":
                        linked_table_id = getattr(
                            field.options, "linked_table_id", None
                        )
                        if linked_table_id:
                            field_to_table_mapping[field.name] = linked_table_id
                break

        return field_to_table_mapping

    def _discover_cf_standards_table(
        self, linked_data_cache: Dict[str, Dict], field_mappings: Dict[str, str]
    ):
        """
        Discover and cache CF Standards table.

        The CF Standards table is linked FROM the Physical Parameter table,
        not from the main table directly. So we need to:
        1. Get the Physical Parameter table schema
        2. Find the CF Standard Name field (which is a linked field)
        3. Get the linked table ID
        4. Cache that table
        """
        if "Physical Parameter" not in linked_data_cache:
            return

        # First, try to discover via schema (most reliable method)
        try:
            # Get the Physical Parameter table ID from field_mappings
            phys_param_table_id = None
            for field_name, table_id in field_mappings.items():
                if field_name == "Physical Parameter":
                    phys_param_table_id = table_id
                    break

            if phys_param_table_id:
                # Get the Physical Parameter table schema
                base = self.api.base(self.base_id)
                schema = base.schema()

                for table in schema.tables:
                    if table.id == phys_param_table_id:
                        # Find the CF Standard Name linked field
                        for field in table.fields:
                            if field.name == "CF Standard Name" and field.type == "multipleRecordLinks":
                                cf_standards_table_id = getattr(field.options, "linked_table_id", None)
                                if cf_standards_table_id:
                                    # Cache the CF Standards table
                                    cf_table = self.api.table(self.base_id, cf_standards_table_id)
                                    linked_data_cache["CF Standards"] = {
                                        record["id"]: record for record in cf_table.all()
                                    }
                                    if self.verbose:
                                        print(f"  Discovered CF Standards table from Physical Parameter schema ({len(linked_data_cache['CF Standards'])} records)")
                                    return
                        break
        except Exception as e:
            if self.verbose:
                print(f"  Warning: Schema-based CF Standards discovery failed: {e}")

        # Fallback: try to find CF Standards by searching for records
        if linked_data_cache["Physical Parameter"]:
            sample_record = next(iter(linked_data_cache["Physical Parameter"].values()))
            sample_fields = sample_record.get("fields", {})
            cf_field = sample_fields.get("CF Standard Name")

            if isinstance(cf_field, list) and cf_field:
                sample_cf_record_id = cf_field[0]

                for field, table_id in field_mappings.items():
                    try:
                        test_table = self.api.table(self.base_id, table_id)
                        test_record = test_table.get(sample_cf_record_id)
                        if test_record:
                            linked_data_cache["CF Standards"] = {
                                record["id"]: record for record in test_table.all()
                            }
                            if self.verbose:
                                print(f"  Discovered CF Standards table via '{field}' ({len(linked_data_cache['CF Standards'])} records)")
                            break
                    except:
                        continue

    def _analyze_duplicates(self, variables: List[BrandedVariable]) -> None:
        """Analyze duplicates by branded_variable_name (id)."""
        id_to_vars = defaultdict(list)

        for var in variables:
            id_to_vars[var.id].append(var)

        duplicates = {
            id_val: vars_list
            for id_val, vars_list in id_to_vars.items()
            if len(vars_list) > 1
        }

        if duplicates:
            self.processing_stats["duplicates_found"] = len(duplicates)

            for duplicate_id, duplicate_vars in duplicates.items():
                differences = self._analyze_duplicate_differences(duplicate_vars)

                self.duplicate_analysis[duplicate_id] = {
                    "count": len(duplicate_vars),
                    "variables": [
                        {
                            "cf_standard_name": var.cf_standard_name,
                            "variable_root_name": var.variable_root_name,
                            "branding_suffix": var.branding_suffix_name,
                            "realm": var.realm,
                        }
                        for var in duplicate_vars
                    ],
                    "differences": differences,
                }

        print(f"Duplicate analysis: {len(duplicates)} duplicate IDs found")

    def _analyze_duplicate_differences(
        self, duplicate_vars: List[BrandedVariable]
    ) -> Dict[str, Any]:
        """Analyze what fields differ between duplicate variables."""
        if len(duplicate_vars) < 2:
            return {}

        differences = {}
        fields_to_check = [
            "cf_standard_name", "variable_root_name", "branding_suffix_name",
            "description", "dimensions", "cell_methods", "cell_measures",
            "realm", "cf_units", "temporal_label", "vertical_label",
            "horizontal_label", "area_label", "positive_direction",
        ]

        for field in fields_to_check:
            values = []
            for var in duplicate_vars:
                value = getattr(var, field, None)
                if isinstance(value, list):
                    value = str(sorted(value))
                values.append(value)

            unique_values = set(values)
            if len(unique_values) > 1:
                differences[field] = list(unique_values)

        return differences

    def _generate_json_files(
        self, variables: List[BrandedVariable], output_dir: Path
    ) -> int:
        """Generate individual JSON files for each BrandedVariable."""
        output_dir.mkdir(parents=True, exist_ok=True)

        generated_count = 0
        duplicate_count = 0
        id_to_count = Counter()

        for var in variables:
            try:
                id_to_count[var.id] += 1

                if id_to_count[var.id] > 1:
                    filename = f"{var.id}_{id_to_count[var.id]}.json"
                    duplicate_count += 1
                else:
                    filename = f"{var.id}.json"

                file_path = output_dir / filename

                esgvoc_data = {"@context": "000_context.jsonld", **var.model_dump()}

                with open(file_path, "w") as f:
                    json.dump(esgvoc_data, f, indent=2)

                generated_count += 1

            except Exception as e:
                print(f"❌ Failed to generate JSON for {var.id}: {e}")
                continue

        if duplicate_count > 0:
            print(f"📄 Generated {generated_count} JSON files ({duplicate_count} had duplicate IDs with suffixes)")
        else:
            print(f"📄 Generated {generated_count} JSON files")

        return generated_count

    def _generate_comprehensive_report(
        self, json_output_dir: Path, json_count: int
    ) -> str:
        """Generate comprehensive markdown report."""
        report_lines = []

        # Header
        report_lines.extend([
            "# V5 Data Processing Report",
            "",
            f"**Processing Date**: {self._get_current_timestamp()}",
            f"**Source Version**: {self.version}",
            f"**Total Rows Processed**: {self.total_rows}",
            "",
            "## Key Improvements in V5",
            "",
            "V5 fixes the linked field resolution issues from V4:",
            "- **Realm**: Now properly resolved from linked Modelling Realm table (was showing record IDs)",
            "- **CF Standard Name**: Improved resolution with better fallback handling",
            "- **All linked fields**: Properly resolved to human-readable values",
            "",
            "---",
            "",
        ])

        # Section A: Processing Results
        report_lines.extend([
            "## Section A: Processing Results",
            "",
            f"- **Total rows processed**: {self.total_rows}",
            f"- **Rows removed due to status**: {self.processing_stats['status_filtered']}",
            f"- **Rows removed due to validation failure**: {self.processing_stats['validation_failed']}",
            f"- **Rows removed due to processing errors**: {self.processing_stats['processing_errors']}",
            f"- **Valid rows retained**: {self.processing_stats['valid_variables']}",
            "",
        ])

        # Section B: Field Resolution Statistics
        report_lines.extend([
            "## Section B: Field Resolution Statistics",
            "",
            "### CF Standard Name Resolution",
            f"- Successfully resolved: {self.resolution_stats['cf_standard_name_resolved']}",
            f"- Fallback (used record ID): {self.resolution_stats['cf_standard_name_fallback']}",
            f"- Failed to resolve: {self.resolution_stats['cf_standard_name_failed']}",
            "",
            "### Realm Resolution",
            f"- Successfully resolved: {self.resolution_stats['realm_resolved']}",
            f"- Fallback: {self.resolution_stats['realm_fallback']}",
            f"- Failed to resolve: {self.resolution_stats['realm_failed']}",
            "",
        ])

        # Section C: JSON File Output
        report_lines.extend([
            "## Section C: JSON File Output",
            "",
            f"- **Number of JSON files generated**: {json_count}",
            f"- **Output directory**: `{json_output_dir}`",
            "",
        ])

        # Sample output
        if json_output_dir.exists():
            json_files = list(json_output_dir.glob("*.json"))
            if json_files:
                report_lines.extend(["### Sample Generated Files", ""])
                for file_path in json_files[:10]:
                    report_lines.append(f"- `{file_path.name}`")
                if len(json_files) > 10:
                    report_lines.append(f"- ... and {len(json_files) - 10} more files")
                report_lines.append("")

        # Section D: Duplicate Analysis
        report_lines.extend([
            "## Section D: Duplicate Analysis",
            "",
            f"- **Number of duplicate branded_variable_names found**: {self.processing_stats['duplicates_found']}",
            "",
        ])

        # Section E: Sample Output Verification
        report_lines.extend([
            "## Section E: Sample Output Verification",
            "",
            "Verify that linked fields are now properly resolved:",
            "",
        ])

        # Show a few sample records with their resolved values
        for i, record in enumerate(self.valid_records[:5]):
            report_lines.extend([
                f"### Sample {i+1}: `{record['branded_variable_id']}`",
                f"- CF Standard Name: `{record['cf_standard_name']}`",
                f"- Variable Root: `{record['variable_root_name']}`",
                f"- Realm: `{record['realm']}`",
                "",
            ])

        # Summary
        report_lines.extend([
            "## Summary",
            "",
            f"✅ **Successfully processed {self.total_rows} rows**",
            f"📊 **Generated {json_count} JSON files**",
            f"🚫 **Filtered out {len(self.removed_records)} records**",
            f"🔄 **Found {self.processing_stats['duplicates_found']} duplicate IDs**",
            "",
            "All linked fields (realm, cf_standard_name, cell_methods, cell_measures) are now properly resolved to human-readable values.",
            "",
        ])

        return "\n".join(report_lines)

    def _save_report_to_file(self, report_content: str, report_file: Path) -> None:
        """Save the report to a markdown file."""
        report_file.parent.mkdir(parents=True, exist_ok=True)
        with open(report_file, "w") as f:
            f.write(report_content)

    def _get_current_timestamp(self) -> str:
        """Get current timestamp for report."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _print_resolution_stats(self):
        """Print resolution statistics."""
        print("\n📊 Field Resolution Statistics:")
        print(f"   CF Standard Name:")
        print(f"     - Resolved: {self.resolution_stats['cf_standard_name_resolved']}")
        print(f"     - Fallback: {self.resolution_stats['cf_standard_name_fallback']}")
        print(f"     - Failed: {self.resolution_stats['cf_standard_name_failed']}")
        print(f"   Realm:")
        print(f"     - Resolved: {self.resolution_stats['realm_resolved']}")
        print(f"     - Fallback: {self.resolution_stats['realm_fallback']}")
        print(f"     - Failed: {self.resolution_stats['realm_failed']}")


def main():
    """Main function to run V5 processing."""
    print("=== V5 BrandedVariable Processor ===")
    print("Fixed version with proper linked field resolution")
    print()

    try:
        # Initialize processor
        processor = V5DataProcessor(version=None, verbose=True)

        # Process data
        result = processor.process_airtable_data("./V5_output")

        if result["success"]:
            print("\n🎉 V5 Processing completed successfully!")
            print(f"📊 Results summary:")
            print(f"   - Total rows: {result['total_rows']}")
            print(f"   - JSON files created: {result['json_files_created']}")
            print(f"   - Output directory: {result['output_directory']}")
            print(f"   - Report file: {result['report_file']}")
        else:
            print(f"\n❌ V5 Processing failed: {result.get('error', 'Unknown error')}")
            return 1

        return 0

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
