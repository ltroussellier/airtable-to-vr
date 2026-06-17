#!/usr/bin/env python3
"""
Cleanup uppercase files and sync V6 Variable JSON files to WCRP-universe/variable.

Steps:
1. Find files in target with uppercase letters that have lowercase equivalents
2. Remove the uppercase duplicates
3. Sync V6 files (all lowercase) to target
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Tuple


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: Path) -> None:
    """Save JSON file with consistent formatting."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)
    with open(filepath, 'a') as f:
        f.write('\n')


def find_uppercase_duplicates(target_dir: Path) -> List[Tuple[Path, Path]]:
    """
    Find files with uppercase letters that have lowercase equivalents.

    Returns:
        List of tuples (uppercase_file, lowercase_file) where both exist
    """
    duplicates = []
    files = list(target_dir.glob("*.json"))

    # Build set of lowercase filenames
    lowercase_files = {f.name.lower(): f for f in files if f.name == f.name.lower()}

    for f in files:
        if f.name != f.name.lower():  # Has uppercase
            lowercase_name = f.name.lower()
            if lowercase_name in lowercase_files:
                duplicates.append((f, lowercase_files[lowercase_name]))

    return duplicates


def sync_files(
    source_dir: Path,
    target_dir: Path,
    dry_run: bool = True
) -> Dict[str, List[str]]:
    """Sync files from source to target."""
    results = {
        "UPPERCASE_REMOVED": [],
        "NEW": [],
        "UPDATED": [],
        "ERRORS": [],
    }

    # Step 1: Find and remove uppercase duplicates
    print("Step 1: Finding uppercase duplicates...")
    duplicates = find_uppercase_duplicates(target_dir)

    for uppercase_file, lowercase_file in duplicates:
        results["UPPERCASE_REMOVED"].append(uppercase_file.name)
        if not dry_run:
            uppercase_file.unlink()

    print(f"  Found {len(duplicates)} uppercase duplicates to remove")

    # Step 2: Sync source files
    print("\nStep 2: Syncing source files...")
    source_files = list(source_dir.glob("*.json"))

    for source_file in sorted(source_files):
        filename = source_file.name
        target_file = target_dir / filename

        try:
            source_data = load_json(source_file)

            if not target_file.exists():
                results["NEW"].append(filename)
                if not dry_run:
                    save_json(source_data, target_file)
            else:
                results["UPDATED"].append(filename)
                if not dry_run:
                    save_json(source_data, target_file)

        except Exception as e:
            results["ERRORS"].append(f"{filename}: {str(e)}")

    return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Cleanup and sync V6 Variable files")
    parser.add_argument("--apply", action="store_true", help="Actually apply changes")
    args = parser.parse_args()

    source_dir = Path(__file__).parent.parent / "V6_output" / "variable_json"
    target_dir = Path(__file__).parent.parent.parent / "WCRP-universe" / "variable"

    print(f"Source: {source_dir}")
    print(f"Target: {target_dir}")
    print(f"Mode: {'APPLY' if args.apply else 'DRY-RUN'}")
    print()

    if not source_dir.exists():
        print(f"Error: Source directory does not exist")
        return 1

    if not target_dir.exists():
        print(f"Error: Target directory does not exist")
        return 1

    results = sync_files(source_dir, target_dir, dry_run=not args.apply)

    print("\n" + "=" * 60)
    print("SYNC SUMMARY")
    print("=" * 60)
    print(f"UPPERCASE files removed:     {len(results['UPPERCASE_REMOVED'])}")
    print(f"NEW files copied:            {len(results['NEW'])}")
    print(f"UPDATED files:               {len(results['UPDATED'])}")
    print(f"ERRORS:                      {len(results['ERRORS'])}")

    if results["UPPERCASE_REMOVED"]:
        print(f"\n--- UPPERCASE REMOVED ({len(results['UPPERCASE_REMOVED'])}) ---")
        for f in results["UPPERCASE_REMOVED"][:20]:
            print(f"  - {f}")
        if len(results["UPPERCASE_REMOVED"]) > 20:
            print(f"  ... and {len(results['UPPERCASE_REMOVED']) - 20} more")

    if results["NEW"]:
        print(f"\n--- NEW ({len(results['NEW'])}) ---")
        for f in results["NEW"][:10]:
            print(f"  + {f}")
        if len(results["NEW"]) > 10:
            print(f"  ... and {len(results['NEW']) - 10} more")

    if results["ERRORS"]:
        print(f"\n--- ERRORS ---")
        for e in results["ERRORS"]:
            print(f"  ! {e}")

    if not args.apply:
        print("\n" + "=" * 60)
        print("DRY-RUN. Use --apply to make changes.")
        print("=" * 60)

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
