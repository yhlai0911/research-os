#!/usr/bin/env python3
"""Compare Markdown or literal LaTeX sources without executing TeX commands."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path


HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
CLAIM_ID = re.compile(r"\b(?:claim|clm)[-_:/.][A-Za-z0-9_.:/-]+\b", re.I)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--include", action="append", default=[], metavar="RELATIVE_FILE",
                        help="Compare a local TeX/table/bibliography input under each document root")
    return parser.parse_args()


def section_map(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {"<preamble>#1": []}
    counts: Counter[str] = Counter()
    current = "<preamble>#1"
    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            label = f"{match.group(1)} {match.group(2).strip()}"
            counts[label] += 1
            current = f"{label}#{counts[label]}"
            sections[current] = [line]
        else:
            sections[current].append(line)
    return {key: "\n".join(value).strip() for key, value in sections.items()}


def table_map(text: str) -> dict[str, str]:
    tables: dict[str, str] = {}
    current_section = "<preamble>#1"
    section_counts: Counter[str] = Counter()
    table_counts: Counter[str] = Counter()
    block: list[str] = []

    def flush() -> None:
        nonlocal block
        if block:
            table_counts[current_section] += 1
            key = f"{current_section}/table-{table_counts[current_section]}"
            tables[key] = "\n".join(block)
            block = []

    for line in text.splitlines() + [""]:
        match = HEADING.match(line)
        if match:
            flush()
            label = f"{match.group(1)} {match.group(2).strip()}"
            section_counts[label] += 1
            current_section = f"{label}#{section_counts[label]}"
        if line.lstrip().startswith("|"):
            block.append(line.rstrip())
        else:
            flush()
    return tables


def changed_keys(base: dict[str, str], target: dict[str, str]) -> list[str]:
    return sorted(
        key
        for key in set(base) | set(target)
        if base.get(key) != target.get(key)
    )


TEX_TOKEN = re.compile(
    r"\\(?P<heading>part|chapter|section|subsection|subsubsection|paragraph)\*?\s*(?:\[[^\]]*\])?\s*\{"
    r"|\\begin\{(?P<env>table\*?|tabular\*?|tabularx|longtable|equation\*?|align\*?|gather\*?|multline\*?)\}"
    r"|(?P<display>(?<!\\)\\\[|\$\$)"
    r"|\\(?P<cite>[a-zA-Z]*cite[a-zA-Z]*)\*?\s*(?:\[[^\]]*\]\s*)*\{"
)


def brace_end(text, start):
    depth = 1
    for match in re.finditer(r"\\.|[{}]", text[start:]):
        if match[0] == "{":
            depth += 1
        elif match[0] == "}":
            depth -= 1
            if not depth:
                return start + match.start()
    raise ValueError("unclosed LaTeX argument")


def tex_map(text):
    # Comments are still visible in unified_diff and may contain claim IDs.
    text = re.sub(r"(?<!\\)%[^\n]*", "", text)
    text = re.sub(r"\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}", "", text, flags=re.S)
    parts = {key: {} for key in ("sections", "tables", "equations", "citations")}
    counts = Counter()
    section = "<preamble>#1"
    cursor = start = 0
    while match := TEX_TOKEN.search(text, cursor):
        cursor = match.end()
        if match["heading"]:
            parts["sections"][section] = text[start:match.start()].strip()
            end = brace_end(text, cursor)
            title = match["heading"] + " " + text[cursor:end].strip()
            counts[title] += 1
            section = f"{title}#{counts[title]}"
            start, cursor = match.start(), end + 1
        elif match["cite"]:
            end = brace_end(text, cursor)
            for key in text[cursor:end].split(","):
                parts["citations"].setdefault(key.strip(), []).append(
                    (section, text[match.start():end + 1])
                )
            cursor = end + 1
        else:
            env = match["env"]
            stop = (r"\end{" + env + "}") if env else (r"\]" if match["display"] == r"\[" else "$$")
            end = text.find(stop, cursor)
            if end < 0:
                raise ValueError(f"missing {stop}")
            kind = "tables" if env and env.startswith(("tab", "longtable")) else "equations"
            tag = (section, kind)
            counts[tag] += 1
            parts[kind][f"{section}/{kind}-{counts[tag]}"] = text[match.start():end + len(stop)]
            # Keep scanning for citations and tabular environments inside floats.
            if not env:
                cursor = end + len(stop)
    parts["sections"][section] = text[start:].strip()
    return parts


def included(path, name):
    root = path.resolve().parent
    part = (root / name).resolve()
    if (Path(name).is_absolute() or not part.is_relative_to(root)
            or part.suffix.lower() not in {".tex", ".bib", ".csv", ".bst"}):
        raise ValueError(f"invalid relative input: {name}")
    return part.read_bytes() if part.exists() else None


def build_packet(base_path: Path, target_path: Path, includes=()) -> dict[str, object]:
    base_bytes = base_path.read_bytes()
    target_bytes = target_path.read_bytes()
    base_hash = digest(base_bytes)
    target_hash = digest(target_bytes)
    base_text = base_bytes.decode("utf-8")
    target_text = target_bytes.decode("utf-8")
    diff_lines = list(
        difflib.unified_diff(
            base_text.splitlines(),
            target_text.splitlines(),
            fromfile=base_path.name,
            tofile=target_path.name,
            lineterm="",
        )
    )
    changed_text = "\n".join(
        line[1:]
        for line in diff_lines
        if (line.startswith("+") or line.startswith("-"))
        and not line.startswith("+++")
        and not line.startswith("---")
    )
    packet_id = f"delta-{base_hash[:12]}-{target_hash[:12]}"
    status = "no-op" if base_hash == target_hash else "changed"
    extra = {}
    if base_path.suffix.lower() == ".tex" or target_path.suffix.lower() == ".tex":
        old, new = tex_map(base_text), tex_map(target_text)
        extra = {"changed_" + key: changed_keys(old[key], new[key]) for key in old}
        extra["scope"] = "Literal TeX and explicit inputs only. Inspect macros, inline math and rendered pages."
    if includes:
        inputs = {}
        for name in sorted(set(includes)):
            a, b = included(base_path, name), included(target_path, name)
            if a is None and b is None:
                raise ValueError(f"missing input on both sides: {name}")
            inputs[name] = [digest(x) if x is not None else None for x in (a, b)]
            if a != b:
                status = "changed"
                before, after = [(x or b"").decode("utf-8") for x in (a, b)]
                diff = list(difflib.unified_diff(before.splitlines(), after.splitlines(),
                                                "base/" + name, "target/" + name, lineterm=""))
                diff_lines.extend(diff)
                changed_text += "\n" + "\n".join(line[1:] for line in diff[2:] if line[:1] in "+-")
                if name.endswith(".tex"):
                    left, right = tex_map(before), tex_map(after)
                    for key in left:
                        changed = changed_keys(left[key], right[key])
                        extra.setdefault("changed_" + key, []).extend(
                            f"{name}: {label}" for label in changed
                        )
                    for key in ("tables", "equations"):
                        for doc in (base_text, target_text):
                            for label, block in tex_map(doc)[key].items():
                                refs = re.findall(r"\\(?:rawinput|input|include)\s*\{([^}]+)\}", block)
                                if name in refs or name[:-4] in refs:
                                    item = f"{label} input: {name}"
                                    if item not in extra["changed_" + key]:
                                        extra["changed_" + key].append(item)
        extra["inputs"] = inputs
        extra["changed_inputs"] = [key for key, (a, b) in inputs.items() if a != b]
        packet_id += "-" + digest(json.dumps(inputs, sort_keys=True).encode())[:12]
    return {
        "schema_version": 1,
        "packet_id": packet_id,
        "status": status,
        "base": {"path": str(base_path.resolve()), "sha256": base_hash},
        "target": {"path": str(target_path.resolve()), "sha256": target_hash},
        "changed_sections": changed_keys(
            section_map(base_text), section_map(target_text)
        ),
        "changed_claim_ids": sorted(set(CLAIM_ID.findall(changed_text))),
        "changed_tables": changed_keys(table_map(base_text), table_map(target_text)),
        "unified_diff": "\n".join(diff_lines),
        **extra,
    }


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def main() -> int:
    args = parse_args()
    if not args.base.is_file() or not args.target.is_file():
        raise SystemExit("base and target must both be readable files")
    if args.output:
        sources = {p.resolve() for p in (args.base, args.target)}
        sources.update((p.resolve().parent / name).resolve()
                       for p in (args.base, args.target) for name in args.include)
        if args.output.resolve() in sources:
            raise SystemExit("the packet cannot replace an input")
    try:
        packet = build_packet(args.base, args.target, args.include)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    rendered = json.dumps(packet, indent=2, sort_keys=True) + "\n"
    if args.output:
        atomic_write(args.output, rendered)
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
