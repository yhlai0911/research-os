"""Screen local daily quotes, compare a witness and trace flags to fitted observations."""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, DecimalException
from hashlib import sha256
from pathlib import Path


OHLC = ("open", "high", "low", "close")


def rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        if not required <= set(fields) or len(set(fields)) != len(fields) or "" in fields:
            raise ValueError(f"{path.name}: need unique columns including {sorted(required)}")
        count = 0
        for row in reader:
            count += 1
            if None in row or None in row.values() or any(not row[f].strip() for f in required):
                raise ValueError(f"{path.name}: malformed record {count}")
            row = {k: v.strip() for k, v in row.items()}
            day = date.fromisoformat(row["date"]).isoformat()
            yield (day, row["series"]), row
        if not count:
            raise ValueError(f"{path.name}: empty input")


def number(value):
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError("nonfinite number")
    return result


def quotes(path, change=None, witness=False):
    data, bases, duplicates = {}, {}, {}
    required = {"date", "series", "basis", "close"}
    if not witness:
        required.update(OHLC)
    for key, row in rows(path, required):
        series, basis = key[1], row["basis"]
        if bases.setdefault(series, basis) != basis:
            raise ValueError(f"mixed bases for {series}, split by basis before comparing")
        for field in OHLC:
            if field in row:
                row[field] = number(row[field]) if row[field] else None
        if change:
            if change in required or change not in row:
                raise ValueError("name a separate signed point-change column")
            row[change] = number(row[change]) if row[change] else None
        if key in data:
            detail = duplicates.setdefault(key, dict(count=1, identical_rows=True))
            detail["count"] += 1
            detail["identical_rows"] &= data[key] == row
        data[key] = row
    # Never select a winner on an ambiguous key.
    for key in duplicates:
        del data[key]
    return data, bases, duplicates


