#!/usr/bin/env python3
"""Developer tools for Research OS application API v1. Never import app code."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

if __package__:
    from . import install_skills as installer
else:
    import install_skills as installer

API = installer.app_api()


def index():
    """Regenerate bundled discovery data so the core can identify missing apps."""
    apps = {}
    for name in installer.PROFILES:
        if name == "core":
            continue
        folder = installer.ROOT / "profiles" / name
        apps[name] = validate_bundle(folder, name)
    return dict(api=1, core=installer.CATALOG["version"], core_skills=installer.CORE_NAMES,
                applications=apps)


def check_index():
    expected = index()
    if expected != API["read"](API["INDEX"]):
        raise ValueError("stale applications.json; run uv run python scripts/applications.py index --write")
    return expected


def validate_bundle(folder, bundled=None):
    """The external CLI and the installer share catalog and manifest validation."""
    if bundled:
        catalog, skills_root, _ = installer.profile_settings(bundled)
    else:
        if (folder / "catalog.yaml").is_symlink():
            raise ValueError("symlinked application catalog")
        spec = installer.load_yaml_strict(folder / "catalog.yaml")
        if not isinstance(spec, dict) or not API["name_ok"](spec.get("profile")):
            raise ValueError("missing application id")
        catalog, skills_root, _ = installer.profile_settings(spec["profile"], folder)
    result = installer.application_info(catalog, skills_root)
    skill = skills_root / "orchestrators" / ("research-" + catalog["profile"])
    errors = installer.dependency_errors(skill, installer.packaged_roots() if bundled else [skill])
    if errors:
        raise ValueError("; ".join(errors))
    return result


def pack(skill, output):
    """Package one initialized, authored skill without altering it or an existing bundle."""
    if not skill.is_dir() or skill.is_symlink() or output.resolve().is_relative_to(skill.resolve()):
        raise ValueError("specify an initialized application skill and a separate output")
    API["fingerprint"](skill)
    manifest = API["read"](skill / "references/application.json")
    if not isinstance(manifest, dict) or not API["name_ok"](manifest.get("id")):
        raise ValueError("missing application id")
    name = manifest["id"]
    if name in installer.PROFILES or "research-" + name in installer.CORE_NAMES:
        raise ValueError("external application id is reserved")
    entry = dict(name="research-" + name, bucket="orchestrators", invocation="user")
    catalog = dict(version=manifest["version"], profile=name, requires_core=manifest["requires_core"],
                   skills=[entry])
    API["inspect_app"](skill, name, catalog["version"], installer.CATALOG["version"],
                       installer.CORE_NAMES)
    output.mkdir(parents=True, exist_ok=False)
    try:
        (output / "catalog.yaml").write_text(yaml.safe_dump(catalog, sort_keys=False), encoding="utf-8")
        shutil.copytree(skill, output / "skills/orchestrators" / skill.name,
                        ignore=shutil.ignore_patterns("__pycache__"))
        return validate_bundle(output)
    except Exception:
        shutil.rmtree(output)
        raise


def portable_files(folder):
    """Include only the declared skill and its catalog, never sibling folders."""
    validate_bundle(folder)
    name = installer.load_yaml_strict(folder / "catalog.yaml")["profile"]
    skill = folder / "skills/orchestrators" / ("research-" + name)
    return ["catalog.yaml", *(p.relative_to(folder).as_posix()
                              for p in sorted(skill.rglob("*"))
                              if p.is_file() and "__pycache__" not in p.parts)]


def check_paths(entries):
    # Keep API v1 bundles to instructions and small resources, not datasets or caches.
    if len(entries) > 1024 or sum(size for _, size in entries) > 64 * 1024**2:
        raise ValueError("maximum 1024 files and 64 MiB per application")
    seen = set()
    for name, _ in entries:
        if (name.casefold() in seen or "\\" in name or ":" in name
                or any(p in ("", ".", "..") for p in name.split("/"))
                or not (name == "catalog.yaml" or name.startswith("skills/orchestrators/research-"))):
            raise ValueError(f"invalid archive path: {name}")
        seen.add(name.casefold())


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archive(folder, output):
    paths = portable_files(folder)
    if output.resolve().is_relative_to(folder.resolve()):
        raise ValueError("archive output must be outside the bundle")
    check_paths([(p, (folder / p).stat().st_size) for p in paths])
    with zipfile.ZipFile(output, "x") as zipped:
        for name in paths:
            zipped.writestr(zipfile.ZipInfo(name), (folder / name).read_bytes(),
                            compress_type=zipfile.ZIP_DEFLATED)
    return dict(archive=str(output), sha256=checksum(output))


def unpack(package, output, sha256):
    if checksum(package) != sha256.lower():
        raise ValueError("archive checksum mismatch")
    if output.exists() or output.is_symlink():
        raise ValueError("output already exists")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        folder = Path(temp)
        with zipfile.ZipFile(package) as zipped:
            entries = zipped.infolist()
            check_paths([(f.filename, f.file_size) for f in entries])
            for entry in entries:
                if stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG):
                    raise ValueError("only regular files allowed")
                path = folder / entry.filename
                path.parent.mkdir(parents=True, exist_ok=True)
                with zipped.open(entry) as source, path.open("xb") as dest:
                    shutil.copyfileobj(source, dest)
        if set(portable_files(folder)) != set(zipped.namelist()):
            raise ValueError("undeclared files in application archive")
        folder.rename(output)
    return dict(app_dir=str(output), sha256=sha256)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("index").add_argument("--write", action="store_true")
    actions.add_parser("validate").add_argument("app_dir", type=Path)
    API["register_scaffold"](actions)
    archiver = actions.add_parser("archive")
    archiver.add_argument("app_dir", type=Path)
    archiver.add_argument("output", type=Path)
    reader = actions.add_parser("unpack")
    reader.add_argument("package", type=Path)
    reader.add_argument("output", type=Path)
    reader.add_argument("--sha256", required=True)
    packer = actions.add_parser("pack")
    packer.add_argument("skill", type=Path)
    packer.add_argument("output", type=Path)
    discovery = actions.add_parser("discover")
    discovery.add_argument("request", nargs="?", default="")
    discovery.add_argument("--target", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "index":
            if args.write:
                # Rebuild only the generated inventory, never an application's own files.
                if API["INDEX"].is_symlink():
                    raise ValueError("symlinked application index")
                API["INDEX"].write_text(json.dumps(index(), ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
            result = dict(index="current", bundled=list(check_index()["applications"]))
        elif args.action == "validate":
            result = validate_bundle(args.app_dir)
        elif args.action == "pack":
            result = pack(args.skill, args.output)
        elif args.action == "scaffold":
            result = API["scaffold"](args.skill, args.kind, args.cue)
        elif args.action == "archive":
            result = archive(args.app_dir, args.output)
        elif args.action == "unpack":
            result = unpack(args.package, args.output, args.sha256)
        else:
            entries = (API["registry"](args.target)["applications"] if args.target
                       else check_index()["applications"])
            result = {name: spec for name, spec in entries.items()
                      if not args.request or API["matches"](args.request, spec["cues"])}
            if args.target:
                for name, spec in result.items():
                    folder = args.target / ("research-" + name)
                    spec["installed"] = (folder / "SKILL.md").is_file()
                    if spec["installed"]:
                        API["verified_app"](args.target, name, folder)
    except (ValueError, TypeError, KeyError, OSError, RuntimeError, zipfile.BadZipFile, yaml.YAMLError) as exc:
        print(f"APPLICATION ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
