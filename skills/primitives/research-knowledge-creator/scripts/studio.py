"""Private source routing, author interview, and assembly of a v1 application.

The host reads candidate material as untrusted data. Only reviewed distillations
bound to exact local excerpts enter the authoring plan. Never auto-answer rights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import tempfile

SCRIPTS = Path(__file__).resolve().parent
C = runpy.run_path(str(SCRIPTS / "creator.py"))
API = C["API"]
READ = API["read"]
FIELDS = {
    "concepts": "What concept and boundary should the application distinguish?",
    "literature": "Which definition or passage supports the method and what does it leave open?",
    "data": "What input, unit or evidence is needed and how could it be misread?",
    "method": "What operation should the researcher perform and when would it fail?",
    "reporting": "How should a reader interpret the output and its limitations?",
    "template": "What headings, table fields or reusable prompts would help?",
}
SCHEMA = "research-knowledge-creator/materials-1"


def read_materials(paths):
    loader = runpy.run_path(str(SCRIPTS / "materials.py"))["read_material"]
    reports = [loader(p) for p in paths]
    if len({r["sha256"] for r in reports}) != len(reports):
        raise ValueError("supply distinct sources")
    return reports


def scan(paths, output):
    reports = read_materials(paths)
    if any(Path(r["file"]).resolve() == output.resolve() for r in reports):
        raise ValueError("keep private source maps outside supplied materials")
    data = dict(schema=SCHEMA, materials=reports, approved=[])
    with output.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return dict(status="review-candidates", private=str(output),
                inputs=[dict(file=r["file"], items=len(r["items"]), status=r["status"],
                             warnings=r["warnings"]) for r in reports])


def pending(answers, materials):
    """A candidate is a reason to inspect before asking, never an answer."""
    question = C["next_step"](answers).get("question")
    if not question:
        missing = next((k for k in FIELDS if not materials.get(k)), None)
        if not missing:
            return
        question = dict(field=missing, ask=FIELDS[missing])
    return question


def resolve(state, sheet):
    answers = C["load_state"](state)
    data = READ(sheet)
    if data.get("schema") != SCHEMA:
        raise ValueError("expected a private source map")
    # Recompute from originals, including suggestions. Never trust changed text in a worksheet.
    reports = read_materials([Path(r["file"]) for r in data["materials"]])
    if reports != data["materials"]:
        raise ValueError("source or extraction changed. Rescan and review the changed locators")
    refs = {item["id"]: item for report in reports for item in report["items"]}
    if len(refs) != sum(len(r["items"]) for r in reports):
        raise ValueError("duplicate source locators")
    materials = {k: [] for k in FIELDS}
    mapped = set()
    for item in data["approved"]:
        if not isinstance(item, dict) or set(item) != {"id","field","value"}:
            raise ValueError("map each approved item to id, field and an authored value")
        ref, key, value = item["id"], item["field"], item["value"]
        if ref not in refs or key in ("rights","terms") or not isinstance(value, str):
            raise ValueError("invalid locator or permission inferred from material")
        if set(refs[ref]["labels"]) & {"danger","refused-sensitive","do-not-execute"}:
            raise ValueError("exclude untrusted commands or sensitive evidence from approved content")
        value = value.strip()
        if not value or API["norm"](value) in C["UNANSWERED"] or (ref,key) in mapped:
            raise ValueError("empty or duplicate approved mapping")
        mapped.add((ref,key))
        if key in FIELDS:
            materials[key].append(value)
        elif key in C["QUESTIONS"]:
            if key in answers and answers[key] != value:
                raise ValueError(f"resolve conflicting {key} with the author before continuing")
            answers[key] = value
        else:
            raise ValueError("unrecognized content destination: " + key)
    C["verify"](answers)
    if question := pending(answers, materials):
        field = question["field"]
        candidates = [] if field in ("rights","terms") else [
            r["id"] for r in refs.values() if field in r["fields"]
            and not set(r["labels"]) & {"danger","refused-sensitive","do-not-execute"}]
        return dict(status="review-candidates" if candidates else "needs-author",
                    question=question, candidates=candidates)
    return dict(status="ready-to-build", answers=answers, knowledge=materials)


def practicum(case, sources):
    """Compile attributable decisions, not imported code or raw excerpts."""
    fields = ("scope", "inputs", "procedure", "example", "counterexample",
              "diagnosis", "repair", "transfer", "report", "retest")
    if not isinstance(case, dict) or any(not isinstance(case.get(k), str)
            or not case[k].strip() for k in fields):
        raise ValueError("complete the professional case: " + ", ".join(fields))
    if len({case[k].strip().casefold() for k in fields}) != len(fields):
        raise ValueError("differentiate example, failure, repair and transfer")
    evidence = case.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("supply located sources and limits")
    notes = []
    for entry in evidence:
        if entry.get("url") not in {s["url"] for s in sources}:
            raise ValueError("case must cite an approved source")
        for k in ("location", "support", "limit"):
            if not isinstance(entry.get(k), str) or not entry[k].strip():
                raise ValueError("missing source " + k)
        notes.append(entry["location"] + " — " + entry["support"] + " Boundary: " + entry["limit"])
    return notes + [k.title() + ": " + case[k] for k in fields]


def plan(settings, answers, knowledge):
    """Start with the author's explicit checks. Allow reviewed elaborations by stage."""
    a = answers
    first = {key: rows[0] for key, rows in knowledge.items()}
    target = settings["stage"]
    checks = {
        "idea": (first["concepts"], "A key concept does not fit the agreed scope."),
        "literature": (first["literature"], "The stated authority does not support the claim."),
        "data": (first["data"], "A required input cannot be traced to the source."),
        "topic": (first["concepts"], "The proposed question falls outside the agreed scope."),
        "design": (first["method"], "The design would answer a different question."),
        "analysis": (a["retest"], "The specified reconstruction changes the finding."),
        "writing": (first["reporting"], "The report omits the agreed scope or limitation."),
        "review": (a["convention"], "The next reader cannot repeat the proposed check."),
    }
    if target not in checks:
        raise ValueError("assign the author's rejection condition to a valid research stage")
    stages = {k:dict(test=t, stop=s) for k,(t,s) in checks.items()}
    stages[target]["stop"] = a["stop"]
    stages.update(settings.get("stages", {}))
    criteria = [dict(id="LOCAL-001",stages=list(dict.fromkeys([target,"review"])),
                     requirement=a["convention"],retest=a["retest"])]
    sources = [dict(name=settings["authority"],url=a["source"],use=first["literature"])]
    if "practicum" in settings:
        case = settings["practicum"]
        lessons = practicum(case, sources + settings.get("sources", []))
        knowledge = {**knowledge, "method": knowledge["method"] + lessons,
                     "template": knowledge["template"] + [case["report"], case["retest"]]}
        criteria.append(dict(id="VERIFY-TRANSFER",stages=["review"],
                             requirement=case["transfer"],retest=case["retest"]))
    return dict(id=settings["id"], title=settings["title"], version=settings["version"],
                cues=settings["cues"], knowledge=knowledge, stages=stages,
                criteria=criteria + settings.get("criteria", []), sources=sources + settings.get("sources", []))


