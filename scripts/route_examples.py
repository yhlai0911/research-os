"""Suggest private draft destinations for a mixed batch without writing any file."""
import argparse
import json
from pathlib import Path
import runpy

HOME = Path(__file__).resolve().parents[1] / "skills/primitives/research-knowledge-creator/scripts"
read = runpy.run_path(str(HOME / "materials.py"))["read_material"]
recall = runpy.run_path(str(HOME / "recall.py"))["recall"]
history = runpy.run_path(str(HOME / "library.py"))["history"]


def route(root, paths):
    known = {}
    for option in recall(root, "")["options"]:
        for key in history(root, option["folder"])[1].get("documents", {}):
            known.setdefault(key, []).append(option["title"])
    rows = []
    for path in paths:
        report = read(path)
        # Restrict suggestions to the opening text. Bibliography mentions are weak signals.
        opening = " ".join(x["text"] for x in report["items"][:35] if not
                           set(x["labels"]) & {"danger", "refused-sensitive", "do-not-execute"})
        match = recall(root, opening)
        duplicates = known.get(report["sha256"], [])
        if duplicates:
            match.update(action="duplicate", already_in=duplicates)
        elif report["status"] != "extracted" or not opening:
            match.update(action="inspect")
        rows.append(dict(file=path.name, **match))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("papers", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps(route(args.root, args.papers), ensure_ascii=False, indent=2))
