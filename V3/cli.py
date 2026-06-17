#!/usr/bin/env python3
"""
CLI interface for V3 Airtable to Variable Registry processor.

This module provides a command-line interface for configuring and running
different processing methods with configurable versions.
"""

import argparse
import sys
from typing import Optional
from pathlib import Path

from airtable_processor import AirtableProcessor
from methods import ProcessingMethod


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        description="Airtable to Variable Registry Processor V3",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process with default version (1.2.1) and standard method
  python cli.py

  # Process with specific version
  python cli.py --version 1.2.2b

  # Export all records with specific version  
  python cli.py --version 1.2.1 --method export_all --output-dir ./my_export

  # Process and export to ESGVoc format
  python cli.py --version 1.2.1 --method process_esgvoc --output-dir ./esgvoc_out

  # List available versions and methods
  python cli.py --list-versions
  python cli.py --list-methods
        """
    )
    
    parser.add_argument(
        "--version", "-v",
        type=str,
        default="1.2.1",
        help="Airtable version to use (default: 1.2.1)"
    )
    
    parser.add_argument(
        "--method", "-m",
        type=str,
        default="standard",
        choices=["standard", "export_all", "process_esgvoc", "debug_mode"],
        help="Processing method to use (default: standard)"
    )
    
    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        default=None,
        help="Output directory (method-specific default if not specified)"
    )
    
    parser.add_argument(
        "--input-file", "-i",
        type=str,
        default=None,
        help="Input file for hierarchical processing (optional)"
    )
    
    parser.add_argument(
        "--list-versions",
        action="store_true",
        help="List available Airtable versions"
    )
    
    parser.add_argument(
        "--list-methods",
        action="store_true",
        help="List available processing methods"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without executing"
    )
    
    parser.add_argument(
        "--verbose", "-V",
        action="store_true",
        help="Enable verbose output"
    )
    
    parser.add_argument(
        "--no-debug",
        action="store_true",
        help="Disable debug analysis (enabled by default)"
    )
    
    return parser


def list_versions():
    """List available Airtable versions."""
    print("Available Airtable versions:")
    print("  1.2.1   - Base: appWckZq1gtWMbO9d, Table: tblpo5L8maBIGlM1B")
    print("  1.2.2b  - Base: appTHWrVDMDAS3fBA, Table: tblTLr91kMNaQTiCQ")


def list_methods():
    """List available processing methods."""
    print("Available processing methods:")
    print("  standard      - Standard processing: fetch data and export to ESGVoc")
    print("  export_all    - Export ALL records as JSON (including invalid ones)")
    print("  process_esgvoc - Process data and export only to ESGVoc format")
    print("  debug_mode    - Process with detailed debugging information")


def validate_args(args) -> bool:
    """Validate command line arguments."""
    if args.input_file and not Path(args.input_file).exists():
        print(f"Error: Input file not found: {args.input_file}")
        return False
    
    return True


def main():
    """Main CLI function."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Handle list options
    if args.list_versions:
        list_versions()
        return 0
    
    if args.list_methods:
        list_methods()
        return 0
    
    # Validate arguments
    if not validate_args(args):
        return 1
    
    # Configure processor
    processor = AirtableProcessor(
        version=args.version,
        verbose=args.verbose,
        enable_debug=not args.no_debug
    )
    
    # Configure method
    method = ProcessingMethod.from_string(args.method)
    
    # Set output directory if specified
    if args.output_dir:
        method.output_dir = args.output_dir
    
    if args.dry_run:
        print("=== DRY RUN MODE ===")
        print(f"Version: {args.version}")
        print(f"Method: {args.method}")
        print(f"Output directory: {method.output_dir}")
        if args.input_file:
            print(f"Input file: {args.input_file}")
        print("=== Would execute the above configuration ===")
        return 0
    
    try:
        print(f"=== Airtable to VR Processor V3 ===")
        print(f"Version: {args.version}")
        print(f"Method: {args.method}")
        print(f"Output: {method.output_dir}")
        print(f"Debug Analysis: {'enabled' if not args.no_debug else 'disabled'}")
        print()
        
        # Execute the processing method
        result = processor.execute_method(method, input_file=args.input_file)
        
        if result:
            print("\n✅ Processing completed successfully!")
            return 0
        else:
            print("\n❌ Processing failed!")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️  Processing interrupted by user")
        return 130
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())