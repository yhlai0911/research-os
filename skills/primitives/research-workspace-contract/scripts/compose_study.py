"""Compose a read-only checklist from the core and explicitly chosen disciplines."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

CONTRACT = Path(__file__).absolute().parents[1]
FRAMEWORK = CONTRACT / "references/study-framework.json"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def require_fields(value, fields, location):
    if (
        not isinstance(value, dict)
        or set(value) != set(fields)
        or not all(isinstance(v, str) and v.strip() for v in value.values())
    ):
        raise ValueError(f"invalid or missing fields: {location}")


def load_module(name, root, stages):
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError(f"invalid module name {name!r}")
    if root is None:
        # A checkout has bucketed skills. An installation has sibling skills.
        if CONTRACT.parent.name == "primitives" and CONTRACT.parents[1].name == "skills":
            root = CONTRACT.parents[2] / "profiles" / name / "skills/orchestrators"
        else:
            root = CONTRACT.parent
    skill = root / f"research-{name}"
    if not (skill / "SKILL.md").is_file():
        raise ValueError(f"module unavailable: {name} in {root}")
    raw = (skill / "references/discipline.json").read_bytes()
    module = json.loads(raw, object_pairs_hook=unique_object)
    if (
        not isinstance(module, dict)
        or module.get("module") != name
        or module.get("schema") != 1
        or not isinstance(module.get("checks"), dict)
        or set(module["checks"]) != set(stages)
    ):
        raise ValueError(f"module identity, schema or stage mismatch: {name}")
    for stage, check in module["checks"].items():
        require_fields(check, ("test", "stop"), f"{name}/{stage}")
    require_fields(
        module.get("practice"),
        ("framing", "search", "method", "voice", "structure", "plan", "citation"),
        name,
    )
    if not isinstance(module.get("tracks"), dict) or not module["tracks"]:
        raise ValueError(f"missing topic tracks: {name}")
    for track, content in module["tracks"].items():
        require_fields(content, ("question", "terms", "method", "writing", "countercheck", "return_if"),
                       f"{name}:{track}")
    return module, hashlib.sha256(raw).hexdigest()


def selections(args, *, keep_none=False):
    if not args.context:
        return args.module
    lines = args.context.read_text(encoding="utf-8").splitlines()
    entries = []
    in_mission = "## Mission" not in lines
    fenced = False
    for line in lines:
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if fenced:
            continue
        if line.startswith("## "):
            in_mission = line.strip() == "## Mission"
        if in_mission and re.match(r"^\s*[-*]\s*(Research modules|研究模組)\s*[:：]", line, re.I):
            entries.append(re.split(r"[:：]", line, maxsplit=1)[1].strip())
    if not entries or (entries == ["none"] and not keep_none):
        return []
    if len(entries) != 1 or not entries[0]:
        raise ValueError("ambiguous Research modules in context")
    return entries[0].split()


def compose(core, args):
    guide = getattr(args, "style_guide", None)
    if guide and (not guide.is_file() or not guide.stat().st_size):
        raise ValueError("expected a readable, nonempty style guide")
    modules = {}
    versions = {}
    practices = {}
    for selection in dict.fromkeys(selections(args)):
        name, sep, track = selection.partition(":")
        if name in modules:
            raise ValueError(f"select one track per discipline: {name}")
        module, versions[name] = load_module(name, args.skills_root, core["stages"])
        if sep and track not in module["tracks"]:
            raise ValueError(f"unknown track {selection}, choose from {list(module['tracks'])}")
        practice = module["practice"].copy()
        if practices:
            # A secondary field cannot override the primary narrative or style.
            for key in ("voice", "structure", "plan", "citation"):
                del practice[key]
        elif args.destination in ("plan", "proposal"):
            practice["structure"] = practice.pop("plan")
        else:
            del practice["plan"]
        practices[name] = {
            "role": "secondary" if practices else "primary",
            "practice": practice,
            "track": track or None,
            "topic_guidance": module["tracks"].get(track),
            "available_tracks": list(module["tracks"]),
        }
        modules[name] = module["checks"]

    destination = core["destinations"].get(args.destination)
    rows = {}
    for stage, base in core["stages"].items():
        if args.stage and stage not in args.stage:
            continue
        row = dict(base)
        if stage == "analysis" and args.destination in ("plan", "proposal", "blueprint"):
            row["owner"] = "methodology-designer"
            row["output"] = "Analysis plan and open prerequisites"
            row["gate"] = destination["analysis"]
            row["check_mode"] = "prospective-only"
        elif stage == "analysis" and not destination:
            row["check_mode"] = "unspecified"
            row["gate"] = "Check the approved package and scope before inferring work status or authority."
        elif stage == "analysis" and args.destination == "note":
            row["gate"] += " " + destination["analysis"]
        if stage == "data":
            row["routes"] = {key: core["data_routes"][key] for key in args.data}
        if stage == "writing" and destination:
            row["workflow"] = destination["skill"]
            row["deliverable"] = destination["deliverable"]
            row["results_rule"] = destination["analysis"]
            if guide:
                row["style_guide"] = {"filename": guide.name,
                                      "sha256": hashlib.sha256(guide.read_bytes()).hexdigest(),
                                      "compliance_verified": False}
            if args.destination == "paper":
                row["depth_check"] = "research-writing/scripts/check_depth.py"
                row["chapter_workflow"] = "research-writing/references/chapter-cycle.md"
            if args.destination == "paper" and modules and not guide:
                writing = CONTRACT.parent / "research-writing"
                catalog = writing / "references/manuscripts.json"
                data = catalog.read_bytes()
                profiles = json.loads(data, object_pairs_hook=unique_object)
                primary = next(iter(modules))
                choices = [key for key, spec in profiles.items() if spec["module"] == primary]
                if choices:
                    row["manuscript"] = {
                        "module": primary,
                        "draft_default": "academic",
                        "available": ["academic", *choices],
                        "catalog_sha256": hashlib.sha256(data).hexdigest(),
                        "rule": "User and verified venue first. Confirm stage, language and identity policy before drafting.",
                    }
        row["discipline_checks"] = {}
        for name, checks in modules.items():
            item = checks[stage].copy()
            selection = practices[name]
            if selection["track"]:
                guide_key = {"idea": "question", "topic": "question", "literature": "terms",
                             "writing": "writing"}.get(stage, "method")
                item["track"] = selection["track"]
                item["obligation"] = selection["topic_guidance"][guide_key]
                if stage in ("design", "analysis", "review"):
                    test = selection["topic_guidance"]["countercheck"]
                    item["test"] += " " + test
                    item["return_if"] = selection["topic_guidance"]["return_if"]
            row["discipline_checks"][name] = item
        rows[stage] = row
    return {
        "status": "checklist-only",
        "destination": args.destination,
        "module_sha256": versions,
        "disciplines": practices,
        "stages": rows,
    }


def main():
    core = json.loads(FRAMEWORK.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", choices=core["destinations"])
    parser.add_argument("--style-guide", type=Path, help="Record a user-provided style reference")
    parser.add_argument("--data", action="append", default=[], choices=core["data_routes"])
    parser.add_argument("--stage", action="append", default=[], choices=core["stages"])
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument(
        "--module", action="append", default=[], help="field[:track], primary first"
    )
    selection.add_argument("--context", type=Path, help="Explicitly resolved project context")
    parser.add_argument("--skills-root", type=Path, help="Flat installed skills directory")
    args = parser.parse_args()
    try:
        result = compose(core, args)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
