# V4 Data Processing Report

**Processing Date**: 2025-07-03 15:13:13
**Source Version**: 1.2.2b (representing v1.2.1b)
**Total Rows Processed**: 2533

---

## Section A: Status Filtering Results

- **Total rows processed**: 2533
- **Rows removed due to status**: 666
- **Rows removed due to validation failure**: 6
- **Rows removed due to processing errors**: 0
- **Valid rows retained**: 1861

### Detailed Analysis of Invalidate Groups (672 Filtered Records)

#### Breakdown by Rejection Reason:

- **Status Filtered**: 666 records
- **Validation Failed**: 6 records

#### Status Filtered Analysis (666 records)

**Status Distribution:**

- **Rejected**: 666 records

**Common Patterns in Rejected Records:**

- Missing only Branded Variable Name: 649 records
- No Branded Variable Name: 659 records
- Missing 2 required fields: 10 records
- No Physical Parameter: 10 records

**Sample Rejected Records with Context:**

**Record 1** (ID: `rec08X4uO5xpYB5Af`):
- Status: `Rejected`
- Branded Variable Name: ``
- Missing Required Fields: ['Branded Variable Name']
- Has Physical Parameter: True
- Has CMIP6/CMIP7 Compound: True
- Variable Status: ``

**Record 2** (ID: `rec0DQ5ondumwI3du`):
- Status: `Rejected`
- Branded Variable Name: ``
- Missing Required Fields: ['Branded Variable Name']
- Has Physical Parameter: True
- Has CMIP6/CMIP7 Compound: True
- Variable Status: ``

**Record 3** (ID: `rec0EoAcT9CLZ7rE7`):
- Status: `Rejected`
- Branded Variable Name: ``
- Missing Required Fields: ['Branded Variable Name']
- Has Physical Parameter: True
- Has CMIP6/CMIP7 Compound: True
- Variable Status: ``


#### Validation Failed Analysis (6 records)

**Validation Issue Distribution:**

- Missing Branding Suffix Name: 6 records

**Sample Validation Failures with Context:**

**Record 1** (ID: `rec8dpbi3z8gIsrqY`):
- Branded Variable Name: ``
- Validation Issues: ['missing_branding_suffix_name']
- Linked Field Issues: ['No Branded Variable Name to derive branding suffix']
- Has Physical Parameter: True
- Physical Parameter Count: 1

**Record 2** (ID: `rec9RzksRvE28criA`):
- Branded Variable Name: ``
- Validation Issues: ['missing_branding_suffix_name']
- Linked Field Issues: ['No Branded Variable Name to derive branding suffix']
- Has Physical Parameter: True
- Physical Parameter Count: 1

**Record 3** (ID: `recVwcWkwIuqS0XBM`):
- Branded Variable Name: ``
- Validation Issues: ['missing_branding_suffix_name']
- Linked Field Issues: ['No Branded Variable Name to derive branding suffix']
- Has Physical Parameter: True
- Physical Parameter Count: 1


## Section B: JSON File Output

- **Number of JSON files generated**: 1861
- **Output directory**: `V4_output/branded_variable_json`

### Sample Generated Files

- `abs550so4_tavg-u-hxy-u.json`
- `friver_tavg-u-hxy-sea.json`
- `siflswutop_tavg-u-hxy-si.json`
- `obvfsq_tavg-l-hxy-sea.json`
- `xvelmean_tavg-u-hxy-is.json`
- `o2_tavg-l-hxy-sea.json`
- `psl_tavg-u-hxy-u.json`
- `sitempsnic_tavg-u-hxy-si.json`
- `lwsnl_tavg-u-hxy-lnd.json`
- `icem_tavg-u-hxy-is.json`
- ... and 1851 more files

## Section C: Duplicate Analysis

- **Number of duplicate branded_variable_names found**: 318

### Why Duplicates Exist?

Duplicates occur when multiple records generate the same `branded_variable_name` (ID). 
This can happen due to:
- Different records with same variable root and branding suffix
- Data inconsistencies in source records
- Different CF standard names mapping to same variable structure
- Variations in processing metadata (cell_methods, cell_measures)
- Different coordinate systems for the same physical variable

### Comprehensive Duplicate Analysis by Category

All 318 duplicate groups have been analyzed and categorized:

#### Cell Methods Differences (2 groups)

**Examples from this category:**

- `simpthick_tavg-u-hxy-si` (2 records) - differs in: cell_methods
- `sirdgthick_tavg-u-hxy-sir` (2 records) - differs in: cell_methods

#### Cell Processing Metadata Differences (5 groups)

These duplicates differ in cell processing metadata (cell_methods and/or cell_measures).
**Examples:**

