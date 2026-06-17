# V5 Data Processing Report

**Processing Date**: 2026-02-13 12:38:28
**Source Version**: None
**Total Rows Processed**: 1974

## Key Improvements in V5

V5 fixes the linked field resolution issues from V4:
- **Realm**: Now properly resolved from linked Modelling Realm table (was showing record IDs)
- **CF Standard Name**: Improved resolution with better fallback handling
- **All linked fields**: Properly resolved to human-readable values

---

## Section A: Processing Results

- **Total rows processed**: 1974
- **Rows removed due to status**: 0
- **Rows removed due to validation failure**: 0
- **Rows removed due to processing errors**: 0
- **Valid rows retained**: 1974

## Section B: Field Resolution Statistics

### CF Standard Name Resolution
- Successfully resolved: 1974
- Fallback (used record ID): 0
- Failed to resolve: 0

### Realm Resolution
- Successfully resolved: 1974
- Fallback: 0
- Failed to resolve: 0

## Section C: JSON File Output

- **Number of JSON files generated**: 1974
- **Output directory**: `V5_output/branded_variable_json`

### Sample Generated Files

- `clivi_tavg-u-hxy-u.json`
- `ccnp02_tavg-al-hxy-u.json`
- `hfgeoubed_tavg-u-hxy-gis.json`
- `hfx_tavg-u-hxy-sea.json`
- `mrsol_tavg-d100cm-hxy-lnd.json`
- `fNfert_tavg-u-hxy-lnd.json`
- `utendwtem_tavg-p39-hy-air.json`
- `sieqthick_tavg-u-hxy-si.json`
- `flashrate_tavg-u-hxy-u.json`
- `epfy_tavg-p39-hy-air.json`
- ... and 1964 more files

## Section D: Duplicate Analysis

- **Number of duplicate branded_variable_names found**: 362

## Section E: Sample Output Verification

Verify that linked fields are now properly resolved:

### Sample 1: `clivi_tavg-u-hxy-u`
- CF Standard Name: `atmosphere_mass_content_of_cloud_ice`
- Variable Root: `clivi`
- Realm: `atmospheric`

### Sample 2: `ccnp02_tavg-al-hxy-u`
- CF Standard Name: `number_concentration_of_cloud_condensation_nuclei_assuming_reference_relative_humidity`
- Variable Root: `ccnp02`
- Realm: `aerosol`

### Sample 3: `hfgeoubed_tavg-u-hxy-gis`
- CF Standard Name: `upward_geothermal_heat_flux_at_ground_level_in_land_ice`
- Variable Root: `hfgeoubed`
- Realm: `land ice`

### Sample 4: `hfx_tavg-u-hxy-sea`
- CF Standard Name: `ocean_heat_x_transport`
- Variable Root: `hfx`
- Realm: `ocean`

### Sample 5: `mrsol_tavg-d100cm-hxy-lnd`
- CF Standard Name: `mass_content_of_water_in_soil_layer`
- Variable Root: `mrsol`
- Realm: `land surface`

## Summary

✅ **Successfully processed 1974 rows**
📊 **Generated 1974 JSON files**
🚫 **Filtered out 0 records**
🔄 **Found 362 duplicate IDs**

All linked fields (realm, cf_standard_name, cell_methods, cell_measures) are now properly resolved to human-readable values.