def repetitions(data, expected, flags):
    panels = defaultdict(dict)
    expected_members = defaultdict(set)
    for day, series in expected:
        expected_members[day].add(series)
    for (day, series), row in data.items():
        panels[day][series] = row
    complete = [d for d in sorted(panels) if panels[d].keys() == expected_members[d]]
    result = {"complete_panels": len(complete)}
    payload = sorted(set(next(iter(data.values()), {})) - {"date"})
    for label, fields in (("ohlc", OHLC), ("full_row", payload)):
        per_series, per_panel = defaultdict(list), defaultdict(list)
        for (day, series), row in sorted(data.items()):
            signature = tuple(row[f] for f in fields)
            per_series[series, signature].append(day)
        for day in complete:
            signature = tuple((s, *(row[f] for f in fields)) for s, row in sorted(panels[day].items()))
            per_panel[signature].append(day)
        groups = []
        for (series, _), days in per_series.items():
            if len(days) > 1:
                groups.append(dict(series=series, dates=days))
                for day in days:
                    flags[day, series].add(label)
        result[label] = groups
        result["panel_" + label] = [
            dict(dates=days, series=len(signature), pairs=len(days) * (len(days) - 1) // 2)
            for signature, days in per_panel.items() if len(days) > 1
        ]
    return result


def changes(data, expected, field, tolerance, flags):
    if not field:
        return None
    previous, gaps, conflicts = {}, [], []
    checked = 0
    for day, series in sorted(expected):
        key = day, series
        prior = previous.get(series)
        previous[series] = key
        if prior is None:
            continue
        if prior not in data or key not in data or data[key][field] is None:
            gaps.append([prior, key])
            continue
        checked += 1
        delta = data[key]["close"] - data[prior]["close"]
        reported = data[key][field]
        if abs(delta - reported) > tolerance:
            conflicts.append(dict(previous=prior, current=key, difference=str(delta), reported=str(reported)))
            for endpoint in (prior, key):
                flags[endpoint].add("change")
    return dict(field=field, eligible=checked + len(gaps), checked=checked, unchecked=gaps, conflicts=conflicts,
                initial_without_predecessor=len(previous))


def compare(data, source_keys, reference, origins, lineage, hashes, tolerance, flags):
    if not any((reference, origins, lineage)):
        return None
    if not (reference and origins and lineage):
        raise ValueError("supply --reference, --origins and --lineage together")
    roots = {v.strip().casefold() for v in origins}
    if len(roots) != 2 or "" in roots or hashes["source"] == hashes["reference"]:
        raise ValueError("same upstream or identical file cannot establish independence")
    if not lineage.read_bytes().strip() or hashes["lineage"] in (hashes["reference"], hashes["source"]):
        raise ValueError("supply separate provenance evidence")
    other, bases, duplicates = quotes(reference, witness=True)
    if duplicates:
        raise ValueError("ambiguous reference keys")
    checked_fields = dict.fromkeys(OHLC, 0)
    conflicts, incompatible = [], []
    for key in sorted(data.keys() & other.keys()):
        if data[key]["basis"] != bases[key[1]]:
            incompatible.append(key)
            continue
        for field in OHLC:
            actual, candidate = data[key][field], other[key].get(field)
            if candidate is None:
                continue
            checked_fields[field] += 1
            if abs(actual - candidate) > tolerance:
                conflicts.append(dict(key=key, field=field, source=str(actual), reference=str(candidate)))
                flags[key].add("reference")
    eligible = 4 * len(source_keys)
    checked = sum(checked_fields.values())
    return dict(origins=origins, bases=bases, eligible=eligible, checked=checked, checked_fields=checked_fields,
                unchecked=eligible - checked,
                source_only=sorted(source_keys - other.keys()), reference_only=sorted(other.keys() - source_keys),
                incompatible_basis=incompatible, conflicts=conflicts, independence_verified=False)


def impact(sample, known, flags):
    if not sample:
        return None
    units, values, exposed, hits = set(), {}, defaultdict(set), []
    flagged_days = {d for d, _ in flags}
    for key, row in rows(sample, {"observation", "date", "series", "role"}):
        if key not in known:
            raise ValueError(f"dependency outside audit universe {key}")
        obs = row["observation"]
        units.add(obs)
        if "value" in row:
            value = number(row["value"])
            if values.setdefault(obs, value) != value:
                raise ValueError("inconsistent values for one observation")
        if key[0] in flagged_days:
            exposed["any_flagged_day"].add(obs)
        if key in flags:
            exposed["any_flagged_key"].add(obs)
            for reason in flags[key]:
                exposed[reason].add(obs)
            hits.append(dict(observation=obs, role=row["role"], key=key))

    def mean(ids):
        if values and ids:
            return sum(values[i] for i in sorted(ids)) / len(ids)

    before = mean(units)
    scenarios = {}
    for reason in sorted(set(exposed) | {"any_flagged_key", "any_flagged_day"}):
        removed = exposed[reason]
        retained = units - removed
        after = mean(retained)
        scenarios[reason] = dict(removed=sorted(removed), retained=len(retained),
                                 mean=str(after) if after is not None else None,
                                 sign_flip=(before < 0 < after or after < 0 < before) if after is not None else None)
    return dict(n=len(units), hits=hits, mean=str(before) if before is not None else None,
                exclusions=scenarios, dependency_completeness_verified=False)


def audit(source, calendar=None, change=None, reference=None, origins=None, lineage=None,
          sample=None, tolerance="0"):
    tolerance = number(tolerance)
    if tolerance < 0:
        raise ValueError("negative tolerance")
    files = dict(source=source, calendar=calendar, reference=reference, lineage=lineage, sample=sample)
    hashes = {k: sha256(v.read_bytes()).hexdigest() for k, v in files.items() if v}
    if calendar and hashes["source"] == hashes["calendar"]:
        raise ValueError("the quote extract cannot serve as its own calendar")
    data, bases, duplicates = quotes(source, change)
    observed = data.keys() | duplicates.keys()
    dates = {day for day, _ in observed}
    if calendar:
        schedule = [key for key, _ in rows(calendar, {"date", "series"})]
        expected = set(schedule)
        if len(schedule) != len(expected):
            raise ValueError("duplicate calendar keys")
    else:
        expected = {(day, s) for day in dates for s in bases}
    flags = defaultdict(set)
    for key in duplicates:
        flags[key].add("duplicate_key")
    for key in expected - observed:
        flags[key].add("missing")
    for key in observed - expected:
        flags[key].add("unexpected")
    for key, row in data.items():
        opening, high, low, close = (row[f] for f in OHLC)
        if not (low <= opening <= high and low <= close <= high):
            flags[key].add("range")
    repeats = repetitions(data, expected, flags)
    movement = changes(data, expected, change, tolerance, flags)
    witness = compare(data, observed, reference, origins, lineage, hashes, tolerance, flags)
    coverage = dict(calendar="supplied" if calendar else "observed_union_only",
                    expected=len(expected), observed=len(observed), dates=len(dates),
                    rows=len(data) + sum(v["count"] for v in duplicates.values()), unambiguous_keys=len(data),
                    missing=sorted(expected - observed), unexpected=sorted(observed - expected))
    review = bool(flags or not calendar or not witness or witness["unchecked"] or
                  witness["reference_only"] or (movement and movement["unchecked"]))
    return dict(sha256=hashes, bases=bases, tolerance=str(tolerance), coverage=coverage,
                duplicate_keys=[dict(key=k, **v) for k, v in sorted(duplicates.items())],
                repeats=repeats, change=movement, witness=witness,
                suspect_dates=sorted({day for day, _ in flags}),
                suspects=[dict(key=k, reasons=sorted(v)) for k, v in sorted(flags.items())],
                impact=impact(sample, expected | observed, flags), review_required=review,
                original_values_verified=False, corrected=False, inference_verified=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="date,series,basis,open,high,low,close and other fields")
    parser.add_argument("--calendar", type=Path, help="expected date,series keys")
    parser.add_argument("--change", help="signed change in points from previous session close")
    parser.add_argument("--tolerance", default="0", help="absolute point tolerance for change and witness")
    parser.add_argument("--reference", type=Path, help="second date,series,basis,close CSV with optional OHL")
    parser.add_argument("--origins", nargs=2, help="distinct upstream source IDs")
    parser.add_argument("--lineage", type=Path, help="local evidence of independent acquisition")
    parser.add_argument("--sample", type=Path, help="observation,date,series,role[,value] dependencies")
    try:
        result = audit(**vars(parser.parse_args()))
    except (OSError, ValueError, DecimalException, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(3 if result["review_required"] else 0)
