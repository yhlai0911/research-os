"""Check a pre-estimation design: selection first, then substitution on identical keys."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        if not r.fieldnames or set(r.fieldnames) != {"date", "series", "basis", "period", "value"} or len(r.fieldnames) != 5:
            raise ValueError("require date,series,basis,period,value")
        values = {}
        for row in r:
            if None in row or not all(v and v.strip() == v for v in row.values()):
                raise ValueError("empty or malformed cell")
            key = row["date"], row["series"]
            number = float(row["value"])
            if key in values or not math.isfinite(number):
                raise ValueError("duplicate or nonfinite")
            values[key] = row["basis"], row["period"], number
    if not values:
        raise ValueError("empty sample")
    return values


def check(raw, matched, corrected):
    if matched.keys() != corrected.keys() or not matched.keys() <= raw.keys():
        raise ValueError("require identical matched keys within raw")
    changes, counts = [], {}
    for key, (basis, period, value) in raw.items():
        c = counts.setdefault(period, dict(raw=0, matched=0, changed=0))
        c["raw"] += 1
        if key not in matched:
            continue
        if matched[key] != raw[key]:
            raise ValueError("selection changed a raw value or label")
        if corrected[key][:2] != (basis, period):
            raise ValueError("basis or period mismatch")
        c["matched"] += 1
        if corrected[key][2] != value:
            c["changed"] += 1
            changes.append(key)
    if any(not c["matched"] for c in counts.values()):
        raise ValueError("entire period lost")
    return dict(counts=counts, removed=sorted(raw.keys()-matched.keys()),
                changed=sorted(changes), inference_verified=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "matched", "corrected"):
        p.add_argument(name, type=Path)
    files = vars(p.parse_args())
    try:
        result = check(*(load(path) for path in files.values()))
        result["sha256"] = {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in files.items()}
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError) as e:
        p.error(str(e))
