"""Audit long-form ISO dates, instrument IDs, price conventions and matched reference cells."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path


def read(path):
    cells, basis = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        fields = rows.fieldnames or []
        if not {"date", "series", "value", "basis"} <= set(fields) or len(set(fields)) != len(fields):
            raise ValueError("expected unique date,series,value,basis columns")
        for row in rows:
            day = date.fromisoformat(row["date"]).isoformat()
            name, unit = row["series"].strip(), row["basis"].strip()
            key = day, name
            value = Decimal(row["value"])
            if not name or not unit or not value.is_finite() or key in cells:
                raise ValueError(f"invalid or duplicate observation {key}")
            if basis.setdefault(name, unit) != unit:
                raise ValueError("changed basis for " + name)
            cells[key] = value
    if not cells:
        raise ValueError("empty data")
    return cells, basis


def audit(source, reference=None, tolerance=Decimal(0)):
    if not tolerance.is_finite() or tolerance < 0:
        raise ValueError("invalid tolerance")
    cells, bases = read(source)
    cross = defaultdict(dict)
    for (day, name), value in cells.items():
        cross[day][name] = value
    incomplete, duplicates, seen = [], [], {}
    for day, row in sorted(cross.items()):
        if len(row) != len(bases):
            incomplete.append([day, sorted(set(bases) - set(row))])
        signature = tuple(sorted(row.items()))
        if signature in seen:
            duplicates.append([seen[signature], day])
        seen[signature] = day
    ref, checked, gaps, conflicts = {}, 0, [], []
    if reference:
        if reference.samefile(source):
            raise ValueError("same source is not corroboration")
        ref, units = read(reference)
        for key in sorted(cells):
            if key not in ref:
                gaps.append(key)
                continue
            if units[key[1]] != bases[key[1]]:
                raise ValueError(f"reference basis mismatch {key}")
            checked += 1
            if abs(ref[key] - cells[key]) > tolerance:
                conflicts.append([*key, str(cells[key]), str(ref[key])])
    return dict(source_sha256=sha256(source.read_bytes()).hexdigest(),
                reference_sha256=sha256(reference.read_bytes()).hexdigest() if reference else None,
                bases=bases, days=len(cross), cells=len(cells), checked=checked,
                unchecked=len(cells)-checked, unmatched=gaps, reference_only=sorted(set(ref)-set(cells)),
                missing=incomplete, repeated_snapshots=duplicates, discrepancies=conflicts,
                tolerance=str(tolerance), independence_verified=False, corrected=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--reference", type=Path)
    p.add_argument("--tolerance", default="0")
    a = p.parse_args()
    try:
        result = audit(a.source, a.reference, Decimal(a.tolerance))
    except (OSError, ValueError, AttributeError, TypeError, InvalidOperation) as exc:
        p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if any(result[k] for k in ("missing", "repeated_snapshots",
                                                "unchecked", "reference_only", "discrepancies")) else 0)
