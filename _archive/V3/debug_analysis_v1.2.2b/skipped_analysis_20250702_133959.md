# 📋 SKIPPED RECORDS ANALYSIS
============================================================
**Generated:** 2025-07-02 13:39:59

## ❓ Variables with Empty Branding Suffix
Found 194 variables with **empty branding suffix**

**Issue:** These variables have `branding_suffix_name = ""` which creates IDs like `prc_` (trailing underscore)
**Pattern:** `{variable_root_name}_` + `""` = `{variable_root_name}_`

**Examples:**
- Variable: `prc` → ID: `prc_` (empty suffix)
- Variable: `prc` → ID: `prc_` (empty suffix)
- Variable: `hfss` → ID: `hfss_` (empty suffix)
- Variable: `hfss` → ID: `hfss_` (empty suffix)
- Variable: `cfc12` → ID: `cfc12_` (empty suffix)
- ... and 189 more

**Investigation needed:** Should these variables have:
1. A proper branding suffix (e.g., `prc_tavg-u-hxy-u`)
2. OR no underscore at all (just `prc`)

## Missing CF Standard Name
**Count:** 10 records

**Investigation Question:** What are these variables for?

**Details:**
These records could not be processed because they lack CF Standard Names.
**No branded variable IDs were generated** - processing was skipped entirely.

**Available Information:**
**Record 1: recBp7ayRzEZMZ0Hj**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 2: recFzs3jEBXR01Tz5**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 3: recHGm9HFFAmfl1fo**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 27
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 4: recJVS4NWV23qsbcM**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 5: recYpJlc3HFLaHh6z**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 32
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 6: recd9tsWMC8flR02D**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 31
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 7: recqfu8jzNZRbw1M4**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 29
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 8: recsUz7TPC1aEnGAT**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 9: rectQjVUeSEPsZ96p**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name

**Record 10: recvnTgZBx1JpaXuf**
  - Has fields: CMIP6 Compound Name, CMIP7 Compound Name, Title, Description, Theme
  - Total fields: 26
  - **Status:** Cannot generate branded variable ID without CF Standard Name
