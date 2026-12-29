"""Describe comparable published papers without inferring a manuscript quota."""
import argparse
from datetime import date
import json
from pathlib import Path
from statistics import median


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate inventory key")
    return obj


def require(row, *names):
    if not isinstance(row, dict):
        raise ValueError("expected a record")
    for key in names:
        value = row.get(key)
        if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
            raise ValueError(f"fill {key}")


def inspect_source(row, allowed):
    require(row, "source", "locator", "accessed", "access")
    if row["access"] not in allowed:
        raise ValueError("unsupported access level")
    date.fromisoformat(row["accessed"])


def compare(data):
    """Facts are reader supplied. Only compute spans for recorded page endpoints."""
    require(data, "outlet", "purpose", "selection", "limits")
    policy = data.get("policy")
    inspect_source(policy, ("current", "archive", "unavailable"))
    require(policy, "length", "layout")
    chapters = data.get("chapters")
    if not isinstance(chapters, dict) or not chapters:
        raise ValueError("plan actual chapters")
    for title, item in chapters.items():
        require({"heading": title}, "heading")
        require(item, "question", "evidence", "scope")
    articles = data.get("comparables")
    if not isinstance(articles, list):
        raise ValueError("expected comparable article records")
    seen, spans, warnings = set(), [], []
    if policy["access"] != "current":
        warnings.append("current policy unconfirmed")
    for row in articles:
        inspect_source(row, ("full", "excerpt", "abstract", "metadata"))
        require(row, "title", "comparison", "consequence")
        key = row["source"].strip().casefold().removeprefix("https://doi.org/")
        if key in seen:
            raise ValueError("duplicate comparison source")
        seen.add(key)
        pair = row.get("pages")
        if pair is None:
            continue
        if (not isinstance(pair, list) or len(pair) != 2 or
                not all(type(x) is int and x > 0 for x in pair) or pair[1] < pair[0]):
            raise ValueError("use [first,last] for printed pages or null")
        spans.append(pair[1] - pair[0] + 1)
    if len(articles) < 2:
        warnings.append("limited comparison set")
    full = sum(a["access"] == "full" for a in articles)
    if full != len(articles) or not full:
        warnings.append("limited full-text comparison")
    fit = "partial" if warnings else "documented"
    if policy["access"] == "unavailable":
        fit = "blocked"
    return dict(outlet=data["outlet"], fit=fit, comparisons=len(articles), full_texts=full,
                printed_pages=dict(n=len(spans), median=median(spans), low=min(spans),
                                   high=max(spans)) if spans else None,
                chapters=list(chapters), warnings=warnings, limits=data["limits"],
                sources_verified=False, submission_authorized=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inventory", type=Path)
    args = cli.parse_args()
    try:
        result = compare(json.loads(args.inventory.read_text("utf-8"), object_pairs_hook=unique))
    except (OSError, ValueError) as error:
        cli.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
