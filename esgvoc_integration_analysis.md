# ESGVoc Integration Analysis: Branded Variables

## Table of Contents
1. [Current State](#current-state)
2. [Constraints & Requirements](#constraints--requirements)
3. [Integration Options](#integration-options)
4. [Option 1: Direct Mapping](#option-1-direct-mapping)
5. [Option 2: Structured Mapping](#option-2-structured-mapping)
6. [Option 3: Hybrid Approach](#option-3-hybrid-approach)
7. [Implementation Considerations](#implementation-considerations)

## Current State

### Hierarchical JSON Structure

Currently, `dynamic_resolver.py` generates hierarchical JSON files like `air_temperature.json`:

```json
{
  "standard_name": {
    "air_temperature": {
      "units": "K",
      "sn_status": "approved",
      "variable_root_name": {
        "ta": {
          "var_def_qualifier": "",
          "branding_suffix": {
            "tavg-p19-hxy-air": {
              "brand_description": "Air temperature on 19 pressure levels",
              "bn_status": "accepted",
              "dimensions": ["longitude", "latitude", "plev19", "time"],
              "cell_methods": "time: mean",
              "temporal_label": "tavg",
              "vertical_label": "p19",
              "horizontal_label": "hxy",
              "area_label": "air",
              "realm": "atmos"
            }
          }
        },
        "tas": {
          "var_def_qualifier": "",
          "branding_suffix": {
            "tavg-h2m-hxy-u": {
              "brand_description": "Temperature at surface",
              "bn_status": "accepted",
              "dimensions": ["longitude", "latitude", "time", "height2m"],
              "cell_methods": "area: time: mean",
              "temporal_label": "tavg",
              "vertical_label": "h2m",
              "horizontal_label": "hxy",
              "area_label": "u",
              "realm": "atmos"
            }
          }
        }
      }
    }
  }
}
```

### Current Pydantic Models

```mermaid
classDiagram
    class BrandingSuffix {
        +str brand_description
        +str bn_status
        +List[str] dimensions
        +str cell_methods
        +str cell_measures
        +str history
        +str temporal_label
        +str vertical_label
        +str horizontal_label
        +str area_label
        +str realm
    }

    class VariableRoot {
        +str var_def_qualifier
        +Dict[str, BrandingSuffix] branding_suffix
    }

    class BrandedVariableDD {
        +str cf_standard_name
        +str variable_root_name
        +str var_def_qualifier
        +str cell_methods
        +str branding_suffix_name
        +str brand_description
        +str bn_status
        +List[str] dimensions
        +str temporal_label
        +str vertical_label
        +str horizontal_label
        +str area_label
        +str realm
        +from_variable_root_and_suffix() BrandedVariableDD
        +get_lookup_key() str
    }

    class StandardName {
        +str units
        +str sn_status
        +Dict[str, VariableRoot] variable_root_name
    }

    class TransformedData {
        +Dict[str, StandardName] standard_name
        +from_json_data() TransformedData
        +get_branded_variables() List[BrandedVariableDD]
        +build_reverse_lookup_index() Dict[str, str]
        +find_cf_standard_name() Optional[str]
        +find_branded_variable() Optional[BrandedVariableDD]
    }

    VariableRoot --> BrandingSuffix : contains
    StandardName --> VariableRoot : contains
    TransformedData --> StandardName : contains
    BrandedVariableDD ..> VariableRoot : uses
    BrandedVariableDD ..> BrandingSuffix : uses
    TransformedData ..> BrandedVariableDD : creates
```

### Current ESGVoc Structure

ESGVoc currently has:
- `branded_variable/label.json` - methodology definition (CompositeTermDataDescriptor)
- `known_branded_variable/` - 500+ individual JSON files (PlainTermDataDescriptor)

Example current esgvoc file (`clt_tavg-z0-hxy-x.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "clt_tavg-z0-hxy-x",
  "description": "TBC (clashes in original table)",
  "dimensions": ["longitude", "latitude", "time"],
  "type": "known_branded_variable",
  "cell_methods": "area: time: mean",
  "variable": "clt",
  "label": "clt_tavg-z0-hxy-x",
  "drs_name": "clt_tavg-z0-hxy-x"
}
```

## Constraints & Requirements

### ESGVoc Requirements
1. **Individual validation**: Each term must be a separate `PlainTermDataDescriptor`
2. **Cross-references**: Terms should reference other terms by ID, not embed full objects
3. **Inheritance**: Must inherit from esgvoc base classes for compatibility
4. **JSON-LD context**: All terms need `@context` and standard fields

### Data Structure Requirements
1. **Multiple branded variables per root**: Variable roots can have multiple temporal/spatial variants
2. **Hierarchical relationships**: Preserve CF standard name → variable root → branded variable structure
3. **Label decomposition**: Extract and normalize temporal, vertical, horizontal, and area labels
4. **Reverse lookup**: Enable lookup from label combination to CF standard name
5. **Rich metadata**: Maintain all current fields (dimensions, cell_methods, descriptions, etc.)

### Integration Constraints
1. **Backward compatibility**: Existing `TransformedData` workflows must continue working
2. **Performance**: Efficient querying for both flat and structured access patterns
3. **Normalization**: Avoid data duplication while maintaining relationships
4. **Extensibility**: Support future additions of new label types or metadata

## Integration Options

We have three main approaches to integrate the hierarchical structure with esgvoc's individual term validation:

1. **Direct Mapping**: Flatten everything into simple lists
2. **Structured Mapping**: Preserve hierarchy with intermediate reference objects
3. **Hybrid Approach**: Provide both flat and structured access

## Option 1: Direct Mapping

### Architecture

```mermaid
classDiagram
    class VariableRegistry {
        +str id
        +str type
        +str drs_name
        +str cf_standard_name
        +str units
        +str sn_status
        +List[str] branded_variables
        +str description
        +from_transformed_data_entry() VariableRegistry
    }
    
    class BrandedVariable {
        +str id
        +str type
        +str cf_standard_name
        +str variable_root_name
        +str branding_suffix_name
        +str description
        +List[str] dimensions
        +str cell_methods
        +str temporal_label_id
        +str vertical_label_id
        +str horizontal_label_id
        +str area_label_id
        +str realm
    }
    
    class TemporalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class VerticalLabel {
        +str id
        +str type
        +str regex
        +str description
    }
    
    class HorizontalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class AreaLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    VariableRegistry --> BrandedVariable : references 10+ IDs
    BrandedVariable --> TemporalLabel : temporal_label_id
    BrandedVariable --> VerticalLabel : vertical_label_id
    BrandedVariable --> HorizontalLabel : horizontal_label_id
    BrandedVariable --> AreaLabel : area_label_id
```

### JSON Examples

**VariableRegistry** (`air_temperature.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "air_temperature",
  "type": "variable_registry",
  "drs_name": "air_temperature",
  "cf_standard_name": "air_temperature",
  "units": "K",
  "sn_status": "approved",
  "branded_variables": [
    "ta_tavg-p19-hxy-air",
    "ta_tpt-p19-hxy-air",
    "tas_tavg-h2m-hxy-u",
    "tasmax_tstat-h2m-hxy-u"
  ],
  "description": "Air temperature registry"
}
```

**BrandedVariable** (`ta_tavg-p19-hxy-air.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "ta_tavg-p19-hxy-air",
  "type": "branded_variable",
  "drs_name": "ta_tavg-p19-hxy-air",
  "cf_standard_name": "air_temperature",
  "variable_root_name": "ta",
  "branding_suffix_name": "tavg-p19-hxy-air",
  "description": "Air temperature on 19 pressure levels",
  "dimensions": ["longitude", "latitude", "plev19", "time"],
  "cell_methods": "time: mean",
  "temporal_label_id": "tavg",
  "vertical_label_id": "p19",
  "horizontal_label_id": "hxy",
  "area_label_id": "air",
  "realm": "atmos"
}
```

**TemporalLabel** (`tavg.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "tavg",
  "type": "temporal_label",
  "drs_name": "tavg",
  "description": "Time average",
  "label": "tavg"
}
```

### Pros
- **Simple structure**: Easy to understand and implement
- **Fast iteration**: Quick to iterate through all branded variables
- **Minimal complexity**: No intermediate reference objects
- **Direct queries**: Simple lookup by branded variable ID

### Cons
- **Loss of hierarchy**: Variable root relationships not immediately visible
- **Complex queries**: Difficult to find all variants of a variable root
- **Manual grouping**: Need additional logic to group by variable root
- **No structured access**: All access is through flat list iteration

### Use Cases
- Simple iteration over all branded variables
- Direct lookup by branded variable ID
- Systems that don't need variable root grouping
- Performance-critical flat access patterns

## Option 2: Structured Mapping

### Architecture

```mermaid
classDiagram
    class VariableRegistry {
        +str id
        +str type
        +str drs_name
        +str cf_standard_name
        +str units
        +str sn_status
        +List[VariableRootReference] variable_roots
        +str description
        +get_all_branded_variable_ids() List[str]
    }
    
    class VariableRootReference {
        +str variable_root_name
        +str var_def_qualifier
        +List[str] branded_variables
    }
    
    class BrandedVariable {
        +str id
        +str type
        +str cf_standard_name
        +str variable_root_name
        +str branding_suffix_name
        +str description
        +List[str] dimensions
        +str cell_methods
        +str temporal_label_id
        +str vertical_label_id
        +str horizontal_label_id
        +str area_label_id
        +str realm
    }
    
    class TemporalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class VerticalLabel {
        +str id
        +str type
        +str regex
        +str description
    }
    
    class HorizontalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class AreaLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    VariableRegistry --> VariableRootReference : contains 7 roots
    VariableRootReference --> BrandedVariable : references multiple IDs
    BrandedVariable --> TemporalLabel : temporal_label_id
    BrandedVariable --> VerticalLabel : vertical_label_id
    BrandedVariable --> HorizontalLabel : horizontal_label_id
    BrandedVariable --> AreaLabel : area_label_id
```

### JSON Examples

**VariableRegistry** (`air_temperature.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "air_temperature",
  "type": "variable_registry",
  "drs_name": "air_temperature",
  "cf_standard_name": "air_temperature",
  "units": "K",
  "sn_status": "approved",
  "variable_roots": [
    {
      "variable_root_name": "ta",
      "var_def_qualifier": "",
      "branded_variables": [
        "ta_tavg-p19-hxy-air",
        "ta_tpt-p19-hxy-air"
      ]
    },
    {
      "variable_root_name": "tas",
      "var_def_qualifier": "",
      "branded_variables": [
        "tas_tavg-h2m-hxy-u"
      ]
    },
    {
      "variable_root_name": "tasmax",
      "var_def_qualifier": "",
      "branded_variables": [
        "tasmax_tstat-h2m-hxy-u"
      ]
    }
  ],
  "description": "Air temperature registry"
}
```

**VariableRootReference** (embedded in VariableRegistry):
```json
{
  "variable_root_name": "ta",
  "var_def_qualifier": "",
  "branded_variables": [
    "ta_tavg-p19-hxy-air",
    "ta_tpt-p19-hxy-air"
  ]
}
```

### Pros
- **Preserves hierarchy**: Variable root structure is explicit and maintained
- **Structured queries**: Easy to find all variants of a variable root
- **Logical grouping**: Natural organization by variable root
- **Clear relationships**: Variable root to branded variable mapping is explicit

### Cons
- **Additional complexity**: Requires intermediate `VariableRootReference` objects
- **Nested access**: More complex to access individual branded variables
- **Extra processing**: Need to flatten for simple iteration use cases
- **Larger JSON**: More verbose structure with reference objects

### Use Cases
- Systems that need variable root grouping
- Queries for temporal/spatial variants of a variable
- Hierarchical data exploration
- Maintaining original data structure relationships

## Option 3: Hybrid Approach

### Architecture

```mermaid
classDiagram
    class VariableRegistry {
        +str id
        +str type
        +str drs_name
        +str cf_standard_name
        +str units
        +str sn_status
        +str description
        +List[str] branded_variables
        +Dict[str, List[str]] variable_roots
        +from_standard_name() VariableRegistry
        +get_branded_vars_for_root(root_name) List[str]
        +get_all_temporal_variations(root_name) List[str]
    }
    
    class BrandedVariable {
        +str id
        +str type
        +str cf_standard_name
        +str variable_root_name
        +str branding_suffix_name
        +str description
        +List[str] dimensions
        +str cell_methods
        +str temporal_label_id
        +str vertical_label_id
        +str horizontal_label_id
        +str area_label_id  
        +str realm
    }
    
    class TemporalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class VerticalLabel {
        +str id
        +str type
        +str regex
        +str description
    }
    
    class HorizontalLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    class AreaLabel {
        +str id
        +str type
        +str drs_name
        +str description
        +str label
    }
    
    VariableRegistry --> BrandedVariable : references 10+ IDs (flat)
    VariableRegistry --> BrandedVariable : maps root→multiple IDs
    BrandedVariable --> TemporalLabel : temporal_label_id
    BrandedVariable --> VerticalLabel : vertical_label_id
    BrandedVariable --> HorizontalLabel : horizontal_label_id
    BrandedVariable --> AreaLabel : area_label_id
```

### JSON Examples

**VariableRegistry** (`air_temperature.json`):
```json
{
  "@context": "000_context.jsonld",
  "id": "air_temperature",
  "type": "variable_registry",
  "drs_name": "air_temperature",
  "cf_standard_name": "air_temperature",
  "units": "K",
  "sn_status": "approved",
  "description": "Air temperature registry",
  "branded_variables": [
    "ta_tavg-p19-hxy-air",
    "ta_tpt-p19-hxy-air",
    "tas_tavg-h2m-hxy-u",
    "tasmax_tstat-h2m-hxy-u"
  ],
  "variable_roots": {
    "ta": [
      "ta_tavg-p19-hxy-air",
      "ta_tpt-p19-hxy-air"
    ],
    "tas": [
      "tas_tavg-h2m-hxy-u"
    ],
    "tasmax": [
      "tasmax_tstat-h2m-hxy-u"
    ]
  }
}
```

### Pros
- **Best of both worlds**: Supports both flat and structured access patterns
- **Flexible queries**: Fast flat iteration AND structured variable root queries
- **No data loss**: All relationships preserved without additional complexity
- **Performance optimized**: Both access patterns are O(1) or O(k) where k is small
- **Future-proof**: Can add more access patterns without breaking existing ones

### Cons
- **Data duplication**: Same branded variable IDs appear in both structures
- **Consistency maintenance**: Need to keep both structures in sync
- **Slightly larger JSON**: More verbose than single-structure approaches
- **Implementation complexity**: More complex validation and update logic

### Use Cases
- **Universal solution**: Works well for all query patterns
- **High-performance systems**: Need both flat and structured access
- **Complex applications**: Support multiple user interfaces and use cases
- **Future extensibility**: Unknown future requirements

## Implementation Considerations

### Migration Strategy

1. **Phase 1: Rename existing esgvoc structure**
   - `branded_variable/` → `possible_branded_variable/` (methodology)
   - `known_branded_variable/` → `branded_variable/` (individual instances)

2. **Phase 2: Enhance data models**
   - Update `KnownBrandedVariable` → `BrandedVariable` with full field set
   - Add cross-reference fields for label IDs
   - Create `VariableRegistry` model class

3. **Phase 3: Data pipeline modification**
   - Modify `dynamic_resolver.py` to output both formats:
     - Hierarchical JSON (existing)
     - Individual esgvoc JSON files (new)
   - Add label extraction and deduplication

4. **Phase 4: Cross-reference system**
   - Implement ID generation strategies
   - Create resolution methods for cross-references
   - Add validation for reference integrity

### Data Pipeline Flow

```
Airtable Data
     ↓
dynamic_resolver.py
     ↓
Hierarchical JSON Files
     ↓
TransformedData.export_to_esgvoc()
     ↓
┌─────────────────────────────────┐
│ ESGVoc Individual Term Files:   │
│ ├── variable_registry/          │
│ ├── branded_variable/           │
│ ├── temporal_label/             │
│ ├── vertical_label/             │
│ ├── horizontal_label/           │
│ └── area_label/                 │
└─────────────────────────────────┘
     ↓
ESGVoc Validation & Storage
```

### Cross-Reference Resolution

```python
# Example resolution methods
def resolve_branded_variables(registry: VariableRegistry, esgvoc_loader) -> List[BrandedVariable]:
    """Resolve branded variable IDs to full objects"""
    return [esgvoc_loader.load_branded_variable(id) for id in registry.branded_variables]

def resolve_labels(branded_var: BrandedVariable, esgvoc_loader) -> Dict[str, Any]:
    """Resolve label IDs to full label objects"""
    return {
        "temporal": esgvoc_loader.load_temporal_label(branded_var.temporal_label_id),
        "vertical": esgvoc_loader.load_vertical_label(branded_var.vertical_label_id),
        "horizontal": esgvoc_loader.load_horizontal_label(branded_var.horizontal_label_id),
        "area": esgvoc_loader.load_area_label(branded_var.area_label_id)
    }
```

### Recommendation

**Option 3 (Hybrid Approach)** is recommended because:

1. **Flexibility**: Supports all current and future use cases
2. **Performance**: Optimized for both flat and structured queries
3. **Compatibility**: Works with existing `TransformedData` workflows
4. **ESGVoc Integration**: Full compliance with esgvoc validation requirements
5. **Extensibility**: Easy to add new features without breaking changes

The slight complexity overhead is justified by the comprehensive functionality and future-proofing it provides.