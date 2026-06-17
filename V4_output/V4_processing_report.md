# V4 Data Processing Report

**Processing Date**: 2026-02-11 09:51:49
**Source Version**: None (representing v1.2.1b)
**Total Rows Processed**: 1974

---

## Section A: Status Filtering Results

- **Total rows processed**: 1974
- **Rows removed due to status**: 0
- **Rows removed due to validation failure**: 0
- **Rows removed due to processing errors**: 0
- **Valid rows retained**: 1974

### Detailed Analysis of Invalidate Groups (672 Filtered Records)

#### Breakdown by Rejection Reason:


## Section B: JSON File Output

- **Number of JSON files generated**: 1974
- **Output directory**: `V4_output/branded_variable_json`

### Sample Generated Files

- `cliviSouth30_tavg-u-hxy-u.json`
- `ccn02_tavg-al-hxy-u.json`
- `hfgeoubed_tavg-u-hxy-gis.json`
- `hfxint_tavg-u-hxy-sea.json`
- `mrso100_tavg-d100cm-hxy-lnd.json`
- `fNfert_tavg-u-hxy-lnd.json`
- `utendwtem_tavg-p39-hy-air.json`
- `sivol_tavg-u-hxy-si.json`
- `flashrate_tavg-u-hxy-u.json`
- `epfy_tavg-p39-hy-air.json`
- ... and 1964 more files

## Section C: Duplicate Analysis

- **Number of duplicate branded_variable_names found**: 305

### Why Duplicates Exist?

Duplicates occur when multiple records generate the same `branded_variable_name` (ID). 
This can happen due to:
- Different records with same variable root and branding suffix
- Data inconsistencies in source records
- Different CF standard names mapping to same variable structure
- Variations in processing metadata (cell_methods, cell_measures)
- Different coordinate systems for the same physical variable

### Comprehensive Duplicate Analysis by Category

All 305 duplicate groups have been analyzed and categorized:

#### Description Differences Only (139 groups)

These duplicates differ only in their description text (usually minor formatting/capitalization).
**Examples with description differences:**

**epfy_tavg-p39-hy-air**:
- Count: 2 records
  - Description 1: "zonal mean; hence YZT
"
  - Description 2: "Transformed Eulerian Mean Diagnostics Meridional component Fy of Eliassen-Palm (..."

**litempbotgr_tavg-u-hxy-gis**:
- Count: 4 records
  - Description 1: "quantity averaged over grounded land ice
"
  - Description 2: "quantity averaged over grounded ice sheet
"

**litemptop_tavg-u-hxy-is**:
- Count: 4 records
  - Description 1: "quantity averaged over ice sheet (grounded ice sheet and floating ice shelf) onl..."
  - Description 2: "quantity averaged over ice sheet only, to avoid contamination from other surface..."

... and 136 more in this category

#### Identical Records (161 groups)

These are true duplicates with no differences between records.
**Examples:**

- `hfgeoubed_tavg-u-hxy-gis` (2 identical records)
- `hfxint_tavg-u-hxy-sea` (2 identical records)
- `flashrate_tavg-u-hxy-u` (2 identical records)
- `tdps_tavg-h2m-hxy-u` (2 identical records)
- `ua_tavg-al-hxy-u` (2 identical records)
- ... and 156 more identical groups

#### General Metadata Differences (2 groups)

**Examples from this category:**

- `tas_tavg-h2m-hxy-u` (5 records) - differs in: description, realm
- `tasSouth30_tavg-h2m-hxy-u` (2 records) - differs in: description, realm

#### Minor Field Differences (3 groups)

**Examples from this category:**

- `sftgrf_tavg-u-hxy-u` (3 records) - differs in: description, cell_measures
- `sftgif_tavg-u-hxy-u` (3 records) - differs in: description, cell_measures
- `sftflf_tavg-u-hxy-u` (3 records) - differs in: description, cell_measures

### Detailed Examples of Different Duplicate Types

#### Example 1: `hfgeoubed_tavg-u-hxy-gis` (Identical Records)

**Count**: 2 records with same ID

**No differences found** - records are identical

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `recaCsbcR9VzAzTl2`
- Variable Root: `hfgeoubed`
- Branding Suffix: `tavg-u-hxy-gis`
- Description: `Geothermal Heat Flux Beneath Land Ice
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recgk8mjgbwdrpii6`
- Cell Methods: `area: time: mean where grounded_ice_sheet (mask=sfgrlf)`
- Cell Measures: `area: areacellg`

