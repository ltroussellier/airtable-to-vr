# Problem Analysis: V5 Airtable vs CMIP7 Data Request Discrepancies

## Overview

When comparing the V5 processor output (from Airtable) against the CMIP7 Data Request API (v1.2.2.3), there are **211 branded variable names** that exist in the Data Request but not in the V5 output.

## Data Sources

| Source | Identifier | Records/Variables |
|--------|------------|-------------------|
| **Airtable (V5 source)** | Base: `appXAkunRaKm2n7bX`, Table: `tblpo5L8maBIGlM1B` | 1974 records |
| **CMIP7 Data Request** | Version: `v1.2.2.3` | 1430 unique branded names |

## Comparison Summary

| Metric | Count |
|--------|-------|
| Total in CMIP7 Data Request | 1430 |
| Total unique in V5 (Airtable) | 1592 |
| **In both (matching)** | **1219** |
| Only in CMIP7 (missing from V5) | 211 |
| Only in V5 (extra, not in CMIP7) | 373 |

## Categories of Missing Variables (CMIP7 → V5)

The 211 missing branded variable names fall into these categories:

| Category | Count | Description |
|----------|-------|-------------|
| `other_suffix_diff` | 58 | General branding suffix differences |
| `variable_root_missing` | 35 | Variable root doesn't exist in Airtable |
| `vertical_ols_vs_ol` | 29 | CMIP7 uses `ols` (ocean level surface), V5 uses `ol` |
| `area_label_missing` | 26 | Area labels like `ng`, `shb`, `tree`, `crp` not in Airtable |
| `temporal_label_missing` | 26 | Temporal labels like `tmax`, `tmin`, `tclm` not in Airtable |
| `vertical_pressure_levels` | 19 | Specific pressure levels like `100hPa`, `10hPa` not in Airtable |
| `vertical_depth_levels` | 12 | Depth levels like `d10cm`, `d100m`, `d2000m` not in Airtable |
| `vertical_op20bar` | 6 | Vertical label `op20bar` not in Airtable |

## Detailed Examples by Category

### 1. Vertical Label: `ols` vs `ol` (29 variables)

CMIP7 Data Request uses `ols` (ocean level surface) but Airtable has `ol`:

| CMIP7 Expected | V5 Has |
|----------------|--------|
| `phydiat_tavg-ols-hxy-sea` | `phydiat_tavg-ol-hxy-sea` |
| `o2_tavg-ols-hxy-sea` | `o2_tavg-ol-hxy-sea` |
| `chldiat_tavg-ols-hxy-sea` | `chldiat_tavg-ol-hxy-sea` |
| `arag_tavg-ols-hxy-sea` | `arag_tavg-ol-hxy-sea` |

### 2. Variable Root Missing (35 variables)

These variable roots exist in CMIP7 but not in Airtable:

- `siarea_tavg-u-hm-u`
- `litempbot_tavg-u-hxy-fis`
- `ccnp02_tavg-al-hxy-u` (Airtable has `ccn02`, not `ccnp02`)
- `libmassbf_tavg-u-hxy-fis`

### 3. Area Labels Missing (26 variables)

CMIP7 expects specific area labels that Airtable generalizes:

| CMIP7 Expected | V5 Has |
|----------------|--------|
| `vegHeight_tavg-u-hxy-tree` | `vegHeight_tavg-u-hxy-veg` |
| `vegHeight_tavg-u-hxy-shb` | `vegHeight_tavg-u-hxy-veg` |
| `cVeg_tavg-u-hxy-ng` | `cVeg_tavg-u-hxy-lnd` |
| `gpp_tavg-u-hxy-tree` | `gpp_tavg-u-hxy-lnd` |

### 4. Temporal Labels Missing (26 variables)

CMIP7 expects temporal labels that Airtable doesn't have:

| CMIP7 Expected | V5 Has |
|----------------|--------|
| `tas_tmin-h2m-hxy-crp` | `tas_tpt-h2m-hxy-u`, `tas_tavg-h2m-hxy-u` |
| `tas_tmax-h2m-hxy-u` | `tas_tavg-h2m-hxy-u` |
| `ch4_tclm-u-hm-air` | `ch4_tavg-p19-hxy-air` |
| `bldep_tmax-u-hxy-u` | `bldep_tavg-u-hxy-u` |

Missing temporal labels: `tmax`, `tmin`, `tclm`, `tmaxavg`, `tminavg`

### 5. Vertical Pressure Levels (19 variables)

CMIP7 expects specific pressure levels:

| CMIP7 Expected | V5 Has |
|----------------|--------|
| `hur_tpt-100hPa-hxy-u` | `hur_tavg-p19-hxy-air` |
| `zg_tavg-10hPa-hxy-air` | `zg_tavg-al-hxy-u` |
| `clcalipso_tavg-220hPa-hxy-air` | `clcalipso_tavg-h40-hxy-air` |

### 6. Vertical Depth Levels (12 variables)

CMIP7 expects specific ocean depth levels:

| CMIP7 Expected | V5 Has |
|----------------|--------|
| `thetao_tavg-d2000m-hxy-sea` | `thetao_tavg-ol-hxy-sea` |
| `mrsol_tavg-d10cm-hxy-lnd` | `mrsol_tavg-sl-hxy-lnd` |
| `expc_tavg-d1000m-hxy-sea` | `expc_tavg-ol-hxy-sea` |

## Root Cause Analysis

The discrepancies stem from **different data sources/versions**:

1. **Different Airtable Base**: The V5 processor queries Airtable base `appXAkunRaKm2n7bX`, which may not be the same version that the CMIP7 Data Request API (v1.2.2.3) was built from.

2. **Branding Suffix Vocabulary**: The branded variable naming conventions differ:
   - Vertical labels: `ols` vs `ol`, specific levels vs generic
   - Temporal labels: CMIP7 has `tmax/tmin/tclm`, Airtable has `tavg/tpt`
   - Area labels: CMIP7 has specific PFTs (`tree`, `shb`, `ng`), Airtable has generic (`veg`, `lnd`)

3. **Variable Set Differences**:
   - 35 variable roots exist in CMIP7 but not in Airtable
   - 373 branded variables exist in Airtable but not in CMIP7

## Recommendations

1. **Identify Correct Airtable Version**: Determine which Airtable base/version corresponds to CMIP7 Data Request v1.2.2.3.

2. **Vocabulary Alignment**: If the Airtable is intended to match CMIP7 Data Request, the branding suffix vocabulary needs to be aligned:
   - Add `ols` vertical label or map `ol` → `ols`
   - Add temporal labels: `tmax`, `tmin`, `tclm`, `tmaxavg`, `tminavg`
   - Add specific area labels: `ng`, `shb`, `tree`, `crp`, `sir`, etc.
   - Add specific pressure/depth levels

3. **Sync Sources**: Ensure both the Airtable and CMIP7 Data Request API are built from the same source data.

## Files

- V5 output: `V5_output/branded_variable_json/` (1974 JSON files)
- Comparison script: `issue1/sb.py`
- This analysis: `issue1/pb.md`
