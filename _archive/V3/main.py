#!/usr/bin/env python3
"""
Main entry point for V3 Airtable to Variable Registry processor.

This is a simple wrapper around the CLI interface for easy execution.
You can either run this file directly or use cli.py for more control.
"""

import sys
import os
from pathlib import Path

# Add the current directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from cli import main as cli_main
from airtable_processor import AirtableProcessor
from methods import ProcessingMethod


def simple_demo():
    """Run a simple demonstration using the standard method."""
    print("=== V3 Airtable to Variable Registry Demo ===\n")
    
    try:
        # Create processor with default version
        processor = AirtableProcessor(version="1.2.1", verbose=True)
        
        # Use standard processing method
        method = ProcessingMethod.standard()
        
        print(f"Running demo with:")
        print(f"  Version: 1.2.1")
        print(f"  Method: {method.name}")
        print(f"  Output: {method.output_dir}")
        print()
        
        # Execute the method
        result = processor.execute_method(method)
        
        if result:
            print("\n✅ Demo completed successfully!")
            print(f"\nOutput locations:")
            print(f"  ESGVoc files: {method.output_dir}/branded_variable/")
            print(f"  All records: {method.get_param('all_records_dir')}/")
        else:
            print("\n❌ Demo failed!")
            
        return result
        
    except Exception as e:
        print(f"\n❌ Error during demo: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    Main function - delegates to CLI if arguments provided, otherwise runs demo.
    """
    if len(sys.argv) > 1:
        # Arguments provided - use CLI
        return cli_main()
    else:
        # No arguments - run simple demo
        print("No arguments provided. Running simple demo...")
        print("For CLI options, run: python main.py --help")
        print()
        result = simple_demo()
        return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())