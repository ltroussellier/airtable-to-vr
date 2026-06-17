"""
Pydantic models for Variable Registry and ESGVoc integration.

Contains all data models for both the hierarchical structure and
the ESGVoc Option 2 (Structured Mapping) implementation.
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


# Original hierarchical models
class BrandingSuffix(BaseModel):
    """Represents a branding suffix with all its metadata."""
    brand_description: str
    bn_status: str
    dimensions: List[str]
    cell_methods: str
    cell_measures: str = ""
    history: str = ""
    temporal_label: str
    vertical_label: str
    horizontal_label: str
    area_label: str
    realm: str


class VariableRoot(BaseModel):
    """Represents a variable root with its qualifier and branding suffixes."""
    var_def_qualifier: str
    branding_suffix: Dict[str, BrandingSuffix]


class BrandedVariableDD(BaseModel):
    """Data descriptor for a branded variable - flattened representation."""
    cf_standard_name: str
    variable_root_name: str
    var_def_qualifier: str
    cell_methods: str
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
    def from_variable_root_and_suffix(
        cls,
        cf_standard_name: str,
        variable_root_name: str,
        variable_root: VariableRoot,
        suffix_name: str,
        suffix: BrandingSuffix
    ) -> 'BrandedVariableDD':
        """Create a BrandedVariableDD from variable root and suffix components."""
        return cls(
            cf_standard_name=cf_standard_name,
            variable_root_name=variable_root_name,
            var_def_qualifier=variable_root.var_def_qualifier,
            cell_methods=suffix.cell_methods,
            branding_suffix_name=suffix_name,
            brand_description=suffix.brand_description,
            bn_status=suffix.bn_status,
            dimensions=suffix.dimensions,
            temporal_label=suffix.temporal_label,
            vertical_label=suffix.vertical_label,
            horizontal_label=suffix.horizontal_label,
            area_label=suffix.area_label,
            realm=suffix.realm
        )
    
    def get_lookup_key(self) -> str:
        """Generate a lookup key for this branded variable."""
        return f"{self.variable_root_name}_{self.branding_suffix_name}"


class StandardName(BaseModel):
    """Represents a CF standard name with its units and variable roots."""
    units: str
    sn_status: str
    variable_root_name: Dict[str, VariableRoot]


class TransformedData(BaseModel):
    """Main container for transformed hierarchical data."""
    standard_name: Dict[str, StandardName]
    
    @classmethod
    def from_json_data(cls, json_data: Dict[str, Any]) -> 'TransformedData':
        """Create TransformedData from raw JSON data."""
        return cls(**json_data)
    
    def get_branded_variables(self) -> List[BrandedVariableDD]:
        """Get all branded variables as a flat list."""
        branded_vars = []
        
        for cf_name, std_name in self.standard_name.items():
            for var_root_name, var_root in std_name.variable_root_name.items():
                for suffix_name, suffix in var_root.branding_suffix.items():
                    branded_var = BrandedVariableDD.from_variable_root_and_suffix(
                        cf_standard_name=cf_name,
                        variable_root_name=var_root_name,
                        variable_root=var_root,
                        suffix_name=suffix_name,
                        suffix=suffix
                    )
                    branded_vars.append(branded_var)
        
        return branded_vars
    
    def build_reverse_lookup_index(self) -> Dict[str, str]:
        """Build a reverse lookup index from branded variable keys to CF standard names."""
        lookup_index = {}
        
        for cf_name, std_name in self.standard_name.items():
            for var_root_name, var_root in std_name.variable_root_name.items():
                for suffix_name in var_root.branding_suffix.keys():
                    key = f"{var_root_name}_{suffix_name}"
                    lookup_index[key] = cf_name
        
        return lookup_index
    
    def find_cf_standard_name(self, lookup_key: str) -> Optional[str]:
        """Find CF standard name for a given lookup key."""
        index = self.build_reverse_lookup_index()
        return index.get(lookup_key)
    
    def find_branded_variable(self, lookup_key: str) -> Optional[BrandedVariableDD]:
        """Find a branded variable by its lookup key."""
        branded_vars = self.get_branded_variables()
        for var in branded_vars:
            if var.get_lookup_key() == lookup_key:
                return var
        return None


# ESGVoc Integration Models (Option 2: Structured Mapping)

class RootVariableDD(BaseModel):
    """Reference to a variable root within a Variable Registry."""
    variable_root_name: str
    var_def_qualifier: str
    branded_variables: List[str]


class VariableCFDD(BaseModel):
    """Variable Registry following Option 2 structured mapping approach."""
    id: str
    type: str = "variable_registry"
    drs_name: str
    cf_standard_name: str
    units: str
    sn_status: str
    variable_roots: List[RootVariableDD]
    description: str
    
    def get_all_branded_variable_ids(self) -> List[str]:
        """Get all branded variable IDs from all variable roots."""
        all_ids = []
        for root in self.variable_roots:
            all_ids.extend(root.branded_variables)
        return all_ids


class BrandedVariable(BaseModel):
    """Individual branded variable for ESGVoc."""
    id: str
    type: str = "branded_variable"
    drs_name: str
    cf_standard_name: str
    variable_root_name: str
    branding_suffix_name: str
    description: str
    dimensions: List[str]
    cell_methods: str
    temporal_label_id: str
    vertical_label_id: str
    horizontal_label_id: str
    area_label_id: str
    realm: str


class TemporalLabel(BaseModel):
    """Temporal label definition."""
    id: str
    type: str = "temporal_label"
    drs_name: str
    description: str
    label: str


class VerticalLabel(BaseModel):
    """Vertical label definition."""
    id: str
    type: str = "vertical_label"
    regex: str
    description: str


class HorizontalLabel(BaseModel):
    """Horizontal label definition."""
    id: str
    type: str = "horizontal_label"
    drs_name: str
    description: str
    label: str


class AreaLabel(BaseModel):
    """Area label definition."""
    id: str
    type: str = "area_label"
    drs_name: str
    description: str
    label: str