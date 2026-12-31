"""Build a local Research OS application from an approved knowledge plan."""
from __future__ import annotations

import json
from pathlib import Path
import re
import runpy
import tempfile
from urllib.parse import urlsplit

HOME = Path(__file__).absolute().parents[1]
API = runpy.run_path(str(HOME.parent / "research-workspace-contract/scripts/application_contract.py"))
SECTIONS = ("concepts", "literature", "data", "method", "reporting", "template")
UNSAFE = re.compile(r"[\x00-\x1f\x7f\u2028\u2029]|</?[a-z!][^>]*>|"
                    r"\]\s*\(|^\s*(?:#{1,6}\s|---|~~~|\.{2}/|\[[^\]]+\]:)|"
                    r"javascript:|file://|data:text/|(?:http|ftp)://|https://[^\s/]*@|\bTODO\b", re.I)


def required(value, label):
    if (not isinstance(value, str) or API["norm"](value) in {"", "?", "tbd", "unknown", "待填", "待確認"}
            or UNSAFE.search(value)):
        raise ValueError(f"supply approved single-line plain text for {label}")
    return value


def validate(destination, answers, plan, index):
    API["fields"](plan, "title id version cues knowledge stages criteria sources", "knowledge plan")
    name = plan["id"]
    if (not API["name_ok"](name) or destination.name != "research-" + name
            or name in index["applications"] or destination.name in index["core_skills"]):
        raise ValueError("choose an unreserved research-<id> destination matching the plan")
    if not isinstance(answers, dict) or answers.get("rights") not in ("share", "private"):
        raise ValueError("resolve use rights before assembly")
    # Private prompts may span lines. Use them for matching only.
    for key in ("scope", "include", "exclude"):
        if not isinstance(answers.get(key), str) or not answers[key].strip():
            raise ValueError(f"missing interview field {key}")
    for key in ("kind", "source", "convention", "stop", "retest"):
        required(answers.get(key), key)
    if answers["rights"] == "share":
        required(answers.get("terms"), "reuse terms")
    required(plan["title"], "title")
    API["strings"](plan["cues"], "cues")
    for cue in plan["cues"]:
        required(cue, "cue")
    if (not API["matches"](answers["include"], plan["cues"])
            or API["matches"](answers["exclude"], plan["cues"])):
        raise ValueError("revise the cues to match the author's scope")
    knowledge = plan["knowledge"]
    if not isinstance(knowledge, dict) or not set(SECTIONS) <= knowledge.keys():
        raise ValueError(f"provide knowledge sections {SECTIONS}")
    for section, lines in knowledge.items():
        if not isinstance(section, str) or not re.fullmatch(r"[\w][\w -]*", section):
            raise ValueError("use plain section names")
        required(section, "section name")
        API["strings"](lines, section)
        for line in lines:
            required(line, section)
    stages = API["read"](API["HOME"] / "references/study-framework.json")["stages"]
    if not isinstance(plan["stages"], dict) or set(plan["stages"]) != set(stages):
        raise ValueError("supply checks for all research stages")
    for stage, rule in plan["stages"].items():
        API["fields"](rule, "test stop", stage)
        required(rule["test"], stage)
        required(rule["stop"], stage)
    API["validate_checks"](plan["criteria"], stages, set())
    for rule in plan["criteria"]:
        required(rule["requirement"], "requirement")
        required(rule["retest"], "retest")
    stopped = {stage for stage, row in plan["stages"].items() if row["stop"] == answers["stop"]}
    if not any(rule["retest"] == answers["retest"] and stopped.intersection(rule["stages"])
               for rule in plan["criteria"]):
        raise ValueError("bind the agreed stop and retest to the same stage")
    if (not isinstance(plan["sources"], list) or not all(isinstance(s, dict) for s in plan["sources"])
            or not any(s.get("url") == answers["source"] for s in plan["sources"])):
        raise ValueError("include the agreed source")
    for source in plan["sources"]:
        API["fields"](source, "name url use", "source")
        for key, value in source.items():
            required(value, key)
        url = source["url"]
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                or any(ch.isspace() or ch in '<>\\' for ch in url)):
            raise ValueError("use public HTTPS source links without credentials")


def contracts(answers, plan, index):
    knowledge = plan["knowledge"]
    stages = plan["stages"]
    manifest = dict(api=1, id=plan["id"], kind=answers["kind"], version=plan["version"],
                    requires_core=index["core"],
                    requires_skills=["research-assistant", "research-workspace-contract", "research-review"],
                    cues=plan["cues"], sources=plan["sources"], conventions=[answers["convention"]])
    practice = dict(framing=knowledge["concepts"][0], search=knowledge["literature"][0],
                    method=knowledge["method"][0], voice=answers["convention"],
                    structure=" / ".join(knowledge["template"]),
                    plan=stages["design"]["test"] + "\n" + stages["data"]["test"],
                    citation=stages["literature"]["test"])
    track = dict(question=stages["idea"]["test"], terms=", ".join(plan["cues"]),
                 method="\n".join(knowledge["method"]), writing="\n".join(knowledge["reporting"]),
                 countercheck=answers["retest"], return_if=answers["stop"])
    discipline = dict(schema=1, module=plan["id"], practice=practice,
                      checks=stages, tracks={"primary": track})
    checks = dict(schema=1, criteria=plan["criteria"], specialists=[])
    return {"references/application.json": manifest, "references/discipline.json": discipline,
            "assets/professional-checks.json": checks}