**Record 2**:
- CF Standard Name: `recaCsbcR9VzAzTl2`
- Variable Root: `hfgeoubed`
- Branding Suffix: `tavg-u-hxy-gis`
- Description: `Geothermal Heat Flux Beneath Land Ice
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recgk8mjgbwdrpii6`
- Cell Methods: `area: time: mean where grounded_ice_sheet (mask=sfgrlf)`
- Cell Measures: `area: areacellg`

---

#### Example 2: `hfxint_tavg-u-hxy-sea` (Identical Records)

**Count**: 2 records with same ID

**No differences found** - records are identical

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `recTgIsqaM5olC10e`
- Variable Root: `hfxint`
- Branding Suffix: `tavg-u-hxy-sea`
- Description: `Ocean heat x transport vertically integrated over the whole ocean depth. Contains all contributions ...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recuqwitnuz01hp2f`
- Cell Methods: `area: mean where sea depth: sum where sea (over entire ocean column) time: mean`
- Cell Measures: `area: areacello`

**Record 2**:
- CF Standard Name: `recTgIsqaM5olC10e`
- Variable Root: `hfxint`
- Branding Suffix: `tavg-u-hxy-sea`
- Description: `Ocean heat x transport vertically integrated over the whole ocean depth. Contains all contributions ...`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recuqwitnuz01hp2f`
- Cell Methods: `area: mean where sea depth: sum where sea (over entire ocean column) time: mean`
- Cell Measures: `area: areacello`

---

#### Example 3: `epfy_tavg-p39-hy-air` (Description Differences Only)

**Count**: 2 records with same ID

**Differences found in these fields**:

- **description**: [Values too long to display - 2 different values]

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `recdI0oJBbqTqawHV`
- Variable Root: `epfy`
- Branding Suffix: `tavg-p39-hy-air`
- Description: `Transformed Eulerian Mean Diagnostics Meridional component Fy of Eliassen-Palm (EP) flux (Fy, Fz) de...`
- Dimensions: `['latitude', 'plev39', 'time']`
- Realm: `rec6a5499xjqntcdv`
- Cell Methods: `longitude: time: mean where air`
- Cell Measures: ``

**Record 2**:
- CF Standard Name: `recdI0oJBbqTqawHV`
- Variable Root: `epfy`
- Branding Suffix: `tavg-p39-hy-air`
- Description: `zonal mean; hence YZT
`
- Dimensions: `['latitude', 'plev39', 'time']`
- Realm: `rec6a5499xjqntcdv`
- Cell Methods: `longitude: time: mean where air`
- Cell Measures: ``

---

#### Example 4: `litempbotgr_tavg-u-hxy-gis` (Description Differences Only)

**Count**: 4 records with same ID

**Differences found in these fields**:

- **description**: ['quantity averaged over grounded land ice\n', 'quantity averaged over grounded ice sheet\n']

**Side-by-side Comparison**:

**Record 1**:
- CF Standard Name: `recAnDu5pDsVHOqOf`
- Variable Root: `litempbotgr`
- Branding Suffix: `tavg-u-hxy-gis`
- Description: `quantity averaged over grounded land ice
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recgk8mjgbwdrpii6`
- Cell Methods: `area: time: mean where grounded_ice_sheet (mask=sfgrlf)`
- Cell Measures: `area: areacellg`

**Record 2**:
- CF Standard Name: `recAnDu5pDsVHOqOf`
- Variable Root: `litempbotgr`
- Branding Suffix: `tavg-u-hxy-gis`
- Description: `quantity averaged over grounded ice sheet
`
- Dimensions: `['longitude', 'latitude', 'time']`
- Realm: `recgk8mjgbwdrpii6`
- Cell Methods: `area: time: mean where grounded_ice_sheet (mask=sfgrlf)`
- Cell Measures: `area: areacellg`

---

## Summary

✅ **Successfully processed 1974 rows**
📊 **Generated 1974 JSON files**
🚫 **Filtered out 0 records**
🔄 **Found 305 duplicate IDs**

Processing completed successfully! All files are ready for use in the Variable Registry.
