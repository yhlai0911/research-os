"""Research OS discipline application API v1. Only read data from applications."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import runpy
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

KINDS = ("domain", "method", "knowledge", "data", "writing", "review")
HOME = Path(__file__).absolute().parents[1]
INDEX = HOME / "references/applications.json"
NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
ID = re.compile(r"[a-zA-Z][a-zA-Z0-9-]*")
VERSION = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)")


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate application key")
    return obj


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def validate(ok, where):
    if not ok:
        raise ValueError(f"invalid application {where}")


def fields(value, keys, where):
    validate(isinstance(value, dict) and set(value) == set(keys.split()), where)


def name_ok(name):
    return isinstance(name, str) and NAME.fullmatch(name) and name not in ("none", "core")


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def strings(values, where):
    validate(isinstance(values, list) and values
             and all(isinstance(v, str) and norm(v) for v in values)
             and len(values) == len(set(map(norm, values))), where)


def matches(text, cues):
    """Match literal terms with ASCII token boundaries, including CJK-adjacent terms."""
    text = norm(text)
    for value in cues:
        term = norm(value)
        if term not in text:
            continue
        left = r"(?<![a-z0-9])" if term[0].isascii() and term[0].isalnum() else ""
        right = r"(?![a-z0-9])" if term[-1].isascii() and term[-1].isalnum() else ""
        if re.search(left + re.escape(term) + right, text):
            return True
    return False


def fingerprint(folder):
    """Match the installer tree digest. Never dereference links inside an app."""
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        validate(not path.is_symlink(), f"symlink: {path}")
        if path.is_dir() or (path.parent.name == "__pycache__" and path.suffix == ".pyc"):
            continue
        validate(path.is_file(), f"non-file: {path}")
        digest.update(path.relative_to(folder).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def valid_id(value, seen):
    validate(isinstance(value, str) and ID.fullmatch(value) and value not in seen,
             f"duplicate or malformed id {value}")
    seen.add(value)


def validate_checks(rows, stages, seen):
    validate(isinstance(rows, list) and rows, "criteria")
    for row in rows:
        fields(row, "id stages requirement retest", "criterion")
        valid_id(row["id"], seen)
        strings(row["stages"], "stages")
        validate(set(row["stages"]) <= set(stages), "unknown stage")
        for key in ("requirement", "retest"):
            validate(isinstance(row[key], str) and row[key].strip(), key)


def inspect_app(folder, name, version, core_version, core_skills):
    """Validate package-local instructions and references, without imports from apps."""
    validate(name_ok(name) and folder.name == "research-" + name and folder.is_dir(), "identity")
    fingerprint_value = fingerprint(folder)
    for rel in ("references/application.json", "references/discipline.json",
                "assets/professional-checks.json", "SKILL.md"):
        validate("TODO:" not in (folder / rel).read_text(encoding="utf-8"), f"unfinished {rel}")
    manifest = read(folder / "references/application.json")
    fields(manifest, "api id kind version requires_core requires_skills cues sources conventions", "manifest")
    validate(manifest["kind"] in KINDS, "application kind")
    validate(type(manifest["api"]) is int and manifest["api"] == 1, "API version")
    validate(manifest["id"] == name, "identity")
    validate(isinstance(version, str) and VERSION.fullmatch(version)
             and manifest["version"] == version, "version")
    validate(manifest["requires_core"] == core_version, "core compatibility")
    strings(manifest["requires_skills"], "dependencies")
    validate(set(manifest["requires_skills"]) <= set(core_skills), "unavailable skill dependency")
    strings(manifest["cues"], "cues")
    strings(manifest["conventions"], "conventions")
    validate(isinstance(manifest["sources"], list) and manifest["sources"], "sources")
    for source in manifest["sources"]:
        fields(source, "name url use", "source")
        validate(all(isinstance(x, str) and x.strip() for x in source.values()), "source values")
        link = urlsplit(source["url"])
        validate(link.scheme == "https" and link.hostname and not link.username and not link.password,
                 "source URL")
    composer = runpy.run_path(str(HOME / "scripts/compose_study.py"))
    stages = read(composer["FRAMEWORK"])["stages"]
    composer["load_module"](name, folder.parent, stages)
    checks = read(folder / "assets/professional-checks.json")
    fields(checks, "schema criteria specialists", "professional-checks")
    validate(type(checks["schema"]) is int and checks["schema"] == 1, "checks schema")
    seen = set()
    validate_checks(checks["criteria"], stages, seen)
    validate(isinstance(checks["specialists"], list), "specialists")
    cues = list(manifest["cues"])
    for sub in checks["specialists"]:
        fields(sub, "id cues guide criteria", "specialist")
        valid_id(sub["id"], seen)
        strings(sub["cues"], "specialist cues")
        cues.extend(sub["cues"])
        validate(isinstance(sub["guide"], str)
                 and re.fullmatch(r"references/[a-zA-Z0-9][a-zA-Z0-9_-]*\.md", sub["guide"]),
                 "specialist guide path")
        validate((folder / sub["guide"]).read_text(encoding="utf-8").strip(), "empty guide")
        validate_checks(sub["criteria"], stages, seen)
    return dict(version=version, kind=manifest["kind"], folder=str(folder), sha256=fingerprint_value,
                criteria=checks["criteria"], specialists=checks["specialists"],
                sources=manifest["sources"], conventions=manifest["conventions"],
                cues=list(dict.fromkeys(map(norm, cues))), requires_skills=manifest["requires_skills"])


def discovery_entry(app):
    return {k: app[k] for k in ("version", "kind", "cues")}


def registry(skills, source=False):
    """The core index includes absent builtins. Only managed receipts add new names."""
    index = read(INDEX)
    fields(index, "api core core_skills applications", "index")
    validate(index["api"] == 1 and isinstance(index["applications"], dict), "index version")
    if not source:
        for path in sorted(skills.glob(".research-os-*-install.json")):
            name = path.name[len(".research-os-"):-len("-install.json")]
            if not name_ok(name) or name in index["applications"]:
                continue
            record = read(path)
            validate(isinstance(record, dict) and record.get("managed_by") == "research-os"
                     and record.get("profile") == name, "receipt")
            entry = record.get("application")
            fields(entry, "version kind cues", "receipt entry")
            index["applications"][name] = entry
    for name, entry in index["applications"].items():
        validate(name_ok(name), "index id")
        fields(entry, "version kind cues", "index entry")
        validate(entry["kind"] in KINDS, "index application kind")
        strings(entry["cues"], "index cues")
    return index


def verified_app(skills, name, folder, source=False):
    index = registry(skills, source)
    entry = index["applications"][name]
    app = inspect_app(folder, name, entry["version"], index["core"], index["core_skills"])
    validate(discovery_entry(app) == entry, "discovery index mismatch")
    if not source:
        core = read(skills / ".research-os-install.json")
        receipt = read(skills / f".research-os-{name}-install.json")
        for record in (core, receipt):
            validate(isinstance(record, dict) and record.get("managed_by") == "research-os"
                     and record.get("target") == str(skills.resolve())
                     and isinstance(record.get("skills"), dict), "installation receipt")
        validate(core["catalog_version"] == index["core"] and receipt["profile"] == name
                 and receipt["catalog_version"] == app["version"]
                 and receipt["harness"] == core["harness"]
                 and receipt["skills"] == {folder.name: app["sha256"]}
                 and receipt["application"] == entry, "installed identity, version or content")
        for dependency in app["requires_skills"]:
            path = skills / dependency
            validate((path / "SKILL.md").is_file() and dependency in core["skills"]
                     and fingerprint(path) == core["skills"][dependency],
                     f"installed dependency {dependency}")
    return app


def scaffold(skill, kind, cues):
    """Add blank application contracts to a skill already created by the host's initializer."""
    index = read(INDEX)
    name = skill.name.removeprefix("research-")
    validate(name_ok(name) and name not in index["applications"]
             and skill.name == "research-" + name and skill.name not in index["core_skills"],
             "external skill id")
    validate(skill.is_dir() and not skill.is_symlink() and (skill / "SKILL.md").is_file(),
             "initialize a research-<id> skill first")
    fingerprint(skill)
    validate(kind in KINDS, "kind")
    strings(cues, "cues")
    stages = list(read(HOME / "references/study-framework.json")["stages"])
    manifest = dict(api=1, id=name, kind=kind, version="0.1.0", requires_core=index["core"],
                    requires_skills=["research-assistant", "research-review"], cues=cues,
                    sources=[dict(name="TODO: primary source", url="TODO: https URL",
                                  use="TODO: verify edition and limits")],
                    conventions=["TODO: reporting convention with authority"])
    def pending(keys):
        return {key: "TODO: " + key for key in keys.split()}
    discipline = dict(schema=1, module=name,
                      practice=pending("framing search method voice structure plan citation"),
                      checks={stage: pending("test stop") for stage in stages},
                      tracks={"primary": pending("question terms method writing countercheck return_if")})
    checks = dict(schema=1, criteria=[dict(id="CHECK-001", stages=stages,
                                         **pending("requirement retest"))], specialists=[])
    files = {"references/application.json": manifest, "references/discipline.json": discipline,
             "assets/professional-checks.json": checks}
    for rel in files:
        path = skill / rel
        validate(not path.exists() and (not path.parent.exists() or path.parent.is_dir()),
                 f"scaffold would overwrite {rel}")
    for rel, data in files.items():
        path = skill / rel
        path.parent.mkdir(exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return dict(id=name, created=list(files), status="draft")


def register_scaffold(actions):
    parser = actions.add_parser("scaffold", help="add blank contracts to an initialized skill")
    parser.add_argument("skill", type=Path)
    parser.add_argument("--kind", choices=KINDS, required=True)
    parser.add_argument("--cue", action="append", required=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    register_scaffold(cli.add_subparsers(required=True))
    args = cli.parse_args()
    try:
        print(json.dumps(scaffold(args.skill, args.kind, args.cue), ensure_ascii=False))
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
