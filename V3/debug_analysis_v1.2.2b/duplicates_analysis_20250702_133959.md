# 🔍 DUPLICATE VARIABLES ANALYSIS
============================================================
**Version:** 1.2.2b
**Total duplicates:** 517
**Generated:** 2025-07-02 13:39:59

## 📊 PATTERNS BY DIFFERENCE TYPE
### cmip6_compound_name + description: 184 cases
- mrro_tavg-u-hxy-lnd
- rsds_tavg-u-hxy-u
- uas_tpt-h10m-hxy-u
- ... and 181 more

### cmip6_compound_name: 184 cases
- zooc_tavg-l-hxy-sea
- areacellg_ti-u-hxy-u
- sisnmasss_tavg-u-hm-u
- ... and 181 more

### cmip6_compound_name + dimensions: 54 cases
- wpp_tavg-u-hxy-sea
- yvelsurf_tavg-u-hxy-is
- rlds_tavg-u-hxy-is
- ... and 51 more

### cell_methods + cmip6_compound_name + description + dimensions: 27 cases
- prc_
- hfss_
- ua_
- ... and 24 more

### cmip6_compound_name + description + dimensions: 15 cases
- wap_
- va27_
- ua_
- ... and 12 more

### cell_methods + cmip6_compound_name + dimensions: 15 cases
- siitdsnconc_tavg-u-hxy-si
- siitdsnthick_tavg-u-hxy-si
- grplmxrat_
- ... and 12 more

### cell_measures + cell_methods + cmip6_compound_name + description + dimensions: 10 cases
- vtendnogw_
- snw_
- va_
- ... and 7 more

### cell_measures + cell_methods + cmip6_compound_name: 6 cases
- siflsenstop_tavg-u-hxy-si
- siflswutop_tavg-u-hxy-si
- sifllattop_tavg-u-hxy-si
- ... and 3 more

### cell_methods + cmip6_compound_name + description: 6 cases
- reffcclwtop_tavg-u-hxy-ccl
- reffsclwtop_tavg-u-hxy-scl
- prw_tpt-u-hxy-u
- ... and 3 more

### cell_measures + cmip6_compound_name + description + dimensions: 4 cases
- sftflf_tavg-u-hxy-u
- sftgif_tavg-u-hxy-u
- sftgif_tavg-u-hxy-u
- ... and 1 more

### cell_methods + cmip6_compound_name: 3 cases
- sfdsi_
- simpthick_tavg-u-hxy-si
- sirdgthick_tavg-u-hxy-sir

### cell_measures + cmip6_compound_name + description: 3 cases
- albsrfc_
- tauvo_tavg-u-hxy-sea
- ta_tavg-p39-hy-air

### cell_measures + cmip6_compound_name: 2 cases
- tauuo_tavg-u-hxy-sea
- tauvo_tavg-u-hxy-sea

### cell_measures + cell_methods + cmip6_compound_name + dimensions: 2 cases
- ygwdparam_
- xgwdparam_

### cell_measures + cell_methods + cmip6_compound_name + description: 2 cases
- siflswdtop_tavg-u-hxy-si
- prra_

## 🔬 INVESTIGATION SAMPLES

### ✅ Different CMIP6 Compound Names (Expected)
These duplicates are **wanted** - same variable ID for different compound names.

**Sample 1: mrro_tavg-u-hxy-lnd**
- Original CMIP6 Compound: `Eday.mrro`
- Duplicate CMIP6 Compound: `day.mrro`

**Sample 2: zooc_tavg-l-hxy-sea**
- Original CMIP6 Compound: `Omon.zooc`
- Duplicate CMIP6 Compound: `Oday.zooc`

**Sample 3: rsds_tavg-u-hxy-u**
- Original CMIP6 Compound: `E1hr.rsds`
- Duplicate CMIP6 Compound: `Amon.rsds`

### ⚠️ Dimension Differences (Problematic)
These may indicate issues with dimension handling.

**Sample 1: prc_**
**Differences:**
- **dimensions:** `['longitude', 'latitude', 'time1']` vs `['longitude', 'latitude', 'time']`
**Entries:**
  1. Variable: `prc`, Dimensions: `['longitude', 'latitude', 'time1']`
  2. Variable: `prc`, Dimensions: `['longitude', 'latitude', 'time']`

**Sample 2: hfss_**
**Differences:**
- **dimensions:** `['longitude', 'latitude', 'time']` vs `['longitude', 'latitude', 'time1']`
**Entries:**
  1. Variable: `hfss`, Dimensions: `['longitude', 'latitude', 'time']`
  2. Variable: `hfss`, Dimensions: `['longitude', 'latitude', 'time1']`

**Sample 3: wap_**
**Differences:**
- **dimensions:** `['longitude', 'latitude', 'plev4', 'time']` vs `['longitude', 'latitude', 'alevel', 'time1']`
**Entries:**
  1. Variable: `wap`, Dimensions: `['longitude', 'latitude', 'plev4', 'time']`
  2. Variable: `wap`, Dimensions: `['longitude', 'latitude', 'alevel', 'time1']`

### ❓ Cell Measures Differences (Unknown Impact)
These differences need investigation to understand their impact.

**Sample 1: siflsenstop_tavg-u-hxy-si**
**Differences:**
- **cell_measures:** `recdWlLVgWuRs0LGa` vs `recb1V00ayWZnmm79` *(Airtable record IDs - unresolved)*
**Entries:**
  1. Variable: `siflsenstop`, Cell Measures: `recdWlLVgWuRs0LGa *(Airtable ID)*`
  2. Variable: `siflsenstop`, Cell Measures: `recb1V00ayWZnmm79 *(Airtable ID)*`

**Sample 2: siflswutop_tavg-u-hxy-si**
**Differences:**
- **cell_measures:** `recb1V00ayWZnmm79` vs `recdWlLVgWuRs0LGa` *(Airtable record IDs - unresolved)*
**Entries:**
  1. Variable: `siflswutop`, Cell Measures: `recb1V00ayWZnmm79 *(Airtable ID)*`
  2. Variable: `siflswutop`, Cell Measures: `recdWlLVgWuRs0LGa *(Airtable ID)*`

**Sample 3: sifllattop_tavg-u-hxy-si**
**Differences:**
- **cell_measures:** `recdWlLVgWuRs0LGa` vs `recb1V00ayWZnmm79` *(Airtable record IDs - unresolved)*
**Entries:**
  1. Variable: `sifllattop`, Cell Measures: `recdWlLVgWuRs0LGa *(Airtable ID)*`
  2. Variable: `sifllattop`, Cell Measures: `recb1V00ayWZnmm79 *(Airtable ID)*`
