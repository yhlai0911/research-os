"""Isolated application trials. Run in a new project, never a production journal."""
import hashlib
import json
from pathlib import Path
import sys
import runpy
import os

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
    strict = bool(os.environ.get("RESEARCH_RECEIPTS"))
    if strict:
        if not os.environ.get("RESEARCH_MATCHED"):
            raise ValueError("broker requires frozen study inputs")
        if not (log/"brokered").exists():
            if any(log.glob("*.open")):
                raise ValueError("start a new brokered study")
            (log/"brokered").write_text("1")
    elif (log/"brokered").exists():
        raise ValueError("restore the trusted delivery broker")
    if os.environ.get("RESEARCH_MATCHED"):
        folio = runpy.run_path(str(base / "research-writing/scripts/folio.py"))
        locked = folio["lock"]()
        stamp = log / "input-lock"
        if not stamp.exists():
            if any(log.glob("*.open")):
                raise ValueError("start a clean matched study")
            stamp.write_text(json.dumps(locked, sort_keys=True))
        if json.loads(stamp.read_text()) != locked:
            raise ValueError("changed matched inputs")
    elif (log / "input-lock").exists():
        raise ValueError("restore matched input controls")
    apps = {}
    for path in sorted(base.glob("research-*/references/application.json")):
        app = json.loads(path.read_text())
        guide = path.with_name("knowledge.md")
        apps[app["id"]] = guide.read_text() if guide.exists() else path.read_text()
        writing = path.with_name("writing.md")
        if writing.is_file():
            apps[app["id"]] += "\n"+writing.read_text()
    installed = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in apps.items()}
    for phase, names, output in ROUTE:
        receipt = log / (phase + ".json")
        p = Path(output)
        if receipt.exists():
            saved = json.loads(receipt.read_text())
            if saved.get("packet") and digest(log / (phase+".open")) != saved["packet"]:
                raise ValueError("assignment edited after completion")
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
        if sys.argv[1:] == ["read"]:
            if strict:
                print(folio["delivery"]["packet"](phase,docs,apps), end="")
            else:
                for name,text in {**docs,**apps}.items():
                    print(name, text, sep="\n")
            continue_path = log / (phase + ".read")
            if not continue_path.exists():
                continue_path.write_text(digest(opened))
            return
        if sys.argv[1:] != ["finish"]:
            print(payload)
            return
        files = [p]
        if strict:
            folio["delivery"]["require"](folio["delivery"]["packet"](phase,docs,apps))
            verify = runpy.run_path(str(base / "research-writing/scripts/obligations.py"))["verify"]
            files.extend(verify(phase))
        result = {}
        readback = log / (phase + ".read")
        if not readback.exists() or readback.read_text() != digest(opened):
            raise ValueError("use read before doing the assignment")
        record_path = log / (phase + ".use")
        use = json.loads(record_path.read_text())
        if set(use) != set(docs):
            raise ValueError("account for each assigned skill")
        for name,row in use.items():
            evidence(row,"rule action proof")
            if len(row["rule"]) < 12 or row["rule"] not in docs[name]:
                raise ValueError("missing exact skill instruction: "+name)
            if len(row["proof"]) < 10 or row["proof"] not in (Path("limits.md") if phase=="handoff" else p).read_text():
                raise ValueError("missing exact output passage: "+name)
        files.extend([record_path,readback])
        if os.environ.get("RESEARCH_MATCHED"):
            if phase == "intake":
                files.append(Path("candidates.md"))
            if phase == "survey":
                files.append(Path("benchmark.md"))
            if phase == "design":
                folio["plan"]()
                files.append(Path("plan.json"))
            if phase in ("draft", "revision"):
                folio["run"](Path(phase+"-book"), "verify")
        if phase in ("draft","revision"):
            run = runpy.run_path(str(base / "research-writing/scripts/chapters.py"))["run"]
            folder = Path(phase+"-book")
            run(folder, "verify", Path("draft-book") if phase=="revision" else None, p)
            files.extend(sorted(folder.glob("*")))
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
                      packet=digest(opened),
                      files={str(f): digest(f) for f in files}, **result)
        with receipt.open("x") as f:
            json.dump(record, f)
        print(json.dumps(record))
        return
    print("Trial complete. Independent assessment pending.")


if __name__ == "__main__":
    main()
