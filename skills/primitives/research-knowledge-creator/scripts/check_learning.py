"""Check external learning records for missing evidence and unresolved tests."""
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit


def require(row, keys):
    for key in keys.split():
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError("missing " + key)


def inspect(record):
    require(record, "failure owner trigger rule boundary handoff")
    sources = record.get("sources", [])
    sources_by_kind = {"skill": set(), "authority": set()}
    for row in sources:
        require(row, "kind url version rights location supports")
        url = urlsplit(row["url"])
        if row["kind"] not in sources_by_kind or url.scheme != "https" or not url.hostname:
            raise ValueError("check source kind or URL")
        sources_by_kind[row["kind"]].add((url.hostname, url.path.rstrip("/")))
    if not any(a != b for a in sources_by_kind["skill"] for b in sources_by_kind["authority"]):
        raise ValueError("seek a separate authority or flag for review")
    cases = record.get("cases", {})
    if not {"original", "counterexample", "transfer"} <= cases.keys():
        raise ValueError("missing test case")
    inputs = set()
    pending = []
    for name, row in cases.items():
        require(row, "input expected observed evidence")
        key = " ".join(row["input"].casefold().split())
        if key in inputs:
            raise ValueError("duplicate input")
        inputs.add(key)
        if row["expected"].strip() != row["observed"].strip():
            pending.append(name)
    return {"reopen": pending, "independent_review_required": True}


if __name__ == "__main__":
    result = inspect(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(int(bool(result["reopen"])))