def workflow(plan):
    """Compile stage dependencies from the approved plan, never execute package code."""
    lines = []
    previous = "commission and source register"
    for stage in ("idea", "literature", "topic", "data", "design", "analysis", "writing", "review"):
        rule = plan["stages"][stage]
        if rule["test"].strip().lower().rstrip(".。") in {
                "do good work", "做好研究", "把研究做好", "todo", "check"}:
            raise ValueError("provide a discriminating stage test")
        lines.append(f"- {stage} consumes {previous}. Test: {rule['test']} "
                     f"Return if: {rule['stop']} Emit {stage} evidence with locator, "
                     "failed checks and next owner. Invalidate dependent results on change.")
        for criterion in plan["criteria"]:
            if stage in criterion["stages"]:
                lines.append(f"  - {criterion['id']} Recheck: {criterion['retest']}")
        previous = stage + " evidence"
    return "\n".join(lines)


def write_instructions(folder, answers, plan):
    title = plan["title"]
    description = f"Apply {title} when the task involves " + ", ".join(plan["cues"]) + "."
    terms = (answers["terms"] if answers["rights"] == "share"
             else "Authorized private use only. Do not redistribute this application.")
    skill = f"""---
name: {folder.name}
description: {json.dumps(description, ensure_ascii=False)}
---

# {title}

Apply this {answers['kind']} application only within the scope of the
[concepts and evidence guide](references/knowledge.md). Check the intended
research question and available material before applying a method.

1. Read the [source register](references/application.json). Verify the applicable
   edition and record its location, limitations and access conditions.
2. Run the current [stage check](references/discipline.json). If its stop
   condition holds, return the affected claim and missing evidence to its owner.
3. Complete the [report](assets/report-template.md). Separate observed evidence
   from intended analysis and document conflicting observations.
4. Hand off the version, evidence locations and open objections. An independent
   reader repeats each [required check](assets/professional-checks.json) on the
   same materials. Record the result and reopen any unsupported claim.

## Execution sequence

{workflow(plan)}

## Reporting convention

{answers["convention"]}

## Use and redistribution

{terms}
"""
    (folder / "SKILL.md").write_text(skill, encoding="utf-8")
    interface = dict(display_name=title, short_description="Apply evidence checks and review conventions",
                     default_prompt=f"Use ${folder.name} to review {title} in my study.")
    agent = {"interface": interface, "policy": {"allow_implicit_invocation": False}}
    # JSON is a YAML subset. Keep quote handling identical across installed hosts.
    write_json(folder / "agents/openai.yaml", agent)
    guide = [f"# {title}"]
    for section, lines in plan["knowledge"].items():
        if section != "template":
            guide += ["", "## " + section.replace("-", " ").title(), ""]
            guide.extend("- " + line for line in lines)
    guide += ["", "## Source checks", ""]
    guide.extend(f"- {s['name']} ({s['url']}) — {s['use']}" for s in plan["sources"])
    (folder / "references/knowledge.md").write_text("\n".join(guide) + "\n", encoding="utf-8")
    report = [f"# {title}", "", "Study, stage, version, evidence owner and independent reader", ""]
    for line in plan["knowledge"]["template"]:
        report.extend([f"## {line}", "", "Finding, evidence location, counterexample and limits", ""])
    report += ["## Independent checks", ""]
    for rule in plan["criteria"]:
        report += [f"### {rule['id']} ({', '.join(rule['stages'])})", "", rule["requirement"], "",
                   rule["retest"], "", "Evidence location, independent result, objection and next action", ""]
    (folder / "assets/report-template.md").write_text("\n".join(report), encoding="utf-8")


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build(destination: Path, answers: dict, plan: dict) -> Path:
    """Validate, assemble privately, then create one new local folder without network access."""
    destination = Path(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    index = API["read"](API["INDEX"])
    validate(destination, answers, plan, index)
    if ".." in destination.parts:
        raise ValueError("use a destination without parent traversals")
    branch = destination
    while not branch.parent.exists():
        branch = branch.parent
    with tempfile.TemporaryDirectory(dir=branch.parent) as staging:
        folder = Path(staging) / destination.relative_to(branch.parent)
        folder.mkdir(mode=0o700, parents=True)
        for child in ("references", "assets", "agents"):
            (folder / child).mkdir()
        for relative, data in contracts(answers, plan, index).items():
            write_json(folder / relative, data)
        write_instructions(folder, answers, plan)
        API["inspect_app"](folder, plan["id"], plan["version"], index["core"], index["core_skills"])
        if branch.exists() or branch.is_symlink():
            raise FileExistsError(branch)
        (Path(staging) / branch.name).rename(branch)
    return destination
