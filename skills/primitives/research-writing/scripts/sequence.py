"""Replay a cumulative commissioned article. Use a read-only external receipt mount."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[2]
require = runpy.run_path(str(Path(__file__).with_name("delivery.py")))["require"]
flow = runpy.run_path(str(ROOT/"research-assistant/scripts/commission_flow.py"))
ORDER = (
    ("question", "Develop stakes, mechanism and a precise research question."),
    ("increment", "Contrast the nearest rival, an alternative explanation and the limited increment."),
    ("literature", "Synthesize conflicting designs, versions, evidence and comparable magnitudes."),
    ("predictions", "Derive distinguishable predictions and the result that defeats each."),
    ("data", "Reconstruct sample flow, measurement, transformations and an adverse case."),
    ("method", "Derive estimands and restrictions. Define notation and identification threats."),
    ("inference", "Justify uncertainty, diagnostic decisions and independent counterchecks."),
    ("findings", "Use a self-contained exhibit. Reconstruct an estimate and interpret its scale."),
    ("sensitivity", "Quantify counterevidence and compare the strongest rival on aligned support."),
    ("discussion", "Reconcile surprises with prior evidence, mechanism and limits of transfer."),
    ("conclusion", "Answer the actual question, bound claims and specify decisive missing evidence."),
    ("abstract", "Summarize design, magnitudes, uncertainty and limitations without overclaiming."),
)


def material(rel):
    return f"RESOURCE {rel}\n" + (ROOT/rel).read_text() + "\n"


def replay(book, inputs, order=ORDER):
    text = inputs
    parts = []
    for name, goal in order:
        packet = "NEXT " + name + " — " + goal + "\n" + text
        path = book/(name+".json")
        if not path.exists():
            return name, packet, parts
        require(packet)
        saved = json.loads(path.read_text())
        if saved["prefix"] != hashlib.sha256(packet.encode()).hexdigest():
            raise ValueError("changed dependency: invalidate from " + name)
        body = saved["body"]
        if not body.strip() or body in parts:
            raise ValueError("empty or duplicated section")
        parts.append(body)
        text += "\n" + body + "\n"
    return None, text, parts


def execute(args):
    plan = flow["load"](Path("route.json"))
    if plan != flow["route"](ROOT, plan["request"]):
        raise ValueError("changed route")
    op = args[0]
    if op == "read" and args[1] in plan["files"]:
        return material(args[1])
    for rel in plan["files"]:
        try:
            require(material(rel))
        except ValueError:
            if op == "next":
                return material(rel)
            raise
    book = Path("sections")
    book.mkdir(exist_ok=True)
    inputs = plan["request"] + "\n"
    for file in ("scope.md", "survey.md", "design.md", "evidence.json"):
        inputs += file + "\n" + flow["local"](Path.cwd(), file).read_text() + "\n"
    name, packet, parts = replay(book, inputs)
    if op == "next":
        return packet if name else "All sections recorded. Assemble main.tex then submit.\n"
    if op == "save" and name and args[1] == name:
        require(packet)
        body = Path(args[2]).read_text().strip()
        if not body or body in parts:
            raise ValueError("develop new prose")
        with (book/(name+".json")).open("x") as f:
            json.dump(dict(body=body, prefix=hashlib.sha256(packet.encode()).hexdigest()), f)
        return "Saved " + name + "\n"
    if op == "submit" and not name:
        tex = Path("main.tex").read_text()
        positions = [tex.find(body) for body in parts[-1:] + parts[:-1]]
        if min(positions) < 0 or positions != sorted(positions):
            raise ValueError("section missing or edited outside sequence")
        import os
        result = flow["audit"](ROOT, Path.cwd(), Path(os.environ["RESEARCH_INPUTS"]))
        result["sections"] = [key for key, _ in ORDER]
        result["state"] = "return" if result["pending"] else "external review"
        return json.dumps(result, indent=2, ensure_ascii=False)+"\n"
    raise ValueError("next required section: " + str(name))


if __name__ == "__main__":
    sys.stdout.write(execute(sys.argv[1:]))
