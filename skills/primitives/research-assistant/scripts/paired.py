"""Isolated application trials. Run in a new project, never a production journal."""
import hashlib
import json
from pathlib import Path
import sys

ROUTE = [
    ("intake", "research-setup", "question.md"),
    ("survey", "literature-landscape gap-audit journal-fit", "sources.json"),
    ("design", "methodology-designer data-feasibility falsification-first", "design.md"),
    ("analysis", "research-5-run", "analysis.md"),
    ("draft", "research-writing", "draft.tex"),
    ("critique", "research-review citation-audit", "review.md"),
    ("revision", "research-writing", "main.tex"),
    ("handoff", "render-research-deliverable", "main.pdf"),
]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def evidence(row, fields):
    values = [row.get(k) for k in fields.split()]
    if any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError("complete " + fields)
    if len(set(v.strip() for v in values)) != len(values):
        raise ValueError("separate the evidence from its interpretation")


def check_sources(rows):
    roles = set()
    full = set()
    for row in rows:
        evidence(row, "role citation url access location finding design difference consequence")
        if row["access"] not in ("full", "abstract", "metadata"):
            raise ValueError("unknown source access")
        roles.add(row["role"])
        if row["access"] == "full":
            full.add(row["role"])
    if not {"original", "nearest", "challenge"} <= roles:
        raise ValueError("missing comparison role")
    return "limited" if "nearest" not in full else "compare"


def impact(rows, apps, text):
    if set(rows) != set(apps):
        raise ValueError("account for every installed application")
    for name, row in rows.items():
        evidence(row, "instruction alternative test result passage effect")
        if row["instruction"] not in apps[name] or row["passage"] not in text:
            raise ValueError("untraceable rule or manuscript passage for " + name)
        if row["effect"] not in ("changed", "confirmed", "limited", "unused"):
            raise ValueError("unknown effect")


def main():
    base = Path(__file__).resolve().parents[2]
    log = Path(".trial")
    log.mkdir(exist_ok=True)
    apps = {}
    for path in sorted(base.glob("research-*/references/application.json")):
        app = json.loads(path.read_text())
        guide = path.with_name("knowledge.md")
        apps[app["id"]] = guide.read_text() if guide.exists() else path.read_text()
    installed = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in apps.items()}
    for phase, names, output in ROUTE:
        receipt = log / (phase + ".json")
        p = Path(output)
        if receipt.exists():
            saved = json.loads(receipt.read_text())
            if saved["apps"] != installed or any(digest(Path(k)) != h for k,h in saved["files"].items()):
                raise ValueError("inputs changed since " + phase + ". Preserve this run and restart.")
            continue
        docs = {n: (base / n / "SKILL.md").read_text() for n in names.split()}
        packet = dict(phase=phase, output=output, skills=docs, applications=apps)
        opened = log / (phase + ".open")
        payload = json.dumps(packet, ensure_ascii=False, indent=2)
        if not opened.exists():
            if sys.argv[1:] == ["finish"]:
                raise ValueError("open the assignment first")
            opened.write_text(payload)
        if opened.read_text() != payload:
            raise ValueError("assignment changed")
        if sys.argv[1:] != ["finish"]:
            print(payload)
            return
        files = [p]
        result = {}
        if phase == "survey":
            result["comparison"] = check_sources(json.loads(p.read_text()))
        if phase == "revision":
            files.append(Path("impact.json"))
            impact(json.loads(files[-1].read_text()), apps, p.read_text())
            files.append(Path("response.md"))
        if phase == "analysis":
            files.extend([Path("run.py"), Path("results.csv")])
        if phase == "handoff":
            files.append(Path("limits.md"))
        if any(not f.stat().st_size for f in files):
            raise ValueError("empty evidence")
        record = dict(phase=phase, skills=list(docs), apps=installed,
                      files={str(f): digest(f) for f in files}, **result)
        with receipt.open("x") as f:
            json.dump(record, f)
        print(json.dumps(record))
        return
    print("Trial complete. Independent assessment pending.")


if __name__ == "__main__":
    main()
