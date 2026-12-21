"""Compare two results.json files, tolerating floating-point noise.

Usage: python tests/compare_results.py before.json after.json

Different CPUs/BLAS builds change the last 1-2 digits of floats (seen in
project 03), so floats are compared with a 1e-9 relative tolerance; everything
else (keys, strings, ints, list lengths) must match exactly.

Retrieval-date fields (keys named "retrieved" or ending "_retrieved") are
ignored: pipelines stamp them with the run date, so they legitimately change
when CI reruns on a later day (seen in project 11 on 2026-12-21).
"""
import json
import math
import sys


def diff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k == "retrieved" or k.endswith("_retrieved"):
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: key missing")
            else:
                diff(a[k], b[k], f"{path}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} -> {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                diff(x, y, f"{path}[{i}]", out)
    elif isinstance(a, float) or isinstance(b, float):
        try:
            if not (math.isnan(a) and math.isnan(b)) and not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12):
                out.append(f"{path}: {a} -> {b}")
        except TypeError:
            out.append(f"{path}: {a!r} -> {b!r}")
    elif a != b:
        out.append(f"{path}: {a!r} -> {b!r}")
    return out


if __name__ == "__main__":
    d = diff(json.load(open(sys.argv[1])), json.load(open(sys.argv[2])))
    if d:
        print("results.json changed on rerun:")
        print("\n".join(d[:30]))
        sys.exit(1)
    print("results.json identical on rerun (floats within 1e-9)")
