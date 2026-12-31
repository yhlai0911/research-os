"""Ask one missing author question, resume privately and test a Research OS application."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import runpy
import tempfile
from urllib.parse import urlsplit

HOME = Path(__file__).resolve().parents[1]
API = runpy.run_path(str(HOME.parent / "research-workspace-contract/scripts/application_contract.py"))
QUESTIONS = {q["field"]: q for q in API["read"](HOME / "assets/questions.json")}
SCHEMA = "research-knowledge-creator/1"
UNANSWERED = {"unknown", "n/a", "todo", "tbd", "?", "不知道", "不確定", "不清楚", "待確認"}


def verify(answers):
    if not isinstance(answers, dict) or set(answers) - QUESTIONS.keys():
        raise ValueError("unrecognized interview answers")
    for key, value in answers.items():
        if (not isinstance(value, str) or not value.strip()
                or (key != "rights" and API["norm"](value) in UNANSWERED)):
            raise ValueError(f"still missing {key}. Ask the author or suggest supported options")
        choices = QUESTIONS[key].get("choices")
        if choices and value not in choices:
            raise ValueError(f"choose {key} from {choices}")
        if key == "source":
            parsed = urlsplit(value)
            if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                    or any(c.isspace() for c in value)):
                raise ValueError("record an inspected public HTTPS source without credentials")
    if "terms" in answers and answers.get("rights") != "share":
        raise ValueError("obtain explicit redistribution rights before recording terms")
    if ("include" in answers
            and API["norm"](answers["include"]) == API["norm"](answers.get("exclude", ""))):
        raise ValueError("use different examples for include and exclude")


def load_state(path):
    if path.is_symlink():
        raise ValueError("keep the private interview in a regular file")
    if not path.exists():
        return {}
    data = API["read"](path)
    if (not isinstance(data, dict) or set(data) != {"schema", "answers"}
            or data["schema"] != SCHEMA):
        raise ValueError("unrecognized interview file. Choose a new private path")
    verify(data["answers"])
    return data["answers"]


def answer(path, answers, key, value):
    value = value.strip()
    if key in answers and value != answers[key]:
        if key != "terms":
            answers.pop("terms", None)
        if key not in ("rights", "terms"):
            answers.pop("rights", None)
    answers[key] = value
    verify(answers)
    data = {"schema": SCHEMA, "answers": answers}
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with tmp as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def next_step(answers):
    for key, question in QUESTIONS.items():
        if key == "terms" and answers.get("rights") != "share":
            continue
        if key not in answers or (key == "rights" and answers[key] == "unknown"):
            return dict(status="needs-author", question=question)
    return dict(status="ready-to-author", kind=answers["kind"], use=answers["rights"])


def replay(answers, cues, include, exclude):
    for key, more in (("include", include), ("exclude", exclude)):
        cases = [answers[key], *more]
        if len(set(map(API["norm"], cases))) != len(cases) or not all(c.strip() for c in cases):
            raise ValueError(f"use distinct {key} cases")
        for i, case in enumerate(cases, 1):
            if API["matches"](case, cues) != (key == "include"):
                raise ValueError(f"cues fail {key} example {i}. Revise the cues or clarify scope")


def check(skill, answers, include, exclude):
    if len(include) < 2 or not exclude:
        raise ValueError("supply two additional --include prompts and one additional --exclude")
    index = API["read"](API["INDEX"])
    if (skill / "references").is_symlink() or (skill / "references/application.json").is_symlink():
        raise ValueError("use local application references without symlinks")
    manifest = API["read"](skill / "references/application.json")
    app = API["inspect_app"](skill, manifest["id"], manifest["version"],
                             index["core"], index["core_skills"])
    if app["kind"] != answers["kind"]:
        raise ValueError("application kind differs from the agreed scope")
    replay(answers, app["cues"], include, exclude)
    if answers["source"] not in {source["url"] for source in app["sources"]}:
        raise ValueError("the agreed source is missing from application.json")
    if answers["convention"] not in app["conventions"]:
        raise ValueError("restore the agreed convention in application.json")
    checks = API["read"](skill / "references/discipline.json")["checks"]
    stopped = {stage for stage, rule in checks.items() if rule["stop"] == answers["stop"]}
    rules = app["criteria"] + [c for s in app["specialists"] for c in s["criteria"]]
    if not any(rule["retest"] == answers["retest"] and stopped.intersection(rule["stages"])
               for rule in rules):
        raise ValueError("bind the agreed stop and retest to the same stage")
    if (answers["rights"] == "share"
            and answers["terms"] not in (skill / "SKILL.md").read_text(encoding="utf-8")):
        raise ValueError("include the agreed reuse terms in SKILL.md")
    return dict(status="local-checks-passed", sha256=app["sha256"], use=answers["rights"],
                positives=1 + len(include), negatives=1 + len(exclude), publication_authorized=False)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    for action in ("next", "answer", "scaffold", "check"):
        sub = actions.add_parser(action)
        sub.add_argument("state", type=Path)
        if action == "answer":
            sub.add_argument("field", choices=QUESTIONS)
            sub.add_argument("value")
        if action in ("scaffold", "check"):
            sub.add_argument("skill", type=Path)
        if action == "scaffold":
            sub.add_argument("--cue", action="append", required=True)
        if action == "check":
            for label in ("include", "exclude"):
                sub.add_argument("--" + label, action="append", default=[])
    args = cli.parse_args()
    try:
        answers = load_state(args.state)
        if args.action == "answer":
            answer(args.state, answers, args.field, args.value)
        result = next_step(answers)
        if args.action in ("scaffold", "check"):
            if "question" in result:
                print(json.dumps(result, ensure_ascii=False))
                return 2
            if args.skill.is_symlink() or args.state.resolve().is_relative_to(args.skill.resolve()):
                raise ValueError("use a normal draft folder separate from the private interview")
            if args.action == "scaffold":
                replay(answers, args.cue, [], [])
                result = API["scaffold"](args.skill, answers["kind"], args.cue)
            else:
                result = check(args.skill, answers, args.include, args.exclude)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (KeyError, OSError, TypeError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
