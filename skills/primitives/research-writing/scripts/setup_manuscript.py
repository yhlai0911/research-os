"""Resolve field and review stage, optionally seed a new (never existing) folder."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "references/manuscripts.json"


def select(module, profile):
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    options = [key for key, spec in data.items() if spec["module"] == module and module != "*"]
    if not options and module != "*":
        raise ValueError("unmapped discipline, verify a local format")
    options.insert(0, "academic")
    key = profile or options[0]
    if key not in options:
        raise ValueError(f"profile and discipline mismatch, choose from {options}")
    return {"profile": key, "alternatives": options, **data[key], "module": module, "venue_verified": False}


def template(key, language, kind):
    if key != "academic":
        if language != "en" or kind != "paper":
            raise ValueError("use the general template or adapt the verified venue guide")
        return key
    base = "academic" if kind == "paper" else "plan"
    return base + ("-zh" if language == "zh-TW" else "")


def seed(key, destination):
    assets = ROOT / "assets"
    files = {"main.tex": (assets / (key + ".tex")).read_bytes(),
             "build.sh": (assets / "build.sh").read_bytes(),
             "refs.bib": b"% Supply verified entries before delivery.\n"}
    destination.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (destination / name).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module")
    parser.add_argument("--profile")
    parser.add_argument("--language", choices=("en", "zh-TW"), default="en")
    parser.add_argument("--kind", choices=("paper", "plan", "proposal"), default="paper")
    parser.add_argument("--create", type=Path)
    args = parser.parse_args()
    try:
        spec = select(args.module, args.profile)
        asset = template(spec["profile"], args.language, args.kind)
        spec.update(template=asset, language=args.language, kind=args.kind)
        if args.create:
            seed(asset, args.create)
        print(json.dumps(spec, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
