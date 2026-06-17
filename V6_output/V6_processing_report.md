# V6 Variable Data Descriptor Processing Report

**Processing Date**: 2026-03-05 13:44:43
**Source Version**: None
**Total Rows Processed**: 1974

## Overview

V6 creates Variable data descriptors for each distinct variable_root_name.
Each Variable contains metadata from:
- **Physical Parameter table**: Title -> long_name
- **CF Standard Name table**: Name -> standard_name, Description -> description, Canonical Units -> units

---

## Processing Statistics

- **Total rows processed**: 1974
- **Records filtered by status**: 0
- **Records missing Physical Parameter**: 0
- **Records missing CF Standard Name**: 0
- **Duplicate records merged**: 987
- **Unique variables extracted**: 987

## Output Files

- **Number of JSON files generated**: 987
- **Output directory**: `V6_output/variable_json`

### Sample Variables

#### 1. `abs550aer`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_ambient_aerosol_particles`
- **long_name**: `Ambient Aerosol Absorption Optical Thickness at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 2. `abs550bc`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_black_carbon_ambient_aerosol`
- **long_name**: `ambient black carbon aerosol absorption optical depth at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 3. `abs550dust`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_dust_ambient_aerosol_particles`
- **long_name**: `dust absorption aerosol optical depth @550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 4. `abs550no3`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_nitrate_ambient_aerosol_particles`
- **long_name**: `Ambient nitrate aerosol absorption optical thickness at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 5. `abs550oa`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_particulate_organic_matter_ambient_aerosol_particles`
- **long_name**: `Ambient Particulate Organic Matter Aerosol Absorption Optical Thickness at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 6. `abs550so4`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_sulfate_ambient_aerosol_particles`
- **long_name**: `Ambient Sulfate Aerosol Absorption Optical Thickness at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 7. `abs550ss`
- **standard_name**: `atmosphere_absorption_optical_thickness_due_to_sea_salt_ambient_aerosol_particles`
- **long_name**: `Ambient Seasalt Aerosol Absorption Optical Thickness at 550nm`
- **units**: `1`
- **description**: The optical thickness is the integral along the path of radiation of a volume scattering/absorption/...

#### 8. `absscint`
- **standard_name**: `integral_wrt_depth_of_sea_water_absolute_salinity_expressed_as_salt_mass_content`
- **long_name**: `Integral wrt depth of sea water absolute salinity expressed as salt mass content`
- **units**: `kg m-2`
- **description**: The phrase "integral_wrt_X_of_Y" means int Y dX. To specify the limits of the integral the data vari...

#### 9. `acabf`
- **standard_name**: `land_ice_surface_specific_mass_balance_flux`
- **long_name**: `Surface Mass Balance Flux`
- **units**: `kg m-2 s-1`
- **description**: "Land ice" means glaciers, ice-caps and ice-sheets resting on bedrock and also includes ice-shelves....

#### 10. `agesno`
- **standard_name**: `age_of_surface_snow`
- **long_name**: `Mean Age of Snow`
- **units**: `day`
- **description**: "Age of surface snow" means the length of time elapsed since the snow accumulated on the earth's sur...

... and 977 more variables

## Summary

Successfully processed 1974 rows
Generated 987 Variable JSON files
