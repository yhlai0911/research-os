"""Sequential, evidence-bound subsection writing for a matched article."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import sys

book = runpy.run_path(str(Path(__file__).with_name("chapters.py")))
ORDER, read, save, sha = (book[k] for k in ("ORDER", "read", "save", "sha"))
delivery = runpy.run_path(str(Path(__file__).with_name("delivery.py")))
develop = runpy.run_path(str(Path(__file__).with_name("develop.py")))


def need(ok, why):
    if not ok:
        raise ValueError(why)


def inventory(root):
    root = Path(root)
    paths = sorted(root.rglob("*"))
    need(root.is_dir() and not root.is_symlink() and not any(p.is_symlink() for p in paths),
         "use a real, read-only input directory")
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths if p.is_file()}


def lock():
    frozen = json.loads(read(Path(os.environ["RESEARCH_MATCHED"])))
    need(frozen and frozen == inventory(os.environ["RESEARCH_INPUTS"]), "input drift")
    return frozen


def plan():
    spec = json.loads(read(Path("plan.json")))
    need(list(spec) == list(ORDER), "plan the six chapters in order")
    seen = set()
    for chapter, units in spec.items():
        need(isinstance(units, list) and units, "identify the work for "+chapter)
        need(all(isinstance(u, str) and u.strip() for u in units)
             and len(set(units)) == len(units), "distinct questions")
        for unit in units:
            key = " ".join(unit.casefold().split())
            need(key not in seen, "duplicate question across chapters")
            seen.add(key)
    return spec


def check_review():
    report = read(Path("review.md"))
    ids = re.findall(r"(?m)^## (R[0-9]+) ", report)
    need(ids and len(set(ids)) == len(ids), "assign unique referee issue IDs")
    reply = read(Path("response.md"))
    manuscript = read(Path("main.tex"))
    for issue in ids:
        m = re.search(r"(?m)^## "+issue+r" (open|repaired|defended)\s*$", reply)
        need(m, "missing decision for "+issue)
        body = reply[m.end():].split("\n## ")[0]
        quote = re.search(r"(?m)^> (.+)$", body)
        need(quote and len(quote[1]) >= 12 and quote[1] in manuscript and
             re.search(r"(?m)^Test: \S.+", body), "locate repair and test "+issue)
    return ids


def run(folder, op, *, nested=False):
    folder = Path(folder)
    need(folder.name in ("draft-book", "revision-book") and not folder.is_symlink(), "book")
    base = Path("draft-book") if folder.name == "revision-book" else None
    if base:
        run(base, "verify", nested=True)
    frozen = lock()
    spec = plan()
    folder.mkdir(exist_ok=True)
    strict = bool(os.environ.get("RESEARCH_RECEIPTS"))
    need(strict or not (Path(".trial")/"brokered").exists(), "restore external delivery controls")
    files = ["question.md", "design.md", "sources.json", "analysis.md", "plan.json",
             "benchmark.md", "run.py", "results.csv"]
    if base:
        files += ["review.md", "draft.tex"]
    anchors = {f: sha(read(Path(f))) for f in files}
    past = []
    for chapter, questions in spec.items():
        pieces = []
        for i, q in enumerate(questions, 1):
            key = chapter+"-"+str(i)
            ticket, src, seal = (folder/(key+s) for s in (".ticket", ".part", ".seal"))
            prev = read(base/src.name) if base else ""
            context = dict(key=key, question=q, prior=sha("\n\n".join(past)),
                           inputs=frozen, anchors=anchors, previous=sha(prev))
            if not ticket.exists():
                need(op == "open" and not src.exists() and not seal.exists(), "open "+key)
                save(ticket, context)
            need(json.loads(read(ticket)) == context, "stale "+key)
            expected = delivery["prefix"](key, q, past, prev, read(Path("review.md")) if base else "")
            cycles = folder/(key+".cycles")
            if strict and (seal.exists() or op!="open"):
                proof = delivery["require"](expected)
            if not seal.exists():
                if op == "open":
                    print(expected,end="")
                    return
                need(op == "write" or (strict and op=="improve"), "unwritten "+key)
                body = sys.stdin.read().strip()
                if strict:
                    body = develop["step"](cycles,op,body,proof)
                    if body is None:
                        return
                need(body.startswith("\\subsection{") and body.count("\\subsection{") == 1
                     and "\\section{" not in body and "\n\n" in body and body not in past,
                     "one developed subsection, with separate paragraphs")
                need(not src.exists() and not src.is_symlink(), "preserve earlier version")
                with src.open("x", encoding="utf8") as f:
                    f.write(body)
                save(seal, [sha(read(ticket)), sha(body)])
                print("filed", key)
                return
            body = read(src)
            if strict:
                _, rebuilt, state = develop["replay"](cycles,proof)
                need(state!="again" and rebuilt==body, "unfinished or altered unit")
            need(json.loads(read(seal)) == [sha(read(ticket)), sha(body)], "changed "+key)
            pieces.append(body)
            past.append(body)
        source = folder/(chapter+".tex")
        if not source.exists() or not (folder/(chapter+".done")).exists():
            need(op == "open", "complete chapter "+chapter)
            print("CHAPTER", chapter, "use chapters.py open then join .part files with two newlines")
            return
        text = read(source)
        need(text.partition("\n")[2].strip() == "\n\n".join(pieces), "changed assembly "+chapter)
        past[-len(pieces):] = [text]
    book["run"](folder, "verify", base)
    if base and op == "verify":
        check_review()
    if not nested:
        print("verified structural links only", folder)


if __name__ == "__main__":
    run(*sys.argv[1:])
