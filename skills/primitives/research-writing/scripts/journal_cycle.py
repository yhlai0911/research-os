"""Create chapter reading requests, collect responses and replay them against a journal manuscript."""
import argparse
import json
from pathlib import Path
import re
import runpy

HERE = Path(__file__).resolve()
depth = runpy.run_path(str(HERE.with_name("check_depth.py")))
outlets = runpy.run_path(str(HERE.parents[2] / "journal-fit/scripts/compare.py"))
require = outlets["require"]
TEX = re.compile(r"\\(chapter|section)(?:\[[^]]*\])?\{([^{}]+)\}")
MARKDOWN = re.compile(r"(##?)\s+(.+?)\s*#*\s*$")


def actor(name):
    return name.strip().casefold()


class Evidence:
    """Only reference files inside this manuscript's version directory."""

    def __init__(self, root):
        self.root = root.resolve()
        self.files = {}

    def bind(self, name, expected=None):
        local = Path(name)
        if local.is_absolute() or ".." in local.parts:
            raise ValueError("use version-local relative paths")
        path = self.root / local
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"missing or linked journal evidence {name}")
        sha = depth["digest"](path)
        if self.files.get(local.as_posix(), sha) != sha:
            raise ValueError(f"journal evidence changed during check {name}")
        if expected is not None and expected != sha:
            raise ValueError(f"stale evidence {name}")
        self.files[local.as_posix()] = sha
        return path

    def record(self, name, expected=None):
        content = self.bind(name, expected).read_text("utf-8")
        return json.loads(content, object_pairs_hook=depth["unique"])

    def book(self, draft, chapters):
        source = self.bind(draft)
        bodies = depth["body_files"](source, headings=True)
        files, groups = {}, {}
        # A heading owns ordinary body passages only, never a table or the bibliography.
        for path, lines in bodies.items():
            relative = path.relative_to(self.root).as_posix()
            self.bind(relative)
            files[relative] = self.files[relative]
            headings = {}
            for i, line in enumerate(lines, 1):
                value = line.strip()
                if path.suffix.lower() == ".txt":
                    if value in chapters:
                        headings[i] = value
                    continue
                tag = TEX if path.suffix.lower() == ".tex" else MARKDOWN
                token = tag.match(value)
                if token:
                    headings[i] = token.groups()
            if path.suffix.lower() != ".txt":
                kinds = [k for k, heading in headings.values()]
                if "chapter" in kinds:
                    kind = "chapter"
                elif path.suffix.lower() == ".tex":
                    kind = "section"
                else:
                    kind = "##" if "##" in kinds and kinds.count("#") <= 1 else "#"
                headings = {i: h.strip() for i, (k, h) in headings.items() if k == kind}
            prose = {i: t for i, _, t in depth["passages"](lines)
                     if not t.lstrip().startswith("#")}
            current = None
            for n in range(1, len(lines)+1):
                if n in headings:
                    current = headings[n]
                    if current in groups:
                        raise ValueError(f"ambiguous chapter heading {current}")
                    groups[current] = []
                elif current and n in prose:
                    groups[current].append((relative, n, prose[n]))
        exact(groups, chapters)
        if not all(groups.values()):
            raise ValueError("a planned chapter contains no reviewable prose")
        return files, groups


def exact(rows, chapters):
    if not isinstance(rows, dict) or set(rows) != set(chapters):
        raise ValueError(f"expected every chapter {list(chapters)}, got {list(rows or [])}")


def locate(lines, excerpt):
    hits = [(f, n) for f, n, t in lines for _ in range(t.count(excerpt.strip()))]
    if len(hits) != 1 or not any(ch.isalpha() for ch in excerpt):
        raise ValueError(f"locate one actual chapter passage: {excerpt[:90]}")
    return list(hits[0])


def _request(store, comparison, draft, author, reviewer):
    chapters = outlets["compare"](store.record(comparison))["chapters"]
    files, text = store.book(draft, chapters)
    require({"author": author, "reviewer": reviewer}, "author", "reviewer")
    if actor(author) == actor(reviewer):
        raise ValueError("use a chapter reader separate from the writer")
    return dict(author=author, reviewer=reviewer, draft=draft, files=files,
                comparison_sha256=store.files[Path(comparison).as_posix()],
                chapters={k: dict(quote="<exact passage in this draft>",
                                  objection="<specific challenge to reasoning or evidence>",
                                  test="<what would resolve it and where to check>",
                                  decision="<revise, retain or unresolved>") for k in chapters}), text


def prepare(store, comparison, draft, author, reviewer):
    return _request(store, comparison, draft, author, reviewer)[0]


def _reading(store, comparison, review, sha=None):
    row = store.record(review, sha)
    require(row, "author", "reviewer", "draft", "comparison_sha256")
    expected, text = _request(store, comparison, row["draft"], row["author"], row["reviewer"])
    for key in ("files", "comparison_sha256"):
        if row.get(key) != expected[key]:
            raise ValueError(f"stale chapter reading {key}")
    exact(row["chapters"], expected["chapters"])
    for title, critique in row["chapters"].items():
        require(critique, "quote", "objection", "test", "decision")
        locate(text[title], critique["quote"])
        if critique["decision"] not in ("revise", "retain", "unresolved"):
            raise ValueError("decide revise, retain or unresolved")
    return row, text


