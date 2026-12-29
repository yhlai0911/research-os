"""Synthetic counterexamples for the installed, standalone daily-quote screen."""
import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/primitives/data-feasibility/scripts/audit_market.py"
HEADER = "date,series,basis,open,high,low,close,spread,volume\n"


def quote(day, price, series="A", change=1, volume=10):
    return f"2024-03-{day:02d},{series},raw,{price},{price+1},{price-1},{price},{change},{volume}\n"


def check(path, *options, code=3):
    result = subprocess.run([sys.executable, SCRIPT, path, *options], cwd=path.parent,
                            capture_output=True, text=True)
    assert result.returncode == code, result.stderr or result.stdout
    assert "Traceback" not in result.stderr
    if code != 2:
        return json.loads(result.stdout)


def test_calendar_must_not_be_a_copy_of_quotes(tmp_path):
    path = tmp_path / "quotes.csv"
    path.write_text(HEADER + quote(1, 10))
    copied = tmp_path / "calendar.csv"
    copied.write_bytes(path.read_bytes())
    for calendar in (path, copied):
        check(path, "--calendar", calendar, code=2)


def test_all_series_all_dates_even_when_spread_differs(tmp_path):
    path = tmp_path / "quotes.csv"
    # Three non-adjacent repeated panels, differently ordered and with different changes.
    original = HEADER + "".join(
        quote(d, 10 * i + (d - 1) % 3, f"S{i}", change=d)
        for d in range(1, 7) for i in (range(20) if d <= 3 else reversed(range(20)))
    )
    path.write_text(original)
    result = check(path)
    repeats = result["repeats"]
    assert len(repeats["ohlc"]) == 60
    assert repeats["panel_ohlc"] == [
        dict(dates=[f"2024-03-0{i}", f"2024-03-0{i+3}"], series=20, pairs=1)
        for i in range(1, 4)
    ]
    assert not repeats["panel_full_row"] and not repeats["full_row"]
    assert len(result["suspect_dates"]) == 6 and len(result["suspects"]) == 120
    assert not result["corrected"] and not result["original_values_verified"]
    assert path.read_text() == original


def test_full_rows_and_partial_panels_are_distinct(tmp_path):
    path = tmp_path / "quotes.csv"
    path.write_text(HEADER + quote(1, 1) + quote(2, 1) + quote(3, 1, volume=50) + quote(4, 1)
                    + quote(1, 2, "B") + quote(2, 2, "B") + quote(3, 2, "B"))
    r = check(path)
    assert r["coverage"]["missing"] == [["2024-03-04", "B"]]
    assert r["coverage"]["calendar"] == "observed_union_only"
    assert r["repeats"]["panel_ohlc"][0]["pairs"] == 3
    assert r["repeats"]["panel_full_row"][0]["pairs"] == 1
    assert len(r["repeats"]["full_row"][0]["dates"]) == 3
    assert r["change"] is None and r["witness"] is None and r["impact"] is None


def test_duplicate_key_missing_session_and_change_endpoints(tmp_path):
    path, calendar = tmp_path / "quotes", tmp_path / "calendar"
    calendar.write_text("date,series\n" + "".join(f"2024-03-0{i},A\n" for i in range(1, 7)))
    path.write_text(HEADER + quote(1, 5) + quote(2, 6) + quote(2, 7) + quote(3, 20)
                    + quote(5, 100) + quote(6, 102) + quote(7, 105))
    r = check(path, "--calendar", calendar, "--change", "spread")
    assert r["duplicate_keys"] == [dict(key=["2024-03-02", "A"], count=2, identical_rows=False)]
    assert r["coverage"]["rows"] == 7 and r["coverage"]["unambiguous_keys"] == 5
    assert r["coverage"]["missing"] == [["2024-03-04", "A"]]
    assert r["coverage"]["unexpected"] == [["2024-03-07", "A"]]
    assert r["change"]["checked"] == 1 and len(r["change"]["unchecked"]) == 4
    assert r["change"]["conflicts"] == [
        dict(previous=["2024-03-05", "A"], current=["2024-03-06", "A"], difference="2", reported="1")
    ]
    assert [s["key"][0] for s in r["suspects"] if "change" in s["reasons"]] == ["2024-03-05", "2024-03-06"]


