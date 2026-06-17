#!/usr/bin/env python3
"""
Demonstration script for reverse lookup functionality.

This shows how a third-party software can find CF Standard Names
when they only know the branded variable components:
- Variable root name
- Temporal label
- Vertical label  
- Horizontal label
- Area label
"""

import json
import random
from pathlib import Path
from pydantic_models import TransformedData


class CFLookupService:
    """Service class for CF Standard Name reverse lookups."""
    
    def __init__(self):
        """Initialize the lookup service."""
        self.data_models = {}
        self.global_lookup_index = {}
        
    def load_data_directory(self, directory_path: Path):
        """Load all JSON files from a directory into the service."""
        print(f"🔄 Loading CF data from {directory_path}...")
        
        json_files = list(directory_path.glob("*.json"))
        loaded_count = 0
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Create model and store it
                model = TransformedData.from_json_data(data)
                cf_name = list(model.standard_name.keys())[0]  # Get the CF standard name
                self.data_models[cf_name] = model
                
                # Update global lookup index
                model_index = model.build_reverse_lookup_index()
                self.global_lookup_index.update(model_index)
                
                loaded_count += 1
                
            except Exception as e:
                print(f"⚠️  Failed to load {json_file.name}: {e}")
        
        print(f"✅ Loaded {loaded_count} CF standard names")
        print(f"📊 Total lookup entries: {len(self.global_lookup_index)}")
        
    def find_cf_standard_name(self, 
                             variable_root: str,
                             temporal_label: str,
                             vertical_label: str,
                             horizontal_label: str,
                             area_label: str) -> str:
        """Find CF standard name from branded variable components."""
        lookup_key = f"{variable_root}|{temporal_label}|{vertical_label}|{horizontal_label}|{area_label}"
        return self.global_lookup_index.get(lookup_key)
    
    def find_branded_variable(self,
                             variable_root: str,
                             temporal_label: str,
                             vertical_label: str,
                             horizontal_label: str,
                             area_label: str):
        """Find complete branded variable information."""
        cf_name = self.find_cf_standard_name(variable_root, temporal_label, vertical_label, horizontal_label, area_label)
        
        if not cf_name or cf_name not in self.data_models:
            return None
            
        model = self.data_models[cf_name]
        return model.find_branded_variable(variable_root, temporal_label, vertical_label, horizontal_label, area_label)
    
    def get_all_variables_for_root(self, variable_root: str) -> list:
        """Get all branded variables that use a specific variable root."""
        results = []
        for key, cf_name in self.global_lookup_index.items():
            if key.startswith(f"{variable_root}|"):
                parts = key.split("|")
                results.append({
                    'cf_standard_name': cf_name,
                    'variable_root': parts[0],
                    'temporal_label': parts[1],
                    'vertical_label': parts[2],
                    'horizontal_label': parts[3],
                    'area_label': parts[4],
                    'realm': 'unknown'  # Will be available from branded variable details
                })
        return results
    
    def get_stats(self):
        """Get statistics about the loaded data."""
        stats = {
            'total_cf_names': len(self.data_models),
            'total_branded_variables': len(self.global_lookup_index),
            'unique_variable_roots': len(set(key.split('|')[0] for key in self.global_lookup_index.keys())),
            'unique_temporal_labels': len(set(key.split('|')[1] for key in self.global_lookup_index.keys())),
            'unique_vertical_labels': len(set(key.split('|')[2] for key in self.global_lookup_index.keys())),
            'unique_horizontal_labels': len(set(key.split('|')[3] for key in self.global_lookup_index.keys())),
            'unique_area_labels': len(set(key.split('|')[4] for key in self.global_lookup_index.keys()))
        }
        return stats


