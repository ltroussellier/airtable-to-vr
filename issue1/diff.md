# Diff: WCRP-universe/known_branded_variable vs V5_output/branded_variable_json

## Summary

| Metric | Count |
|--------|-------|
| **Old files (WCRP-universe)** | 1418 |
| **New files (V5_output)** | 1974 |
| Files only in old (will be removed) | 394 |
| Files only in new (will be added) | 950 |
| Files in both directories | 1024 |

---

## Content Changes (files in both)

All 1024 common files have content differences. Key schema changes:

| Field | Old Value | New Value |
|-------|-----------|-----------|
| `type` | `known_branded_variable` | `branded_variable` |
| `@context` position | End of JSON | Beginning of JSON |
| `history` | `""` | `": registered"` |
| `bn_status` | Capitalized (e.g., `"Accepted"`) | Lowercase (e.g., `"accepted"`) |

---

## Files Removed (394 total)

### 1. Horizontal Label: `hxys` renamed to `hs` (101 files)

The `hxys` (horizontal XY subgrid) label has been replaced with `hs` (horizontal subgrid).

Examples:
- `ccb_tpt-u-hxys-u.json` → `ccb_tpt-u-hs-u.json`
- `cli_tpt-al-hxys-u.json` → `cli_tpt-al-hs-u.json`
- `tas_tpt-h2m-hxys-u.json` → `tas_tpt-h2m-hs-u.json`

<details>
<summary>Full list of hxys files removed</summary>

```
ccb_tpt-u-hxys-u.json
cct_tpt-u-hxys-u.json
ci_tpt-u-hxys-u.json
cli_tpt-al-hxys-u.json
clivi_tpt-u-hxys-u.json
cl_tpt-al-hxys-u.json
clt_tpt-u-hxys-u.json
clw_tpt-al-hxys-u.json
clwvi_tpt-u-hxys-u.json
conccn_tpt-u-hxys-u.json
edt_tpt-al-hxys-u.json
evspsbl_tpt-u-hxys-u.json
evu_tpt-al-hxys-u.json
fco2antt_tpt-u-hxys-u.json
fco2fos_tpt-u-hxys-u.json
fco2nat_tpt-u-hxys-u.json
hfls_tpt-u-hxys-u.json
hfss_tpt-u-hxys-u.json
hurs_tpt-h2m-hxys-u.json
hur_tpt-100hpa-hxy-u.json
hur_tpt-500hpa-hxy-air.json
hur_tpt-850hpa-hxy-air.json
hur_tpt-al-hxys-u.json
huss_tpt-h2m-hxys-u.json
hus_tpt-al-hxys-u.json
lat_ti-u-hxys-u.json
lon_ti-u-hxys-u.json
mc_tpt-alh-hxys-u.json
mmraerh2o_tpt-h2m-hxys-u.json
mmrbc_tpt-h2m-hxys-u.json
mmrdust_tpt-h2m-hxys-u.json
mmrnh4_tpt-h2m-hxys-u.json
mmrno3_tpt-h2m-hxys-u.json
mmroa_tpt-h2m-hxys-u.json
mmrso4_tpt-h2m-hxys-u.json
mmrss_tpt-h2m-hxys-u.json
pfull_tpt-al-hxys-u.json
phalf_tpt-alh-hxys-u.json
prc_tpt-u-hxys-u.json
prsn_tpt-u-hxys-u.json
pr_tpt-u-hxys-u.json
prw_tpt-u-hxys-u.json
psl_tpt-u-hxys-u.json
ps_tpt-u-hxys-u.json
reffclic_tpt-al-hxys-ccl.json
reffclis_tpt-al-hxys-scl.json
reffclwc_tpt-al-hxys-ccl.json
reffclws_tpt-al-hxys-scl.json
rldcs_tpt-alh-hxys-u.json
rldscs_tpt-u-hxys-u.json
rlds_tpt-u-hxys-u.json
rld_tpt-alh-hxys-u.json
rlucs_tpt-alh-hxys-u.json
rlus_tpt-u-hxys-u.json
rlutcs_tpt-u-hxys-u.json
rlu_tpt-alh-hxys-u.json
rlut_tpt-u-hxys-u.json
rsdcs_tpt-alh-hxys-u.json
rsdscs_tpt-u-hxys-u.json
rsds_tpt-u-hxys-u.json
rsd_tpt-alh-hxys-u.json
rsdt_tpt-u-hxys-u.json
rsucs_tpt-alh-hxys-u.json
rsuscs_tpt-u-hxys-u.json
rsus_tpt-u-hxys-u.json
rsutcs_tpt-u-hxys-u.json
rsu_tpt-alh-hxys-u.json
rsut_tpt-u-hxys-u.json
rtmt_tpt-u-hxys-u.json
sbl_tpt-u-hxys-u.json
sci_tavg-u-hxys-u.json
sfcwind_tpt-h10m-hxys-u.json
tas_tpt-h2m-hxys-u.json
ta_tpt-al-hxys-u.json
tauu_tpt-u-hxys-u.json
tauv_tpt-u-hxys-u.json
tnhusa_tpt-al-hxys-u.json
tnhusc_tpt-al-hxys-u.json
tnhusd_tpt-al-hxys-u.json
tnhusmp_tpt-al-hxys-u.json
tnhuspbl_tpt-al-hxys-u.json
tnhusscpbl_tpt-al-hxys-u.json
tnhusscp_tpt-al-hxys-u.json
tnhus_tpt-al-hxys-u.json
tnta_tpt-al-hxys-u.json
tntc_tpt-al-hxys-u.json
tntd_tpt-al-hxys-u.json
tntmp_tpt-al-hxys-u.json
tntpbl_tpt-al-hxys-u.json
tntrlcs_tpt-al-hxys-u.json
tntrl_tpt-al-hxys-u.json
tntrscs_tpt-al-hxys-u.json
tntrs_tpt-al-hxys-u.json
tntr_tpt-al-hxys-u.json
tntscpbl_tpt-al-hxys-u.json
tntscp_tpt-al-hxys-u.json
tnt_tpt-al-hxys-u.json
ts_tpt-u-hxys-u.json
uas_tpt-h10m-hxys-u.json
ua_tpt-al-hxys-u.json
vas_tpt-h10m-hxys-u.json
va_tpt-al-hxys-u.json
wap_tpt-al-hxys-u.json
zg_tpt-al-hxys-u.json
```

