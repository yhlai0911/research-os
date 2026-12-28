"""Reconcile a numeric estimate, its design and an independent calculation."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def unique(pairs):
    record = {}
    for k, v in pairs:
        if k in record:
            raise ValueError(f"duplicate key {k}")
        record[k] = v
    return record


def detail(value):
    if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
        raise ValueError("explain the inference and its trace")
    return " ".join(value.split()).casefold()


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected a nonnegative count")
    return value


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    return value


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inspect(record, design, data):
    for label, path in (("design", design), ("data", data)):
        if digest(path) != record[label + "_sha256"]:
            raise ValueError(f"stale {label}")
    for key in ("target", "unit", "uncertainty", "rival", "diagnostic"):
        detail(record[key])
    flow, a, b = (record[k] for k in ("flow", "primary", "crosscheck"))
    if not isinstance(flow["excluded"], dict) or not count(flow["retained"]):
        raise ValueError("expected exclusion reasons and a positive retained count")
    gaps = []
    for name in flow["excluded"]:
        detail(name)
    removed = sum(count(v) for v in flow["excluded"].values())
    if flow["retained"] + removed != count(flow["input"]):
        gaps.append("sample-flow")
    for row in (a, b):
        if count(row["n"]) != flow["retained"]:
            gaps.append("denominator")
        if number(row["se"]) < 0:
            raise ValueError("negative standard error")
    for key in ("method", "locator"):
        if detail(a[key]) == detail(b[key]):
            gaps.append("duplicate-" + key)
    tol = number(record["tolerance"])
    if tol < 0:
        raise ValueError("negative tolerance")
    for key in ("estimate", "se"):
        if abs(number(a[key]) - number(b[key])) > tol:
            gaps.append(key)
    tests = record["sensitivity"]
    if not isinstance(tests, list):
        raise ValueError("expected sensitivity list")
    if not tests:
        gaps.append("untested")
    alternative = []
    for row in tests:
        detail(row["interpretation"])
        detail(row["change"])
        if type(row["same_target"]) is not bool:
            raise ValueError("state whether the target changed")
        if not row["same_target"]:
            alternative.append(row["change"])
    return {"discrepancies": sorted(set(gaps)), "different_targets": alternative,
            "absolute_tolerance": tol, "independence_verified": False,
            "inference_verified": False}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("form", "design", "data"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    try:
        row = json.loads(args.form.read_text(encoding="utf8"), object_pairs_hook=unique)
        result = inspect(row, args.design, args.data)
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["discrepancies"] else 0)
