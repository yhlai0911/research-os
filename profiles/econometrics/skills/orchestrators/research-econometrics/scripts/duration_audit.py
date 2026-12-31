"""Read-only arithmetic for fixed-parameter, linear duration models.

One record per fit. No model selection, parameter estimation or academic verdict.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def number(row, name):
    value = row.get(name)
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return value


def diagnostic(row):
    if not isinstance(row, dict):
        raise ValueError("expected a model row")
    for name in ("id", "source"):
        if not isinstance(row.get(name), str) or not row[name].strip():
            raise ValueError(f"provide a nonblank {name}")
    family = row.get("family")
    if family not in ("multiplicative", "shifted-nb"):
        raise ValueError("only multiplicative or shifted-nb linear (1,1) models")
    shifted = family == "shifted-nb"
    variance = "kappa" if shifted else "innovation_variance"
    expected = {"id", "source", "family", "omega", "alpha", "beta", variance}
    if set(row) not in (expected, expected | {"state", "duration"}):
        raise ValueError(f"expected {sorted(expected)}, optionally both state and duration")
    w, a, b, v = (number(row, key) for key in ("omega", "alpha", "beta", variance))
    if w <= 0 or a < 0 or b < 0 or v <= 0:
        raise ValueError("positive intercept and dispersion, nonnegative slopes required")
    persistence = a + b
    factor = persistence**2 + a**2 * v
    if not math.isfinite(factor):
        raise ValueError("nonfinite moment factor")
    result = dict(id=row["id"], source=row["source"], family=family,
                  duration_intercept=w + (1 - persistence if shifted else 0),
                  alpha_plus_beta=persistence,
                  stationary_mean_D=None, second_moment_factor=factor, flags=[])
    # Each condition is evaluated at the supplied point estimate, not its sampling law.
    if persistence < 1:
        result["stationary_mean_D"] = (1 if shifted else 0) + w / (1 - persistence)
    else:
        result["flags"].append("finite-stationary-mean-condition-failed")
    if factor >= 1:
        result["flags"].append("finite-stationary-variance-condition-failed")
    if min(abs(1 - persistence), abs(1 - factor)) < 1e-10:
        result["flags"].append("check-unrounded-coefficients-near-boundary")
    if "duration" in row:
        d, state = (number(row, key) for key in ("duration", "state"))
        if d <= 0 or state <= 0:
            raise ValueError("duration and state on positive D scale required")
        if shifted and (int(d) != d or state <= 1):
            raise ValueError("shifted-nb requires integer D and a conditional mean D above 1")
        # Keep the shift inside the recursion so that omega is always on its fitted scale.
        value = w + a * (d - int(shifted)) + b * (state - int(shifted))
        result["next_mean_D"] = value + int(shifted)
        if shifted:
            product = v * value
            if not math.isfinite(product) or product <= 0:
                raise ValueError("dispersion times next mean X outside numerical range")
            result["probability_D_equals_one"] = math.exp(-math.log1p(product) / v)
    return result


def audit(raw):
    inputs = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(inputs, dict) or set(inputs) != {"schema", "rows"}
            or type(inputs["schema"]) is not int or inputs["schema"] != 1
            or not isinstance(inputs["rows"], list) or not inputs["rows"]):
        raise ValueError("provide schema 1 and a nonempty rows list")
    results = [diagnostic(row) for row in inputs["rows"]]
    if len({r["id"] for r in results}) != len(results):
        raise ValueError("duplicate fit id")
    return dict(schema=1, input_sha256=hashlib.sha256(raw).hexdigest(),
                criteria=["ACD-003", "ACD-004"], scope="fixed-parameter arithmetic only",
                flagged=sum(bool(r["flags"]) for r in results), rows=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        report = audit(args.input.read_bytes())
        print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
