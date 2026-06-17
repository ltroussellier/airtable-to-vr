"""
Enhanced debug analysis for V3 Airtable to Variable Registry processor.

This module provides comprehensive analysis of duplicate IDs, skipped records,
and processing issues to help understand data quality and processing problems.
"""

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from collections import defaultdict
from datetime import datetime


class DebugAnalyzer:
    """
    Comprehensive debug analyzer for tracking and analyzing processing issues.
    """
    
    def __init__(self, debug_dir: str = "./debug_analysis"):
        """
        Initialize the debug analyzer.
        
        Args:
            debug_dir: Directory to store debug files
        """
        self.debug_dir = Path(debug_dir)
        self.debug_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize tracking dictionaries
        self.skipped_records = {
            "status_rejected": [],
            "missing_cf_standard_name": [],
            "missing_variable_root_name": [],
            "processing_errors": []
        }
        
        self.duplicate_vars = []
        self.seen_ids = {}
        
        # Processing statistics
        self.stats = {
            "total_records": 0,
            "processed_records": 0,
            "valid_variables": 0,
            "skipped_records": 0,
            "duplicate_ids": 0,
            "processing_start": datetime.now().isoformat()
        }
    
    def track_skipped_record(self, record: Dict[str, Any], reason: str, error_msg: str = ""):
        """
        Track a skipped record with detailed information.
        
        Args:
            record: The Airtable record that was skipped
            reason: Reason for skipping (missing_cf_standard_name, missing_variable_root_name, processing_errors)
            error_msg: Additional error message for processing errors
        """
        record_id = record.get("id", "unknown")
        record_name = record.get("fields", {}).get("Variable Root Name", "Unknown")
        
        record_info = {
            "record_id": record_id,
            "variable_root_name": record_name,
            "record_fields": list(record.get("fields", {}).keys()),
            "timestamp": datetime.now().isoformat(),
        }
        
        if reason == "processing_errors":
            record_info["error_message"] = error_msg
        
        if reason in self.skipped_records:
            self.skipped_records[reason].append(record_info)
            self.stats["skipped_records"] += 1
    
    def track_duplicate_variable(self, variable_id: str, original_var, current_var, index: int):
        """
        Track a duplicate variable ID with detailed comparison.
        
        Args:
            variable_id: The duplicate variable ID
            original_var: The original variable object
            current_var: The current (duplicate) variable object
            index: Processing index of the current variable
        """
        # Get full data for both variables
        original_data = original_var.model_dump() if hasattr(original_var, 'model_dump') else {}
        current_data = current_var.model_dump() if hasattr(current_var, 'model_dump') else {}
        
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
        
        duplicate_info = {
            "duplicate_id": variable_id,
            "original_index": self.seen_ids[variable_id]["index"],
            "duplicate_index": index,
            "differences": differences,
            "differences_count": len(differences),
            "original_variable_complete": original_data,
            "duplicate_variable_complete": current_data,
            "timestamp": datetime.now().isoformat(),
        }
        
        self.duplicate_vars.append(duplicate_info)
        self.stats["duplicate_ids"] += 1
    
    def register_variable(self, variable, index: int):
        """
        Register a variable and check for duplicates.
        
        Args:
            variable: The variable object
            index: Processing index
            
        Returns:
            bool: True if this is a duplicate, False if new
        """
        variable_id = variable.id
        
        if variable_id in self.seen_ids:
            # This is a duplicate
            original_var_obj = self.seen_ids[variable_id]["variable_object"]
            self.track_duplicate_variable(variable_id, original_var_obj, variable, index)
            
            # Update the seen_ids with the new variable (it will overwrite)
            self.seen_ids[variable_id] = {
                "index": index,
                "variable_root_name": getattr(variable, "variable_root_name", "unknown"),
                "cf_standard_name": getattr(variable, "cf_standard_name", "unknown"),
                "cmip6_compound_name": getattr(variable, "cmip6_compound_name", "unknown"),
                "variable_object": variable,
            }
            return True
        else:
            # First time seeing this ID
            self.seen_ids[variable_id] = {
                "index": index,
                "variable_root_name": getattr(variable, "variable_root_name", "unknown"),
                "cf_standard_name": getattr(variable, "cf_standard_name", "unknown"),
                "cmip6_compound_name": getattr(variable, "cmip6_compound_name", "unknown"),
                "variable_object": variable,
            }
            return False
    
    def update_stats(self, total_records: int, processed_records: int, valid_variables: int):
        """Update processing statistics."""
        self.stats.update({
            "total_records": total_records,
            "processed_records": processed_records,
            "valid_variables": valid_variables,
            "processing_end": datetime.now().isoformat()
        })
    
    def export_debug_files(self, version: str = "unknown"):
        """
        Export all debug information to files.
        
        Args:
            version: Airtable version being processed
        """
        print(f"\n📊 Exporting debug analysis to {self.debug_dir}/")
        
        # Export skipped records
        for reason, records in self.skipped_records.items():
            if records:
                filename = self.debug_dir / f"{reason}.json"
                with open(filename, "w") as f:
                    json.dump(records, f, indent=2)
                print(f"📁 Exported {len(records)} {reason.replace('_', ' ')} records to {filename}")
        
        # Export duplicate analysis
        if self.duplicate_vars:
            duplicate_analysis = {
                "metadata": {
                    "version": version,
                    "analysis_date": datetime.now().isoformat(),
                    "total_duplicates": len(self.duplicate_vars),
                },
                "summary": {
                    "total_variables": self.stats["valid_variables"],
                    "unique_variable_ids": len(self.seen_ids),
                    "duplicate_count": len(self.duplicate_vars),
                    "files_overwritten": len(self.duplicate_vars),
                },
                "duplicates": self.duplicate_vars,
            }
            
            filename = self.debug_dir / "duplicate_variable_ids.json"
            with open(filename, "w") as f:
                json.dump(duplicate_analysis, f, indent=2)
            print(f"📁 Exported {len(self.duplicate_vars)} duplicate variable ID details to {filename}")
        
        # Export processing statistics
        stats_filename = self.debug_dir / "processing_statistics.json"
        with open(stats_filename, "w") as f:
            json.dump(self.stats, f, indent=2)
        print(f"📁 Exported processing statistics to {stats_filename}")
        
        # Generate and export summary analysis
        self._export_summary_analysis(version)
        
        # Copy analysis scripts
        self._copy_analysis_scripts()
    
    def _export_summary_analysis(self, version: str):
        """Export a comprehensive summary analysis."""
        summary = {
            "version": version,
            "analysis_date": datetime.now().isoformat(),
            "overview": {
                "total_records": self.stats["total_records"],
                "valid_variables": self.stats["valid_variables"],
                "skipped_records": self.stats["skipped_records"],
                "duplicate_ids": self.stats["duplicate_ids"],
                "success_rate": f"{(self.stats['valid_variables'] / max(self.stats['total_records'], 1)) * 100:.1f}%"
            },
            "skipped_breakdown": {
                reason: len(records) for reason, records in self.skipped_records.items()
            },
            "duplicate_analysis": self._analyze_duplicate_patterns(),
            "recommendations": self._generate_recommendations()
        }
        
        filename = self.debug_dir / "summary_analysis.json"
        with open(filename, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"📁 Exported summary analysis to {filename}")
    
    def _analyze_duplicate_patterns(self) -> Dict[str, Any]:
        """Analyze patterns in duplicate variables."""
        if not self.duplicate_vars:
            return {"total": 0, "patterns": {}}
        
        # Categorize duplicates by difference types
        patterns = defaultdict(list)
        field_frequency = defaultdict(int)
        
        for dup in self.duplicate_vars:
            differences = set(dup['differences'].keys())
            pattern_key = tuple(sorted(differences))
            patterns[pattern_key].append(dup['duplicate_id'])
            
            for field in differences:
                field_frequency[field] += 1
        
        # Analyze CMIP6 table transitions
        cmip6_transitions = defaultdict(int)
        for dup in self.duplicate_vars:
            if 'cmip6_compound_name' in dup['differences']:
                diff = dup['differences']['cmip6_compound_name']
                orig = str(diff['original_value'])
                dupl = str(diff['duplicate_value'])
                
                orig_table = orig.split('.')[0] if '.' in orig else orig
                dupl_table = dupl.split('.')[0] if '.' in dupl else dupl
                
                transition = f"{orig_table} → {dupl_table}"
                cmip6_transitions[transition] += 1
        
        return {
            "total": len(self.duplicate_vars),
            "patterns": {
                str(pattern): {
                    "count": len(ids),
                    "examples": ids[:5]  # First 5 examples
                }
                for pattern, ids in sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True)
            },
            "field_frequency": dict(sorted(field_frequency.items(), key=lambda x: x[1], reverse=True)),
            "cmip6_transitions": dict(sorted(cmip6_transitions.items(), key=lambda x: x[1], reverse=True)[:10])
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on the analysis."""
        recommendations = []
        
        # Check skipped records
        total_skipped = sum(len(records) for records in self.skipped_records.values())
        if total_skipped > 0:
            skip_rate = (total_skipped / max(self.stats["total_records"], 1)) * 100
            if skip_rate > 10:
                recommendations.append(f"High skip rate ({skip_rate:.1f}%) - review data quality in Airtable")
        
        # Check duplicates
        if len(self.duplicate_vars) > 0:
            dup_rate = (len(self.duplicate_vars) / max(self.stats["valid_variables"], 1)) * 100
            recommendations.append(f"Found {len(self.duplicate_vars)} duplicate IDs ({dup_rate:.1f}%) - review variable naming logic")
            
            # Specific CMIP6 recommendations
            cmip6_duplicates = sum(1 for dup in self.duplicate_vars if 'cmip6_compound_name' in dup['differences'])
            if cmip6_duplicates > 0:
                recommendations.append(f"{cmip6_duplicates} duplicates due to CMIP6 table/frequency differences - consider including table in ID generation")
        
        # Missing CF standard names
        missing_cf = len(self.skipped_records.get("missing_cf_standard_name", []))
        if missing_cf > 0:
            recommendations.append(f"{missing_cf} records missing CF standard names - check Physical Parameter linkage in Airtable")
        
        # Missing variable root names
        missing_root = len(self.skipped_records.get("missing_variable_root_name", []))
        if missing_root > 0:
            recommendations.append(f"{missing_root} records missing variable root names - ensure Variable Root Name field is populated")
        
        return recommendations
    
    def _copy_analysis_scripts(self):
        """Copy analysis scripts to the debug directory for easy access."""
        # Create enhanced analysis script
        analysis_script = '''#!/usr/bin/env python3
"""
Debug Analysis Runner for V3

