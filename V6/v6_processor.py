#!/usr/bin/env python3
"""
V6 Data Processor - Variable Data Descriptor Generator.

This processor creates Variable data descriptors for each distinct
variable_root_name by extracting information from:
- Physical Parameter table (Title -> long_name)
- CF Standard Name table (Name -> standard_name, Description -> description, Canonical Units -> units)

Output format:
{
    "@context": "000_context.jsonld",
    "id": "acabf",
    "type": "variable",
    "description": "Surface Mass Balance Flux",
    "drs_name": "acabf",
    "long_name": null,
    "standard_name": "land_ice_surface_specific_mass_balance_flux",
    "units": "kg m-2 s-1"
}
"""

import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
from dotenv import load_dotenv
from pyairtable import Api
from collections import defaultdict

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from models import Variable

# Load environment variables
load_dotenv()


class V6DataProcessor:
    """
    V6 processor for generating Variable data descriptors.

    For each distinct variable_root_name, this processor:
    1. Extracts Physical Parameter information
    2. Follows the link to CF Standard Name table
    3. Creates a Variable JSON file with the combined metadata
    """

    def __init__(self, version: str | None = None, verbose: bool = False):
        """Initialize the V6 processor."""
        self.version = version
        self.verbose = verbose

        # Initialize API
        self.api = Api(os.getenv("AIRTABLE_API_KEY"))

        # Get base and table IDs
        self.base_id, self.table_id = self._get_base_and_table_id_from_version()

        # Initialize tracking
        self.total_rows = 0
        self.unique_variables = {}  # variable_root_name -> Variable
        self.processing_stats = {
            "total_processed": 0,
            "status_filtered": 0,
            "missing_physical_param": 0,
            "missing_cf_standard": 0,
            "unique_variables": 0,
            "duplicates_merged": 0,
        }

        if self.verbose:
            print(f"Initialized V6 processor for version {version}")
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

    def process_airtable_data(self, output_dir: str = "./V6_output") -> Dict[str, Any]:
        """
        Process all Airtable data and generate Variable JSON files.

        Returns:
            Dictionary containing processing results and report data
        """
        print(f"=== V6 Variable Data Descriptor Processing Started ===")
        print(f"Version: {self.version}")
        print(f"Output directory: {output_dir}")
        print()

        try:
            # Step 1: Fetch all records and linked data
            print("Step 1: Fetching all records from Airtable...")
            records, linked_data_cache, field_mappings = self._fetch_all_records()
            self.total_rows = len(records)

            print(f"Total rows fetched: {self.total_rows}")
            print(f"Linked tables cached: {list(linked_data_cache.keys())}")

            # Step 2: Process records to extract unique variables
            print("\nStep 2: Processing records to extract unique variables...")
            self._process_records_for_variables(records, linked_data_cache, field_mappings)

            # Step 3: Generate JSON files
            print("\nStep 3: Generating Variable JSON files...")
            json_output_dir = Path(output_dir) / "variable_json"
            json_count = self._generate_json_files(json_output_dir)

            # Step 4: Generate report
            print("\nStep 4: Generating processing report...")
            report = self._generate_report(json_output_dir, json_count)

            # Step 5: Save report
            report_file = Path(output_dir) / "V6_processing_report.md"
            self._save_report_to_file(report, report_file)

            print(f"\n V6 processing completed successfully!")
            print(f"Report saved to: {report_file}")
            print(f"JSON files in: {json_output_dir}")

            return {
                "success": True,
                "total_rows": self.total_rows,
                "unique_variables": len(self.unique_variables),
                "json_files_created": json_count,
                "output_directory": str(output_dir),
                "report_file": str(report_file),
                "processing_stats": self.processing_stats,
            }

        except Exception as e:
            print(f"Error during V6 processing: {e}")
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

        # Discover and cache CF Standards table
        self._discover_cf_standards_table(linked_data_cache, field_mappings)

        # Fetch all records
        records = main_table.all()

        return records, linked_data_cache, field_mappings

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
        not from the main table directly.
        """
        if "Physical Parameter" not in linked_data_cache:
            return

        # Try to discover via schema
        try:
            phys_param_table_id = None
            for field_name, table_id in field_mappings.items():
                if field_name == "Physical Parameter":
                    phys_param_table_id = table_id
                    break

            if phys_param_table_id:
                base = self.api.base(self.base_id)
                schema = base.schema()

                for table in schema.tables:
                    if table.id == phys_param_table_id:
                        for field in table.fields:
                            if field.name == "CF Standard Name" and field.type == "multipleRecordLinks":
                                cf_standards_table_id = getattr(field.options, "linked_table_id", None)
                                if cf_standards_table_id:
                                    cf_table = self.api.table(self.base_id, cf_standards_table_id)
                                    linked_data_cache["CF Standards"] = {
                                        record["id"]: record for record in cf_table.all()
                                    }
                                    if self.verbose:
                                        print(f"  Discovered CF Standards table ({len(linked_data_cache['CF Standards'])} records)")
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
                                print(f"  Discovered CF Standards table via '{field}'")
                            break
                    except:
                        continue

    def _process_records_for_variables(
        self,
        records: List[Dict[str, Any]],
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str]
    ) -> None:
        """Process records to extract unique variable_root_names with their metadata."""

        for i, record in enumerate(records, 1):
            self.processing_stats["total_processed"] += 1

            fields = record.get("fields", {})
            status = fields.get("Status", "")

            # Skip rejected/removed records
            if status and status.lower() in ["rejected", "reject", "removed"]:
                self.processing_stats["status_filtered"] += 1
                continue

            # Extract variable_root_name from Branded Variable Name
            branded_name = fields.get("Branded Variable Name", "")
            if not branded_name or "_" not in branded_name:
                continue

            variable_root_name = branded_name.split("_", 1)[0]
            variable_root_name_lower = variable_root_name.lower()

            # Skip if we already have this variable (check by lowercase)
            if variable_root_name_lower in self.unique_variables:
                self.processing_stats["duplicates_merged"] += 1
                continue

            # Get Physical Parameter data
            physical_param_ids = fields.get("Physical Parameter", [])
            if not physical_param_ids:
                self.processing_stats["missing_physical_param"] += 1
                continue

            physical_param_id = physical_param_ids[0]
            if physical_param_id not in linked_data_cache.get("Physical Parameter", {}):
                self.processing_stats["missing_physical_param"] += 1
                continue

            param_record = linked_data_cache["Physical Parameter"][physical_param_id]
            param_fields = param_record.get("fields", {})

            # Get Physical Parameter Title -> long_name
            physical_param_title = param_fields.get("Title", "")

            # Get CF Standard Name data
            cf_standard_name_ids = param_fields.get("CF Standard Name", [])
            if not cf_standard_name_ids or not isinstance(cf_standard_name_ids, list):
                self.processing_stats["missing_cf_standard"] += 1
                continue

            cf_standard_name_id = cf_standard_name_ids[0]
            if cf_standard_name_id not in linked_data_cache.get("CF Standards", {}):
                self.processing_stats["missing_cf_standard"] += 1
                continue

            cf_record = linked_data_cache["CF Standards"][cf_standard_name_id]
            cf_fields = cf_record.get("fields", {})

            # Extract CF Standard Name fields
            cf_standard_name = (
                cf_fields.get("Name")
                or cf_fields.get("CF Standard Name")
                or cf_fields.get("Standard Name")
                or ""
            )

            cf_description = (
                cf_fields.get("Description")
                or cf_fields.get("description")
                or ""
            )

            cf_units = (
                cf_fields.get("Canonical Units")
                or cf_fields.get("Units")
                or cf_fields.get("units")
                or ""
            )

            # Create Variable data descriptor
            variable = Variable.from_physical_parameter(
                variable_root_name=variable_root_name,
                physical_param_title=physical_param_title if physical_param_title else None,
                cf_standard_name=cf_standard_name,
                cf_description=cf_description,
                cf_units=cf_units,
            )

            self.unique_variables[variable_root_name_lower] = variable
            self.processing_stats["unique_variables"] += 1

            if self.verbose and i % 500 == 0:
                print(f"  Progress: {i}/{len(records)} processed, {len(self.unique_variables)} unique variables")

        print(f"Processing completed: {len(self.unique_variables)} unique variables from {len(records)} total records")

    def _generate_json_files(self, output_dir: Path) -> int:
        """Generate individual JSON files for each Variable."""
        output_dir.mkdir(parents=True, exist_ok=True)

        generated_count = 0

        for variable_id, variable in sorted(self.unique_variables.items()):
            try:
                # Use lowercase id for filename
                filename = f"{variable.id}.json"
                file_path = output_dir / filename

                # Create ESGVoc format with @context
                esgvoc_data = {
                    "@context": "000_context.jsonld",
                    **variable.model_dump()
                }

                with open(file_path, "w") as f:
                    json.dump(esgvoc_data, f, indent=4)

                generated_count += 1

            except Exception as e:
                print(f"Failed to generate JSON for {variable.id}: {e}")
                continue

        print(f"Generated {generated_count} Variable JSON files")
        return generated_count

    def _generate_report(self, json_output_dir: Path, json_count: int) -> str:
        """Generate markdown processing report."""
        report_lines = []

        report_lines.extend([
            "# V6 Variable Data Descriptor Processing Report",
            "",
            f"**Processing Date**: {self._get_current_timestamp()}",
            f"**Source Version**: {self.version}",
            f"**Total Rows Processed**: {self.total_rows}",
            "",
            "## Overview",
            "",
            "V6 creates Variable data descriptors for each distinct variable_root_name.",
            "Each Variable contains metadata from:",
            "- **Physical Parameter table**: Title -> long_name",
            "- **CF Standard Name table**: Name -> standard_name, Description -> description, Canonical Units -> units",
            "",
            "---",
            "",
        ])

        # Processing Statistics
        report_lines.extend([
            "## Processing Statistics",
            "",
            f"- **Total rows processed**: {self.processing_stats['total_processed']}",
            f"- **Records filtered by status**: {self.processing_stats['status_filtered']}",
            f"- **Records missing Physical Parameter**: {self.processing_stats['missing_physical_param']}",
            f"- **Records missing CF Standard Name**: {self.processing_stats['missing_cf_standard']}",
            f"- **Duplicate records merged**: {self.processing_stats['duplicates_merged']}",
            f"- **Unique variables extracted**: {self.processing_stats['unique_variables']}",
            "",
        ])

        # Output Files
        report_lines.extend([
            "## Output Files",
            "",
            f"- **Number of JSON files generated**: {json_count}",
            f"- **Output directory**: `{json_output_dir}`",
            "",
        ])

        # Sample Variables
        if self.unique_variables:
            report_lines.extend(["### Sample Variables", ""])
            for i, (name, var) in enumerate(sorted(self.unique_variables.items())[:10]):
                report_lines.extend([
                    f"#### {i+1}. `{name}`",
                    f"- **standard_name**: `{var.standard_name}`",
                    f"- **long_name**: `{var.long_name}`",
                    f"- **units**: `{var.units}`",
                    f"- **description**: {var.description[:100]}..." if len(var.description) > 100 else f"- **description**: {var.description}",
                    "",
                ])
            if len(self.unique_variables) > 10:
                report_lines.append(f"... and {len(self.unique_variables) - 10} more variables")
                report_lines.append("")

        # Summary
        report_lines.extend([
            "## Summary",
            "",
            f"Successfully processed {self.total_rows} rows",
            f"Generated {json_count} Variable JSON files",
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


def main():
    """Main function to run V6 processing."""
    print("=== V6 Variable Data Descriptor Processor ===")
    print("Generates Variable JSON files from Physical Parameter data")
    print()

    try:
        # Initialize processor
        processor = V6DataProcessor(version=None, verbose=True)

        # Process data
        result = processor.process_airtable_data("./V6_output")

        if result["success"]:
            print("\nV6 Processing completed successfully!")
            print(f"Results summary:")
            print(f"   - Total rows: {result['total_rows']}")
            print(f"   - Unique variables: {result['unique_variables']}")
            print(f"   - JSON files created: {result['json_files_created']}")
            print(f"   - Output directory: {result['output_directory']}")
            print(f"   - Report file: {result['report_file']}")
        else:
            print(f"\nV6 Processing failed: {result.get('error', 'Unknown error')}")
            return 1

        return 0

    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