def demo_third_party_usage():
    """Demonstrate how a third-party software would use the lookup service."""
    
    print("🎯 CF Standard Name Reverse Lookup Demo")
    print("=" * 60)
    
    # Initialize the service
    service = CFLookupService()
    
    # Load data (this would typically be done once at startup)
    data_dir = Path("standard_names_output")
    if not data_dir.exists():
        print("❌ Data directory not found!")
        return
    
    service.load_data_directory(data_dir)
    
    # Show statistics
    print(f"\n📈 Data Statistics:")
    stats = service.get_stats()
    for key, value in stats.items():
        print(f"   {key.replace('_', ' ').title()}: {value}")
    
    print(f"\n" + "=" * 60)
    print("🔍 REVERSE LOOKUP EXAMPLES")
    print("=" * 60)
    
    # Example 1: Known exact lookup
    print(f"\n1️⃣  Exact Lookup Examples:")
    test_cases = [
        ("ta", "tpt", "l", "hxy", "u"),
        ("sithick", "tavg", "u", "hxy", "si"),
        ("fsn", "tavg", "u", "hm", "sea"),
    ]
    
    for var_root, temp, vert, horiz, area in test_cases:
        print(f"\n🔎 Looking up: {var_root} + T:{temp} + V:{vert} + H:{horiz} + A:{area}")
        
        cf_name = service.find_cf_standard_name(var_root, temp, vert, horiz, area)
        if cf_name:
            print(f"   ✅ Found: {cf_name}")
            
            # Get detailed info
            branded_var = service.find_branded_variable(var_root, temp, vert, horiz, area)
            if branded_var:
                print(f"   📝 Description: {branded_var.brand_description.strip()}")
                print(f"   📊 Dimensions: {', '.join(branded_var.dimensions)}")
        else:
            print(f"   ❌ Not found")
    
    # Example 2: Explore all variables for a root
    print(f"\n2️⃣  Find All Variables for Root 'ta':")
    ta_variables = service.get_all_variables_for_root("ta")
    print(f"   Found {len(ta_variables)} variables:")
    for i, var in enumerate(ta_variables[:5], 1):  # Show first 5
        print(f"   {i}. {var['cf_standard_name']}")
        print(f"      Labels: T:{var['temporal_label']} V:{var['vertical_label']} H:{var['horizontal_label']} A:{var['area_label']}")
    
    if len(ta_variables) > 5:
        print(f"   ... and {len(ta_variables) - 5} more")
    
    # Example 3: Random lookup tests
    print(f"\n3️⃣  Random Lookup Tests:")
    random_keys = random.sample(list(service.global_lookup_index.keys()), min(3, len(service.global_lookup_index)))
    
    for i, key in enumerate(random_keys, 1):
        parts = key.split("|")
        var_root, temp, vert, horiz, area = parts
        cf_name = service.global_lookup_index[key]
        
        print(f"\n   Test {i}: {var_root} + T:{temp} + V:{vert} + H:{horiz} + A:{area}")
        print(f"   Expected: {cf_name}")
        
        # Verify lookup works
        found_cf = service.find_cf_standard_name(var_root, temp, vert, horiz, area)
        if found_cf == cf_name:
            print(f"   ✅ Lookup successful!")
        else:
            print(f"   ❌ Lookup failed! Got: {found_cf}")
    
    print(f"\n" + "=" * 60)
    print("🚀 USAGE FOR THIRD-PARTY SOFTWARE")
    print("=" * 60)
    print("""
# In your application:

from reverse_lookup_demo import CFLookupService

# Initialize once at startup
cf_service = CFLookupService()
cf_service.load_data_directory(Path("standard_names_output"))

# Use in your code when you have branded variable info
def process_variable(var_root, temporal, vertical, horizontal, area):
    cf_name = cf_service.find_cf_standard_name(
        variable_root=var_root,
        temporal_label=temporal, 
        vertical_label=vertical,
        horizontal_label=horizontal,
        area_label=area
    )
    
    if cf_name:
        print(f"This is CF standard name: {cf_name}")
        # Get full details if needed
        full_info = cf_service.find_branded_variable(var_root, temporal, vertical, horizontal, area)
        return cf_name, full_info
    else:
        print("Unknown variable combination")
        return None, None

# Example usage:
cf_name, details = process_variable("ta", "tpt", "l", "hxy", "u")
    """)


if __name__ == "__main__":
    demo_third_party_usage()