This script runs comprehensive analysis on the debug files generated by V3.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

def analyze_duplicates():
    """Analyze duplicate variables."""
    duplicate_file = Path("duplicate_variable_ids.json")
    if not duplicate_file.exists():
        print("❌ duplicate_variable_ids.json not found.")
        return
    
    with open(duplicate_file, 'r') as f:
        data = json.load(f)
    
    print("🔍 DUPLICATE VARIABLES ANALYSIS")
    print("=" * 60)
    print(f"Version: {data.get('metadata', {}).get('version', 'unknown')}")
    print(f"Total duplicates: {len(data['duplicates'])}")
    print()
    
    # Categorize by difference patterns
    patterns = defaultdict(list)
    for dup in data['duplicates']:
        diff_fields = tuple(sorted(dup['differences'].keys()))
        patterns[diff_fields].append(dup['duplicate_id'])
    
    print("📊 PATTERNS BY DIFFERENCE TYPE:")
    for pattern, ids in sorted(patterns.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {' + '.join(pattern)}: {len(ids)} cases")
        for example_id in ids[:3]:
            print(f"    - {example_id}")
        if len(ids) > 3:
            print(f"    ... and {len(ids) - 3} more")
        print()

def analyze_skipped():
    """Analyze skipped records."""
    files = [
        ("missing_cf_standard_name.json", "Missing CF Standard Name"),
        ("missing_variable_root_name.json", "Missing Variable Root Name"),
        ("processing_errors.json", "Processing Errors")
    ]
    
    print("📋 SKIPPED RECORDS ANALYSIS")
    print("=" * 60)
    
    for filename, title in files:
        filepath = Path(filename)
        if filepath.exists():
            with open(filepath, 'r') as f:
                data = json.load(f)
            print(f"{title}: {len(data)} records")
            
            # Show examples
            for i, record in enumerate(data[:3]):
                print(f"  {i+1}. {record.get('variable_root_name', 'Unknown')} ({record.get('record_id', 'unknown')})")
            if len(data) > 3:
                print(f"  ... and {len(data) - 3} more")
            print()

def show_summary():
    """Show summary from the summary analysis."""
    summary_file = Path("summary_analysis.json")
    if summary_file.exists():
        with open(summary_file, 'r') as f:
            data = json.load(f)
        
        print("📈 SUMMARY")
        print("=" * 60)
        overview = data['overview']
        print(f"Total Records: {overview['total_records']}")
        print(f"Valid Variables: {overview['valid_variables']}")
        print(f"Success Rate: {overview['success_rate']}")
        print(f"Duplicates: {overview['duplicate_ids']}")
        print()
        
        if data.get('recommendations'):
            print("💡 RECOMMENDATIONS:")
            for i, rec in enumerate(data['recommendations'], 1):
                print(f"  {i}. {rec}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "duplicates":
            analyze_duplicates()
        elif sys.argv[1] == "skipped":
            analyze_skipped()
        elif sys.argv[1] == "summary":
            show_summary()
        else:
            print("Usage: uv run python analyze.py [duplicates|skipped|summary]")
    else:
        show_summary()
        analyze_duplicates()
        analyze_skipped()
'''
        
        script_file = self.debug_dir / "analyze.py"
        with open(script_file, "w") as f:
            f.write(analysis_script)
        
        # Make it executable
        try:
            script_file.chmod(0o755)
        except:
            pass  # Windows compatibility
        
        print(f"📁 Created analysis script: {script_file}")
        print(f"   Usage: cd {self.debug_dir} && uv run python analyze.py")
    
    def print_summary(self):
        """Print a summary of the debug analysis."""
        print(f"\n📊 DEBUG ANALYSIS SUMMARY")
        print(f"=" * 50)
        print(f"Total Records: {self.stats['total_records']}")
        print(f"Valid Variables: {self.stats['valid_variables']}")
        print(f"Skipped Records: {self.stats['skipped_records']}")
        print(f"Duplicate IDs: {self.stats['duplicate_ids']}")
        print()
        
        if self.stats['total_records'] > 0:
            success_rate = (self.stats['valid_variables'] / self.stats['total_records']) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        
        # Show skipped breakdown
        if any(len(records) > 0 for records in self.skipped_records.values()):
            print(f"\nSkipped Records Breakdown:")
            for reason, records in self.skipped_records.items():
                if records:
                    print(f"  {reason.replace('_', ' ')}: {len(records)}")
        
        # Show duplicate info
        if self.duplicate_vars:
            print(f"\nDuplicate Variables:")
            print(f"  Found {len(self.duplicate_vars)} variables with duplicate IDs")
            print(f"  These will overwrite previous files with the same ID")
        
        print(f"\n📁 Debug files saved to: {self.debug_dir}/")
        print(f"📋 Run 'uv run python {self.debug_dir}/analyze.py' for detailed analysis")