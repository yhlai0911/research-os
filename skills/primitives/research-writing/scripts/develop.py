"""Return weak units for another round before filing. Academic judgment stays external."""
import json
from pathlib import Path
import hashlib


def check(ok, message):
    if not ok:
        raise ValueError("RETURN: "+message)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def revise(body, patch):
    fields = ("weakness", "source", "anchor", "test", "old", "new", "remaining", "decision")
    check(all(isinstance(patch.get(k),str) and patch[k].strip() for k in fields),
          "state weakness, source, test, old, new, remaining and decision")
    check(len({patch[k].strip() for k in fields}) == len(fields), "separate reasons from evidence")
    src = Path(patch["source"])
    check(src.name == patch["source"] and src.suffix in (".txt",".md",".csv",".json",".py"),
          "use a local evidence filename")
    import os
    if not src.exists():
        src = Path(os.environ["RESEARCH_INPUTS"])/src
    check(src.is_file() and not src.is_symlink() and len(patch["anchor"]) >= 8 and
          patch["anchor"] in src.read_text(), "locate the exact evidence in the stated source")
    old, new = patch["old"], patch["new"]
    check(len(old) >= 8 and body.count(old)==1, "locate one exact passage of at least eight characters")
    check(new not in body and len(set(new)-set(old)) >= 4, "make a substantive change")
    check(patch["decision"] in ("again","file","bounded"), "invalid decision")
    result = body.replace(old,new)
    check(len([p for p in result.split("\n\n") if p.strip()]) >= 2, "develop evidence and interpretation")
    return result


def replay(path, receipt):
    row = json.loads(path.read_text())
    check(row["receipt"]==receipt, "unexpected delivery")
    body = row["initial"]
    result = "again"
    for patch in row["rounds"]:
        check(result=="again", "already filed")
        body = revise(body,patch)
        result = patch["decision"]
    return row, body, result


def step(path, op, text, receipt):
    if op=="write":
        check(not path.exists(), "use improve on the existing candidate")
        check(text.startswith("\\subsection{") and "\n\n" in text, "supply a complete provisional subsection")
        with path.open("x") as f:
            json.dump(dict(initial=text,receipt=receipt,rounds=[]),f,ensure_ascii=False)
        print("RETURN: challenge the strongest inference against a source or rival. Run improve.")
        return
    check(op=="improve" and path.is_file() and not path.is_symlink(), "write a provisional unit first")
    row, body, current = replay(path,receipt)
    check(current=="again", "previously filed")
    patch = json.loads(text)
    revised = revise(body,patch)
    check(revised.startswith("\\subsection{") and revised.count("\\subsection{")==1 and
          "\\section{" not in revised, "one subsection")
    row["rounds"].append(patch)
    path.write_text(json.dumps(row,ensure_ascii=False,indent=2))
    if patch["decision"]=="again":
        print("RETURN:",patch["remaining"])
        return
    return revised
