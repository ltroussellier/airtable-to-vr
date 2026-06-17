#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generate output files for DR v1.2.2.4 delta vs v1.2.2.3.
Creates terms to add/remove in CMIP7_CVs and WCRP-universe.
"""

import json
import os
from pathlib import Path

from data_request_api.query.data_request import DataRequest as CMIP7DataRequest
from data_request_api.content.dump_transformation import get_transformed_content


OUTPUT_ROOT = Path("dr_1_2_2_4_output")


def load_version(version_str):
    content = get_transformed_content(version=version_str, force_retrieve=False)
    data_request = CMIP7DataRequest.from_separated_inputs(**content)
    variables = data_request.get_variables()
    var_dict = {}
    for v in variables:
        bn = str(v.branded_variable_name)
        var_dict[bn] = v
    return var_dict


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.write("\n")
    print(f"  Written: {path}")


def extract_variable_metadata(dr_variable):
    """Extract variable root metadata from a DR variable object."""
    attrs = dr_variable.__dict__.get("attributes", {})
    meta = {}
    for key, val in attrs.items():
        # Convert ConstantValueObj to its value
        if hasattr(val, "value"):
            meta[key] = val.value
        elif val is not None:
            meta[key] = str(val)
    return meta


def main():
    print("Loading v1.2.2.3...")
    vars_old = load_version("v1.2.2.3")
    print(f"  -> {len(vars_old)} branded variables")

    print("Loading v1.2.2.4...")
    vars_new = load_version("v1.2.2.4")
    print(f"  -> {len(vars_new)} branded variables")

    old_names = set(vars_old.keys())
    new_names = set(vars_new.keys())

    added = sorted(new_names - old_names)
    removed = sorted(old_names - new_names)

    # Identify new variable roots
    old_roots = {n.split("_")[0] for n in old_names}
    new_variable_roots = set()
    for name in added:
        root = name.split("_")[0] if "_" in name else name
        if root not in old_roots:
            new_variable_roots.add(root)

    print(f"\nAdded: {added}")
    print(f"Removed: {removed}")
    print(f"New variable roots: {new_variable_roots}")

    # Clean output directory
    if OUTPUT_ROOT.exists():
        import shutil
        shutil.rmtree(OUTPUT_ROOT)

    # =========================================================
    # CMIP7_CVs output
    # =========================================================
    cmip7_bv = OUTPUT_ROOT / "CMIP7_CVs" / "branded_variable"
    cmip7_var = OUTPUT_ROOT / "CMIP7_CVs" / "variable"

    # 1. New branded variables to ADD
    for bn in added:
        write_json(cmip7_bv / "to_add" / f"{bn}.json", {
            "@context": "000_context.jsonld",
            "id": bn,
            "type": "known_branded_variable"
        })

    # 2. Branded variables to REMOVE
    for bn in removed:
        write_json(cmip7_bv / "to_remove" / f"{bn}.json", {
            "@context": "000_context.jsonld",
            "id": bn,
            "type": "known_branded_variable",
            "_action": "REMOVE"
        })

    # 3. New variable roots (simple format for CMIP7_CVs)
    for root in sorted(new_variable_roots):
        write_json(cmip7_var / "to_add" / f"{root}.json", {
            "@context": "000_context.jsonld",
            "id": root,
            "type": "variable"
        })

    # =========================================================
    # WCRP-universe output
    # =========================================================
    universe_var = OUTPUT_ROOT / "WCRP-universe" / "variable"

    # New variable roots with full metadata from DR
    for root in sorted(new_variable_roots):
        # Find a DR variable with this root to extract metadata
        dr_var = None
        for bn in added:
            if bn.startswith(root + "_"):
                dr_var = vars_new[bn]
                break
        if dr_var is None:
            # fallback: search all new vars
            for bn, v in vars_new.items():
                if bn.startswith(root + "_"):
                    dr_var = v
                    break

        meta = extract_variable_metadata(dr_var) if dr_var else {}

        # Build variable JSON with available metadata
        var_json = {
            "@context": "000_context.jsonld",
            "id": root.lower(),
            "type": "variable",
            "drs_name": root,
        }

        # Try to extract relevant fields
        if "description" in meta:
            var_json["description"] = meta["description"]
        elif "cf_standard_name_description" in meta:
            var_json["description"] = meta["cf_standard_name_description"]

        if "title" in meta:
            var_json["long_name"] = meta["title"]
        elif "long_name" in meta:
            var_json["long_name"] = meta["long_name"]

        if "cf_standard_name" in meta:
            var_json["standard_name"] = meta["cf_standard_name"]
        elif "standard_name" in meta:
            var_json["standard_name"] = meta["standard_name"]

        if "units" in meta:
            var_json["units"] = meta["units"]
        elif "cf_standard_name_units" in meta:
            var_json["units"] = meta["cf_standard_name_units"]

        write_json(universe_var / "to_add" / f"{root.lower()}.json", var_json)

    # =========================================================
    # Summary report
    # =========================================================
    summary = {
        "data_request_version": "v1.2.2.4",
        "compared_against": "v1.2.2.3",
        "branded_variables": {
            "to_add": added,
            "to_remove": removed,
        },
        "variable_roots": {
            "new_roots": sorted(new_variable_roots),
        },
        "actions": {
            "CMIP7_CVs": {
                "branded_variable/to_add": [f"{bn}.json" for bn in added],
                "branded_variable/to_remove": [f"{bn}.json" for bn in removed],
                "variable/to_add": [f"{r}.json" for r in sorted(new_variable_roots)],
            },
            "WCRP-universe": {
                "variable/to_add": [f"{r.lower()}.json" for r in sorted(new_variable_roots)],
            },
        },
    }
    write_json(OUTPUT_ROOT / "summary.json", summary)

    # Print debug: dump available attributes for new variable roots
    print("\n--- Metadata available for new variable roots ---")
    for root in sorted(new_variable_roots):
        for bn in sorted(vars_new.keys()):
            if bn.startswith(root + "_"):
                meta = extract_variable_metadata(vars_new[bn])
                print(f"\n{bn} attributes:")
                for k, v in sorted(meta.items()):
                    val_str = str(v)[:100]
                    print(f"  {k}: {val_str}")
                break


if __name__ == "__main__":
    main()