</details>

### 2. Depth Level: `d0m` renamed to `ols` (30 files)

The `d0m` (depth 0 meters) vertical label has been replaced with `ols` (ocean level surface).

Examples:
- `arag_tavg-d0m-hxy-sea.json` → `arag_tavg-ols-hxy-sea.json`
- `chl_tavg-d0m-hxy-sea.json` → `chl_tavg-ols-hxy-sea.json`
- `o2_tavg-d0m-hxy-sea.json` → `o2_tavg-ols-hxy-sea.json`

<details>
<summary>Full list of d0m files removed</summary>

```
arag_tavg-d0m-hxy-sea.json
bacc_tavg-d0m-hxy-sea.json
calc_tavg-d0m-hxy-sea.json
chlcalc_tavg-d0m-hxy-sea.json
chldiat_tavg-d0m-hxy-sea.json
chldiaz_tavg-d0m-hxy-sea.json
chlmisc_tavg-d0m-hxy-sea.json
chlpico_tavg-d0m-hxy-sea.json
chl_tavg-d0m-hxy-sea.json
co3satarag_tavg-d0m-hxy-sea.json
co3_tavg-d0m-hxy-sea.json
dfe_tavg-d0m-hxy-sea.json
dissi13c_tavg-d0m-hxy-sea.json
dissi14cabio_tavg-d0m-hxy-sea.json
dissic_tavg-d0m-hxy-sea.json
dmso_tavg-d0m-hxy-sea.json
nh4_tavg-d0m-hxy-sea.json
no3_tavg-d0m-hxy-sea.json
o2_tavg-d0m-hxy-sea.json
ph_tavg-d0m-hxy-sea.json
phycalc_tavg-d0m-hxy-sea.json
phyc_tavg-d0m-hxy-sea.json
phydiatos_tavg-d0m-hxy-sea.json
phydiat_tavg-d0m-hxy-sea.json
phydiazos_tavg-d0m-hxy-sea.json
phydiaz_tavg-d0m-hxy-sea.json
phymisc_tavg-d0m-hxy-sea.json
phypico_tavg-d0m-hxy-sea.json
pp_tavg-d0m-hxy-sea.json
si_tavg-d0m-hxy-sea.json
```

