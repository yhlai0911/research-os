"""Route manuscript work through trusted local skills. All judgments advisory."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys

HOME = Path(__file__).resolve().parents[2]
CORE = ["literature-landscape", "contribution-design", "methodology-designer",
        "research-writing", "research-review"]


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def route(root, request):
    selected = {name: "manuscript" for name in CORE}
    for p in sorted(root.glob("*/references/application.json")):
        cues = [c for c in load(p)["cues"] if c.strip() and c.casefold() in request.casefold()]
        if cues:
            selected[p.parents[1].name] = cues
    files = [root / name / "SKILL.md" for name in selected]
    files.append(root / "research-writing/references/argument-revision.md")
    for name in selected:
        for rel in ("references/knowledge.md", "references/discipline.json",
                    "assets/professional-checks.json", "assets/qualification.json"):
            if (root/name/rel).is_file():
                files.append(root/name/rel)
    return dict(request=request, skills=selected,
                files={str(f.relative_to(root)): digest(f) for f in files})


def local(root, name):
    p = root / name
    if Path(name).name != name or p.is_symlink() or not p.is_file():
        raise ValueError("require local regular file")
    return p


def evidence(data, rows):
    pending = []
    nearest = False
    sources = set()
    for item in rows:
        name = item["source"]
        text = local(data, name).read_text()
        if not item["quote"].strip() or item["quote"] not in text:
            raise ValueError("unlocated evidence")
        sources.add(name)
        if item["role"] not in ("nearest", "context") or item["access"] not in ("full", "abstract"):
            raise ValueError("unknown source role or access")
        for field in ("locator", "attempt", "finding", "difference", "reversal"):
            if not item[field].strip():
                pending.append(name + ":" + field)
        if item["role"] == "nearest":
            nearest = True
            if item["access"] != "full" or not all(
                    item.get(k, "").strip() and item[k] in text for k in ("equation", "table")):
                pending.append("novelty:" + name)
    if not nearest or len(sources) < 2:
        pending.append("uncompared")
    return pending


def objections(project, manuscript):
    active = set()
    for p in sorted((project/"reviews").glob("*.json")):
        doc = load(local(p.parent, p.name))
        for key, row in doc["issues"].items():
            if row["decision"] != "accepted":
                active.add((doc["reader"], key))
                continue
            if (manuscript and doc["reader"].strip() and row["reason"].strip()
                    and row["manuscript"] == digest(manuscript)
                    and row["quote"].strip() and row["quote"] in manuscript.read_text()):
                active.discard((doc["reader"], key))
            else:
                active.add((doc["reader"], key))
    return sorted("review:" + reader + ":" + key for reader, key in active)


def audit(root, project, data):
    plan = load(project/"route.json")
    if plan != route(root, plan["request"]):
        raise ValueError("routing inputs changed")
    pending = ["independent review"]
    proof = {}
    for file in ("scope.md", "survey.md", "design.md", "main.tex", "main.pdf"):
        if not (project/file).is_file():
            pending.append(file)
        else:
            proof[file] = digest(local(project, file))
    for file in ("uses.json", "evidence.json", "contrast.json"):
        if (project/file).exists():
            proof[file] = digest(local(project, file))
    pending.extend(objections(project, project/"main.tex" if "main.tex" in proof else None))
    rows = load(project/"evidence.json") if "evidence.json" in proof else []
    pending.extend(evidence(data, rows))
    uses = load(project/"uses.json") if "uses.json" in proof else {}
    for name in plan["skills"]:
        item = uses.get(name)
        if not item or not all(item.get(k, "").strip() for k in ("file", "quote", "decision", "retest")):
            pending.append(name)
            continue
        path = local(project, item["file"])
        if path.name in ("uses.json", "route.json") or item["quote"] not in path.read_text():
            raise ValueError("unlocated use " + name)
        proof[path.name] = digest(path)
    result = dict(pending=pending, artifacts=proof, advisory=True,
                  sources={r["source"]: digest(data/r["source"]) for r in rows})
    if "research-econometrics" in plan["skills"]:
        if "contrast.json" in proof:
            tool = root/"research-econometrics/scripts/contrast.py"
            if digest(tool) != "ab811141747d859f74d2e02f07de0bf754ce2a700bca0e6f0b2a9a1524aaa400":
                raise ValueError("unrecognized contrast implementation")
            result["contrast"] = runpy.run_path(str(tool))["compare"](load(project/"contrast.json"))
            result["tool"] = digest(tool)
            if "se_difference" not in result["contrast"]:
                pending.append("incomplete contrast")
        else:
            pending.append("contrast applicability")
    return result


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "start":
        plan = route(HOME, Path(sys.argv[2]).read_text())
        with open("route.json", "x") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        print(plan["skills"])
        print("Use research-writing/scripts/sequence.py next before writing any prose.")
        print((HOME/"research-assistant/references/work-order.md").read_text())
    elif sys.argv[1:] == ["audit"]:
        print(json.dumps(audit(HOME, Path.cwd(), Path(os.environ["RESEARCH_INPUTS"])),
                         ensure_ascii=False, indent=2))
    else:
        sys.exit("start REQUEST.txt | audit")
