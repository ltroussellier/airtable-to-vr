"""
Processing methods for V3 Airtable to Variable Registry processor.

This module defines different processing methods that can be executed
with configurable parameters, organizing all approaches in one place.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, Callable
from pathlib import Path


@dataclass
class ProcessingMethod:
    """
    Represents a processing method with its configuration.
    """
    name: str
    description: str
    output_dir: str
    requires_input_file: bool = False
    default_params: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.default_params is None:
            self.default_params = {}
    
    @classmethod
    def from_string(cls, method_name: str) -> 'ProcessingMethod':
        """Create a ProcessingMethod from a string name."""
        methods = {
            "standard": cls.standard(),
            "export_all": cls.export_all(),
            "process_esgvoc": cls.process_esgvoc(),
            "debug_mode": cls.debug_mode(),
        }
        
        if method_name not in methods:
            raise ValueError(f"Unknown method: {method_name}")
        
        return methods[method_name]
    
    @classmethod
    def standard(cls) -> 'ProcessingMethod':
        """Standard processing: fetch data, export to ESGVoc, and export all records."""
        return cls(
            name="standard",
            description="Standard processing with ESGVoc export and all records export",
            output_dir="./esgvoc_output_v3",
            default_params={
                "show_demo": True,
                "generate_report": True,
                "export_all_records": True,
                "all_records_dir": "./all_airtable_records_v3"
            }
        )
    
    @classmethod
    def export_all(cls) -> 'ProcessingMethod':
        """Export all records method: only export all records as JSON."""
        return cls(
            name="export_all",
            description="Export ALL records from Airtable as JSON files",
            output_dir="./all_airtable_records_v3",
            default_params={
                "export_only": True,
                "include_invalid": True
            }
        )
    
    @classmethod
    def process_esgvoc(cls) -> 'ProcessingMethod':
        """Process and export to ESGVoc only."""
        return cls(
            name="process_esgvoc",
            description="Process data and export only to ESGVoc format",
            output_dir="./esgvoc_output_v3",
            default_params={
                "export_all_records": False,
                "generate_report": True
            }
        )
    
    @classmethod
    def debug_mode(cls) -> 'ProcessingMethod':
        """Debug mode with detailed logging and analysis."""
        return cls(
            name="debug_mode",
            description="Process with detailed debugging and analysis",
            output_dir="./debug_output_v3",
            default_params={
                "debug": True,
                "export_all_records": True,
                "generate_detailed_analysis": True,
                "export_debug_files": True,
                "all_records_dir": "./debug_all_records_v3"
            }
        )
    
    def get_param(self, key: str, default=None):
        """Get a parameter value with fallback to default."""
        return self.default_params.get(key, default)
    
    def set_param(self, key: str, value: Any):
        """Set a parameter value."""
        self.default_params[key] = value


class MethodRegistry:
    """Registry for available processing methods."""
    
    @staticmethod
    def list_available() -> Dict[str, ProcessingMethod]:
        """Get all available processing methods."""
        return {
            "standard": ProcessingMethod.standard(),
            "export_all": ProcessingMethod.export_all(),
            "process_esgvoc": ProcessingMethod.process_esgvoc(),
            "debug_mode": ProcessingMethod.debug_mode(),
        }
    
    @staticmethod
    def get_method_names() -> list:
        """Get list of available method names."""
        return list(MethodRegistry.list_available().keys())
    
    @staticmethod
    def describe_method(method_name: str) -> str:
        """Get description of a specific method."""
        methods = MethodRegistry.list_available()
        if method_name in methods:
            return methods[method_name].description
        return f"Unknown method: {method_name}"


# Method execution strategies
class MethodExecutor:
    """Handles execution of different processing methods."""
    
    def __init__(self, processor):
        self.processor = processor
    
    def execute_standard(self, method: ProcessingMethod, **kwargs) -> bool:
        """Execute standard processing method."""
        try:
            # Fetch and process data
            collection = self.processor.fetch_and_process_airtable_data()
            
            if not collection:
                return False
            
            # Export to ESGVoc
            self.processor.export_collection_to_esgvoc(
                collection, 
                output_dir=method.output_dir
            )
            
            # Export all records if requested
            if method.get_param("export_all_records", False):
                all_records_dir = method.get_param("all_records_dir", "./all_airtable_records_v3")
                self.processor.export_all_records_as_json(output_dir=all_records_dir)
            
            # Generate report if requested
            if method.get_param("generate_report", False):
                report = self.processor.generate_summary_report(collection)
                self._display_report(report)
            
            return True
            
        except Exception as e:
            print(f"Error in standard method: {e}")
            return False
    
    def execute_export_all(self, method: ProcessingMethod, **kwargs) -> bool:
        """Execute export all records method."""
        try:
            self.processor.export_all_records_as_json(output_dir=method.output_dir)
            return True
        except Exception as e:
            print(f"Error in export_all method: {e}")
            return False
    
    def execute_process_esgvoc(self, method: ProcessingMethod, **kwargs) -> bool:
        """Execute process ESGVoc only method."""
        try:
            # Fetch and process data
            collection = self.processor.fetch_and_process_airtable_data()
            
            if not collection:
                return False
            
            # Export to ESGVoc only
            self.processor.export_collection_to_esgvoc(
                collection, 
                output_dir=method.output_dir
            )
            
            # Generate report if requested
            if method.get_param("generate_report", False):
                report = self.processor.generate_summary_report(collection)
                self._display_report(report)
            
            return True
            
        except Exception as e:
            print(f"Error in process_esgvoc method: {e}")
            return False
    
    def execute_debug_mode(self, method: ProcessingMethod, **kwargs) -> bool:
        """Execute debug mode method."""
        try:
            print("=== DEBUG MODE ENABLED ===")
            
            # Enable debug mode in processor
            self.processor.set_debug_mode(True)
            
            # Fetch and process data with debug info
            collection = self.processor.fetch_and_process_airtable_data()
            
            if not collection:
                return False
            
            # Export to ESGVoc
            self.processor.export_collection_to_esgvoc(
                collection, 
                output_dir=method.output_dir
            )
            
            # Export all records for debugging
            if method.get_param("export_all_records", True):
                all_records_dir = method.get_param("all_records_dir", "./debug_all_records_v3")
                self.processor.export_all_records_as_json(output_dir=all_records_dir)
            
            # Generate detailed analysis
            if method.get_param("generate_detailed_analysis", True):
                analysis = self.processor.generate_detailed_analysis(collection)
                self._export_analysis(analysis, method.output_dir)
            
            # Generate standard report
            report = self.processor.generate_summary_report(collection)
            self._display_report(report)
            
            return True
            
        except Exception as e:
            print(f"Error in debug_mode method: {e}")
            return False
    
    def _display_report(self, report: Dict[str, Any]):
        """Display summary report."""
        print("\n=== Summary Report ===")
        print(f"Total Variables: {report.get('total_variables', 0)}")
        print(f"CF Standard Names: {report.get('total_cf_standard_names', 0)}")
        print(f"CMIP6 Compound Names: {report.get('total_cmip6_compounds', 0)}")
        
        label_stats = report.get('label_statistics', {})
        realms = label_stats.get('realms', [])
        if realms:
            print(f"Realms: {', '.join(realms)}")
    
    def _export_analysis(self, analysis: Dict[str, Any], output_dir: str):
        """Export detailed analysis to file."""
        import json
        from pathlib import Path
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        analysis_file = output_path / "detailed_analysis.json"
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        print(f"📁 Detailed analysis exported to: {analysis_file}")