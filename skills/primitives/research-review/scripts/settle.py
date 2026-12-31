"""Check matched-study integrity and return coverage, never award acceptance."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def digest(p):
    if p.is_symlink() or not p.is_file():
        raise ValueError("require regular artifact")
    return hashlib.sha256(p.read_bytes()).hexdigest()


def reconcile(project, report, manifest, actor):
    """Compare an external re-reader's artifact to the exact revised book."""
    if not manifest or json.loads((project/".trial/input-lock").read_text()) != manifest:
        raise ValueError("unmatched input")
    for phase in ("intake", "survey", "design", "analysis", "draft", "critique", "revision", "handoff"):
        packet = json.loads((project/f".trial/{phase}.json").read_text())
        if packet["packet"] != digest(project/f".trial/{phase}.open"):
            raise ValueError("changed assignment")
        for name, h in packet["files"].items():
            path = project/name
            if not path.resolve().is_relative_to(project.resolve()) or h != digest(path):
                raise ValueError("changed study artifact "+name)
    if not report["reader"].strip() or report["reader"] == actor:
        raise ValueError("separate reader required")
    for name in ("review.md", "response.md", "main.tex", "main.pdf"):
        if report["hashes"][name] != digest(project/name):
            raise ValueError("reviewed a different version")
    issues = re.findall(r"(?m)^## (R[0-9]+) ", (project/"review.md").read_text())
    if not issues or len(set(issues)) != len(issues) or set(issues) != set(report["issues"]):
        raise ValueError("revisit every issue exactly once")
    current = (project/"main.tex").read_text()
    reply = (project/"response.md").read_text()
    pending = []
    for issue in issues:
        row = report["issues"][issue]
        if row["decision"] not in ("accepted", "open", "escalated"):
            raise ValueError("unknown decision")
        if len(row["quote"].strip()) < 12 or row["quote"] not in current:
            raise ValueError("unlocated revision")
        if not row["test"].strip() or not row["reason"].strip():
            raise ValueError("explain the reopening test")
        response = re.findall(r"(?m)^## "+issue+r" (open|repaired|defended)\s*$", reply)
        if len(response) != 1:
            raise ValueError("ambiguous reply")
        if row["decision"] != "accepted" or response[0] == "open":
            pending.append(issue)
    pending.extend(inherit(project, report))
    return {"reader":report["reader"], "rechecked":issues, "pending":pending,
            "new_issues":report["new_issues"], "advisory":True}


def inherit(project, report):
    import runpy
    carry = ["new:" + str(item) for item in report["new_issues"]]
    book = project / "revision-book"
    if not book.is_dir():
        return carry + ["section:missing-book"]
    if not report.get("units"):
        return carry + ["section:missing-review"]
    inspect = runpy.run_path(str(Path(__file__).with_name("units.py")))["inspect"]
    result = inspect(book, report["units"])
    return carry + ["section:" + name for name in result["pending"]]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("pairs", nargs="+", help="author=project-path=external-report-json")
    args = cli.parse_args()
    results = {}
    for arg in args.pairs:
        actor, project, path = arg.split("=", 2)
        if actor in results:
            raise ValueError("duplicate author")
        results[actor] = reconcile(Path(project), json.loads(Path(path).read_text()),
                                   json.loads(args.manifest.read_text()), actor)
    readers = {x["reader"] for x in results.values()}
    if readers.intersection(results) or len(readers) != len(results):
        raise ValueError("separate rereaders")
    print(json.dumps(results, ensure_ascii=False, indent=2))
