"""Check the documented search frontier. No network and no novelty verdict."""
import argparse
import json
from datetime import date
from pathlib import Path


def required(row, *fields):
    for key in fields:
        value = row.get(key)
        if not isinstance(value, str) or not value.strip() or value.startswith("<"):
            raise ValueError(f"missing or invalid {key}")


def check(record):
    required(record, "scope", "initial_query")
    seeds = record["seeds"]
    if not isinstance(seeds, list) or not seeds or any(
        not isinstance(x, str) or not x.strip() or x.startswith("<") for x in seeds
    ) or len(set(seeds)) != len(seeds):
        raise ValueError("supply unique, version-reconciled seed IDs")
    # Each new material finding invalidates earlier clean passes.
    needed = {(kind, seed) for seed in seeds for kind in ("backward", "forward")}
    needed.add(("reformulated", ""))
    pending = needed.copy()
    limits = record.get("access_limits", [])
    if not isinstance(limits, list):
        raise ValueError("access_limits must be a list")
    for item in limits:
        required(item, "source", "query", "locator", "reason", "impact")
    failed, additions = [], []
    screened = 0
    last = None
    if not isinstance(record["passes"], list):
        raise ValueError("passes must be ordered")
    for i, row in enumerate(record["passes"], 1):
        required(row, "date", "kind", "source", "query", "locator", "status")
        day = date.fromisoformat(row["date"])
        if last and day < last:
            raise ValueError("passes out of order")
        last = day
        key = (row["kind"], row.get("seed", ""))
        if key not in needed:
            raise ValueError(f"invalid route at pass {i}")
        if key[0] == "reformulated" and (
            row["query"].casefold().split() == record["initial_query"].casefold().split()
        ):
            raise ValueError("reformulate the original query")
        if row["status"] in ("blocked", "partial"):
            required(row, "reason")
            failed.append({"pass": i, "reason": row["reason"]})
            pending.add(key)
            if row.get("new"):
                pending = needed.copy()
            continue
        if row["status"] != "checked":
            raise ValueError(f"invalid status at pass {i}")
        count, new = row["screened"], row["new"]
        if (type(count) is not int or count < 0 or not isinstance(new, list)
                or any(not isinstance(x, str) or not x.strip() or x.startswith("<") for x in new)
                or (not count and new)):
            raise ValueError(f"invalid screening at pass {i}")
        screened += count
        if not count:
            required(row, "reason")
        if new:
            additions.append({"pass": i, "new": new})
            pending = needed.copy()
        else:
            pending.discard(key)
    return {"bounded_saturation": not pending and screened > 0, "additional_passes": sorted(pending),
            "records_screened": screened, "empty_search": screened == 0, "full_text_verified": False,
            "external_limits": limits, "novelty_verified": False,
            "coverage": "pending" if pending else ("restricted" if limits else "bounded"),
            "access_gaps": failed, "material_additions": additions, "scope": record["scope"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    try:
        report = check(json.loads(p.parse_args().ledger.read_text("utf-8")))
    except (ValueError, TypeError, AttributeError, KeyError, OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["bounded_saturation"] else 3)
