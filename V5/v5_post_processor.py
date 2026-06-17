#!/usr/bin/env python3
"""
V5 Post-Processor

Transforms V5_output branded variable JSON files for compatibility with WCRP-universe.

Transformations:
1. type: "branded_variable" → "known_branded_variable"
2. Filename and id: must be lowercase
3. drs_name and variable_root_name: keep CamelCase as-is
4. Remove duplicate entries (_2, _3, etc.) after verifying they have identical content
"""

import json
import re
import shutil
from pathlib import Path
from collections import defaultdict


INPUT_DIR = Path(__file__).parent.parent / "V5_output" / "branded_variable_json"
OUTPUT_DIR = (
    Path(__file__).parent.parent / "V5_output_postproc" / "branded_variable_json"
)


def normalize_filename(filename: str) -> str:
    """Convert filename to lowercase."""
    return filename.lower()


def normalize_id(id_value: str) -> str:
    """Convert id to lowercase."""
    return id_value.lower()


def is_duplicate_file(filename: str) -> bool:
    """Check if filename is a duplicate (ends with _2.json, _3.json, etc.)."""
    return bool(re.search(r"_\d+\.json$", filename))


def get_base_filename(filename: str) -> str:
    """Get base filename without duplicate suffix."""
    return re.sub(r"_\d+(\.json)$", r"\1", filename)


def files_have_same_content(
    file1_data: dict, file2_data: dict
) -> tuple[bool, list[str]]:
    """
    Compare two JSON files for semantic equality.

    Returns (is_same, list_of_differences)
    """
    differences = []

    # Fields to compare (excluding id which may differ due to _2 suffix)
    fields_to_compare = [
        "cf_standard_name",
        "cf_units",
        "cf_sn_status",
        "variable_root_name",
        "var_def_qualifier",
        "branding_suffix_name",
        "description",
        "dimensions",
        "cell_methods",
        "cell_measures",
        "realm",
        "temporal_label",
        "vertical_label",
        "horizontal_label",
        "area_label",
        "positive_direction",
    ]

    for field in fields_to_compare:
        val1 = file1_data.get(field)
        val2 = file2_data.get(field)
        if val1 != val2:
            differences.append(f"{field}: '{val1}' vs '{val2}'")

    return len(differences) == 0, differences


def transform_json(data: dict, new_filename: str) -> dict:
    """
    Transform JSON data for universe compatibility.

    - type: branded_variable → known_branded_variable
    - id: lowercase version of the filename (without .json)
    - drs_name, variable_root_name: keep as-is (CamelCase)
    """
    transformed = data.copy()

    # Fix type
    if transformed.get("type") == "branded_variable":
        transformed["type"] = "known_branded_variable"

    # Fix id to be lowercase (matching filename)
    new_id = new_filename.replace(".json", "")
    transformed["id"] = new_id

    # drs_name stays as-is (CamelCase) - no change needed
    # variable_root_name stays as-is (CamelCase) - no change needed

    return transformed


def process_files():
    """Main processing function."""
    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Group files by base name
    file_groups = defaultdict(list)

    for json_file in sorted(INPUT_DIR.glob("*.json")):
        base_name = get_base_filename(json_file.name)
        file_groups[base_name].append(json_file)

    stats = {
        "total_input_files": 0,
        "output_files": 0,
        "duplicates_removed": 0,
        "duplicates_with_differences": [],
    }

    for base_name, files in sorted(file_groups.items()):
        stats["total_input_files"] += len(files)

        # Read the primary file (without suffix)
        primary_file = None
        duplicate_files = []

        for f in files:
            if is_duplicate_file(f.name):
                duplicate_files.append(f)
            else:
                primary_file = f

        # If no primary file, use the first duplicate as primary
        if primary_file is None and duplicate_files:
            primary_file = duplicate_files.pop(0)

        if primary_file is None:
            print(f"WARNING: No files found for base name {base_name}")
            continue

        # Read primary file
        with open(primary_file, "r", encoding="utf-8") as f:
            primary_data = json.load(f)

        # Verify duplicates have same content
        for dup_file in duplicate_files:
            with open(dup_file, "r", encoding="utf-8") as f:
                dup_data = json.load(f)

            is_same, differences = files_have_same_content(primary_data, dup_data)
            if not is_same:
                stats["duplicates_with_differences"].append(
                    {
                        "primary": primary_file.name,
                        "duplicate": dup_file.name,
                        "differences": differences,
                    }
                )

            stats["duplicates_removed"] += 1

        # Transform and write output
        output_filename = normalize_filename(base_name)
        transformed_data = transform_json(primary_data, output_filename)

        output_path = OUTPUT_DIR / output_filename
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(transformed_data, f, indent=2, ensure_ascii=False)
            f.write("\n")

        stats["output_files"] += 1

    return stats


def write_duplicates_report(stats: dict, report_path: Path):
    """Write a detailed markdown report of duplicate differences."""
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Duplicate Differences Report\n\n")
        f.write(f"Generated by v5_post_processor.py\n\n")
        f.write("## Summary\n\n")
        f.write(f"- Total duplicates removed: {stats['duplicates_removed']}\n")
        f.write(
            f"- Duplicates with differences: {len(stats['duplicates_with_differences'])}\n"
        )
        f.write(
            f"- Duplicates with identical content: {stats['duplicates_removed'] - len(stats['duplicates_with_differences'])}\n\n"
        )

        if not stats["duplicates_with_differences"]:
            f.write("All duplicates had identical content.\n")
            return

        f.write("## Differences\n\n")
        f.write(
            "The primary file (without suffix) was kept. The following differences were found:\n\n"
        )

        for item in stats["duplicates_with_differences"]:
            f.write(f"### {item['primary']} vs {item['duplicate']}\n\n")
            f.write("| Field | Primary | Duplicate |\n")
            f.write("|-------|---------|----------|\n")
            for diff in item["differences"]:
                # Parse the difference string
                field, values = diff.split(": ", 1)
                # Extract the two values
                parts = values.split(" vs ")
                if len(parts) == 2:
                    val1 = parts[0].strip("'").replace("\n", "\\n")[:80]
                    val2 = parts[1].strip("'").replace("\n", "\\n")[:80]
                    f.write(f"| {field} | {val1}... | {val2}... |\n")
            f.write("\n")


def main():
    print("V5 Post-Processor")
    print("=" * 50)
    print(f"Input:  {INPUT_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    if not INPUT_DIR.exists():
        print(f"ERROR: Input directory does not exist: {INPUT_DIR}")
        return 1

    stats = process_files()

    print("Processing complete!")
    print("-" * 50)
    print(f"Total input files:    {stats['total_input_files']}")
    print(f"Output files:         {stats['output_files']}")
    print(f"Duplicates removed:   {stats['duplicates_removed']}")

    if stats["duplicates_with_differences"]:
        print()
        print(
            f"WARNING: {len(stats['duplicates_with_differences'])} duplicates had differences!"
        )

        # Write detailed report
        report_path = OUTPUT_DIR.parent / "duplicates_report.md"
        write_duplicates_report(stats, report_path)
        print(f"Detailed report written to: {report_path}")

        print()
        for item in stats["duplicates_with_differences"][:5]:
            print(f"  {item['primary']} vs {item['duplicate']}:")
            for diff in item["differences"]:
                print(f"    - {diff[:100]}...")
        if len(stats["duplicates_with_differences"]) > 5:
            print(
                f"  ... and {len(stats['duplicates_with_differences']) - 5} more (see report)"
            )
    else:
        print()
        print("All duplicates had identical content.")

    return 0


if __name__ == "__main__":
    exit(main())
