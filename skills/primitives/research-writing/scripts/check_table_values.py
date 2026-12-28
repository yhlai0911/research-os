"""Check selected plain numbers in one-line LaTeX rows. Never infer units or evidence."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

NUMBER = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)"
INTERVAL = re.compile(rf"\[\s*({NUMBER})\s*,\s*({NUMBER})\s*\]")


def display(value, places):
    """Round a decimal or exact rational once, with ties away from zero."""
    if not isinstance(value, str) or not re.fullmatch(rf"(?:{NUMBER}|[+-]?\d+/\d+)", value):
        raise ValueError("supply an exact decimal or ratio string in display units")
    if type(places) is not int or not 0 <= places <= 15:
        raise ValueError("invalid places")
    scaled = Fraction(value) * 10 ** places
    whole, remainder = divmod(abs(scaled.numerator), scaled.denominator)
    rounded = whole + (2 * remainder >= scaled.denominator)
    digits = str(rounded).zfill(places + 1)
    sign = "-" if rounded and scaled < 0 else ""
    return sign + (digits[:-places] + "." + digits[-places:] if places else digits)


def check(tex, ledger):
    lines = tex.decode("utf-8").splitlines()
    rows = json.loads(ledger)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty list of checks")
    seen = set()
    results = []
    for row in rows:
        for key in ("prefix", "evidence"):
            if not isinstance(row[key], str) or not row[key].strip() or row[key].startswith("<"):
                raise ValueError(f"missing {key}")
        matches = [(n, s.strip()) for n, s in enumerate(lines, 1)
                   if s.strip().startswith(row["prefix"])]
        if len(matches) != 1:
            raise ValueError(f"expected one row for {row['prefix']!r}, got {len(matches)}")
        line, source = matches[0]
        column, item = row["column"], row["item"]
        if type(column) is not int or column < 1 or type(item) is not int or item not in (1, 2):
            raise ValueError("indices start at one, item is 1 or 2")
        key = (line, column, item)
        if key in seen:
            raise ValueError("duplicate check")
        seen.add(key)
        if r"\&" in source or not source.endswith(r"\\"):
            raise ValueError("expected a plain one-line row")
        cell = source[:-2].split("&")[column - 1].replace("−", "-")
        cell = cell.strip()
        if cell.startswith("$") and cell.endswith("$"):
            cell = cell[1:-1].strip()
        match = INTERVAL.fullmatch(cell)
        if match:
            actual = match[item]
        elif item == 1 and re.fullmatch(NUMBER, cell):
            actual = cell
        else:
            raise ValueError("expected a plain numeric cell or a two-number interval")
        expected = display(row["value"], row["places"])
        results.append(dict(line=line, column=column, item=item, evidence=row["evidence"],
                            actual=actual, expected=expected, matches=actual == expected))
    return dict(tex_sha256=hashlib.sha256(tex).hexdigest(),
                ledger_sha256=hashlib.sha256(ledger).hexdigest(), checks=results,
                discrepancies=sum(not r["matches"] for r in results))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tex", type=Path)
    cli.add_argument("ledger", type=Path)
    args = cli.parse_args()
    try:
        result = check(args.tex.read_bytes(), args.ledger.read_bytes())
    except (ValueError, TypeError, OSError, KeyError, IndexError, ZeroDivisionError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(3 if result["discrepancies"] else 0)
