#!/usr/bin/env python3
"""
V4 Data Processor for generating BrandedVariable JSON files and comprehensive report.

This script processes Airtable data (v1.2.1b) and generates:
1. JSON files for valid BrandedVariable objects
2. Comprehensive report on status filtering, duplicates, and processing results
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


class V4DataProcessor:
    """Enhanced processor for V4 data processing with comprehensive reporting."""

    def __init__(self, version: str | None = None, verbose: bool = False):
        """Initialize the V4 processor."""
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

        if self.verbose:
            print(f"✅ Initialized V4 processor for version {version}")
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

    def process_airtable_data(self, output_dir: str = "./V4_output") -> Dict[str, Any]:
        """
        Process all Airtable data and generate JSON files and comprehensive report.

        Returns:
            Dictionary containing processing results and report data
        """
        print(f"=== V4 Data Processing Started ===")
        print(f"Version: {self.version}")
        print(f"Output directory: {output_dir}")
        print()

        try:
            # Step 1: Fetch all records
            print("Step 1: Fetching all records from Airtable...")
            records = self._fetch_all_records()
            self.total_rows = len(records)

            print(f"Total rows fetched: {self.total_rows}")

            # Step 2: Process records with status filtering
            print("\nStep 2: Processing records with status filtering...")
            valid_variables = self._process_records_with_filtering(records)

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
            report_file = Path(output_dir) / "V4_processing_report.md"
            self._save_report_to_file(report, report_file)

            print(f"\n✅ V4 processing completed successfully!")
            print(f"📄 Report saved to: {report_file}")
            print(f"📁 JSON files in: {json_output_dir}")

            return {
                "success": True,
                "total_rows": self.total_rows,
                "json_files_created": json_count,
                "output_directory": str(output_dir),
                "report_file": str(report_file),
                "processing_stats": self.processing_stats,
                "report_content": report,
            }

        except Exception as e:
            print(f"❌ Error during V4 processing: {e}")
            import traceback

            traceback.print_exc()
            return {"success": False, "error": str(e)}

    def _fetch_all_records(self) -> List[Dict[str, Any]]:
        """Fetch all records from Airtable."""
        main_table = self.api.table(self.base_id, self.table_id)

        # Get field mappings and create table connections (adapted from V3)
        field_mappings = self._get_linked_table_mappings()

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
                print(
                    f"Cached {len(linked_data_cache[field_name])} records from {field_name}"
                )

        # Handle CF Standards table discovery
        self._discover_cf_standards_table(linked_data_cache, field_mappings)

        # Fetch all records with enhanced data
        records = main_table.all()

        # Enhance records with cached linked data
        enhanced_records = []
        for record in records:
            enhanced_record = {
                "raw_record": record,
                "linked_data_cache": linked_data_cache,
                "field_mappings": field_mappings,
            }
            enhanced_records.append(enhanced_record)

        return enhanced_records

    def _process_records_with_filtering(
        self, records: List[Dict[str, Any]]
    ) -> List[BrandedVariable]:
        """Process records with comprehensive filtering and tracking."""
        valid_variables = []

        for i, record_data in enumerate(records, 1):
            record = record_data["raw_record"]
            linked_data_cache = record_data["linked_data_cache"]
            field_mappings = record_data["field_mappings"]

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

                    # Get additional context about why it might be rejected
                    rejection_context = self._analyze_rejection_context(fields)

                    self.removed_records.append(
                        {
                            "record_id": record_id,
                            "branded_variable_name": branded_variable_name,
                            "status": status,
                            "reason": "status_filtered",
                            "details": f"Status was '{status}'",
                            "context": rejection_context,
                        }
                    )
                    if self.verbose and i <= 10:  # Show first 10 for debugging
                        print(
                            f"❌ FILTERED record {i} ({branded_variable_name}): Status = {status}"
                        )
                    continue

                # Try to create BrandedVariable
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

                    # Get detailed validation context
                    validation_context = self._analyze_validation_failure(
                        fields, branded_var, validation_issues
                    )

                    self.removed_records.append(
                        {
                            "record_id": record_id,
                            "branded_variable_name": branded_variable_name,
                            "status": status,
                            "reason": "validation_failed",
                            "details": f"Validation issues: {', '.join(validation_issues)}",
                            "context": validation_context,
                        }
                    )
                    if self.verbose and i <= 10:  # Show first 10 for debugging
                        print(
                            f"❌ VALIDATION FAILED record {i} ({branded_variable_name}): {validation_issues}"
                        )
                    continue

                # Record is valid
                self.processing_stats["valid_variables"] += 1
                valid_variables.append(branded_var)

                # Track valid records for reporting
                self.valid_records.append(
                    {
                        "record_id": record_id,
                        "branded_variable_name": branded_variable_name,
                        "branded_variable_id": branded_var.id,
                        "cf_standard_name": branded_var.cf_standard_name,
                        "variable_root_name": branded_var.variable_root_name,
                        "branding_suffix": branded_var.branding_suffix_name,
                    }
                )

                # Progress update
                if self.verbose and i % 500 == 0:
                    print(
                        f"✅ Progress: {i}/{len(records)} processed, {len(valid_variables)} valid"
                    )

            except Exception as e:
                self.processing_stats["processing_errors"] += 1

                # Get error context
                error_context = self._analyze_processing_error(fields, str(e))

                self.removed_records.append(
                    {
                        "record_id": record_id,
                        "branded_variable_name": branded_variable_name,
                        "status": status,
                        "reason": "processing_error",
                        "details": f"Error: {str(e)}",
                        "context": error_context,
                    }
                )
                if self.verbose:
                    print(
                        f"❌ ERROR processing record {i} ({branded_variable_name}): {e}"
                    )
                continue

        print(
            f"Processing completed: {len(valid_variables)} valid variables from {len(records)} total records"
        )
        return valid_variables

    def _analyze_duplicates(self, variables: List[BrandedVariable]) -> None:
        """Analyze duplicates by branded_variable_name (id)."""
        id_to_vars = defaultdict(list)

        # Group by branded variable ID
        for var in variables:
            id_to_vars[var.id].append(var)

        # Find duplicates
        duplicates = {
            id_val: vars_list
            for id_val, vars_list in id_to_vars.items()
            if len(vars_list) > 1
        }

        if duplicates:
            self.processing_stats["duplicates_found"] = len(duplicates)

            for duplicate_id, duplicate_vars in duplicates.items():
                # Analyze what's different between duplicates
                differences = self._analyze_duplicate_differences(duplicate_vars)

                self.duplicate_analysis[duplicate_id] = {
                    "count": len(duplicate_vars),
                    "variables": [
                        {
                            "cf_standard_name": var.cf_standard_name,
                            "variable_root_name": var.variable_root_name,
                            "branding_suffix": var.branding_suffix_name,
                            "description": var.description[:100] + "..."
                            if len(var.description) > 100
                            else var.description,
                            "dimensions": var.dimensions,
                            "realm": var.realm,
                            "cell_methods": var.cell_methods,
                            "cell_measures": var.cell_measures,
                        }
                        for var in duplicate_vars
                    ],
                    "differences": differences,
                    "difference_category": self._categorize_differences(differences),
                }

        print(f"Duplicate analysis: {len(duplicates)} duplicate IDs found")

    def _analyze_duplicate_differences(
        self, duplicate_vars: List[BrandedVariable]
    ) -> Dict[str, Any]:
        """Analyze what fields differ between duplicate variables."""
        if len(duplicate_vars) < 2:
            return {}

        differences = {}

        # Check key fields for differences
        fields_to_check = [
            "cf_standard_name",
            "variable_root_name",
            "branding_suffix_name",
            "description",
            "dimensions",
            "cell_methods",
            "cell_measures",
            "realm",
            "cf_units",
            "temporal_label",
            "vertical_label",
            "horizontal_label",
            "area_label",
            "positive_direction",
        ]

        for field in fields_to_check:
            values = []
            for var in duplicate_vars:
                value = getattr(var, field, None)
                if isinstance(value, list):
                    value = str(sorted(value))  # Convert list to string for comparison
                values.append(value)

            unique_values = set(values)
            if len(unique_values) > 1:
                differences[field] = list(unique_values)

        return differences

    def _categorize_differences(self, differences: Dict[str, Any]) -> str:
        """Categorize the type of differences found between duplicates."""
        if not differences:
            return "identical"

        diff_fields = set(differences.keys())

        # Define categories based on what differs
        if diff_fields == {"description"}:
            return "description_only"
        elif diff_fields == {"dimensions"}:
            return "dimensions_only"
        elif diff_fields == {"cell_methods"}:
            return "cell_methods_only"
        elif diff_fields == {"cell_measures"}:
            return "cell_measures_only"
        elif diff_fields == {"cell_methods", "cell_measures"}:
            return "cell_processing"
        elif "dimensions" in diff_fields and len(diff_fields) == 1:
            return "spatial_structure"
        elif "cf_standard_name" in diff_fields:
            return "cf_standard_name"
        elif diff_fields.intersection({"realm", "cf_units"}):
            return "metadata_differences"
        elif len(diff_fields) == 1:
            return f"single_field_{list(diff_fields)[0]}"
        elif len(diff_fields) <= 3:
            return "minor_differences"
        else:
            return "major_differences"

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

                # Handle duplicate IDs by adding suffix
                if id_to_count[var.id] > 1:
                    filename = f"{var.id}_{id_to_count[var.id]}.json"
                    duplicate_count += 1
                else:
                    filename = f"{var.id}.json"

                file_path = output_dir / filename

                # Create ESGVoc-compatible JSON
                esgvoc_data = {"@context": "000_context.jsonld", **var.model_dump()}

                with open(file_path, "w") as f:
                    json.dump(esgvoc_data, f, indent=2)

                generated_count += 1

            except Exception as e:
                print(f"❌ Failed to generate JSON for {var.id}: {e}")
                continue

        if duplicate_count > 0:
            print(
                f"📄 Generated {generated_count} JSON files ({duplicate_count} had duplicate IDs with suffixes)"
            )
        else:
            print(f"📄 Generated {generated_count} JSON files")

        return generated_count

    def _generate_comprehensive_report(
        self, json_output_dir: Path, json_count: int
    ) -> str:
        """Generate comprehensive markdown report."""
        report_lines = []

        # Header
        report_lines.extend(
            [
                "# V4 Data Processing Report",
                f"",
                f"**Processing Date**: {self._get_current_timestamp()}",
                f"**Source Version**: {self.version} (representing v1.2.1b)",
                f"**Total Rows Processed**: {self.total_rows}",
                f"",
                "---",
                f"",
            ]
        )

        # Section A: Status Filtering Results
        report_lines.extend(
            [
                "## Section A: Status Filtering Results",
                f"",
                f"- **Total rows processed**: {self.total_rows}",
                f"- **Rows removed due to status**: {self.processing_stats['status_filtered']}",
                f"- **Rows removed due to validation failure**: {self.processing_stats['validation_failed']}",
                f"- **Rows removed due to processing errors**: {self.processing_stats['processing_errors']}",
                f"- **Valid rows retained**: {self.processing_stats['valid_variables']}",
                f"",
            ]
        )

        # Enhanced analysis of invalidate groups
        report_lines.extend(
            ["### Detailed Analysis of Invalidate Groups (672 Filtered Records)", ""]
        )

        # Categorize removed records by reason
        reason_counts = Counter(r["reason"] for r in self.removed_records)
        report_lines.extend(["#### Breakdown by Rejection Reason:", ""])
        for reason, count in reason_counts.most_common():
            reason_display = reason.replace("_", " ").title()
            report_lines.append(f"- **{reason_display}**: {count} records")
        report_lines.append("")

        # Detailed analysis for each category
        for reason_type in [
            "status_filtered",
            "validation_failed",
            "processing_errors",
        ]:
            filtered_records = [
                r for r in self.removed_records if r["reason"] == reason_type
            ]
            if not filtered_records:
                continue

            reason_display = reason_type.replace("_", " ").title()
            report_lines.extend(
                [
                    f"#### {reason_display} Analysis ({len(filtered_records)} records)",
                    "",
                ]
            )

            if reason_type == "status_filtered":
                # Analyze status filtering context
                status_counts = Counter(r["status"] for r in filtered_records)
                report_lines.extend(["**Status Distribution:**", ""])
                for status, count in status_counts.most_common():
                    report_lines.append(f"- **{status}**: {count} records")

                # Analyze rejection context patterns
                context_analysis = self._analyze_rejection_patterns(filtered_records)
                if context_analysis:
                    report_lines.extend(
                        ["", "**Common Patterns in Rejected Records:**", ""]
                    )
                    for pattern, count in context_analysis.items():
                        report_lines.append(f"- {pattern}: {count} records")

                report_lines.extend(
                    ["", "**Sample Rejected Records with Context:**", ""]
                )
                for i, record in enumerate(filtered_records[:3]):
                    context = record.get("context", {})
                    report_lines.extend(
                        [
                            f"**Record {i + 1}** (ID: `{record['record_id']}`):",
                            f"- Status: `{record['status']}`",
                            f"- Branded Variable Name: `{record['branded_variable_name']}`",
                            f"- Missing Required Fields: {context.get('missing_required_fields', [])}",
                            f"- Has Physical Parameter: {context.get('has_physical_parameter', False)}",
                            f"- Has CMIP6/CMIP7 Compound: {context.get('has_cmip6_compound', False) or context.get('has_cmip7_compound', False)}",
                            f"- Variable Status: `{context.get('variable_status', '')}`",
                            "",
                        ]
                    )

            elif reason_type == "validation_failed":
                # Analyze validation failure patterns
                validation_patterns = defaultdict(int)
                for record in filtered_records:
                    context = record.get("context", {})
                    issues = context.get("validation_issues", [])
                    for issue in issues:
                        validation_patterns[issue] += 1

                report_lines.extend(["**Validation Issue Distribution:**", ""])
                for issue, count in validation_patterns.items():
                    issue_display = (
                        issue.replace("missing_", "Missing ").replace("_", " ").title()
                    )
                    report_lines.append(f"- {issue_display}: {count} records")

                report_lines.extend(
                    ["", "**Sample Validation Failures with Context:**", ""]
                )
                for i, record in enumerate(filtered_records[:3]):
                    context = record.get("context", {})
                    report_lines.extend(
                        [
                            f"**Record {i + 1}** (ID: `{record['record_id']}`):",
                            f"- Branded Variable Name: `{record['branded_variable_name']}`",
                            f"- Validation Issues: {context.get('validation_issues', [])}",
                            f"- Linked Field Issues: {context.get('linked_field_issues', [])}",
                            f"- Has Physical Parameter: {context.get('has_physical_parameter', False)}",
                            f"- Physical Parameter Count: {context.get('physical_parameter_count', 0)}",
                            "",
                        ]
                    )

            elif reason_type == "processing_errors":
                # Analyze processing error patterns
                error_types = Counter(
                    r.get("context", {}).get("error_type", "unknown")
                    for r in filtered_records
                )
                report_lines.extend(["**Error Type Distribution:**", ""])
                for error_type, count in error_types.most_common():
                    report_lines.append(
                        f"- {error_type.replace('_', ' ').title()}: {count} records"
                    )

                if filtered_records:
                    report_lines.extend(
                        ["", "**Sample Processing Errors with Context:**", ""]
                    )
                    for i, record in enumerate(filtered_records[:3]):
                        context = record.get("context", {})
                        report_lines.extend(
                            [
                                f"**Record {i + 1}** (ID: `{record['record_id']}`):",
                                f"- Branded Variable Name: `{record['branded_variable_name']}`",
                                f"- Error Type: {context.get('error_type', 'unknown')}",
                                f"- Error Message: {context.get('error_message', '')}",
                                f"- Has Basic Fields: {context.get('has_basic_fields', {})}",
                                "",
                            ]
                        )

            report_lines.append("")

        # Section B: JSON File Output
        report_lines.extend(
            [
                "## Section B: JSON File Output",
                f"",
                f"- **Number of JSON files generated**: {json_count}",
                f"- **Output directory**: `{json_output_dir}`",
                f"",
            ]
        )

        # Sample filenames
        if json_output_dir.exists():
            json_files = list(json_output_dir.glob("*.json"))
            if json_files:
                report_lines.extend(["### Sample Generated Files", ""])
                for i, file_path in enumerate(json_files[:10]):
                    report_lines.append(f"- `{file_path.name}`")

                if len(json_files) > 10:
                    report_lines.append(f"- ... and {len(json_files) - 10} more files")
                report_lines.append("")

        # Section C: Duplicate Analysis
        report_lines.extend(
            [
                "## Section C: Duplicate Analysis",
                f"",
                f"- **Number of duplicate branded_variable_names found**: {self.processing_stats['duplicates_found']}",
                f"",
            ]
        )

        if self.duplicate_analysis:
            # Categorize all duplicates
            category_counts = defaultdict(list)
            for duplicate_id, duplicate_info in self.duplicate_analysis.items():
                category = duplicate_info["difference_category"]
                category_counts[category].append((duplicate_id, duplicate_info))

            report_lines.extend(
                [
                    "### Why Duplicates Exist?",
                    f"",
                    "Duplicates occur when multiple records generate the same `branded_variable_name` (ID). ",
                    "This can happen due to:",
                    "- Different records with same variable root and branding suffix",
                    "- Data inconsistencies in source records",
                    "- Different CF standard names mapping to same variable structure",
                    "- Variations in processing metadata (cell_methods, cell_measures)",
                    "- Different coordinate systems for the same physical variable",
                    f"",
                ]
            )

            # Add comprehensive breakdown by category
            report_lines.extend(
                [
                    "### Comprehensive Duplicate Analysis by Category",
                    f"",
                    f"All {len(self.duplicate_analysis)} duplicate groups have been analyzed and categorized:",
                    f"",
                ]
            )

            for category, duplicates_in_category in sorted(category_counts.items()):
                category_description = self._get_category_description(category)
                report_lines.extend(
                    [
                        f"#### {category_description} ({len(duplicates_in_category)} groups)",
                        f"",
                    ]
                )

                # Show representative examples for each category
                if category == "identical":
                    report_lines.extend(
                        [
                            "These are true duplicates with no differences between records.",
                            "**Examples:**",
                            "",
                        ]
                    )
                    for i, (dup_id, dup_info) in enumerate(duplicates_in_category[:5]):
                        report_lines.append(
                            f"- `{dup_id}` ({dup_info['count']} identical records)"
                        )
                    if len(duplicates_in_category) > 5:
                        report_lines.append(
                            f"- ... and {len(duplicates_in_category) - 5} more identical groups"
                        )
                    report_lines.append("")

                elif category == "description_only":
                    report_lines.extend(
                        [
                            "These duplicates differ only in their description text (usually minor formatting/capitalization).",
                            "**Examples with description differences:**",
                            "",
                        ]
                    )
                    for i, (dup_id, dup_info) in enumerate(duplicates_in_category[:3]):
                        report_lines.extend(
                            [f"**{dup_id}**:", f"- Count: {dup_info['count']} records"]
                        )
                        if dup_info["differences"].get("description"):
                            descriptions = dup_info["differences"]["description"]
                            for j, desc in enumerate(descriptions[:2]):
                                short_desc = (
                                    desc[:80] + "..." if len(desc) > 80 else desc
                                )
                                report_lines.append(
                                    f'  - Description {j + 1}: "{short_desc}"'
                                )
                        report_lines.append("")
                    if len(duplicates_in_category) > 3:
                        report_lines.append(
                            f"... and {len(duplicates_in_category) - 3} more in this category"
                        )
                    report_lines.append("")

                elif category == "dimensions_only":
                    report_lines.extend(
                        [
                            "These duplicates differ in their spatial dimensions (different coordinate systems).",
                            "**Examples with dimension differences:**",
                            "",
                        ]
                    )
                    for i, (dup_id, dup_info) in enumerate(duplicates_in_category[:3]):
                        report_lines.extend(
                            [f"**{dup_id}**:", f"- Count: {dup_info['count']} records"]
                        )
                        if dup_info["differences"].get("dimensions"):
                            dims = dup_info["differences"]["dimensions"]
                            for j, dim in enumerate(dims[:2]):
                                report_lines.append(f"  - Dimensions {j + 1}: {dim}")
                        report_lines.append("")
                    if len(duplicates_in_category) > 3:
                        report_lines.append(
                            f"... and {len(duplicates_in_category) - 3} more in this category"
                        )
                    report_lines.append("")

                elif category == "cell_processing":
                    report_lines.extend(
                        [
                            "These duplicates differ in cell processing metadata (cell_methods and/or cell_measures).",
                            "**Examples:**",
                            "",
                        ]
                    )
                    for i, (dup_id, dup_info) in enumerate(duplicates_in_category[:3]):
                        report_lines.extend(
                            [f"**{dup_id}**:", f"- Count: {dup_info['count']} records"]
                        )
                        if dup_info["differences"].get("cell_methods"):
                            methods = dup_info["differences"]["cell_methods"]
                            report_lines.append(f"  - Cell Methods: {methods}")
                        if dup_info["differences"].get("cell_measures"):
                            measures = dup_info["differences"]["cell_measures"]
                            report_lines.append(f"  - Cell Measures: {measures}")
                        report_lines.append("")
                    if len(duplicates_in_category) > 3:
                        report_lines.append(
                            f"... and {len(duplicates_in_category) - 3} more in this category"
                        )
                    report_lines.append("")

                else:
                    # For other categories, show basic info
                    report_lines.extend([f"**Examples from this category:**", ""])
                    for i, (dup_id, dup_info) in enumerate(duplicates_in_category[:3]):
                        diff_fields = (
                            list(dup_info["differences"].keys())
                            if dup_info["differences"]
                            else []
                        )
                        report_lines.append(
                            f"- `{dup_id}` ({dup_info['count']} records) - differs in: {', '.join(diff_fields)}"
                        )
                    if len(duplicates_in_category) > 3:
                        report_lines.append(
                            f"- ... and {len(duplicates_in_category) - 3} more in this category"
                        )
                    report_lines.append("")

            # Detailed examples section
            report_lines.extend(
                ["### Detailed Examples of Different Duplicate Types", ""]
            )

            # Show detailed examples from each major category
            detailed_categories = [
                "identical",
                "description_only",
                "dimensions_only",
                "cell_processing",
            ]
            example_count = 0

            for category in detailed_categories:
                if category in category_counts and example_count < 6:
                    duplicates_in_category = category_counts[category]
                    for dup_id, dup_info in duplicates_in_category[
                        :2
                    ]:  # Show up to 2 per category
                        example_count += 1

                        report_lines.extend(
                            [
                                f"#### Example {example_count}: `{dup_id}` ({self._get_category_description(category)})",
                                f"",
                                f"**Count**: {dup_info['count']} records with same ID",
                                f"",
                            ]
                        )

                        if dup_info["differences"]:
                            report_lines.extend(
                                ["**Differences found in these fields**:", ""]
                            )
                            for field, values in dup_info["differences"].items():
                                if len(str(values)) > 200:
                                    report_lines.append(
                                        f"- **{field}**: [Values too long to display - {len(values)} different values]"
                                    )
                                else:
                                    report_lines.append(f"- **{field}**: {values}")
                            report_lines.append("")
                        else:
                            report_lines.extend(
                                ["**No differences found** - records are identical", ""]
                            )

                        report_lines.extend(["**Side-by-side Comparison**:", ""])

                        for i, var_info in enumerate(
                            dup_info["variables"][:2]
                        ):  # Show first 2
                            report_lines.extend(
                                [
                                    f"**Record {i + 1}**:",
                                    f"- CF Standard Name: `{var_info['cf_standard_name']}`",
                                    f"- Variable Root: `{var_info['variable_root_name']}`",
                                    f"- Branding Suffix: `{var_info['branding_suffix']}`",
                                    f"- Description: `{var_info['description']}`",
                                    f"- Dimensions: `{var_info['dimensions']}`",
                                    f"- Realm: `{var_info['realm']}`",
                                    f"- Cell Methods: `{var_info['cell_methods']}`",
                                    f"- Cell Measures: `{var_info['cell_measures']}`",
                                    "",
                                ]
                            )

                        report_lines.extend(["---", ""])

                        if example_count >= 6:
                            break
        else:
            report_lines.extend(
                ["No duplicates found - all branded_variable_names are unique.", ""]
            )

        # Summary
        report_lines.extend(
            [
                "## Summary",
                f"",
                f"✅ **Successfully processed {self.total_rows} rows**",
                f"📊 **Generated {json_count} JSON files**",
                f"🚫 **Filtered out {len(self.removed_records)} records**",
                f"🔄 **Found {self.processing_stats['duplicates_found']} duplicate IDs**",
                f"",
                "Processing completed successfully! All files are ready for use in the Variable Registry.",
                "",
            ]
        )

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

    def _get_category_description(self, category: str) -> str:
        """Get human-readable description for duplicate category."""
        descriptions = {
            "identical": "Identical Records",
            "description_only": "Description Differences Only",
            "dimensions_only": "Spatial Dimension Differences",
            "cell_methods_only": "Cell Methods Differences",
            "cell_measures_only": "Cell Measures Differences",
            "cell_processing": "Cell Processing Metadata Differences",
            "spatial_structure": "Spatial Structure Differences",
            "cf_standard_name": "CF Standard Name Differences",
            "metadata_differences": "General Metadata Differences",
            "minor_differences": "Minor Field Differences",
            "major_differences": "Major Field Differences",
        }

        if category.startswith("single_field_"):
            field_name = category.replace("single_field_", "")
            return f"{field_name.title()} Field Differences"

        return descriptions.get(category, category.title())

    def _analyze_rejection_context(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze context for why a record was rejected."""
        context = {
            "has_physical_parameter": bool(fields.get("Physical Parameter")),
            "has_cmip6_compound": bool(fields.get("CMIP6 Compound Name")),
            "has_cmip7_compound": bool(fields.get("CMIP7 Compound Name")),
            "has_description": bool(fields.get("Description")),
            "has_dimensions": bool(fields.get("Dimensions")),
            "has_branded_name": bool(fields.get("Branded Variable Name")),
            "variable_status": fields.get("Variable Status", ""),
            "opportunity_status": fields.get("Opportunity Status", []),
            "cmip7_groups": fields.get("CMIP7 Variable Groups", []),
            "missing_required_fields": [],
        }

        # Check for missing critical fields
        if not context["has_physical_parameter"]:
            context["missing_required_fields"].append("Physical Parameter")
        if not context["has_cmip6_compound"] and not context["has_cmip7_compound"]:
            context["missing_required_fields"].append("CMIP6/CMIP7 Compound Name")
        if not context["has_branded_name"]:
            context["missing_required_fields"].append("Branded Variable Name")
        if not context["has_dimensions"]:
            context["missing_required_fields"].append("Dimensions")

        return context

    def _analyze_rejection_patterns(
        self, filtered_records: List[Dict[str, Any]]
    ) -> Dict[str, int]:
        """Analyze patterns in rejected records."""
        patterns = defaultdict(int)

        for record in filtered_records:
            context = record.get("context", {})
            missing_fields = context.get("missing_required_fields", [])

            if missing_fields:
                if len(missing_fields) == 1:
                    patterns[f"Missing only {missing_fields[0]}"] += 1
                elif len(missing_fields) > 1:
                    patterns[f"Missing {len(missing_fields)} required fields"] += 1

            # Check specific patterns
            if not context.get("has_physical_parameter", True):
                patterns["No Physical Parameter"] += 1
            if not context.get("has_cmip6_compound", True) and not context.get(
                "has_cmip7_compound", True
            ):
                patterns["No CMIP Compound Name"] += 1
            if not context.get("has_branded_name", True):
                patterns["No Branded Variable Name"] += 1
            if not context.get("has_dimensions", True):
                patterns["No Dimensions"] += 1

            # Variable status patterns
            var_status = context.get("variable_status", "")
            if var_status:
                patterns[f"Variable Status: {var_status}"] += 1

        return dict(patterns)

    def _analyze_validation_failure(
        self, fields: Dict[str, Any], branded_var, validation_issues: List[str]
    ) -> Dict[str, Any]:
        """Analyze context for validation failures."""
        context = {
            "validation_issues": validation_issues,
            "raw_cf_standard_name": branded_var.cf_standard_name,
            "raw_variable_root": branded_var.variable_root_name,
            "raw_branding_suffix": branded_var.branding_suffix_name,
            "has_physical_parameter": bool(fields.get("Physical Parameter")),
            "physical_parameter_count": len(fields.get("Physical Parameter", []))
            if isinstance(fields.get("Physical Parameter"), list)
            else (1 if fields.get("Physical Parameter") else 0),
            "cmip6_compound": fields.get("CMIP6 Compound Name", ""),
            "cmip7_compound": fields.get("CMIP7 Compound Name", ""),
            "branded_variable_name": fields.get("Branded Variable Name", ""),
            "linked_field_issues": [],
        }

        # Analyze specific validation issues
        if "missing_cf_standard_name" in validation_issues:
            if not context["has_physical_parameter"]:
                context["linked_field_issues"].append("No Physical Parameter linked")
            elif context["physical_parameter_count"] == 0:
                context["linked_field_issues"].append(
                    "Physical Parameter field is empty list"
                )
            else:
                context["linked_field_issues"].append(
                    "Physical Parameter exists but CF Standard Name resolution failed"
                )

        if "missing_variable_root_name" in validation_issues:
            if not context["cmip6_compound"] and not context["cmip7_compound"]:
                context["linked_field_issues"].append(
                    "No CMIP6 or CMIP7 Compound Name to derive variable root"
                )
            else:
                context["linked_field_issues"].append(
                    "CMIP compound name exists but variable root extraction failed"
                )

        if "missing_branding_suffix_name" in validation_issues:
            if not context["branded_variable_name"]:
                context["linked_field_issues"].append(
                    "No Branded Variable Name to derive branding suffix"
                )
            else:
                context["linked_field_issues"].append(
                    "Branded Variable Name exists but suffix extraction failed"
                )

        return context

    def _analyze_processing_error(
        self, fields: Dict[str, Any], error_msg: str
    ) -> Dict[str, Any]:
        """Analyze context for processing errors."""
        context = {
            "error_message": error_msg,
            "error_type": "unknown",
            "has_basic_fields": {
                "Physical Parameter": bool(fields.get("Physical Parameter")),
                "CMIP6 Compound Name": bool(fields.get("CMIP6 Compound Name")),
                "Branded Variable Name": bool(fields.get("Branded Variable Name")),
                "Dimensions": bool(fields.get("Dimensions")),
                "Description": bool(fields.get("Description")),
            },
            "linked_field_types": {},
        }

        # Classify error type
        if "KeyError" in error_msg:
            context["error_type"] = "missing_key"
        elif "AttributeError" in error_msg:
            context["error_type"] = "attribute_error"
        elif "TypeError" in error_msg:
            context["error_type"] = "type_error"
        elif "IndexError" in error_msg:
            context["error_type"] = "index_error"

        # Analyze linked field types
        for field_name in [
            "Physical Parameter",
            "Cell Methods",
            "Cell Measures",
            "Spatial Shape",
        ]:
            field_value = fields.get(field_name)
            if field_value is not None:
                context["linked_field_types"][field_name] = str(
                    type(field_value).__name__
                )
                if isinstance(field_value, list):
                    context["linked_field_types"][f"{field_name}_length"] = len(
                        field_value
                    )

        return context

    # Helper methods adapted from V3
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
        """Discover and cache CF Standards table."""
        if "Physical Parameter" not in linked_data_cache:
            return

        if linked_data_cache["Physical Parameter"]:
            sample_record = next(iter(linked_data_cache["Physical Parameter"].values()))
            sample_fields = sample_record.get("fields", {})
            cf_field = sample_fields.get("CF Standard Name")

            if isinstance(cf_field, list):
                sample_cf_record_id = cf_field[0]

                for field, table_id in field_mappings.items():
                    try:
                        test_table = self.api.table(self.base_id, table_id)
                        test_record = test_table.get(sample_cf_record_id)
                        if test_record:
                            linked_data_cache["CF Standards"] = {
                                record["id"]: record for record in test_table.all()
                            }
                            break
                    except:
                        continue

    def _create_branded_variable_from_airtable_cached(
        self,
        api_row: Dict[str, Any],
        linked_data_cache: Dict[str, Dict],
        field_mappings: Dict[str, str],
    ) -> BrandedVariable:
        """Create BrandedVariable from Airtable record using cached data."""
        fields = api_row.get("fields", {})

        # Resolve linked fields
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
        """Resolve linked fields from Airtable record using cached data."""
        fields = api_row.get("fields", {})

        cf_standard_name = ""
        units = ""
        realm = ""
        cell_methods = ""
        cell_measures = ""

        # Resolve Physical Parameter -> CF Standard Name
        physical_param = fields.get("Physical Parameter", [])
        if physical_param and isinstance(physical_param, list):
            record_id = physical_param[0]
            if (
                "Physical Parameter" in linked_data_cache
                and record_id in linked_data_cache["Physical Parameter"]
            ):
                param_record = linked_data_cache["Physical Parameter"][record_id]
                param_fields = param_record.get("fields", {})

                # Get CF standard name
                cf_field = param_fields.get("CF Standard Name", "")
                if isinstance(cf_field, list) and cf_field:
                    cf_record_id = cf_field[0]
                    if (
                        "CF Standards" in linked_data_cache
                        and cf_record_id in linked_data_cache["CF Standards"]
                    ):
                        cf_record = linked_data_cache["CF Standards"][cf_record_id]
                        cf_fields = cf_record.get("fields", {})
                        cf_standard_name = cf_fields.get(
                            "Name", cf_fields.get("CF Standard Name", str(cf_record_id))
                        )
                    else:
                        cf_standard_name = str(cf_record_id)
                else:
                    cf_standard_name = str(cf_field) if cf_field else ""

                # Get units
                units = param_fields.get("Units", "")

        # Resolve realm
        realm_field = fields.get("Modelling Realm - Primary", [])
        if realm_field and isinstance(realm_field, list):
            realm = realm_field[0].lower() if realm_field[0] else ""

        # Resolve cell methods and measures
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
                # Try common field names for the human-readable value
                cell_methods = (
                    cell_methods_fields.get("Name")
                    or cell_methods_fields.get("Cell Methods")
                    or cell_methods_fields.get("Description")
                    or cell_methods_fields.get("Value")
                    or ""
                )
            else:
                cell_methods = ""
        else:
            cell_methods = ""

        cell_measures_field = fields.get("Cell Measures", [])
        if cell_measures_field and isinstance(cell_measures_field, list):
            cell_measures_id = cell_measures_field[0] if cell_measures_field else ""
            if (
                cell_measures_id
                and "Cell Measures" in linked_data_cache
                and cell_measures_id in linked_data_cache["Cell Measures"]
            ):
                cell_measures_record = linked_data_cache["Cell Measures"][
                    cell_measures_id
                ]
                cell_measures_fields = cell_measures_record.get("fields", {})
                # Try common field names for the human-readable value
                cell_measures = (
                    cell_measures_fields.get("Name")
                    or cell_measures_fields.get("Cell Measures")
                    or cell_measures_fields.get("Description")
                    or cell_measures_fields.get("Value")
                    or ""
                )
            else:
                cell_measures = ""
        else:
            cell_measures = ""

        return cf_standard_name, units, realm, cell_methods, cell_measures


def main():
    """Main function to run V4 processing."""
    print("=== V4 BrandedVariable Processor ===")
    print("Processing v1.2.1b data to generate JSON files and comprehensive report")
    print()

    try:
        # Initialize processor
        processor = V4DataProcessor(version=None, verbose=True)

        # Process data
        result = processor.process_airtable_data("./V4_output")

        if result["success"]:
            print("\n🎉 V4 Processing completed successfully!")
            print(f"📊 Results summary:")
            print(f"   - Total rows: {result['total_rows']}")
            print(f"   - JSON files created: {result['json_files_created']}")
            print(f"   - Output directory: {result['output_directory']}")
            print(f"   - Report file: {result['report_file']}")
        else:
            print(f"\n❌ V4 Processing failed: {result.get('error', 'Unknown error')}")
            return 1

        return 0

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