def test_independent_origin_evidence_and_cell_counts(tmp_path):
    source, reference, calendar, evidence = [tmp_path / f for f in ("quotes", "other", "calendar", "lineage")]
    source.write_text(HEADER + quote(1, 10) + quote(1, 20, "B") + quote(2, 11))
    calendar.write_text("date,series\n2024-03-01,A\n2024-03-01,B\n2024-03-02,A\n")
    evidence.write_text("Synthetic provenance fixture, two distinct upstream paths.")
    options = ["--calendar", calendar, "--reference", reference, "--lineage", evidence]
    reference.write_bytes(source.read_bytes())
    check(source, *options, "--origins", "X", "Y", code=2)
    reference.write_text("date,series,basis,close\n2024-03-01,A,raw,10.02\n"
                         "2024-03-01,B,adjusted,31\n2024-03-03,A,raw,12\n")
    check(source, *options, code=2)
    check(source, *options, "--origins", "X", "x", code=2)
    options += ["--origins", "X", "Y", "--tolerance", "0.01"]
    r = check(source, *options)["witness"]
    assert r["eligible"] == 12 and r["checked"] == 1 and r["unchecked"] == 11
    assert r["checked_fields"] == dict(open=0, high=0, low=0, close=1)
    assert r["incompatible_basis"] == [["2024-03-01", "B"]]
    assert r["source_only"] == [["2024-03-02", "A"]] and r["reference_only"] == [["2024-03-03", "A"]]
    assert r["conflicts"] == [dict(key=["2024-03-01", "A"], field="close", source="10", reference="10.02")]
    reference.write_text(source.read_text().replace("10,11,9,10,", "10,11,9,10.01,"))
    result = check(source, *options, "--change", "spread", code=0)
    assert result["witness"]["checked"] == 12 and not result["witness"]["independence_verified"]
    assert not result["original_values_verified"] and not result["inference_verified"]


def test_fitted_observations_count_once_and_reverse(tmp_path):
    source, sample = tmp_path / "quotes", tmp_path / "dependencies"
    source.write_text(HEADER + quote(1, 10) + quote(2, 11) + quote(3, 10, change=-1) + quote(4, 12)
                      + "".join(quote(day, 25 + day, "B") for day in range(1, 5)))
    dependencies = ("observation,date,series,role,value\n"
                    "a,2024-03-01,A,start,2\na,2024-03-03,A,end,2\n"
                    "b,2024-03-03,A,lag,2\nc,2024-03-01,A,rank,2\n"
                    "d,2024-03-01,B,start,-1\ne,2024-03-02,A,start,-1\n")
    sample.write_text(dependencies)
    r = check(source, "--sample", sample)["impact"]
    assert r["n"] == 5 and len(r["hits"]) == 4 and r["mean"] == "0.8"
    assert r["exclusions"]["any_flagged_key"] == dict(removed=["a", "b", "c"], retained=2, mean="-1", sign_flip=True)
    assert r["exclusions"]["any_flagged_day"]["removed"] == ["a", "b", "c", "d"]
    sample.write_text(dependencies.replace("A,end,2", "A,end,3"))
    check(source, "--sample", sample, code=2)
    sample.write_text(dependencies.replace("A,end,2", "C,end,2"))
    check(source, "--sample", sample, code=2)
    sample.write_text("observation,date,series,role\na,2024-03-01,A,start\n")
    result = check(source, "--sample", sample)["impact"]["exclusions"]["any_flagged_key"]
    assert result == dict(removed=["a"], retained=0, mean=None, sign_flip=None)


def test_same_day_exact_duplicates_bounds_and_unavailable_change(tmp_path):
    path = tmp_path / "quotes"
    path.write_text(HEADER + 2 * quote(1, 20) + quote(2, 21).replace("21,22,20,21", "23,22,20,21")
                    + quote(3, 22, change="") + quote(4, 23, change="1.01"))
    r = check(path, "--change", "spread", "--tolerance", "0.01")
    assert r["duplicate_keys"] == [dict(key=["2024-03-01", "A"], count=2, identical_rows=True)]
    assert r["suspects"][1] == dict(key=["2024-03-02", "A"], reasons=["range"])
    assert r["change"]["eligible"] == 3 and r["change"]["checked"] == 1
    assert not r["change"]["conflicts"] and not r["repeats"]["full_row"]
    check(path, "--change", "close", code=2)
    check(path, "--tolerance", "-1", code=2)
    check(path, "--tolerance", "NaN", code=2)


@pytest.mark.parametrize("bad", [
    quote(2, 11).replace("raw", "adjusted"), quote(2, 11).replace("11", "NaN"),
    quote(2, 12).replace("raw", ""), quote(2, 11).replace("03-02", "02-31"),
])
def test_invalid_price_inputs(tmp_path, bad):
    source = tmp_path / "quotes"
    source.write_text(HEADER + quote(1, 10) + bad)
    check(source, code=2)