**siflswutop_tavg-u-hxy-si**:
- Count: 2 records
  - Cell Methods: ['area: time: mean where sea_ice (mask=siconca)', 'area: time: mean where sea_ice (mask=siconc)']
  - Cell Measures: ['area: areacello', 'area: areacella']

**sifllattop_tavg-u-hxy-si**:
- Count: 2 records
  - Cell Methods: ['area: time: mean where sea_ice (mask=siconca)', 'area: time: mean where sea_ice (mask=siconc)']
  - Cell Measures: ['area: areacella', 'area: areacello']

**siflsenstop_tavg-u-hxy-si**:
- Count: 2 records
  - Cell Methods: ['area: time: mean where sea_ice (mask=siconca)', 'area: time: mean where sea_ice (mask=siconc)']
  - Cell Measures: ['area: areacella', 'area: areacello']

... and 2 more in this category

#### Description Differences Only (108 groups)

These duplicates differ only in their description text (usually minor formatting/capitalization).
**Examples with description differences:**

**friver_tavg-u-hxy-sea**:
- Count: 2 records
  - Description 1: "Computed as the river flux of water into the ocean divided by the area of the oc..."
  - Description 2: "computed as the river flux of water into the ocean divided by the area of the oc..."

**psl_tavg-u-hxy-u**:
- Count: 3 records
  - Description 1: "Sea Level Pressure
"
  - Description 2: "not, in general, the same as surface pressure
"

**lwsnl_tavg-u-hxy-lnd**:
- Count: 2 records
  - Description 1: "liquid\_water\_content\_of\_snow\_layer
"
  - Description 2: "where land over land: this is computed as the total mass of liquid water contain..."

... and 105 more in this category

#### Spatial Dimension Differences (39 groups)

These duplicates differ in their spatial dimensions (different coordinate systems).
**Examples with dimension differences:**

**xvelmean_tavg-u-hxy-is**:
- Count: 2 records
  - Dimensions 1: ['time', 'xant', 'yant']
  - Dimensions 2: ['time', 'xgre', 'ygre']

**icem_tavg-u-hxy-is**:
- Count: 2 records
  - Dimensions 1: ['time', 'xant', 'yant']
  - Dimensions 2: ['time', 'xgre', 'ygre']

**sbl_tavg-u-hxy-is**:
- Count: 2 records
  - Dimensions 1: ['time', 'xant', 'yant']
  - Dimensions 2: ['time', 'xgre', 'ygre']

... and 36 more in this category

#### Identical Records (121 groups)

These are true duplicates with no differences between records.
**Examples:**

- `sitempsnic_tavg-u-hxy-si` (2 identical records)
- `areacellg_ti-u-hxy-u` (2 identical records)
- `tauu_tavg-u-hxy-u` (2 identical records)
- `utendogw_tavg-p39-hy-air` (2 identical records)
- `sisaltmass_tavg-u-hxy-si` (2 identical records)
- ... and 116 more identical groups

#### Major Field Differences (2 groups)

**Examples from this category:**

- `so2_tavg-u-hm-u` (2 records) - differs in: description, dimensions, cell_methods, cell_measures
- `tsn_tavg-u-hxy-lnd` (4 records) - differs in: description, dimensions, cell_methods, cell_measures

#### Minor Field Differences (41 groups)

**Examples from this category:**

- `rsds_tavg-u-hxy-u` (5 records) - differs in: description, positive_direction
- `tasmax_tstat-h2m-hxy-u` (2 records) - differs in: description, dimensions, cell_methods
- `prsn_tavg-u-hxy-u` (4 records) - differs in: description, positive_direction
- ... and 38 more in this category

### Detailed Examples of Different Duplicate Types

#### Example 1: `sitempsnic_tavg-u-hxy-si` (Identical Records)

**Count**: 2 records with same ID

**No differences found** - records are identical

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `sea_ice_surface_temperature`
- Variable Root: `sitempsnic`
- Branding Suffix: `tavg-u-hxy-si`
- Description: `Mean temperature at the snow-ice interface. This is the surface temperature of ice where snow thickn...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where sea_ice (mask=siconc)`
- Cell Measures: `area: areacello`

**Record 2**:
- CF Standard Name: `sea_ice_surface_temperature`
- Variable Root: `sitempsnic`
- Branding Suffix: `tavg-u-hxy-si`
- Description: `Mean temperature at the snow-ice interface. This is the surface temperature of ice where snow thickn...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where sea_ice (mask=siconc)`
- Cell Measures: `area: areacello`

---

#### Example 2: `areacellg_ti-u-hxy-u` (Identical Records)

**Count**: 2 records with same ID

