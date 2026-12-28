"""Create or summarize advisory ratings for a frozen draft. Never decide acceptance."""
import argparse
import hashlib
import json
from pathlib import Path


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate key {k}")
        result[k] = v
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def level(value):
    if type(value) is not int or not 1 <= value <= 4:
        raise ValueError("expected an integer level from 1 through 4")
    return value


def template(kind, manuscript, target):
    criteria = read(Path(__file__).resolve().parents[1] / "assets/rubrics.json")[kind]
    return dict(kind=kind, sha256=hashlib.sha256(manuscript.read_bytes()).hexdigest(),
                target=level(target), ratings={
                    key: dict(criterion=prompt, level=None, status="unassessed",
                              location="", evidence="", advice="")
                    for key, prompt in criteria.items()})


def summarize(form, expected, target=None):
    for key in ("kind", "sha256"):
        if form[key] != expected[key]:
            raise ValueError(f"wrong or stale {key}")
    rows = form["ratings"]
    if not isinstance(rows, dict) or rows.keys() != expected["ratings"].keys():
        raise ValueError("include each criterion once")
    goal = level(form["target"] if target is None else target)
    result = dict(kind=form["kind"], sha256=form["sha256"], target=goal, below_target=[],
                  unassessed=[], not_applicable=[], levels={}, advisory_only=True)
    for key, row in rows.items():
        if row["criterion"] != expected["ratings"][key]["criterion"]:
            raise ValueError(f"criterion changed for {key}")
        for field in ("location", "evidence", "advice"):
            value = row[field]
            if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
                raise ValueError(f"explain {key} {field}")
        state = row["status"]
        if state in ("unassessed", "not_applicable") and row["level"] is None:
            result[state].append(key)
        elif state == "rated":
            score = level(row["level"])
            result["levels"][key] = score
            if score < goal:
                result["below_target"].append(key)
        else:
            raise ValueError(f"invalid rating for {key}")
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind", choices=("paper", "plan"))
    cli.add_argument("manuscript", type=Path)
    cli.add_argument("ratings", type=Path, nargs="?")
    cli.add_argument("--target", type=int, choices=range(1, 5))
    args = cli.parse_args()
    try:
        result = template(args.kind, args.manuscript, args.target or 3)
        if args.ratings:
            result = summarize(read(args.ratings), result, args.target)
    except (KeyError, TypeError, ValueError, OSError) as err:
        cli.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
