from pydantic import BaseModel
from typing import Dict, List, Optional

class BrandingSuffix(BaseModel):
    brand_description: str
    bn_status: str
    dimensions: List[str]
    cell_methods: str
    cell_measures: str
    history: str
    temporal_label: str
    vertical_label: str
    horizontal_label: str
    area_label: str
    realm: str

class VariableRoot(BaseModel):
    var_def_qualifier: str
    branding_suffix: Dict[str, BrandingSuffix]

class BrandedVariableDD(BaseModel):
    """Combined model for VariableRoot and BrandingSuffix data."""
    cf_standard_name: str  # Added CF standard name for reverse lookup
    variable_root_name: str
    var_def_qualifier: str
    cell_methods: str  # From BrandingSuffix only
    branding_suffix_name: str
    brand_description: str
    bn_status: str
    dimensions: List[str]
    temporal_label: str
    vertical_label: str
    horizontal_label: str
    area_label: str
    realm: str
    
    @classmethod
    def from_variable_root_and_suffix(cls, 
                                     cf_standard_name: str,
                                     variable_root_name: str,
                                     variable_root: VariableRoot,
                                     branding_suffix_name: str,
                                     branding_suffix: BrandingSuffix) -> 'BrandedVariableDD':
        """Create a BrandedVariableDD from VariableRoot and BrandingSuffix."""
        return cls(
            cf_standard_name=cf_standard_name,
            variable_root_name=variable_root_name,
            var_def_qualifier=variable_root.var_def_qualifier,
            cell_methods=branding_suffix.cell_methods,  # From BrandingSuffix only
            branding_suffix_name=branding_suffix_name,
            brand_description=branding_suffix.brand_description,
            bn_status=branding_suffix.bn_status,
            dimensions=branding_suffix.dimensions,
            temporal_label=branding_suffix.temporal_label,
            vertical_label=branding_suffix.vertical_label,
            horizontal_label=branding_suffix.horizontal_label,
            area_label=branding_suffix.area_label,
            realm=branding_suffix.realm
        )
    
    def get_lookup_key(self) -> str:
        """Generate a unique lookup key for this branded variable."""
        return f"{self.variable_root_name}|{self.temporal_label}|{self.vertical_label}|{self.horizontal_label}|{self.area_label}"

class StandardName(BaseModel):
    units: str
    sn_status: str
    variable_root_name: Dict[str, VariableRoot]

class TransformedData(BaseModel):
    standard_name: Dict[str, StandardName]
    
    @classmethod
    def from_json_data(cls, json_data: dict) -> 'TransformedData':
        """Create TransformedData from JSON with label transformation."""
        transformed_data = {"standard_name": {}}
        
        for std_name, std_data in json_data["standard_name"].items():
            transformed_std = {
                "units": std_data["units"],
                "sn_status": std_data["sn_status"],
                "variable_root_name": {}
            }
            
            for var_root_name, var_root_data in std_data["variable_root_name"].items():
                transformed_var_root = {
                    "var_def_qualifier": var_root_data["var_def_qualifier"],
                    "branding_suffix": {}
                }
                
                for brand_suffix_name, brand_suffix_data in var_root_data["branding_suffix"].items():
                    transformed_brand_suffix = {
                        "brand_description": brand_suffix_data["brand_description"],
                        "bn_status": brand_suffix_data["bn_status"],
                        "dimensions": brand_suffix_data["dimensions"],
                        "cell_methods": brand_suffix_data["cell_methods"],
                        "cell_measures": brand_suffix_data["cell_measures"],
                        "history": brand_suffix_data["history"],
                        "temporal_label": brand_suffix_data["temporal_label"],
                        "vertical_label": brand_suffix_data["vertical_label"],
                        "horizontal_label": brand_suffix_data["horizontal_label"],
                        "area_label": brand_suffix_data["area_label"],
                        "realm": brand_suffix_data["realm"]
                    }
                    
                    transformed_var_root["branding_suffix"][brand_suffix_name] = transformed_brand_suffix
                
                transformed_std["variable_root_name"][var_root_name] = transformed_var_root
            
            transformed_data["standard_name"][std_name] = transformed_std
        
        return cls(**transformed_data)
    
    def get_branded_variables(self) -> List[BrandedVariableDD]:
        """Extract all BrandedVariableDD instances from the data."""
        branded_variables = []
        
        for std_name, std_data in self.standard_name.items():
            for var_root_name, var_root_data in std_data.variable_root_name.items():
                for brand_suffix_name, brand_suffix_data in var_root_data.branding_suffix.items():
                    branded_var = BrandedVariableDD.from_variable_root_and_suffix(
                        cf_standard_name=std_name,  # Include CF standard name
                        variable_root_name=var_root_name,
                        variable_root=var_root_data,
                        branding_suffix_name=brand_suffix_name,
                        branding_suffix=brand_suffix_data
                    )
                    branded_variables.append(branded_var)
        
        return branded_variables
    
    def build_reverse_lookup_index(self) -> Dict[str, str]:
        """Build a lookup index from branded variable key to CF standard name."""
        lookup_index = {}
        branded_vars = self.get_branded_variables()
        
        for branded_var in branded_vars:
            key = branded_var.get_lookup_key()
            lookup_index[key] = branded_var.cf_standard_name
        
        return lookup_index
    
    def find_cf_standard_name(self, 
                             variable_root: str,
                             temporal_label: str,
                             vertical_label: str,
                             horizontal_label: str,
                             area_label: str) -> Optional[str]:
        """Find CF standard name from branded variable components."""
        lookup_key = f"{variable_root}|{temporal_label}|{vertical_label}|{horizontal_label}|{area_label}"
        lookup_index = self.build_reverse_lookup_index()
        return lookup_index.get(lookup_key)
    
    def find_branded_variable(self,
                             variable_root: str,
                             temporal_label: str,
                             vertical_label: str,
                             horizontal_label: str,
                             area_label: str) -> Optional[BrandedVariableDD]:
        """Find complete BrandedVariableDD from components."""
        lookup_key = f"{variable_root}|{temporal_label}|{vertical_label}|{horizontal_label}|{area_label}"
        branded_vars = self.get_branded_variables()
        
        for branded_var in branded_vars:
            if branded_var.get_lookup_key() == lookup_key:
                return branded_var
        
        return None

