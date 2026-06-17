"""
Pydantic models for V5 Flattened BrandedVariable approach.

This implementation uses a single, rich BrandedVariable model that contains
all necessary information, eliminating the need for intermediate reference
objects while maintaining the ability to simulate structured queries.
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class BrandedVariable(BaseModel):
    """
    Flattened BrandedVariable containing all information needed for ESGVoc.

    This single model replaces the need for separate registry, reference objects,
    and cross-references while maintaining all functionality from Option 2.
    """
    # ESGVoc required fields
    id: str = Field(description="Unique identifier, e.g., 'ta_tavg-p19-hxy-air'")
    type: str = Field(default="branded_variable", description="ESGVoc type identifier")
    drs_name: str = Field(description="DRS name, same as id")

    # CF Standard Name context (flattened from hierarchy)
    cf_standard_name: str = Field(description="CF standard name, e.g., 'air_temperature'")
    cf_units: str = Field(description="CF standard units, e.g., 'K'")
    cf_sn_status: str = Field(description="CF standard name status, e.g., 'approved'")

    # Variable Root context (flattened from hierarchy)
    variable_root_name: str = Field(description="Variable root name, e.g., 'ta'")
    var_def_qualifier: str = Field(default="", description="Variable definition qualifier")
    branding_suffix_name: str = Field(description="Branding suffix, e.g., 'tavg-p19-hxy-air'")

    # Variable metadata
    description: str = Field(description="Human-readable description")
    dimensions: List[str] = Field(description="NetCDF dimensions")
    cell_methods: str = Field(default="", description="CF cell_methods attribute")
    cell_measures: str = Field(default="", description="CF cell_measures attribute")
    history: str = Field(default="", description="Processing history")
    realm: str = Field(description="Earth system realm, e.g., 'atmos'")

    # Label components (embedded, not references)
    temporal_label: str = Field(description="Temporal label, e.g., 'tavg'")
    vertical_label: str = Field(description="Vertical label, e.g., 'p19'")
    horizontal_label: str = Field(description="Horizontal label, e.g., 'hxy'")
    area_label: str = Field(description="Area label, e.g., 'air'")

    # Status
    bn_status: str = Field(description="Branded variable status, e.g., 'accepted'")

    # Additional required fields from specifications
    positive_direction: str = Field(default="", description="Positive direction for the variable")

    def get_lookup_key(self) -> str:
        """Generate a lookup key for this branded variable."""
        return f"{self.variable_root_name}_{self.branding_suffix_name}"

    def matches_labels(self, temporal: str, vertical: str, horizontal: str, area: str) -> bool:
        """Check if this variable matches the given label combination."""
        return (
            self.temporal_label == temporal and
            self.vertical_label == vertical and
            self.horizontal_label == horizontal and
            self.area_label == area
        )

    @classmethod
    def from_hierarchical_data(
        cls,
        cf_standard_name: str,
        cf_units: str,
        cf_sn_status: str,
        variable_root_name: str,
        var_def_qualifier: str,
        branding_suffix_name: str,
        suffix_data: Dict[str, Any]
    ) -> 'BrandedVariable':
        """Create a BrandedVariable from hierarchical data structure."""
        variable_id = f"{variable_root_name}_{branding_suffix_name}"

        return cls(
            id=variable_id,
            drs_name=variable_id,
            cf_standard_name=cf_standard_name,
            cf_units=cf_units,
            cf_sn_status=cf_sn_status,
            variable_root_name=variable_root_name,
            var_def_qualifier=var_def_qualifier,
            branding_suffix_name=branding_suffix_name,
            description=suffix_data.get("brand_description", ""),
            dimensions=suffix_data.get("dimensions", []),
            cell_methods=suffix_data.get("cell_methods", ""),
            cell_measures=suffix_data.get("cell_measures", ""),
            history=suffix_data.get("history", ""),
            realm=suffix_data.get("realm", ""),
            temporal_label=suffix_data.get("temporal_label", ""),
            vertical_label=suffix_data.get("vertical_label", ""),
            horizontal_label=suffix_data.get("horizontal_label", ""),
            area_label=suffix_data.get("area_label", ""),
            bn_status=suffix_data.get("bn_status", ""),
            positive_direction=suffix_data.get("positive_direction", ""),
        )

    @classmethod
    def from_airtable_record(
        cls,
        record_fields: Dict[str, Any],
        cf_standard_name: str,
        cf_units: str,
        realm: str
    ) -> 'BrandedVariable':
        """Create a BrandedVariable directly from Airtable record fields."""
        # Extract branded name - this is the authoritative source for the variable ID
        branded_name = record_fields.get("Branded Variable Name", "")

        # Extract variable_root and branding_suffix from the Branded Variable Name
        # Format: {variable_root}_{branding_suffix} e.g., "arag_tavg-ols-hxy-sea"
        if "_" in branded_name:
            parts = branded_name.split("_", 1)  # Split only on first underscore
            variable_root = parts[0]
            branding_suffix = parts[1] if len(parts) > 1 else ""
        else:
            # Fallback to CMIP6 compound name if no branded name
            cmip6_compound = record_fields.get("CMIP6 Compound Name", "")
            variable_root = cmip6_compound.split(".")[-1] if cmip6_compound else ""
            branding_suffix = ""

        # Parse dimensions
        dimensions_str = record_fields.get("Dimensions", "")
        dimensions = [dim.strip() for dim in dimensions_str.split(",")] if dimensions_str else []

        # Get cell methods and measures, handling potential list values (unresolved linked fields)
        cell_methods = record_fields.get("Cell Methods", "")
        if isinstance(cell_methods, list):
            cell_methods = ""  # Default to empty if unresolved

        cell_measures = record_fields.get("Cell Measures", "")
        if isinstance(cell_measures, list):
            cell_measures = ""  # Default to empty if unresolved

        # Parse branding suffix into label components
        suffix_parts = branding_suffix.split("-") if branding_suffix else []
        temporal_label = suffix_parts[0] if len(suffix_parts) > 0 else ""
        vertical_label = suffix_parts[1] if len(suffix_parts) > 1 else ""
        horizontal_label = suffix_parts[2] if len(suffix_parts) > 2 else ""
        area_label = suffix_parts[3] if len(suffix_parts) > 3 else ""

        # Create variable ID
        variable_id = f"{variable_root}_{branding_suffix}"

        return cls(
            id=variable_id,
            drs_name=variable_id,
            cf_standard_name=cf_standard_name,
            cf_units=cf_units,
            cf_sn_status="approved",  # Default from dynamic_resolver
            variable_root_name=variable_root,
            var_def_qualifier="",  # Default from dynamic_resolver
            branding_suffix_name=branding_suffix,
            description=record_fields.get("Description", ""),
            dimensions=dimensions,
            cell_methods=cell_methods,
            cell_measures=cell_measures,
            history=f"{record_fields.get('createdTime', '')}: registered",
            realm=realm,
            temporal_label=temporal_label,
            vertical_label=vertical_label,
            horizontal_label=horizontal_label,
            area_label=area_label,
            bn_status="accepted",  # Default from dynamic_resolver
            positive_direction=record_fields.get("Positive Direction", ""),
        )


class QueryHelper:
    """
    Helper class to provide structured query capabilities on flattened BrandedVariable data.

    This simulates the structured access patterns from Option 2 without requiring
    intermediate reference objects.
    """

    def __init__(self, variables: List[BrandedVariable]):
        self.variables = variables
        self._cf_index = self._build_cf_index()
        self._root_index = self._build_root_index()
        self._reverse_lookup = self._build_reverse_lookup()

    def _build_cf_index(self) -> Dict[str, List[BrandedVariable]]:
        """Build index of variables by CF standard name."""
        index = {}
        for var in self.variables:
            cf_name = var.cf_standard_name
            if cf_name not in index:
                index[cf_name] = []
            index[cf_name].append(var)
        return index

    def _build_root_index(self) -> Dict[str, Dict[str, List[BrandedVariable]]]:
        """Build nested index: cf_name -> variable_root -> variables."""
        index = {}
        for var in self.variables:
            cf_name = var.cf_standard_name
            root_name = var.variable_root_name

            if cf_name not in index:
                index[cf_name] = {}
            if root_name not in index[cf_name]:
                index[cf_name][root_name] = []

            index[cf_name][root_name].append(var)
        return index

    def _build_reverse_lookup(self) -> Dict[str, str]:
        """Build reverse lookup from variable key to CF standard name."""
        return {var.get_lookup_key(): var.cf_standard_name for var in self.variables}

    def get_by_standard_name(self, cf_standard_name: str) -> List[BrandedVariable]:
        """Get all variables for a CF standard name."""
        return self._cf_index.get(cf_standard_name, [])

    def get_by_variable_root(self, cf_standard_name: str, variable_root_name: str) -> List[BrandedVariable]:
        """Get all variables for a specific variable root within a CF standard name."""
        return self._root_index.get(cf_standard_name, {}).get(variable_root_name, [])

    def group_by_variable_root(self, cf_standard_name: str) -> Dict[str, List[BrandedVariable]]:
        """Group variables by variable root for a CF standard name (simulates Option 2 structure)."""
        return self._root_index.get(cf_standard_name, {})

    def get_temporal_variations(self, cf_standard_name: str, variable_root_name: str) -> List[BrandedVariable]:
        """Get all temporal variations of a specific variable root."""
        return self.get_by_variable_root(cf_standard_name, variable_root_name)

    def find_by_labels(self, temporal: str, vertical: str, horizontal: str, area: str) -> Optional[BrandedVariable]:
        """Find a variable by its label combination."""
        for var in self.variables:
            if var.matches_labels(temporal, vertical, horizontal, area):
                return var
        return None

    def find_cf_standard_name(self, lookup_key: str) -> Optional[str]:
        """Find CF standard name for a lookup key."""
        return self._reverse_lookup.get(lookup_key)

    def find_branded_variable(self, lookup_key: str) -> Optional[BrandedVariable]:
        """Find a branded variable by its lookup key."""
        for var in self.variables:
            if var.get_lookup_key() == lookup_key:
                return var
        return None

    def get_all_cf_standard_names(self) -> List[str]:
        """Get all unique CF standard names."""
        return list(self._cf_index.keys())

    def get_variable_roots_for_cf(self, cf_standard_name: str) -> List[str]:
        """Get all variable root names for a CF standard name."""
        return list(self._root_index.get(cf_standard_name, {}).keys())


class BrandedVariableCollection(BaseModel):
    """
    Collection of BrandedVariable objects with built-in query capabilities.

    This provides a convenient container that combines data storage with
    the QueryHelper functionality.
    """
    variables: List[BrandedVariable] = Field(default_factory=list)

    def __post_init__(self):
        """Initialize query helper after model creation."""
        self._query_helper = QueryHelper(self.variables)

    @property
    def query(self) -> QueryHelper:
        """Access to query helper functionality."""
        if not hasattr(self, '_query_helper'):
            self._query_helper = QueryHelper(self.variables)
        return self._query_helper

    def add_variable(self, variable: BrandedVariable):
        """Add a variable and refresh query helper."""
        self.variables.append(variable)
        self._query_helper = QueryHelper(self.variables)

    def export_to_esgvoc_files(self, output_dir: str):
        """Export all variables as individual ESGVoc JSON files."""
        import json
        import os

        branded_var_dir = os.path.join(output_dir, "branded_variable")
        os.makedirs(branded_var_dir, exist_ok=True)

        for var in self.variables:
            # Add ESGVoc context
            esgvoc_data = {
                "@context": "000_context.jsonld",
                **var.model_dump()
            }

            filename = f"{var.id}.json"
            filepath = os.path.join(branded_var_dir, filename)

            with open(filepath, 'w') as f:
                json.dump(esgvoc_data, f, indent=2)

    @classmethod
    def from_hierarchical_json(cls, json_data: Dict[str, Any]) -> 'BrandedVariableCollection':
        """Create collection from hierarchical JSON data (like from V1)."""
        variables = []

        for cf_name, std_name_data in json_data.get("standard_name", {}).items():
            cf_units = std_name_data.get("units", "")
            cf_sn_status = std_name_data.get("sn_status", "")

            for var_root_name, var_root_data in std_name_data.get("variable_root_name", {}).items():
                var_def_qualifier = var_root_data.get("var_def_qualifier", "")

                for suffix_name, suffix_data in var_root_data.get("branding_suffix", {}).items():
                    branded_var = BrandedVariable.from_hierarchical_data(
                        cf_standard_name=cf_name,
                        cf_units=cf_units,
                        cf_sn_status=cf_sn_status,
                        variable_root_name=var_root_name,
                        var_def_qualifier=var_def_qualifier,
                        branding_suffix_name=suffix_name,
                        suffix_data=suffix_data
                    )
                    variables.append(branded_var)

        return cls(variables=variables)
