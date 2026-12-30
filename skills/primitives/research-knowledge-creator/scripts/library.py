"""Versioned private intake and local review cards. No network or install actions."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import zipfile

HERE = Path(__file__).parent
compare = runpy.run_path(str(HERE / "compare_examples.py"))["compare"]
recall = runpy.run_path(str(HERE / "recall.py"))["recall"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def directory(root, name):
    if not re.fullmatch("[a-z][a-z0-9-]*", name):
        raise ValueError("invalid library entry")
    base = root / ".research-creator"
    if base.is_symlink() or (base / name).is_symlink():
        raise ValueError("linked entry")
    return base / name


def history(root, name):
    folder = directory(root, name)
    versions = sorted(folder.glob("revision-*.json"))
    previous = None
    last = {}
    for i, path in enumerate(versions, 1):
        if path.is_symlink() or path.name != f"revision-{i:06}.json":
            raise ValueError("invalid sequence")
        raw = path.read_bytes()
        doc = json.loads(raw)
        if doc["parent"] != previous or doc["settings"]["id"] != name:
            raise ValueError("broken ancestry")
        previous, last = digest(raw), doc["map"]
    return dict(count=len(versions), head=previous, documents=len(last.get("documents", {}))), last


def intake(root, settings, papers):
    name = settings["id"]
    folder = directory(root, name)
    info, last = history(root, name)
    index = folder / "settings.json"
    if index.is_symlink():
        raise ValueError("linked settings")
    if index.exists():
        prior = json.loads(index.read_text())
        if any(prior[k] != settings[k] for k in ("id", "title", "cues", "include")):
            raise ValueError("resolve changed scope before appending")
    result = compare(papers, last)
    if any(row["status"] != "extracted" for row in result["documents"].values()):
        raise ValueError("resolve failed extraction first")
    if result["batch"]["added"]:
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        if not index.exists():
            save(index, settings)
        path = folder / f"revision-{info['count']+1:06}.json"
        save(path, dict(parent=info["head"], settings=settings, map=result))
    return dict(**history(root, name)[0], batch=result["batch"], approved=False)


def card(bundle, archive, review):
    report = json.loads(review.read_text())
    checksum = digest(archive.read_bytes())
    if report["sha256"] != checksum or report["author"] == report["reviewer"]:
        raise ValueError("require separate review of this archive")
    for key in ("author", "reviewer", "terms", "purpose", "limits", "source",
                "positive", "near_miss", "missing", "retest"):
        if not isinstance(report[key], str) or not report[key].strip():
            raise ValueError(key)
    if report["rights"] != "share" or report["decision"] != "pass":
        raise ValueError("not cleared for exchange")
    paths = list(bundle.rglob("*"))
    if bundle.is_symlink() or any(p.is_symlink() for p in paths):
        raise ValueError("linked bundle")
    files = {p.relative_to(bundle).as_posix(): p for p in paths if p.is_file()}
    with zipfile.ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(files) or any(
                p.suffix not in {".md", ".json", ".yaml", ".txt"} or
                z.read(k) != p.read_bytes() for k, p in files.items()):
            raise ValueError("require exact reviewed text bundle")
    spec = json.loads(files["catalog.yaml"].read_text())
    skill = files.get("skills/orchestrators/research-" + spec["profile"] + "/SKILL.md")
    if not skill or report["terms"] not in skill.read_text(encoding="utf8").splitlines():
        raise ValueError("review must reproduce the package license line")
    return dict(profile=spec["profile"], version=spec["version"], review=report,
                publication_authorized=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest="op")
    for op, fields in {"intake": "root settings papers", "check": "root id",
                       "card": "bundle archive review"}.items():
        cmd = sub.add_parser(op)
        for field in fields.split():
            cmd.add_argument(field, type=str if field == "id" else Path,
                             **({"nargs": "+"} if field == "papers" else {}))
    a = parser.parse_args()
    if a.op == "check":
        out = history(a.root, a.id)[0]
    elif a.op == "card":
        out = card(a.bundle, a.archive, a.review)
    else:
        out = intake(a.root, json.loads(a.settings.read_text()), a.papers)
    print(json.dumps(out, ensure_ascii=False))