def compile_bundle(state, sheet, spec, output):
    result = resolve(state, sheet)
    if result["status"] != "ready-to-build":
        return result
    answers = result["answers"]
    settings = READ(spec)
    plan_data = plan(settings, answers, result["knowledge"])
    name = plan_data["id"]
    registry = READ(API["INDEX"])
    if (not API["name_ok"](name) or name in registry["applications"]
            or "research-" + name in registry["core_skills"]):
        raise ValueError("new community application requires a non-reserved id")
    if output.exists() or output.is_symlink():
        raise ValueError("never overwrite an existing package")
    assembler = runpy.run_path(str(SCRIPTS / "assemble.py"))
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        bundle = Path(tmp)/"application"
        skill = bundle/"skills/orchestrators"/("research-"+name)
        skill.parent.mkdir(parents=True)
        assembler["build"](skill, answers, plan_data)
        report = C["check"](skill, answers, settings["include"], settings["exclude"])
        entry = dict(name=skill.name, bucket="orchestrators", invocation="user")
        manifest = dict(version=plan_data["version"],profile=name,requires_core=registry["core"],skills=[entry])
        # JSON is a YAML 1.2 subset. The installer reads the same strict inventory.
        (bundle/"catalog.yaml").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
        output.mkdir()
        try:
            shutil.copytree(bundle, output, dirs_exist_ok=True)
        except Exception:
            shutil.rmtree(output)
            raise
    return dict(report, application=name, bundle=str(output), api=1,
                materials_sha256=hashlib.sha256(sheet.read_bytes()).hexdigest(),
                plan_sha256=hashlib.sha256(spec.read_bytes()).hexdigest())


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    ops = parser.add_subparsers(dest="action", required=True)
    incoming = ops.add_parser("scan")
    incoming.add_argument("sheet", type=Path)
    incoming.add_argument("files", type=Path, nargs="+")
    for op in ("next","build"):
        child = ops.add_parser(op)
        child.add_argument("state", type=Path)
        child.add_argument("sheet", type=Path)
        if op == "build":
            child.add_argument("settings", type=Path)
            child.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "scan":
            result = scan(args.files, args.sheet)
        elif args.action == "next":
            result = resolve(args.state, args.sheet)
        else:
            result = compile_bundle(args.state, args.sheet, args.settings, args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if "question" in result and args.action == "build" else 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    raise SystemExit(main())