# Example usage
if __name__ == "__main__":
    import json
    from pathlib import Path
    
    # Load a sample JSON file
    json_file = Path("standard_names_output/air_temperature.json")
    if json_file.exists():
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Create Pydantic model instance using the new method
        model = TransformedData.from_json_data(data)
        
        # Print the model
        print("Pydantic model created successfully!")
        print(json.dumps(model.model_dump(), indent=2))
        
        # Access data through the model
        for std_name, std_data in model.standard_name.items():
            print(f"\nStandard Name: {std_name}")
            print(f"Units: {std_data.units}")
            for var_root, var_data in std_data.variable_root_name.items():
                print(f"  Variable Root: {var_root}")
                print(f"    Qualifier: {var_data.var_def_qualifier}")
                for brand_suffix, brand_data in var_data.branding_suffix.items():
                    print(f"    Branding Suffix: {brand_suffix}")
                    print(f"    Dimensions: {brand_data.dimensions}")
                    print(f"    Cell Methods: {brand_data.cell_methods}")
                    print(f"    Temporal Label: {brand_data.temporal_label}")
                    print(f"    Vertical Label: {brand_data.vertical_label}")
                    print(f"    Horizontal Label: {brand_data.horizontal_label}")
                    print(f"    Area Label: {brand_data.area_label}")
                    print(f"    Realm: {brand_data.realm}")
        
        # Demonstrate BrandedVariableDD usage
        print("\n" + "="*50)
        print("BRANDED VARIABLES:")
        print("="*50)
        branded_vars = model.get_branded_variables()
        for branded_var in branded_vars:
            print(f"\nCF Standard Name: {branded_var.cf_standard_name}")
            print(f"Variable: {branded_var.variable_root_name} -> {branded_var.branding_suffix_name}")
            print(f"Description: {branded_var.brand_description.strip()}")
            print(f"Dimensions: {', '.join(branded_var.dimensions)}")
            print(f"Labels: T={branded_var.temporal_label}, V={branded_var.vertical_label}, H={branded_var.horizontal_label}, A={branded_var.area_label}")
        
        # Demonstrate reverse lookup functionality
        print("\n" + "="*60)
        print("REVERSE LOOKUP EXAMPLES:")
        print("="*60)
        
        # Test reverse lookup with known values
        test_cases = [
            ("ta", "tpt", "l", "hxy", "u"),
            ("tas", "tpt", "h2m", "hxys", "u"),
            ("ta700", "tavg", "700hPa", "hxy", "air"),
        ]
        
        for var_root, temp, vert, horiz, area in test_cases:
            print(f"\nLooking up: {var_root} + T:{temp} + V:{vert} + H:{horiz} + A:{area}")
            
            # Method 1: Find just the CF standard name
            cf_name = model.find_cf_standard_name(var_root, temp, vert, horiz, area)
            print(f"  CF Standard Name: {cf_name}")
            
            # Method 2: Find complete branded variable
            branded_var = model.find_branded_variable(var_root, temp, vert, horiz, area)
            if branded_var:
                print(f"  Full Variable: {branded_var.branding_suffix_name}")
                print(f"  Description: {branded_var.brand_description.strip()}")
            else:
                print("  Not found!")
        
        # Show lookup index for debugging
        print(f"\n" + "="*60)
        print("LOOKUP INDEX (first 5 entries):")
        print("="*60)
        lookup_index = model.build_reverse_lookup_index()
        for i, (key, cf_name) in enumerate(lookup_index.items()):
            if i >= 5:
                break
            print(f"  {key} -> {cf_name}")
        print(f"  ... and {len(lookup_index) - 5} more entries")
        
    else:
        print("No sample file found. Run from the correct directory.")