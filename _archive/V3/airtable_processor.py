"""
Enhanced Airtable to Variable Registry processor for V3.

This module provides configurable processing with CLI support,
building on the V2 implementation but with flexible version handling
and organized processing methods.
"""

import json
import os
from typing import Any, Dict, List, Optional
from pathlib import Path
from dotenv import load_dotenv
from pyairtable import Api

from models import BrandedVariable, BrandedVariableCollection
from methods import ProcessingMethod, MethodExecutor
from debug_analysis import DebugAnalyzer

# Load environment variables
load_dotenv()


class AirtableProcessor:
    """
    Enhanced processor for Airtable to Variable Registry conversion.
    
    Supports configurable versions and processing methods through CLI.
    """
    
    def __init__(self, version: str = "1.2.1", verbose: bool = False, enable_debug: bool = True):
        """
        Initialize the processor.
        
        Args:
            version: Airtable version to use
            verbose: Enable verbose output
            enable_debug: Enable debug analysis (default True)
        """
        self.version = version
        self.verbose = verbose
        self.debug_mode = False
        self.enable_debug = enable_debug
        
        # Initialize API
        self.api = Api(os.getenv("AIRTABLE_API_KEY"))
        
        # Initialize method executor
        self.method_executor = MethodExecutor(self)
        
        # Initialize debug analyzer
        if self.enable_debug:
            self.debug_analyzer = DebugAnalyzer(debug_dir=f"./debug_analysis_v{version}")
        else:
            self.debug_analyzer = None
        
        # Validate version
        try:
            self.base_id, self.table_id = self._get_base_and_table_id_from_version(version)
            if self.verbose:
                print(f"✅ Initialized processor for version {version}")
                print(f"   Base ID: {self.base_id}")
                print(f"   Table ID: {self.table_id}")
                if self.enable_debug:
                    print(f"   Debug analysis: enabled")
        except Exception as e:
            raise ValueError(f"Invalid version '{version}': {e}")
    
    def _get_base_and_table_id_from_version(self, version: str) -> tuple:
        """Get Airtable base and table IDs for a specific version."""
        if version == "1.2.1":
            base_id = "appWckZq1gtWMbO9d"
            table_id = "tblpo5L8maBIGlM1B"
        elif version == "1.2.2b":
            base_id = "appTHWrVDMDAS3fBA"
            table_id = "tblTLr91kMNaQTiCQ"
        else:
            raise Exception(f"Unknown version: {version}")
        
        return base_id, table_id
    
    def set_debug_mode(self, enabled: bool):
        """Enable or disable debug mode."""
        self.debug_mode = enabled
        if self.verbose:
            print(f"Debug mode: {'enabled' if enabled else 'disabled'}")
    
    def execute_method(self, method: ProcessingMethod, input_file: Optional[str] = None) -> bool:
        """
        Execute a processing method.
        
        Args:
            method: Processing method to execute
            input_file: Optional input file for hierarchical processing
            
        Returns:
            True if successful, False otherwise
        """
        if self.verbose:
            print(f"Executing method: {method.name}")
            print(f"Description: {method.description}")
            print(f"Output directory: {method.output_dir}")
        
        # Route to appropriate execution method
        execution_methods = {
            "standard": self.method_executor.execute_standard,
            "export_all": self.method_executor.execute_export_all,
            "process_esgvoc": self.method_executor.execute_process_esgvoc,
            "debug_mode": self.method_executor.execute_debug_mode,
        }
        
        executor = execution_methods.get(method.name)
        if not executor:
            print(f"❌ Unknown method: {method.name}")
            return False
        
        return executor(method, input_file=input_file)
    
    def fetch_and_process_airtable_data(self) -> Optional[BrandedVariableCollection]:
        """
        Fetch data from Airtable and create a BrandedVariableCollection.
        
        Returns:
            BrandedVariableCollection or None if failed
        """
        print(f"Fetching data from Airtable version {self.version}")
        
        try:
            main_table = self.api.table(self.base_id, self.table_id)
            
            # Get field mappings and create table connections
            field_mappings = self._get_linked_table_mappings(self.base_id, self.table_id)
            
            # Pre-fetch all linked table data
            if self.verbose:
                print("Pre-fetching linked table data...")
            
            linked_data_cache = {}
            for field_name, table_id_linked in field_mappings.items():
                table = self.api.table(self.base_id, table_id_linked)
                linked_data_cache[field_name] = {record["id"]: record for record in table.all()}
                
                if self.verbose:
                    print(f"Cached {len(linked_data_cache[field_name])} records from {field_name}")
            
            # Handle CF Standards table discovery (from V2 logic)
            self._discover_cf_standards_table(linked_data_cache, field_mappings)
            
            # Fetch all records
            records = main_table.all()
            total_records = len(records)
            print(f"Total records in table: {total_records}")
            
            # Process records
            variables = []
            processed_count = 0
            skipped_count = 0
            
            # Update debug analyzer stats
            if self.debug_analyzer:
                self.debug_analyzer.stats["total_records"] = total_records
            
            for record in records:
                processed_count += 1
                
                try:
                    # Check Status field first - skip rejected records
                    record_status = record.get("raw_fields", {}).get("Status", "")
                    if record_status.lower() == "rejected":
                        skipped_count += 1
                        if self.debug_analyzer:
                            self.debug_analyzer.track_skipped_record(record, "status_rejected")
                        if self.debug_mode:
                            record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
                            print(f"❌ SKIPPED record {processed_count} ({record_name}): Status = Rejected")
                        continue
                    
                    branded_var = self._create_branded_variable_from_airtable_cached(
                        record, linked_data_cache, field_mappings
                    )
                    
                    # Validate required fields and track skipped records
                    if not branded_var.cf_standard_name:
                        skipped_count += 1
                        if self.debug_analyzer:
                            self.debug_analyzer.track_skipped_record(record, "missing_cf_standard_name")
                        if self.debug_mode:
                            record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
                            print(f"❌ SKIPPED record {processed_count} ({record_name}): missing cf_standard_name")
                        continue
                    
                    if not branded_var.variable_root_name:
                        skipped_count += 1
                        if self.debug_analyzer:
                            self.debug_analyzer.track_skipped_record(record, "missing_variable_root_name")
                        if self.debug_mode:
                            record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
                            print(f"❌ SKIPPED record {processed_count} ({record_name}): missing variable_root_name")
                        continue
                    
                    # Check for duplicates and register variable
                    if self.debug_analyzer:
                        is_duplicate = self.debug_analyzer.register_variable(branded_var, processed_count)
                        if is_duplicate and self.verbose:
                            print(f"⚠️  DUPLICATE ID: {branded_var.id} (will overwrite previous)")
                    
                    variables.append(branded_var)
                    
                    # Progress update
                    if self.verbose and processed_count % 100 == 0:
                        print(f"✅ Progress: {processed_count}/{total_records} processed, {len(variables)} valid")
                
                except Exception as e:
                    skipped_count += 1
                    if self.debug_analyzer:
                        self.debug_analyzer.track_skipped_record(record, "processing_errors", str(e))
                    if self.debug_mode:
                        record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
                        print(f"❌ ERROR processing record {processed_count} ({record_name}): {e}")
                    continue
            
            print(f"\nProcessing Summary:")
            print(f"Total records: {total_records}")
            print(f"Valid variables: {len(variables)}")
            print(f"Skipped records: {skipped_count}")
            
            # Update debug analyzer with final stats and export debug files
            if self.debug_analyzer:
                self.debug_analyzer.update_stats(total_records, processed_count, len(variables))
                self.debug_analyzer.export_debug_files(self.version)
                if self.verbose:
                    self.debug_analyzer.print_summary()
            
            return BrandedVariableCollection(variables=variables)
            
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            if self.debug_mode:
                import traceback
                traceback.print_exc()
            return None
    
    def export_all_records_as_json(self, output_dir: str = "./all_airtable_records_v3") -> Optional[str]:
        """
        Export ALL records from Airtable as JSON files.
        
        Args:
            output_dir: Output directory for JSON files
            
        Returns:
            Output directory path if successful, None otherwise
        """
        print(f"Exporting ALL records from Airtable version {self.version} as JSON...")
        
        try:
            main_table = self.api.table(self.base_id, self.table_id)
            field_mappings = self._get_linked_table_mappings(self.base_id, self.table_id)
            
            # Pre-fetch linked data
            linked_data_cache = {}
            for field_name, table_id_linked in field_mappings.items():
                table = self.api.table(self.base_id, table_id_linked)
                linked_data_cache[field_name] = {record["id"]: record for record in table.all()}
            
            # Fetch all records
            records = main_table.all()
            total_records = len(records)
            print(f"Exporting {total_records} records...")
            
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)
            
            exported_count = 0
            
            for i, record in enumerate(records, 1):
                try:
                    # Try to create BrandedVariable to get resolved data
                    try:
                        branded_var = self._create_branded_variable_from_airtable_cached(
                            record, linked_data_cache, field_mappings
                        )
                        record_data = {
                            "record_id": record.get("id"),
                            "status": "valid" if branded_var.cf_standard_name and branded_var.variable_root_name else "invalid",
                            "validation_issues": [],
                            "raw_fields": record.get("fields", {}),
                            "resolved_data": {
                                "cf_standard_name": branded_var.cf_standard_name,
                                "variable_root_name": branded_var.variable_root_name,
                                "units": getattr(branded_var, "units", ""),
                                "realm": getattr(branded_var, "realm", ""),
                            },
                        }
                        
                        # Check validation issues
                        if not branded_var.cf_standard_name:
                            record_data["validation_issues"].append("missing_cf_standard_name")
                        if not branded_var.variable_root_name:
                            record_data["validation_issues"].append("missing_variable_root_name")
                    
                    except Exception as e:
                        record_data = {
                            "record_id": record.get("id"),
                            "status": "error",
                            "validation_issues": [f"processing_error: {str(e)}"],
                            "raw_fields": record.get("fields", {}),
                            "resolved_data": {},
                        }
                    
                    # Create filename
                    variable_name = record.get("fields", {}).get("Variable Root Name", f"record_{record.get('id', i)}")
                    safe_name = "".join(c for c in variable_name if c.isalnum() or c in ("-", "_")).strip()
                    if not safe_name:
                        safe_name = f"record_{i}"
                    
                    filename = f"{output_dir}/{safe_name}.json"
                    
                    # Handle duplicates
                    counter = 1
                    original_filename = filename
                    while os.path.exists(filename):
                        base_name = original_filename.replace(".json", "")
                        filename = f"{base_name}_{counter}.json"
                        counter += 1
                    
                    # Write file
                    with open(filename, "w") as f:
                        json.dump(record_data, f, indent=2)
                    
                    exported_count += 1
                    
                    if self.verbose and i % 100 == 0:
                        print(f"Exported {i}/{total_records} records...")
                
                except Exception as e:
                    print(f"Failed to export record {i}: {e}")
                    continue
            
            print(f"✅ Exported {exported_count} records to {output_dir}/")
            return output_dir
            
        except Exception as e:
            print(f"❌ Error exporting records: {e}")
            return None
    
    def export_collection_to_esgvoc(self, collection: BrandedVariableCollection, output_dir: str = "./esgvoc_output_v3") -> None:
        """Export collection to ESGVoc format."""
        print(f"\nExporting {len(collection.variables)} variables to {output_dir}")
        
        # Create output directory
        branded_var_dir = Path(output_dir) / "branded_variable"
        branded_var_dir.mkdir(parents=True, exist_ok=True)
        
        exported_count = 0
        failed_count = 0
        
        for i, variable in enumerate(collection.variables, 1):
            try:
                # Create ESGVoc-compatible JSON
                esgvoc_data = {"@context": "000_context.jsonld", **variable.model_dump()}
                
                # Write to file
                filename = f"{variable.id}.json"
                file_path = branded_var_dir / filename
                
                with open(file_path, "w") as f:
                    json.dump(esgvoc_data, f, indent=2)
                
                exported_count += 1
                
            except Exception as e:
                failed_count += 1
                if self.debug_mode:
                    print(f"❌ Failed to export variable {i}: {e}")
                continue
        
        print(f"✅ Exported {exported_count} ESGVoc files")
        if failed_count > 0:
            print(f"❌ Failed to export {failed_count} files")
    
    def generate_summary_report(self, collection: BrandedVariableCollection) -> Dict[str, Any]:
        """Generate summary report of the collection."""
        query = collection.query
        
        total_variables = len(collection.variables)
        cf_standard_names = query.get_all_cf_standard_names()
        
        # CMIP6 compounds
        cmip6_compounds = set(
            var.cmip6_compound_name
            for var in collection.variables
            if var.cmip6_compound_name
        )
        
        # Label statistics
        temporal_labels = set(var.temporal_label for var in collection.variables if var.temporal_label)
        vertical_labels = set(var.vertical_label for var in collection.variables if var.vertical_label)
        realms = set(var.realm for var in collection.variables if var.realm)
        
        return {
            "total_variables": total_variables,
            "total_cf_standard_names": len(cf_standard_names),
            "total_cmip6_compounds": len(cmip6_compounds),
            "cf_standard_names": sorted(cf_standard_names),
            "label_statistics": {
                "temporal_labels": sorted(temporal_labels),
                "vertical_labels": sorted(vertical_labels),
                "realms": sorted(realms),
            },
        }
    
    def generate_detailed_analysis(self, collection: BrandedVariableCollection) -> Dict[str, Any]:
        """Generate detailed analysis for debug mode."""
        basic_report = self.generate_summary_report(collection)
        
        # Add detailed breakdowns
        detailed_analysis = {
            **basic_report,
            "detailed_breakdowns": {
                "variables_by_realm": {},
                "variables_by_cf_standard": {},
                "duplicate_analysis": {},
            }
        }
        
        # Group by realm
        for var in collection.variables:
            realm = var.realm or "unknown"
            if realm not in detailed_analysis["detailed_breakdowns"]["variables_by_realm"]:
                detailed_analysis["detailed_breakdowns"]["variables_by_realm"][realm] = []
            detailed_analysis["detailed_breakdowns"]["variables_by_realm"][realm].append(var.id)
        
        return detailed_analysis
    
    # Private helper methods (adapted from V2)
    def _get_linked_table_mappings(self, base_id: str, main_table_id: str) -> Dict[str, str]:
        """Get mapping of field names to their linked table IDs."""
        base = self.api.base(base_id)
        schema = base.schema()
        
        field_to_table_mapping = {}
        
        for table in schema.tables:
            if table.id == main_table_id:
                if self.verbose:
                    print(f"Main table: {table.name} ({table.id})")
                
                for field in table.fields:
                    if field.type == "multipleRecordLinks":
                        linked_table_id = getattr(field.options, "linked_table_id", None)
                        if linked_table_id:
                            field_to_table_mapping[field.name] = linked_table_id
                break
        
        return field_to_table_mapping
    
    def _discover_cf_standards_table(self, linked_data_cache: Dict[str, Dict], field_mappings: Dict[str, str]):
        """Discover and cache CF Standards table (adapted from V2 logic)."""
        if "Physical Parameter" not in linked_data_cache:
            return
        
        # Check if Physical Parameter has CF Standard Name as linked field
        if linked_data_cache["Physical Parameter"]:
            sample_record = next(iter(linked_data_cache["Physical Parameter"].values()))
            sample_fields = sample_record.get("fields", {})
            cf_field = sample_fields.get("CF Standard Name")
            
            if isinstance(cf_field, list):
                # Try to find CF Standards table
                sample_cf_record_id = cf_field[0]
                
                for field, table_id in field_mappings.items():
                    try:
                        test_table = self.api.table(self.base_id, table_id)
                        test_record = test_table.get(sample_cf_record_id)
                        if test_record:
                            # Cache this as CF Standards
                            linked_data_cache["CF Standards"] = {
                                record["id"]: record for record in test_table.all()
                            }
                            if self.verbose:
                                print(f"✅ Cached CF Standards from {field}")
                            break
                    except:
                        continue
    
    def _create_branded_variable_from_airtable_cached(
        self, api_row: Dict[str, Any], linked_data_cache: Dict[str, Dict], field_mappings: Dict[str, str]
    ) -> BrandedVariable:
        """Create BrandedVariable from Airtable record using cached data (adapted from V2)."""
        fields = api_row.get("fields", {})
        
        # Resolve linked fields
        cf_standard_name, units, realm, cell_methods, cell_measures = (
            self._resolve_airtable_record_cached(api_row, linked_data_cache, field_mappings)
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
        self, api_row: Dict[str, Any], linked_data_cache: Dict[str, Dict], field_mappings: Dict[str, str]
    ) -> tuple[str, str, str, str, str]:
        """Resolve linked fields from Airtable record using cached data (adapted from V2)."""
        fields = api_row.get("fields", {})
        
        # This is a simplified version - the full V2 logic would be preserved here
        # For brevity, implementing basic resolution
        
        cf_standard_name = ""
        units = ""
        realm = ""
        cell_methods = ""
        cell_measures = ""
        
        # Resolve Physical Parameter -> CF Standard Name
        physical_param = fields.get("Physical Parameter", [])
        if physical_param and isinstance(physical_param, list):
            record_id = physical_param[0]
            if "Physical Parameter" in linked_data_cache and record_id in linked_data_cache["Physical Parameter"]:
                param_record = linked_data_cache["Physical Parameter"][record_id]
                param_fields = param_record.get("fields", {})
                
                # Get CF standard name
                cf_field = param_fields.get("CF Standard Name", "")
                if isinstance(cf_field, list) and cf_field:
                    cf_record_id = cf_field[0]
                    if "CF Standards" in linked_data_cache and cf_record_id in linked_data_cache["CF Standards"]:
                        cf_record = linked_data_cache["CF Standards"][cf_record_id]
                        cf_fields = cf_record.get("fields", {})
                        cf_standard_name = cf_fields.get("Name", cf_fields.get("CF Standard Name", str(cf_record_id)))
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
            cell_methods = cell_methods_field[0] if cell_methods_field else ""
        
        cell_measures_field = fields.get("Cell Measures", [])
        if cell_measures_field and isinstance(cell_measures_field, list):
            cell_measures = cell_measures_field[0] if cell_measures_field else ""
        
        return cf_standard_name, units, realm, cell_methods, cell_measures