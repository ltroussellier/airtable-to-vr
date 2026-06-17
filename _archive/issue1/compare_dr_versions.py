#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Compare CMIP7 Data Request v1.2.2.3 vs v1.2.2.4
Focus on branded variable differences (what we need to create in the CV).
"""

from data_request_api.query.data_request import DataRequest as CMIP7DataRequest
from data_request_api.content.dump_transformation import get_transformed_content


def load_version(version_str):
    """Load a data request version and extract branded variable names + metadata."""
    content = get_transformed_content(version=version_str, force_retrieve=False)
    data_request = CMIP7DataRequest.from_separated_inputs(**content)
    variables = data_request.get_variables()

    var_dict = {}
    for v in variables:
        bn = str(v.branded_variable_name)
        var_dict[bn] = v
    return var_dict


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
common = old_names & new_names

print(f"\n{'='*70}")
print(f"COMPARISON: v1.2.2.3 vs v1.2.2.4")
print(f"{'='*70}")
print(f"  v1.2.2.3 total: {len(old_names)}")
print(f"  v1.2.2.4 total: {len(new_names)}")
print(f"  In common:      {len(common)}")
print(f"  ADDED in v1.2.2.4:   {len(added)}")
print(f"  REMOVED in v1.2.2.4: {len(removed)}")

if added:
    print(f"\n{'='*70}")
    print(f"ADDED branded variables in v1.2.2.4 ({len(added)}):")
    print(f"{'='*70}")
    # Group by variable root
    added_by_root = {}
    for name in added:
        root = name.split("_")[0] if "_" in name else name
        added_by_root.setdefault(root, []).append(name)

    for root in sorted(added_by_root.keys()):
        names = added_by_root[root]
        print(f"\n  [{root}] ({len(names)} variables):")
        for n in sorted(names):
            print(f"    + {n}")

if removed:
    print(f"\n{'='*70}")
    print(f"REMOVED branded variables in v1.2.2.4 ({len(removed)}):")
    print(f"{'='*70}")
    removed_by_root = {}
    for name in removed:
        root = name.split("_")[0] if "_" in name else name
        removed_by_root.setdefault(root, []).append(name)

    for root in sorted(removed_by_root.keys()):
        names = removed_by_root[root]
        print(f"\n  [{root}] ({len(names)} variables):")
        for n in sorted(names):
            print(f"    - {n}")

# Check for attribute changes in common variables
print(f"\n{'='*70}")
print(f"ATTRIBUTE CHANGES in common variables:")
print(f"{'='*70}")

changes_found = 0
for bn in sorted(common):
    v_old = vars_old[bn]
    v_new = vars_new[bn]
    old_attrs = v_old.__dict__.get("attributes", {})
    new_attrs = v_new.__dict__.get("attributes", {})
    diffs = []
    all_keys = set(list(old_attrs.keys()) + list(new_attrs.keys()))
    for key in sorted(all_keys):
        old_val = old_attrs.get(key)
        new_val = new_attrs.get(key)
        if str(old_val) != str(new_val):
            diffs.append((key, old_val, new_val))
    if diffs:
        changes_found += 1
        if changes_found <= 50:  # limit output
            print(f"\n  {bn}:")
            for key, old_val, new_val in diffs:
                print(f"    {key}: {old_val!r} -> {new_val!r}")

if changes_found > 50:
    print(f"\n  ... and {changes_found - 50} more variables with attribute changes")
elif changes_found == 0:
    print("  No attribute changes found in common variables.")

print(f"\nTotal variables with attribute changes: {changes_found}")

# Summary for CV creation
print(f"\n{'='*70}")
print(f"SUMMARY FOR CV CREATION:")
print(f"{'='*70}")
print(f"  New branded variables to CREATE: {len(added)}")
print(f"  Branded variables to REMOVE:     {len(removed)}")
print(f"  Branded variables to UPDATE:     {changes_found}")
print(f"  Branded variables unchanged:     {len(common) - changes_found}")

# Extract unique new variable roots
if added:
    new_roots = set()
    for name in added:
        root = name.split("_")[0] if "_" in name else name
        if root not in {n.split("_")[0] if "_" in n else n for n in old_names}:
            new_roots.add(root)
    if new_roots:
        print(f"\n  NEW variable roots (not in v1.2.2.3): {sorted(new_roots)}")

# Extract new labels
if added:
    new_suffixes = set()
    old_suffixes = set()
    for name in new_names:
        if "_" in name:
            new_suffixes.add(name.split("_", 1)[1])
    for name in old_names:
        if "_" in name:
            old_suffixes.add(name.split("_", 1)[1])
    added_suffixes = sorted(new_suffixes - old_suffixes)
    if added_suffixes:
        print(f"\n  NEW branding suffixes ({len(added_suffixes)}):")
        for s in added_suffixes:
            print(f"    + {s}")
