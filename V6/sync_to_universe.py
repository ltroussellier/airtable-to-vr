#!/usr/bin/env python3
"""
Sync V6 Variable JSON files to WCRP-universe/variable directory.

Logic:
1. If file doesn't exist in target -> copy it (NEW)
2. If file exists and is identical -> skip (IDENTICAL)
3. If file exists and we're only adding fields (filling null values) -> replace (UPDATED)
4. If file exists and fields are being changed/removed -> flag for review (NEEDS_REVIEW)
"""

import json
import os
import shutil
from pathlib import Path
from typing import Dict, Any, Tuple, List


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: Path) -> None:
    """Save JSON file with consistent formatting."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)
    # Add trailing newline
    with open(filepath, 'a') as f:
        f.write('\n')


def compare_files(source_data: Dict, target_data: Dict) -> Tuple[str, List[str]]:
    """
    Compare source (new) and target (existing) data.

    Returns:
        Tuple of (status, list of changes)

        Status can be:
        - "IDENTICAL": Files are the same
        - "ADD_ONLY": Only adding new fields or filling null values
        - "NEEDS_REVIEW": Fields are being changed or removed
    """
    changes = []
    has_modification = False
    has_removal = False

    # Get all keys from both
    all_keys = set(source_data.keys()) | set(target_data.keys())

    for key in all_keys:
        source_val = source_data.get(key)
        target_val = target_data.get(key)

        if source_val == target_val:
            # No change
            continue

        if key not in target_data:
            # New field in source (adding)
            changes.append(f"ADD {key}: {repr(source_val)[:50]}")
        elif key not in source_data:
            # Field removed in source
            changes.append(f"REMOVE {key}: was {repr(target_val)[:50]}")
            has_removal = True
        elif target_val is None and source_val is not None:
            # Filling a null value (adding info)
            changes.append(f"FILL {key}: null -> {repr(source_val)[:50]}")
        elif target_val is not None and source_val is None:
            # Setting to null (removing info)
            changes.append(f"NULLIFY {key}: {repr(target_val)[:50]} -> null")
            has_removal = True
        else:
            # Value changed
            changes.append(f"CHANGE {key}: {repr(target_val)[:50]} -> {repr(source_val)[:50]}")
            has_modification = True

    if not changes:
        return "IDENTICAL", []
    elif has_removal or has_modification:
        return "NEEDS_REVIEW", changes
    else:
        return "ADD_ONLY", changes


def sync_files(
    source_dir: Path,
    target_dir: Path,
    dry_run: bool = True,
    force_all: bool = False
) -> Dict[str, List[str]]:
    """
    Sync files from source to target directory.

    Args:
        source_dir: Directory with new V6 files
        target_dir: Directory with existing WCRP-universe files
        dry_run: If True, only report what would be done
        force_all: If True, replace all files even those needing review

    Returns:
        Dictionary with categorized files
    """
    results = {
        "NEW": [],           # Files that don't exist in target
        "IDENTICAL": [],     # Files that are the same
        "UPDATED": [],       # Files where we only added info
        "REPLACED": [],      # Files that were force-replaced (had changes)
        "NEEDS_REVIEW": [],  # Files that need manual review (when not forcing)
        "ERRORS": [],        # Files that had errors
    }

    review_details = {}  # Detailed changes for files needing review

    source_files = list(source_dir.glob("*.json"))
    print(f"Found {len(source_files)} files in source directory")

    for source_file in sorted(source_files):
        filename = source_file.name
        target_file = target_dir / filename

        try:
            source_data = load_json(source_file)

            if not target_file.exists():
                # New file - copy it
                results["NEW"].append(filename)
                if not dry_run:
                    save_json(source_data, target_file)
            else:
                # Existing file - compare
                target_data = load_json(target_file)
                status, changes = compare_files(source_data, target_data)

                if status == "IDENTICAL":
                    results["IDENTICAL"].append(filename)
                elif status == "ADD_ONLY":
                    results["UPDATED"].append(filename)
                    if not dry_run:
                        save_json(source_data, target_file)
                else:  # NEEDS_REVIEW
                    if force_all:
                        results["REPLACED"].append(filename)
                        review_details[filename] = changes
                        if not dry_run:
                            save_json(source_data, target_file)
                    else:
                        results["NEEDS_REVIEW"].append(filename)
                        review_details[filename] = changes

        except Exception as e:
            results["ERRORS"].append(f"{filename}: {str(e)}")

    return results, review_details


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description="Sync V6 Variable files to WCRP-universe")
    parser.add_argument("--apply", action="store_true", help="Actually apply changes (default is dry-run)")
    parser.add_argument("--force-all", action="store_true", help="Replace all files, including those with changes")
    parser.add_argument("--show-review", action="store_true", help="Show details of files needing review")
    args = parser.parse_args()

    # Paths
    source_dir = Path(__file__).parent.parent / "V6_output" / "variable_json"
    target_dir = Path(__file__).parent.parent.parent / "WCRP-universe" / "variable"

    print(f"Source: {source_dir}")
    print(f"Target: {target_dir}")
    mode = "DRY-RUN"
    if args.apply:
        mode = "APPLY (force-all)" if args.force_all else "APPLY"
    print(f"Mode: {mode}")
    print()

    if not source_dir.exists():
        print(f"Error: Source directory does not exist: {source_dir}")
        return 1

    if not target_dir.exists():
        print(f"Error: Target directory does not exist: {target_dir}")
        return 1

    # Run sync
    results, review_details = sync_files(
        source_dir, target_dir,
        dry_run=not args.apply,
        force_all=args.force_all
    )

    # Print summary
    print("=" * 60)
    print("SYNC SUMMARY")
    print("=" * 60)
    print(f"NEW files (copied):          {len(results['NEW'])}")
    print(f"IDENTICAL (skipped):         {len(results['IDENTICAL'])}")
    print(f"UPDATED (added info only):   {len(results['UPDATED'])}")
    print(f"REPLACED (with changes):     {len(results['REPLACED'])}")
    print(f"NEEDS_REVIEW (not changed):  {len(results['NEEDS_REVIEW'])}")
    print(f"ERRORS:                      {len(results['ERRORS'])}")
    print()

    # Show new files
    if results["NEW"]:
        print(f"\n--- NEW FILES ({len(results['NEW'])}) ---")
        for f in results["NEW"][:20]:
            print(f"  + {f}")
        if len(results["NEW"]) > 20:
            print(f"  ... and {len(results['NEW']) - 20} more")

    # Show updated files
    if results["UPDATED"]:
        print(f"\n--- UPDATED FILES ({len(results['UPDATED'])}) ---")
        for f in results["UPDATED"][:20]:
            print(f"  ~ {f}")
        if len(results["UPDATED"]) > 20:
            print(f"  ... and {len(results['UPDATED']) - 20} more")

    # Show replaced files
    if results["REPLACED"]:
        print(f"\n--- REPLACED FILES ({len(results['REPLACED'])}) ---")
        for f in results["REPLACED"][:20]:
            print(f"  * {f}")
        if len(results["REPLACED"]) > 20:
            print(f"  ... and {len(results['REPLACED']) - 20} more")

    # Show files needing review
    if results["NEEDS_REVIEW"]:
        print(f"\n--- FILES NEEDING REVIEW ({len(results['NEEDS_REVIEW'])}) ---")
        for f in results["NEEDS_REVIEW"][:20]:
            print(f"  ? {f}")
        if len(results["NEEDS_REVIEW"]) > 20:
            print(f"  ... and {len(results['NEEDS_REVIEW']) - 20} more")

    # Show review details if requested
    if args.show_review and review_details:
        print("\n--- CHANGE DETAILS ---")
        for filename, changes in sorted(review_details.items())[:10]:
            print(f"\n{filename}:")
            for change in changes:
                print(f"    {change}")
        if len(review_details) > 10:
            print(f"\n... and {len(review_details) - 10} more files")

    # Show errors
    if results["ERRORS"]:
        print(f"\n--- ERRORS ({len(results['ERRORS'])}) ---")
        for e in results["ERRORS"]:
            print(f"  ! {e}")

    if not args.apply:
        print("\n" + "=" * 60)
        print("This was a DRY-RUN. Use --apply to actually make changes.")
        print("Use --force-all --apply to replace all files including those with changes.")
        print("Use --show-review to see details of changed files.")
        print("=" * 60)

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
