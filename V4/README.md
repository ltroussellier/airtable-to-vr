# V4 Data Processing

This directory contains the V4 implementation for processing Airtable data (v1.2.1b) and generating BrandedVariable JSON files with comprehensive reporting.

## Overview

V4 builds upon V3 but adds:
- **Updated BrandedVariable model** with missing specification fields (`positive_direction`, `positive`)
- **Comprehensive status filtering** with detailed tracking
- **Advanced duplicate detection** and analysis
- **Detailed reporting** on processing results

## Key Files

- `v4_processor.py` - Main processing engine
- `models.py` - Updated BrandedVariable model with V4 enhancements
- `main.py` - Simple entry point to run processing

## What V4 Does

### 1. Data Processing
- Fetches all records from Airtable version 1.2.1 (representing v1.2.1b)
- Applies status filtering (removes rejected/invalid records)
- Creates BrandedVariable objects with enhanced V4 model
- Validates required fields and tracks issues

### 2. Output Generation
- **JSON Files**: Individual BrandedVariable JSON files (ESGVoc compatible)
- **Comprehensive Report**: Markdown report with detailed analysis

### 3. Report Sections

The generated report includes:

#### Section A: Status Filtering Results
- Total rows processed
- Number of rows removed due to status filtering
- Sample records showing why they were removed

#### Section B: JSON File Output  
- Number of JSON files generated
- Sample of generated filenames
- Output directory location

#### Section C: Duplicate Analysis
- Number of duplicate branded_variable_names found
- Analysis of why duplicates exist
- Side-by-side comparison of duplicate records showing differences

## Running V4 Processing

```bash
cd V4
python main.py
```

This will:
1. Process all Airtable records from v1.2.1b
2. Generate JSON files in `./V4_output/branded_variable_json/`
3. Create comprehensive report at `./V4_output/V4_processing_report.md`

## Model Enhancements

The V4 BrandedVariable model includes all fields from the variable register specifications:

### New Fields Added
- `positive_direction` - Required field from specifications  
- `positive` - Optional field needed by CMOR

### Complete Field Coverage
All specification fields are now present:
- ✅ variable_root_name
- ✅ branded_variable_name  
- ✅ standard_name
- ✅ sn_status
- ✅ var_def_qualifier
- ✅ units
- ✅ dimensions
- ✅ cell_methods
- ✅ cell_measures
- ✅ positive_direction *(new)*
- ✅ bn_status
- ✅ realm
- ✅ brand_description
- ✅ temporalLabelDD
- ✅ verticalLabelDD  
- ✅ horizontalLabelDD
- ✅ areaLabelDD
- ✅ positive *(new)*

## Expected Results

From processing ~2533 rows, you can expect:
- Filtered dataset with status-based exclusions
- Valid JSON files for accepted records
- Detailed analysis of any duplicate branded_variable_names
- Comprehensive report documenting the entire process

## Dependencies

V4 requires the same dependencies as V3:
- `python-dotenv`
- `pyairtable` 
- `pydantic`

Make sure your `.env` file contains the required `AIRTABLE_API_KEY`.