"""Plan and locate manuscript development. This is a coverage check, never a grade."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy

TASKS = {
    "question": ("contribution-design", "從具體爭議導出研究問題，指出答案會改變哪個判斷。"),
    "literature": ("literature-landscape", "比較最接近研究的原文、相反證據及推論差異，說明缺口。"),
    "framework": ("theory-builder", "展開兩個競爭解釋，指出能區分它們的觀察或解讀。"),
    "design": ("methodology-designer", "從材料選取到推論走一遍，說明替代方法與失效條件。"),
    "evidence": ("research-writing", "追查主表或原典，解釋主要發現、反例及不確定性。"),
    "counterargument": ("research-writing", "把最強反對意見和實際檢查對讀，說明仍無法排除什麼。"),
    "implications": ("research-writing", "回到最初的爭議，交代適用範圍、貢獻與會改變答案的情況。"),
    "application": ("research-writing", "把結果帶回專題情境，說明可行性以及不能據此採取的行動。"),
    "debate": ("literature-landscape", "追溯主要學術爭論的源流、分歧和在地證據，連回本研究。"),
    "procedure": ("methodology-designer", "逐步示範一個材料如何進入結論，交代排除和失敗案例。"),
    "synthesis": ("research-writing", "說明各章彼此依賴之處，處理章與章之間的矛盾。"),
    "originality": ("contribution-design", "對照最強既有解釋，逐項論證原創貢獻及其成立條件。"),
    "audience": ("journal-fit", "對照同類刊文，說明此結果改變了領域讀者的哪個判斷及其限制。"),
}
CORE = tuple(TASKS)[:7]
DEGREE = ("debate", "procedure", "synthesis")
EXTRA = {"article": (), "undecided": (), "capstone": ("application",),
         "journal": DEGREE + ("originality", "audience"),
         "master": DEGREE, "doctoral": DEGREE + ("originality",)}
FUNCTIONS = set(CORE)


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def filled(value):
    return isinstance(value, str) and bool(value.strip()) and not value.strip().startswith("<")


def plan(goal):
    template = Path(__file__).resolve().parents[1] / "assets/depth.json"
    base = json.loads(template.read_text(encoding="utf-8"))
    base["goal"] = goal
    base["genre"] = "thesis" if goal in ("master", "doctoral") else "article"
    form = base.pop("section_template")
    base["sections"] = {k: dict(form, owner=TASKS[k][0], next=TASKS[k][1])
                        for k in CORE + EXTRA[goal]}
    if goal == "journal":
        base["journal"] = {"author": "<writer ID>", "comparison": "<inventory path>",
                           "comparison_sha256": "<inventory SHA-256>", "rounds": []}
    return base


def lines(path, main, headings=False):
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".txt", ".md"):
        # Allow an exported body or Markdown manuscript. Exclude headings, code,
        # comments and back matter. Do not interpret TeX commands in plain text.
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        text = re.split(r"(?im)^#{1,6}\s+(?:references|bibliography|appendix|參考文獻|附錄)\b", text)[0]
        fenced = False
        prose = []
        for line in text.splitlines():
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                line = ""
            skip = line.lstrip().startswith("|") or (not headings and line.lstrip().startswith("#"))
            prose.append("" if fenced or skip else line)
        return prose
    text = re.sub(r"(?<!\\)%[^\n]*", "", text)
    if path == main:
        pre, sep, body = text.partition(r"\begin{document}")
        if not sep or r"\end{document}" not in body:
            raise ValueError("expected a TeX document")
        text = "\n" * pre.count("\n") + body.partition(r"\end{document}")[0]
    text = re.split(r"\\(?:appendix\b|bibliography\b|begin\{thebibliography\})", text)[0]
    return text.splitlines()


def body_files(main, headings=False):
    """Follow only literal local input/include directives. Never execute TeX."""
    root = main.parent
    bodies = {}
    pending = [main]
    while pending:
        source = pending.pop()
        if source in bodies:
            continue
        bodies[source] = lines(source, main, headings=headings)
        if source.suffix.lower() != ".tex":
            continue
        for line in bodies[source]:
            for name in re.findall(r"\\(?:input|include)\s*\{([^{}\\]+)\}", line):
                p = (root / (name if name.endswith(".tex") else name + ".tex")).resolve()
                if p.is_relative_to(root) and p.suffix == ".tex" and p.is_file():
                    pending.append(p)
    return bodies


def passages(lines):
    # Match verbatim prose on a single line. Paragraph breaks delimit development.
    skip = None
    paragraph = 0
    for i, line in enumerate(lines, 1):
        if skip:
            if r"\end{" + skip + "}" in line:
                skip = None
            continue
        env = re.match(r"\s*\\begin\{(abstract|figure\*?|table\*?|tabular\*?|verbatim|comment)\}", line)
        if env:
            if r"\end{" + env[1] + "}" not in line:
                skip = env[1]
            continue
        if not line.strip() or re.match(
            r"\s*\\(?:(?:sub)*section|chapter|part|paragraph|par|caption|title|author|label|maketitle)\b", line
        ):
            paragraph += 1
            continue
        clean = re.sub(r"\\(?:\w*cite\w*|label|(?:eq|page)?ref|input|include|footnote|url)"
                       r"(?:\[[^\]]*\])*\{[^{}]*\}", "", line)
        yield i, paragraph, clean


def check(main, ledger, goal=None, author=None):
    row = json.loads(ledger.read_text(encoding="utf-8"), object_pairs_hook=unique)
    main = main.resolve()
    if digest(main) != row["target_sha256"]:
        raise ValueError("stale main source")
    if row["genre"] not in ("article", "thesis"):
        raise ValueError("expected article or thesis")
    goal = goal or row.get("goal") or "undecided"
    expected = plan(goal)
    sections = row["sections"]
    if not isinstance(sections, dict) or set(sections) - TASKS.keys():
        raise ValueError("invalid section inventory")
    bodies = body_files(main)
    gaps, located, seen = {}, {}, set()
    if row.get("goal") != goal or row["genre"] != expected["genre"] or not filled(row.get("goal_source")):
        gaps["goal"] = ["確認交稿用途及原始決定，沿用有效研究。"]
    for key in expected["sections"]:
        item = sections.get(key, {})
        state = item.get("status", "partial")
        if state not in ("complete", "partial", "blocked"):
            raise ValueError("invalid state")
        reasons = []
        if state != "complete":
            reasons.append(state)
        for name in ("chapter", "evidence", "assessment", "objection", "response"):
            if not filled(item.get(name)):
                reasons.append(name)
        source = (main.parent / item.get("file", main.name)).resolve()
        if source not in bodies:
            raise ValueError(f"{key} needs a linked local TeX body file")
        if source != main and item.get("sha256") != digest(source):
            raise ValueError("unbound or stale included file")
        hits = {}
        for role in ("anchor", "development"):
            fragment = item.get(role)
            if not filled(fragment):
                reasons.append(role)
                continue
            fragment = fragment.strip()
            signature = re.sub(r"\s+", "", fragment).casefold()
            matches = [(i, para) for i, para, line in passages(bodies[source])
                       for _ in range(line.count(fragment))]
            if (len(matches) != 1 or signature in seen or
                    not re.search(r"[^\W\d_]", re.sub(r"\\\w+", "", fragment))):
                reasons.append(role)
                continue
            seen.add(signature)
            hits[role] = matches[0]
        if len(hits) == 2 and hits["anchor"][1] == hits["development"][1]:
            reasons.append("same_paragraph")
        if reasons:
            gaps[key] = reasons
        else:
            located[key] = {"file": str(source.relative_to(main.parent)), "line": hits["anchor"][0],
                            "development_line": hits["development"][0], "sha256": digest(source)}
    extra = {}
    if goal == "journal":
        if not isinstance(row.get("journal"), dict) or not row["journal"].get("rounds"):
            gaps["journal"] = ["missing independent chapter readings and outlet comparison"]
        else:
            reader = runpy.run_path(str(Path(__file__).with_name("journal_cycle.py")))
            extra = reader["audit"](main, row, located, author)
            for chapter in extra["journal"]["unresolved"]:
                gaps[f"chapter:{chapter}"] = ["resolve reader's open evidence challenge"]
    repairs = []
    for key, reasons in gaps.items():
        owner, task = TASKS.get(key, ("research-assistant", reasons[0]))
        item = sections.get(key, {})
        repairs.append(dict(function=key, gaps=reasons, owner=item.get("owner") or owner,
                            action=item.get("next") or task))
    return {"target_sha256": digest(main), "ledger_sha256": digest(ledger),
            "goal": goal, "locations": located, "open": list(gaps), "repairs": repairs,
            "coverage": "partial" if gaps else "mapped", "merit_verified": False, **extra}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path, nargs="?")
    parser.add_argument("ledger", type=Path, nargs="?")
    parser.add_argument("--goal", choices=EXTRA)
    parser.add_argument("--author", help="check chapter reader against the delegated writer")
    parser.add_argument("--plan", choices=EXTRA)
    args = parser.parse_args()
    if args.plan:
        if args.main or args.ledger or args.goal:
            parser.error("use --plan alone")
        print(json.dumps(plan(args.plan), ensure_ascii=False, indent=2))
        raise SystemExit(0)
    if not args.main or not args.ledger:
        parser.error("supply main and ledger")
    try:
        result = check(args.main, args.ledger, args.goal, args.author)
    except (TypeError, ValueError, KeyError, AttributeError, OSError, RuntimeError) as err:
        parser.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(3 if result["open"] else 0)
