"""Group private, unverified source locations across example documents."""
import argparse
import json
from pathlib import Path
import runpy


def compare(paths, previous=None):
    read = runpy.run_path(str(Path(__file__).with_name("materials.py")))["read_material"]
    previous = previous or {}
    documents = dict(previous.get("documents", {}))
    groups = {k: dict(v) for k, v in previous.get("candidates", {}).items()}
    added, duplicates, changed = [], [], []
    for path in paths:
        source = read(path)
        key = source["sha256"]
        if key in documents and documents[key]["status"] == "extracted":
            duplicates.append(key)
            continue
        for old, entry in documents.items():
            if entry["file"] == source["file"] and old != key:
                changed.append(dict(previous=old, incoming=key))
        added.append(key)
        documents[key] = {k: source[k] for k in ("file", "status", "warnings")}
        for item in source["items"]:
            if "refused-sensitive" in item["labels"]:
                continue
            for field in item["fields"] or ["unclassified"]:
                groups.setdefault(field, {}).setdefault(key, []).append(
                    dict(id=item["id"], location=item["location"]))
    return dict(documents=documents, candidates=groups, verified=False,
                batch=dict(added=added, duplicates=duplicates, changed_path=changed,
                           requires_author_review=True),
                questions=["Which files are versions of the same work?",
                           "Which choices should transfer, and under what conditions?",
                           "What can be redistributed?"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("examples", nargs="+", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    prior = json.loads(args.previous.read_text("utf8")) if args.previous else None
    print(json.dumps(compare(args.examples, prior), ensure_ascii=False, indent=2))
