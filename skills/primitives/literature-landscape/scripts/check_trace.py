"""Verify local provenance and surface evidence gaps. Never score scholarly quality."""
import argparse
import hashlib
import json
from pathlib import Path


def distinct(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key {key}")
        obj[key] = value
    return obj


def detail(row, key):
    value = row[key]
    if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
        raise ValueError(f"missing {key}")
    return " ".join(value.split())


def check_extract(root, row):
    """Check a private local excerpt without returning its text."""
    source = (root / detail(row, "file")).resolve()
    if not source.is_relative_to(root) or not source.is_file():
        raise ValueError("extract outside local record or missing")
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != row["sha256"]:
        raise ValueError("stale extract")
    anchor = detail(row, "anchor")
    if " ".join(data.decode("utf8").split()).count(anchor) != 1:
        raise ValueError("anchor must identify one passage")
    return digest


def inspect(path):
    root = path.resolve().parent
    trace = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=distinct)
    detail(trace, "scope")
    if not isinstance(trace["works"], list) or not trace["works"]:
        raise ValueError("supply at least one work")
    works, samples, roles, limits, texts = set(), {}, set(), [], {}
    access = {level: [] for level in ("full", "abstract", "metadata", "unavailable")}
    recovery, requested, full_samples = [], set(), set()
    for row in trace["works"]:
        work = detail(row, "id").casefold()
        if work in works:
            raise ValueError("reconcile duplicate studies")
        works.add(work)
        for field in ("version", "url", "consequence"):
            detail(row, field)
        if type(row["central"]) is not bool:
            raise ValueError("central must be boolean")
        labels = row["roles"]
        if not isinstance(labels, list) or not labels or not set(labels) <= {
                "closest", "challenge", "measurement", "context"}:
            raise ValueError("invalid roles")
        level = row["access"]
        if level not in access:
            raise ValueError("unknown access")
        requested.update(labels)
        access[level].append(work)
        if level != "full":
            detail(row, "limit")
            if row["central"]:
                limits.append(work)
            if row["central"] or set(labels) - {"context"}:
                if "follow_up" in row:
                    detail(row, "follow_up")
                else:
                    recovery.append(work)
        if level in ("metadata", "unavailable"):
            continue
        sample = detail(row, "sample").casefold()
        samples.setdefault(sample, []).append(work)
        digest = check_extract(root, row)
        texts.setdefault(digest, []).append(work)
        for field in ("locator", "contrast", "challenge"):
            detail(row, field)
        if level == "full":
            roles.update(labels)
            full_samples.add(sample)
    missing = sorted(({"closest", "challenge"} | (requested & {"measurement"})) - roles)
    repeated = [v for v in texts.values() if len(v) > 1]
    return {"limited_central": limits, "missing_full_roles": missing,
            "access_by_work": access, "follow_up_needed": recovery,
            "full_sample_labels": sorted(full_samples),
            "shared_samples": [v for v in samples.values() if len(v) > 1],
            "reused_extracts": repeated, "entailment_verified": False,
            "needs_review": bool(limits or missing or repeated or recovery)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("trace", type=Path)
    try:
        result = inspect(cli.parse_args().trace)
    except (OSError, TypeError, ValueError, KeyError, RuntimeError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["needs_review"] else 0)