</details>

### 3. Basin Horizontal: `hys` renamed to `hyb`/`ht` (19 files)

The `hys` (horizontal Y section) label has been replaced with `hyb` (horizontal Y basin) or `ht` (horizontal transect).

Examples:
- `hfbasin_tavg-u-hys-sea.json` → `hfbasin_tavg-u-hyb-sea.json`
- `msfty_tavg-ol-hys-sea.json` → `msfty_tavg-ol-ht-sea.json`

<details>
<summary>Full list of hys files removed</summary>

```
hfbasinpadv_tavg-u-hys-sea.json
hfbasinpmadv_tavg-u-hys-sea.json
hfbasinpmdiff_tavg-u-hys-sea.json
hfbasinpsmadv_tavg-u-hys-sea.json
hfbasin_tavg-u-hys-sea.json
htovgyre_tavg-u-hys-sea.json
htovovrt_tavg-u-hys-sea.json
msftmmpa_tavg-ol-hys-sea.json
msftmmpa_tavg-rho-hys-sea.json
msftmsmpa_tavg-ol-hys-sea.json
msftm_tavg-ol-hys-sea.json
msftm_tavg-rho-hys-sea.json
msftypa_tavg-ol-hys-sea.json
msftypa_tavg-rho-hys-sea.json
msfty_tavg-ol-hys-sea.json
msfty_tavg-rho-hys-sea.json
sltbasin_tavg-u-hys-sea.json
sltovgyre_tavg-u-hys-sea.json
sltovovrt_tavg-u-hys-sea.json
```

</details>

### 4. Naming Convention: Lowercase to CamelCase (~200+ files)

Variable names have been standardized to use CamelCase for multi-word names.

Examples:
- `baresoilfrac_tavg-u-hxy-u.json` → `baresoilFrac_tavg-u-hxy-u.json`
- `burntfractionall_tavg-u-hxy-u.json` → `burntFractionAll_tavg-u-hxy-u.json`
- `c13land_tavg-u-hxy-lnd.json` → `c13Land_tavg-u-hxy-lnd.json`
- `cveglut_tpt-u-hxy-multi.json` → `cVegLut_tpt-u-hxy-multi.json`

### 5. Miscellaneous Removals

- `areacell_tavg-u-hxy-u.json` and `areacell_ti-u-hxy-u.json` replaced by specific variants (`areacella`, `areacellg`, `areacello`, `areacellr`)
- `unknown01.json` through `unknown05.json` (5 placeholder files)
- `cwood_tavg-u-hxy-lnd.json` (variable no longer exists)
- Some `ufs` realm files: `rsds_tavg-u-hxy-ufs.json`, `rsus_tavg-u-hxy-ufs.json` (replaced with `ifs`)
- Pressure level case changes: `100hpa` → `100hPa`, `500hpa` → `500hPa`, etc.

### 6. Area/Realm Specific Changes

- `hm-u` → `hm-air` for some chemical tracers: `ch4_tavg-u-hm-u.json` → `ch4_tavg-u-hm-air.json`
- `hm-u` → `hm-sea` for ocean variables
- `sitemptop_tavg-u-hxy-si.json` removed (now captured by `litemptop_*` variants)

---

## Files Added (950 total)

### 1. Duplicate Entries with Suffixes (544 files)

Many variables now have multiple versions with `_2`, `_3`, `_4`, `_5` suffixes, representing different:
- MIP requests (different experiments requesting the same variable)
- Different time frequencies
- Different priority levels

Examples:
- `acabf_tavg-u-hxy-is.json` + `acabf_tavg-u-hxy-is_2.json` + `acabf_tavg-u-hxy-is_3.json` + `acabf_tavg-u-hxy-is_4.json` + `acabf_tavg-u-hxy-is_5.json`
- `clt_tavg-u-hxy-u.json` + `clt_tavg-u-hxy-u_2.json` + `clt_tavg-u-hxy-u_3.json` + `clt_tavg-u-hxy-u_4.json` + `clt_tavg-u-hxy-u_5.json`

