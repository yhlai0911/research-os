"""Resolve a private authoring draft by purpose, within one project only."""
import argparse
import json
from pathlib import Path
import unicodedata
import re


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def recall(project, text, continuation=False):
    home = project / ".research-creator"
    choices = []
    if home.is_symlink():
        raise ValueError("refuse linked private library")
    for folder in sorted(home.glob("*")):
        file = folder / "settings.json"
        if folder.is_symlink() or file.is_symlink() or not file.is_file():
            continue
        data = json.loads(file.read_text("utf8"))
        revisions = sorted(folder.glob("revision-*.json"))
        if revisions and not revisions[-1].is_symlink():
            data = json.loads(revisions[-1].read_text("utf8"))["settings"]
        hits = []
        for cue in data["cues"]:
            term = norm(cue).strip()
            if not term:
                continue
            pattern = re.escape(term)
            if term.isascii():
                pattern = r"(?<![a-z0-9])" + pattern + r"(?![a-z0-9])"
            if re.search(pattern, norm(text)):
                hits.append(cue)
        choices.append(dict(title=data["title"], purpose=data["include"][0],
                            version=data["version"], matches=hits, folder=folder.name))
    matches = [c for c in choices if c["matches"]]
    action = "new" if not choices else "draft" if len(matches) == 1 else "ask"
    return dict(action=action, options=matches or choices, apply=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("text")
    parser.add_argument("--continue", dest="resume", action="store_true")
    args = parser.parse_args()
    print(json.dumps(recall(args.project, args.text, args.resume), ensure_ascii=False))