**No differences found** - records are identical

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `cell_area`
- Variable Root: `areacellg`
- Branding Suffix: `ti-u-hxy-u`
- Description: `Cell areas any grid used to report ice sheet variables. These cell areas should be defined to enable...`
- Dimensions: `['longitude', 'latitude']`
- Realm: ``
- Cell Methods: `area: sum`
- Cell Measures: ``

**Record 2**:
- CF Standard Name: `cell_area`
- Variable Root: `areacellg`
- Branding Suffix: `ti-u-hxy-u`
- Description: `Cell areas any grid used to report ice sheet variables. These cell areas should be defined to enable...`
- Dimensions: `['longitude', 'latitude']`
- Realm: ``
- Cell Methods: `area: sum`
- Cell Measures: ``

---

#### Example 3: `friver_tavg-u-hxy-sea` (Description Differences Only)

**Count**: 2 records with same ID

**Differences found in these fields**:

- **description**: [Values too long to display - 2 different values]

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `water_flux_into_sea_water_from_rivers`
- Variable Root: `friver`
- Branding Suffix: `tavg-u-hxy-sea`
- Description: `computed as the river flux of water into the ocean divided by the area of the ocean portion of the g...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: mean where sea time: mean`
- Cell Measures: `area: areacello`

**Record 2**:
- CF Standard Name: `water_flux_into_sea_water_from_rivers`
- Variable Root: `friver`
- Branding Suffix: `tavg-u-hxy-sea`
- Description: `Computed as the river flux of water into the ocean divided by the area of the ocean portion of the g...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: mean where sea time: mean`
- Cell Measures: `area: areacello`

---

#### Example 4: `psl_tavg-u-hxy-u` (Description Differences Only)

**Count**: 3 records with same ID

**Differences found in these fields**:

- **description**: ['Sea Level Pressure\n', 'not, in general, the same as surface pressure\n']

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `air_pressure_at_mean_sea_level`
- Variable Root: `psl`
- Branding Suffix: `tavg-u-hxy-u`
- Description: `not, in general, the same as surface pressure
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean`
- Cell Measures: `area: areacella`

**Record 2**:
- CF Standard Name: `air_pressure_at_mean_sea_level`
- Variable Root: `psl`
- Branding Suffix: `tavg-u-hxy-u`
- Description: `Sea Level Pressure
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean`
- Cell Measures: `area: areacella`

---

#### Example 5: `xvelmean_tavg-u-hxy-is` (Spatial Dimension Differences)

**Count**: 2 records with same ID

**Differences found in these fields**:

- **dimensions**: ["['time', 'xant', 'yant']", "['time', 'xgre', 'ygre']"]

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `land_ice_vertical_mean_x_velocity`
- Variable Root: `xvelmean`
- Branding Suffix: `tavg-u-hxy-is`
- Description: `The vertical mean land ice velocity is the average from the bedrock to the surface of the ice
`
- Dimensions: `['xgre', 'ygre', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where ice_sheet`
- Cell Measures: `area: areacellg`

**Record 2**:
- CF Standard Name: `land_ice_vertical_mean_x_velocity`
- Variable Root: `xvelmean`
- Branding Suffix: `tavg-u-hxy-is`
- Description: `The vertical mean land ice velocity is the average from the bedrock to the surface of the ice
`
- Dimensions: `['xant', 'yant', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where ice_sheet`
- Cell Measures: `area: areacellg`

---

#### Example 6: `icem_tavg-u-hxy-is` (Spatial Dimension Differences)

**Count**: 2 records with same ID

**Differences found in these fields**:

- **dimensions**: ["['time', 'xant', 'yant']", "['time', 'xgre', 'ygre']"]

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `land_ice_surface_melt_flux`
- Variable Root: `icem`
- Branding Suffix: `tavg-u-hxy-is`
- Description: `Loss of ice mass resulting from surface melting. Computed as the total surface melt water on the lan...`
- Dimensions: `['xgre', 'ygre', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where ice_sheet`
- Cell Measures: `area: areacellg`

**Record 2**:
- CF Standard Name: `land_ice_surface_melt_flux`
- Variable Root: `icem`
- Branding Suffix: `tavg-u-hxy-is`
- Description: `Loss of ice mass resulting from surface melting. Computed as the total surface melt water on the lan...`
- Dimensions: `['xant', 'yant', 'time']`
- Realm: ``
- Cell Methods: `area: time: mean where ice_sheet`
- Cell Measures: `area: areacellg`

---

## Summary

✅ **Successfully processed 2533 rows**
📊 **Generated 1861 JSON files**
🚫 **Filtered out 672 records**
🔄 **Found 318 duplicate IDs**

Processing completed successfully! All files are ready for use in the Variable Registry.