### 2. New `ols` (Ocean Level Surface) Variables (47 files)

Replacing `d0m` with proper `ols` designation:

```
arag_tavg-ols-hxy-sea.json
bacc_tavg-ols-hxy-sea.json
calc_tavg-ols-hxy-sea.json
chlcalc_tavg-ols-hxy-sea.json
chldiat_tavg-ols-hxy-sea.json
chldiaz_tavg-ols-hxy-sea.json
chlmisc_tavg-ols-hxy-sea.json
chlpico_tavg-ols-hxy-sea.json
chl_tavg-ols-hxy-sea.json
co3satarag_tavg-ols-hxy-sea.json
co3_tavg-ols-hxy-sea.json
dfe_tavg-ols-hxy-sea.json
dissi13c_tavg-ols-hxy-sea.json
dissi14cabio_tavg-ols-hxy-sea.json
dissic_tavg-ols-hxy-sea.json
dmso_tavg-ols-hxy-sea.json
nh4_tavg-ols-hxy-sea.json
no3_tavg-ols-hxy-sea.json
o2_tavg-ols-hxy-sea.json
ph_tavg-ols-hxy-sea.json
phycalc_tavg-ols-hxy-sea.json
phyc_tavg-ols-hxy-sea.json
phydiat_tavg-ols-hxy-sea.json
phydiaz_tavg-ols-hxy-sea.json
phymisc_tavg-ols-hxy-sea.json
phypico_tavg-ols-hxy-sea.json
pp_tavg-ols-hxy-sea.json
si_tavg-ols-hxy-sea.json
zmeso_tavg-ols-hxy-sea.json
zmicro_tavg-ols-hxy-sea.json
zmisc_tavg-ols-hxy-sea.json
zooc_tavg-ols-hxy-sea.json
```

### 3. New Grid Cell Area Variables (5 files)

Specific area cell definitions for different realms:
- `areacella_ti-u-hxy-u.json` (atmosphere)
- `areacellg_ti-u-hxy-u.json` (global/generic)
- `areacellg_ti-u-hxy-u_2.json`
- `areacello_ti-u-hxy-u.json` (ocean)
- `areacellr_ti-u-hxy-u.json` (river)

### 4. New `hs` (Horizontal Subgrid) Variables

Replacing `hxys` with `hs`:

```
ccb_tpt-u-hs-u.json
cct_tpt-u-hs-u.json
ci_tpt-u-hs-u.json
cli_tpt-al-hs-u.json
clivi_tpt-u-hs-u.json
cl_tpt-al-hs-u.json
clt_tpt-u-hs-u.json
clw_tpt-al-hs-u.json
clwvi_tpt-u-hs-u.json
... (and more)
```

### 5. New Variables

Some genuinely new variables added:
- `modelcellareai_tavg-u-hxy-u.json` (model cell area)
- `mrroLi_tavg-u-hxy-is.json` (runoff from land ice)
- `nbpLut_tavg-u-hxy-multi.json` (net biosphere production by land use type)
- `hcfc22_tavg-u-hm-air.json` (replacing `ncfc22`)
- Wave variables with `tpt` temporal: `mpwswell_tpt-u-hxy-sea.json`, etc.

---

## Impact Summary

### Breaking Changes
1. **Type field change**: `known_branded_variable` → `branded_variable`
2. **Label vocabulary changes**: `hxys→hs`, `d0m→ols`, `hys→hyb/ht`
3. **Naming convention**: Lowercase → CamelCase for multi-word names
4. **Pressure level case**: `100hpa` → `100hPa`

### New Features
1. **Duplicate handling**: Multiple entries per variable with `_2`, `_3` suffixes
2. **Better realm coverage**: Specific area cells for atmosphere, ocean, river
3. **Standardized ocean surface**: `ols` instead of `d0m`

### Files to Update in Consuming Code
- Any code parsing `type` field
- Any code using the old label vocabulary (`hxys`, `d0m`, `hys`)
- Any code expecting lowercase filenames
- Any code assuming unique filenames per branded variable