def read_round(store, comparison, review, sha=None):
    return _reading(store, comparison, review, sha)[0]


def reply(store, comparison, reviews):
    rounds = []
    author = None
    for name in reviews:
        row = read_round(store, comparison, name)
        if author and author != row["author"]:
            raise ValueError("unexpected writer change")
        author = row["author"]
        responses = {key: dict(passage="<exact resulting passage>",
                               evidence="<new evidence or rechecked source and locator>",
                               scope_review="<actual vs planned reasoning and remaining limits>",
                               reply="<answer and consequence for the claim>")
                     for key in row["chapters"]}
        rounds.append(dict(review=name, sha256=store.files[Path(name).as_posix()],
                           responses=responses))
    return dict(author=author, comparison=comparison,
                comparison_sha256=store.files[Path(comparison).as_posix()], rounds=rounds)


def audit(main, ledger, located, author=None):
    store = Evidence(main.parent)
    spec = ledger["journal"]
    require(spec, "author", "comparison", "comparison_sha256")
    if author is not None and spec["author"] != author:
        raise ValueError("journal writer differs from the task owner")
    inventory = store.record(spec["comparison"], spec["comparison_sha256"])
    summary = outlets["compare"](inventory)
    chapters = summary["chapters"]
    if not isinstance(spec["rounds"], list) or not spec["rounds"]:
        raise ValueError("expected chapter review rounds")
    records, drafts, readers = [], set(), set()
    for entry in spec["rounds"]:
        require(entry, "review", "sha256")
        record, text = _reading(store, spec["comparison"], entry["review"], entry["sha256"])
        draft = Path(record["draft"]).as_posix()
        if record["author"] != spec["author"] or draft in drafts:
            raise ValueError("invalid author or repeated chapter draft")
        drafts.add(draft)
        readers.add(record["reviewer"])
        exact(entry["responses"], chapters)
        records.append((text, record, entry))
    sources, final = store.book(main.name, chapters)
    if any(main.name in row["files"] for _, row, _ in records):
        raise ValueError("preserve the reviewed draft separately from delivery")
    # A mapped function must actually be developed in its named chapter.
    pairs = {}
    for key, loc in located.items():
        title = ledger["sections"][key]["chapter"]
        lines = {n for file, n, _ in final.get(title, []) if file == loc["file"]}
        if not {loc["line"], loc["development_line"]}.issubset(lines):
            raise ValueError(f"{key}: chapter differs from the located passages")
        pair = (loc["file"], *sorted((loc["line"], loc["development_line"])))
        if pair in pairs:
            summary["warnings"].append(f"check shared argument for {pairs[pair]} and {key}")
        pairs[pair] = key
    notes, unresolved = [], []
    for i, (before, record, entry) in enumerate(records):
        after = records[i+1][0] if i+1 < len(records) else final
        for title, critique in record["chapters"].items():
            response = entry["responses"][title]
            require(response, "passage", "evidence", "scope_review", "reply")
            old = locate(before[title], critique["quote"])
            new = locate(after[title], response["passage"])
            decision = critique["decision"]
            if decision == "revise" and any(
                response["passage"].strip() in t for _, _, t in before[title]
            ):
                raise ValueError(f"{title}: locate the revised passage")
            if decision == "unresolved" and after is final:
                unresolved.append(title)
            notes.append(dict(chapter=title, round=i+1, reader=record["reviewer"],
                              before=old, after=new, decision=decision))
    counts = {}
    for title, body in final.items():
        text = "\n".join(t for _, _, t in body)
        counts[title] = dict(han=len(re.findall(r"[\u3400-\u9fff]", text)),
                             latin_words=len(re.findall(r"[A-Za-z]+", re.sub(r"\\\w+", "", text))))
    summary.update(chapter_reviews=notes, chapter_reviewers=sorted(readers),
                   body_indicators=counts, unresolved=unresolved, reviewer_identity_verified=False)
    return dict(journal=summary, dependencies={k: h for k, h in store.files.items() if k not in sources})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="operation", required=True)
    start = sub.add_parser("prepare")
    start.add_argument("comparison")
    start.add_argument("draft")
    start.add_argument("--author", required=True)
    start.add_argument("--reviewer", required=True)
    collect = sub.add_parser("reply")
    collect.add_argument("comparison")
    collect.add_argument("reviews", nargs="+")
    args = cli.parse_args()
    try:
        store = Evidence(Path.cwd())
        if args.operation == "prepare":
            result = prepare(store, args.comparison, args.draft, args.author, args.reviewer)
        else:
            result = reply(store, args.comparison, args.reviews)
    except (TypeError, KeyError, ValueError, AttributeError, RuntimeError, OSError) as err:
        cli.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
