# V3 Airtable to Variable Registry Processor

Enhanced version with CLI interface for configurable processing of Airtable data to Variable Registry format.

## Key Improvements in V3

- **Configurable Versions**: No more hardcoded version numbers - specify any supported version via CLI
- **Organized Methods**: All processing approaches organized in one place with clear selection
- **CLI Interface**: Command-line interface for easy automation and configuration
- **Flexible Output**: Configurable output directories and processing options
- **Enhanced Debug Analysis**: Comprehensive debugging enabled by default with duplicate ID tracking, skipped record analysis, and automated recommendations
- **Smart Debug Scripts**: Auto-generated analysis scripts for easy debugging

## Quick Start

### Simple Demo (No Arguments)
```bash
uv run python main.py
```
This runs a standard demo with default settings (version 1.2.1).

### CLI Usage
```bash
# Process with specific version
uv run python cli.py --version 1.2.2b

# Export all records only
uv run python cli.py --version 1.2.1 --method export_all --output-dir ./my_export

# Process with debug information
uv run python cli.py --version 1.2.1 --method debug_mode --verbose

# Show available options
uv run python cli.py --list-versions
uv run python cli.py --list-methods
uv run python cli.py --help
```

## Available Versions

- **1.2.1**: Base `appWckZq1gtWMbO9d`, Table `tblpo5L8maBIGlM1B`
- **1.2.2b**: Base `appTHWrVDMDAS3fBA`, Table `tblTLr91kMNaQTiCQ`

## Processing Methods

### standard
- **Description**: Standard processing with ESGVoc export and all records export
- **Output**: ESGVoc format + all records JSON
- **Use case**: Complete processing pipeline

### export_all
- **Description**: Export ALL records from Airtable as JSON files (including invalid ones)
- **Output**: JSON files for every record
- **Use case**: Data inspection and debugging

### process_esgvoc
- **Description**: Process data and export only to ESGVoc format
- **Output**: ESGVoc format only
- **Use case**: Production ESGVoc generation

### debug_mode
- **Description**: Process with detailed debugging and analysis
- **Output**: ESGVoc + all records + detailed analysis
- **Use case**: Troubleshooting and development

## CLI Options

```
--version, -v        Airtable version (default: 1.2.1)
--method, -m         Processing method (default: standard)
--output-dir, -o     Output directory (method-specific default)
--input-file, -i     Input file for hierarchical processing
--list-versions      List available Airtable versions
--list-methods       List available processing methods
--dry-run           Show what would be done without executing
--verbose, -V        Enable verbose output
--no-debug          Disable debug analysis (enabled by default)
--help, -h          Show help message
```

## Examples

### Basic Processing
```bash
# Process latest version with standard method
uv run python cli.py

# Process specific version
uv run python cli.py --version 1.2.2b
```

### Export All Records
```bash
# Export all records for analysis
uv run python cli.py --method export_all --output-dir ./analysis_data

# Export with specific version
uv run python cli.py --version 1.2.1 --method export_all --output-dir ./v1_2_1_data
```

### Debug Mode
```bash
# Run debug mode with verbose output
uv run python cli.py --method debug_mode --verbose

# Debug specific version
uv run python cli.py --version 1.2.2b --method debug_mode --output-dir ./debug_v1_2_2b

# Disable debug analysis if needed
uv run python cli.py --no-debug
```

### ESGVoc Only
```bash
# Generate only ESGVoc files
uv run python cli.py --method process_esgvoc --output-dir ./production_esgvoc
```

## Output Structure

### Standard Method
```
./esgvoc_output_v3/
├── branded_variable/
│   ├── variable1.json
│   ├── variable2.json
│   └── ...
./all_airtable_records_v3/
├── record1.json
├── record2.json
└── ...
```

### Export All Method
```
./all_airtable_records_v3/
├── variable_name_1.json
├── variable_name_2.json
├── variable_name_2_1.json  # duplicates get numbered
└── ...
```

### Debug Mode
```
./debug_output_v3/
├── branded_variable/
│   └── ...
├── detailed_analysis.json
./debug_all_records_v3/
└── ...

### Debug Analysis (Automatic)
```
./debug_analysis_v1.2.1/
├── missing_cf_standard_name.json      # Records missing CF standard names
├── missing_variable_root_name.json    # Records missing variable root names
├── processing_errors.json             # Records with processing errors
├── duplicate_variable_ids.json        # Detailed duplicate ID analysis
├── processing_statistics.json         # Processing statistics
├── summary_analysis.json              # Comprehensive summary with recommendations
└── analyze.py                         # Auto-generated analysis script
```

## Debug Analysis Features

V3 includes comprehensive debug analysis **enabled by default** that tracks:

### Duplicate ID Analysis
- **Automatic Detection**: Identifies variables with identical IDs but different content
- **Detailed Comparison**: Shows exactly what fields differ between duplicates
- **Pattern Recognition**: Categorizes duplicates by type (CMIP6 table differences, regional variations, etc.)
- **CMIP6 Transition Analysis**: Tracks transitions between CMIP6 tables/frequencies

### Skipped Record Tracking
- **Missing CF Standard Names**: Records where CF standard name resolution failed
- **Missing Variable Root Names**: Records missing the required variable root name field
- **Processing Errors**: Records that failed during processing with detailed error messages

### Smart Analysis Scripts
- **Auto-generated Scripts**: Each run creates a `analyze.py` script in the debug directory
- **Easy Analysis**: Run analysis with `cd debug_analysis_v1.2.1 && uv run python analyze.py`
- **Multiple Views**: View duplicates, skipped records, or comprehensive summary

### Example Debug Usage
```bash
# Run with debug (default)
uv run python cli.py --version 1.2.1

# After processing, analyze results
cd debug_analysis_v1.2.1
uv run python analyze.py                    # Full analysis
uv run python analyze.py duplicates         # Focus on duplicates
uv run python analyze.py skipped           # Focus on skipped records
uv run python analyze.py summary           # Quick summary
```

## Environment Setup

Make sure you have a `.env` file with your Airtable API key:
```
AIRTABLE_API_KEY=your_api_key_here
```

## Dependencies

- `pyairtable`
- `pydantic`
- `python-dotenv`

## Migration from V2

V3 is fully compatible with V2 data structures but adds CLI configurability:

**V2 (hardcoded):**
```python
# V2 - hardcoded version
collection = fetch_and_process_airtable_data()  # uses 1.2.1
export_all_records_as_json(version="1.2.1")    # hardcoded
```

**V3 (configurable):**
```bash
# V3 - configurable via CLI
uv run python cli.py --version 1.2.2b --method export_all
```

The underlying data processing logic remains the same, with enhanced organization and configurability.