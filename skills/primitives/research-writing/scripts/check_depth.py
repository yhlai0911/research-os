"""Check the links in a depth review. Never infer scholarship from length."""
import argparse
import hashlib
import json
from pathlib import Path

FUNCTIONS = {"question", "literature", "design", "evidence", "counterargument", "implications"}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(main, ledger):
    row = json.loads(ledger.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if row["genre"] not in ("article", "thesis"):
        raise ValueError("expected article or thesis")
    if digest(main) != row["target_sha256"]:
        raise ValueError("stale main source")
    sections = row["sections"]
    if not isinstance(sections, dict) or set(sections) != FUNCTIONS:
        raise ValueError("expected all six functions")
    root = main.resolve().parent
    missing, located, seen = [], {}, set()
    for key, entry in sections.items():
        state = entry["status"]
        if state not in ("complete", "partial", "blocked"):
            raise ValueError("invalid state")
        for field in ("assessment", "evidence"):
            value = entry[field]
            if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
                raise ValueError(f"missing {key} {field}")
        if state != "complete":
            missing.append(key)
            continue
        source = (root / entry.get("file", main.name)).resolve()
        if not source.is_relative_to(root) or source.suffix != ".tex":
            raise ValueError("expected local TeX source")
        if source != main.resolve() and entry.get("sha256") != digest(source):
            raise ValueError("unbound or stale included file")
        anchor = entry["anchor"].strip()
        if not anchor or anchor.startswith("<") or (source, anchor) in seen:
            raise ValueError("missing or reused anchor")
        seen.add((source, anchor))
        text = source.read_text(encoding="utf-8")
        if source == main.resolve():
            pre, sep, body = text.partition(r"\begin{document}")
            if not sep or r"\end{document}" not in body:
                raise ValueError("expected a TeX document")
            text = "\n" * pre.count("\n") + body.partition(r"\end{document}")[0]
        matches = [i for i, line in enumerate(text.splitlines(), 1)
                   if anchor in line and not line.lstrip().startswith("%")]
        if len(matches) != 1:
            raise ValueError(f"{key} needs one matching line")
        located[key] = {"file": str(source.relative_to(root)), "line": matches[0],
                        "sha256": digest(source)}
    return {"target_sha256": digest(main), "ledger_sha256": digest(ledger),
            "locations": located, "open": sorted(missing), "merit_verified": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        result = check(args.main, args.ledger)
    except (TypeError, ValueError, KeyError, AttributeError, OSError) as err:
        parser.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["open"] else 0)
