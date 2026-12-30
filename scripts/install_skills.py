#!/usr/bin/env python3
"""Transactionally install Research OS skills for supported agent harnesses."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from functools import cache
from pathlib import Path

import yaml

try:
    from .skill_links import dependency_errors, rebase_markdown
    from .validate_repository import UniqueKeyLoader, load_yaml_strict
except ImportError:
    from skill_links import dependency_errors, rebase_markdown
    from validate_repository import UniqueKeyLoader, load_yaml_strict


ROOT = Path(__file__).resolve().parent.parent
CATALOG = yaml.safe_load((ROOT / "skills" / "catalog.yaml").read_text())
MARKER_NAME = ".research-os-install.json"
HARNESSES = ("codex", "claude-code")
PROFILES = ("core", *sorted(p.parent.name for p in (ROOT / "profiles").glob("*/catalog.yaml")))
APP_CONTRACT = ROOT / "skills/primitives/research-workspace-contract/scripts/application_contract.py"
CORE_NAMES = [skill["name"] for skill in CATALOG["skills"]]


@cache
def app_api():
    # This script belongs to the trusted core, never the provided application.
    return runpy.run_path(str(APP_CONTRACT))


def application_info(catalog, skills_root):
    """Check the single skill entry point and its declarative application files."""
    name = catalog["profile"]
    folder = skills_root / "orchestrators" / ("research-" + name)
    try:
        if any(p.is_symlink() for p in (skills_root, folder.parent, folder)):
            raise ValueError("application source cannot redirect via symlinks")
        api = app_api()
        app = api["inspect_app"](folder, name, catalog["version"], CATALOG["version"], CORE_NAMES)
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        front = text.split("---\n", 2)
        if len(front) != 3 or front[0] or not front[2].strip():
            raise ValueError("missing SKILL.md frontmatter or instructions")
        meta = yaml.load(front[1], Loader=UniqueKeyLoader)
        if (not isinstance(meta, dict) or set(meta) != {"name", "description"}
                or meta["name"] != folder.name or not isinstance(meta["description"], str)
                or not meta["description"].strip()):
            raise ValueError("invalid application SKILL.md")
        agent = load_yaml_strict(folder / "agents/openai.yaml")
        if (agent["policy"]["allow_implicit_invocation"] is not False
                or "$" + folder.name not in agent["interface"]["default_prompt"]):
            raise ValueError("mismatched application invocation policy")
        return api["discovery_entry"](app)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError) as exc:
        raise ValueError(f"invalid application {name}: {exc}") from exc


def profile_settings(profile: str, app_dir: Path | None = None) -> tuple[dict[str, object], Path, str]:
    """Keep optional inventories and receipts separate from the core install."""
    if profile == "core":
        if app_dir is not None:
            raise ValueError("--app-dir requires --profile <external-app-id>")
        return CATALOG, ROOT / "skills", MARKER_NAME
    if (not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", profile)
            or profile == "none" or "research-" + profile in CORE_NAMES):
        raise ValueError("invalid or reserved application id")
    if app_dir is not None and profile in PROFILES:
        raise ValueError("external application cannot shadow a bundled id")
    if app_dir is None and profile not in PROFILES:
        raise ValueError(f"unsupported profile: {profile}")
    profile_root = app_dir.expanduser().absolute() if app_dir else ROOT / "profiles" / profile
    if profile_root.is_symlink() or (profile_root / "catalog.yaml").is_symlink():
        raise ValueError("application catalog cannot redirect via symlinks")
    try:
        catalog = load_yaml_strict(profile_root / "catalog.yaml")
    except (OSError, TypeError, yaml.YAMLError) as exc:
        raise ValueError(f"cannot read profile {profile!r} catalog: {exc}") from exc
    if not isinstance(catalog, dict):
        raise ValueError(f"profile {profile!r} catalog must be a mapping")
    if catalog.get("requires_core") != CATALOG["version"]:
        raise ValueError(
            f"profile {profile!r} requires core {catalog.get('requires_core')!r}; "
            f"this checkout provides {CATALOG['version']!r}"
        )
    skills = catalog.get("skills")
    if (set(catalog) != {"version", "profile", "requires_core", "skills"}
            or catalog.get("profile") != profile or not isinstance(catalog.get("version"), str)
            or not isinstance(skills, list) or len(skills) != 1 or not isinstance(skills[0], dict)
            or set(skills[0]) - {"name", "bucket", "invocation", "display_name",
                                 "short_description", "default_prompt"}
            or skills[0].get("name") != "research-" + profile
            or skills[0].get("bucket") != "orchestrators" or skills[0].get("invocation") != "user"):
        raise ValueError("invalid application catalog or entry point")
    return catalog, profile_root / "skills", f".research-os-{profile}-install.json"


def default_skills_dir(harness: str) -> Path:
    """Resolve the personal skills directory for a supported agent harness."""
    if harness == "codex":
        codex_home = os.environ.get("CODEX_HOME")
        if codex_home:
            return Path(codex_home).expanduser() / "skills"
        return Path.home() / ".codex" / "skills"
    if harness == "claude-code":
        return Path.home() / ".claude" / "skills"
    raise ValueError(f"unsupported harness: {harness}")


def adapt_skill_markdown(text: str, invocation: str, harness: str) -> str:
    """Generate harness-specific invocation metadata without editing source skills."""
    if harness == "codex":
        return text
    if harness != "claude-code":
        raise ValueError(f"unsupported harness: {harness}")
    # Git for Windows may check out CRLF. Adapt semantic frontmatter while
    # preserving Codex's byte-identical path above and the source file itself.
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md is missing YAML frontmatter")
    frontmatter_end = text.find("\n---\n", 4)
    if frontmatter_end < 0:
        raise ValueError("SKILL.md has unterminated YAML frontmatter")
    field = (
        "disable-model-invocation: true"
        if invocation == "user"
        else "user-invocable: false"
    )
    return text[:frontmatter_end] + f"\n{field}" + text[frontmatter_end:]


def _runtime_bytecode(file: Path) -> bool:
    # Importing dispatch during a mission must not invalidate the core receipt.
    # Keep tracking standalone bytecode and every other file in the skill.
    return file.parent.name == "__pycache__" and file.suffix == ".pyc"


def _skill_files(path: Path) -> list[Path]:
    return sorted(p for p in path.rglob("*") if not _runtime_bytecode(p) and p.is_file())


def tree_hash(path: Path) -> str:
    digest = hashlib.sha256()
    for item in _skill_files(path):
        digest.update(item.relative_to(path).as_posix().encode())
        digest.update(b"\0")
        digest.update(item.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


@cache
def packaged_roots() -> list[Path]:
    roots = [ROOT / 'skills' / skill['bucket'] / skill['name'] for skill in CATALOG['skills']]
    for profile in PROFILES:
        if profile == 'core':
            continue
        try:
            catalog, skills, _marker = profile_settings(profile)
        except ValueError:
            continue  # Unselected optional profiles cannot block core.
        roots.extend(skills / skill['bucket'] / skill['name'] for skill in catalog['skills'])
    return roots


def installed_payload(item: Path, source: Path, invocation: str, harness: str) -> bytes:
    payload = item.read_bytes()
    if item.suffix.lower() == '.md':
        text = payload.decode('utf-8')
        if item.relative_to(source).as_posix() == 'SKILL.md':
            text = adapt_skill_markdown(text, invocation, harness)
        text = rebase_markdown(text, item, packaged_roots())
        payload = text.encode('utf-8')
    return payload


def expected_tree_hash(path: Path, invocation: str, harness: str, mode: str = 'copy') -> str:
    if mode == 'symlink':
        return tree_hash(path)
    digest = hashlib.sha256()
    for item in _skill_files(path):
        relative = item.relative_to(path).as_posix()
        payload = installed_payload(item, path, invocation, harness)
        digest.update(relative.encode())
        digest.update(b"\0")
        digest.update(payload)
        digest.update(b"\0")
    return digest.hexdigest()


def materialize_skill(
    source: Path, destination: Path, invocation: str, harness: str
) -> None:
    shutil.copytree(source, destination, ignore=lambda folder, names: [
        name for name in names if _runtime_bytecode(Path(folder) / name)
    ])
    for item in source.rglob('*.md'):
        (destination / item.relative_to(source)).write_bytes(
            installed_payload(item, source, invocation, harness)
        )


def git_value(*args: str, fallback: str) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), *args],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return fallback


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install a catalogued Research OS profile into an agent harness."
    )
    parser.add_argument(
        "--target",
        type=Path,
        help=(
            "skills directory (default: Codex $CODEX_HOME/skills or ~/.codex/skills; "
            "Claude Code ~/.claude/skills)"
        ),
    )
    parser.add_argument("--harness", choices=HARNESSES, default="codex")
    parser.add_argument("--profile", default="core", help="Bundled or external application id")
    parser.add_argument("--app-dir", type=Path, help="Local external profile directory containing catalog.yaml")
    parser.add_argument("--mode", choices=("copy", "symlink"), default="copy")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.harness == "claude-code" and args.mode == "symlink":
        parser.error("Claude Code installation requires copy mode for generated metadata")
    return args


def read_managed_marker(marker: Path) -> dict[str, object] | None:
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if (
        not isinstance(payload, dict)
        or payload.get("managed_by") != "research-os"
        or not isinstance(payload.get("skills"), dict)
    ):
        return None
    return payload


def main() -> int:
    args = parse_args()
    target = (args.target or default_skills_dir(args.harness)).expanduser().resolve()
    external = getattr(args, "app_dir", None)
    application = None
    try:
        if external:
            if target.is_relative_to(external.expanduser().resolve()):
                raise ValueError("target cannot be inside the external package")
            catalog, skills_root, marker_name = profile_settings(args.profile, external)
        else:
            catalog, skills_root, marker_name = profile_settings(args.profile)
        if args.profile != "core":
            application = application_info(catalog, skills_root)
            if not external and application != app_api()["registry"](None, True)["applications"].get(args.profile):
                raise ValueError("stale application index; rebuild the bundled registry")
    except ValueError as exc:
        print(json.dumps({"profile": args.profile, "failure": str(exc), "created": []}))
        return 2
    marker = target / marker_name
    receipt: dict[str, object] = {
        "managed_by": "research-os",
        "receipt_schema": 2,
        "content_adapter": "flat-markdown-links-v1",
        "harness": args.harness,
        "catalog_version": catalog["version"],
        "source_commit": git_value("rev-parse", "HEAD", fallback="uncommitted"),
        "source_dirty": bool(git_value("status", "--porcelain", fallback="unknown")),
        "target": str(target),
        "mode": args.mode,
        "planned": [],
        "created": [],
        "unchanged": [],
        "conflicts": [],
        "skills": {},
        "source_skills": {},
    }
    if args.profile != "core":
        # Import lazily because the verifier also uses the shared hash/adapter helpers.
        from verify_install import verify_install

        receipt["profile"] = args.profile
        receipt["application"] = application
        prerequisite_errors = verify_install(target, args.harness)
        if prerequisite_errors:
            receipt["failure"] = (
                f"profile {args.profile!r} requires a verified core installation "
                f"for {args.harness!r} at {target}"
            )
            receipt["prerequisite_errors"] = prerequisite_errors
            print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
            return 2

    pending: list[tuple[Path, Path, str, str]] = []
    roots = ([skills_root / "orchestrators" / ("research-" + args.profile)] if external
             else packaged_roots())
    source_errors = []
    for skill in catalog['skills']:
        source_errors.extend(dependency_errors(skills_root / skill['bucket'] / skill['name'], roots))
    if source_errors:
        receipt['failure'] = 'source dependency validation failed'
        receipt['dependency_errors'] = source_errors
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
        return 2
    for skill in catalog["skills"]:
        source = skills_root / skill["bucket"] / skill["name"]
        destination = target / skill["name"]
        source_hash = tree_hash(source)
        installed_hash = expected_tree_hash(
            source, skill["invocation"], args.harness, args.mode
        )
        receipt["source_skills"][skill["name"]] = source_hash
        receipt["skills"][skill["name"]] = installed_hash
        if destination.is_symlink():
            if destination.resolve() == source.resolve() and args.mode == "symlink":
                receipt["unchanged"].append(str(destination))
            else:
                receipt["conflicts"].append(str(destination))
            continue
        if destination.exists():
            if (
                args.mode == "copy"
                and destination.is_dir()
                and tree_hash(destination) == installed_hash
            ):
                receipt["unchanged"].append(str(destination))
            else:
                receipt["conflicts"].append(str(destination))
            continue
        pending.append(
            (source, destination, skill["invocation"], installed_hash)
        )
        receipt["planned"].append(str(destination))

    existing_marker = read_managed_marker(marker) if marker.exists() else None
    if marker.exists() and existing_marker is None:
        receipt["conflicts"].append(str(marker))
    elif existing_marker is not None:
        existing_harness = existing_marker.get("harness", "codex")
        if (
            existing_harness != args.harness
            or existing_marker.get("profile", "core") != args.profile
        ):
            receipt["conflicts"].append(str(marker))

    if receipt["conflicts"]:
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
        return 2

    if args.dry_run:
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    marker_is_current = (
        existing_marker is not None
        and existing_marker.get("catalog_version") == receipt["catalog_version"]
        and existing_marker.get("source_commit") == receipt["source_commit"]
        and existing_marker.get("harness", "codex") == args.harness
        and existing_marker.get("profile", "core") == args.profile
        and existing_marker.get("skills") == receipt["skills"]
        and existing_marker.get("application") == application
    )
    if not pending and marker_is_current:
        receipt["marker"] = "preserved"
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".research-os-stage-", dir=target.parent))
    staged: list[tuple[Path, Path]] = []
    promoted: list[tuple[Path, Path]] = []
    try:
        for source, destination, invocation, installed_hash in pending:
            staged_path = stage / source.name
            if args.mode == "copy":
                materialize_skill(source, staged_path, invocation, args.harness)
                if tree_hash(staged_path) != installed_hash:
                    raise RuntimeError(f"staged tree hash mismatch: {source.name}")
            else:
                staged_path.symlink_to(source, target_is_directory=True)
                if staged_path.resolve() != source.resolve():
                    raise RuntimeError(f"staged symlink mismatch: {source.name}")
            staged.append((staged_path, destination))

        # Cross-skill links resolve across the entire staged view, including
        # a previously verified core when an optional profile is added.
        for staged_path, _destination in staged:
            allowed = [stage, target] + (roots if args.mode == 'symlink' else [])
            errors = dependency_errors(staged_path, allowed, fallback=(stage, target))
            if errors:
                raise RuntimeError('staged dependency validation failed: ' + '; '.join(errors))

        target.mkdir(parents=True, exist_ok=True)
        for staged_path, destination in staged:
            os.replace(staged_path, destination)
            promoted.append((destination, staged_path))
            receipt["created"].append(str(destination))

        for source, destination, _invocation, installed_hash in pending:
            if not destination.is_dir() or tree_hash(destination) != installed_hash:
                raise RuntimeError(f"installed tree hash mismatch: {source.name}")

        final_marker = {
            **receipt,
            "installed_at": datetime.now(UTC).isoformat(),
            "planned": [],
        }
        marker_temp = target / f".{marker_name}.{os.getpid()}.tmp"
        marker_temp.write_text(
            json.dumps(final_marker, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n",
            encoding="utf-8",
        )
        os.replace(marker_temp, marker)
        receipt["marker"] = str(marker)
    except Exception as exc:
        rollback_errors: list[str] = []
        for destination, staged_path in reversed(promoted):
            try:
                os.replace(destination, staged_path)
            except OSError as rollback_error:
                rollback_errors.append(f"{destination}: {rollback_error}")
        receipt["created"] = []
        receipt["failure"] = str(exc)
        receipt["rollback_errors"] = rollback_errors
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
        return 3
    finally:
        shutil.rmtree(stage, ignore_errors=True)

    print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
