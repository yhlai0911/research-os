"""Cumulative manuscript passes. Each section binds the entire accepted prefix."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ORDER = ("introduction", "literature", "method", "findings", "discussion", "conclusion")
GUIDE = (
    "Explain the puzzle, stakes, scope, rival answers and what would change.",
    "Reconstruct the closest designs, compare assumptions and results, derive the unresolved question.",
    "Derive operations from that question. Define inputs, assumptions, failure tests and the rival design.",
    "Report complete estimates or observations, uncertainty, negative evidence and reconciliation to original outputs.",
    "Compare the rival with the literature, explain failures and bound the interpretation.",
    "Answer the opening question with supporting results, surviving uncertainty and feasible next evidence.")


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def read(p):
    if p.is_symlink() or not p.is_file():
        raise ValueError("missing regular file: " + str(p))
    return p.read_text(encoding="utf8")


def save(p, data):
    with p.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def validate(section, body, note, prefix):
    if not body.strip() or len(re.findall(r"(?m)^\s*\\section\*?\{", body)) != 1:
        raise ValueError("write exactly one standalone TeX section")
    if re.search(r"\\(?:input|include|end\{document\}|begin\{document\})", body):
        raise ValueError("keep complete section text inline")
    for field in ("claim", "challenge", "answer", "check"):
        if not isinstance(note.get(field), str) or not note[field].strip():
            raise ValueError(section + ": explain " + field)
    for field in ("claim","answer"):
        if len(note[field]) < 12 or note[field] not in body:
            raise ValueError("locate an exact substantive " + field)
    if body.index(note["claim"]) >= body.index(note["answer"]) or note["claim"] in note["answer"]:
        raise ValueError("develop the argument after the claim")
    links = note.get("links")
    if not isinstance(links, dict) or set(links) != set(prefix):
        raise ValueError("reconcile every earlier section")
    for name, text in prefix.items():
        link = links[name]
        if not isinstance(link, list) or len(link) != 2 or not all(isinstance(x,str) and x.strip() for x in link):
            raise ValueError("each link needs an earlier quote and consequence")
        if len(link[0]) < 10 or link[0] not in text or link[0] == link[1]:
            raise ValueError("untraceable dependency: " + name)


def run(folder, action, base=None, target=None):
    folder.mkdir(exist_ok=True)
    if folder.is_symlink():
        raise ValueError("use a private local directory")
    previous = {}
    if base:
        run(base, "verify")
        previous = {s:read(base/(s+".tex")) for s in ORDER}
    prefix = {}
    for i,s in enumerate(ORDER):
        source = folder/(s+".tex")
        review = folder/(s+".json")
        ticket = folder/(s+".open")
        closed = folder/(s+".done")
        context = dict(section=s, task=GUIDE[i], prior=prefix,
                       original=previous.get(s), review=read(Path("review.md")) if base else None)
        if closed.exists():
            if json.loads(read(ticket)) != context:
                raise ValueError("prior content changed before " + s)
            text = read(source)
            note = json.loads(read(review))
            validate(s,text,note,prefix)
            if json.loads(read(closed)) != [sha(read(x)) for x in (ticket,source,review)]:
                raise ValueError("stale section " + s + ": preserve it and start a new pass")
            prefix[s] = text
            continue
        if action == "open":
            if not ticket.exists():
                if source.exists() or review.exists():
                    raise ValueError("open the entire prior context before writing " + s)
                save(ticket,context)
            if json.loads(read(ticket)) != context:
                raise ValueError("stale context")
            print(s,GUIDE[i], *prefix.values(), context["original"] or "", context["review"] or "", sep="\n\n")
            return
        if action != "finish" or json.loads(read(ticket)) != context:
            raise ValueError("open or repair " + s)
        text = read(source)
        note = json.loads(read(review))
        validate(s,text,note,prefix)
        if base and (not isinstance(note.get("response"),str) or not note["response"].strip()):
            raise ValueError("explain the revision or defend retention")
        if base and text == previous[s] and any(previous[k]!=v for k,v in prefix.items()) and not note.get("retested"):
            raise ValueError("retest retained text after an upstream revision")
        save(closed,[sha(read(x)) for x in (ticket,source,review)])
        print("recorded",s,sha(text))
        return
    body = "\n\n".join(prefix.values())
    if target:
        text = read(target)
        if body not in text or len(re.findall(r"(?m)^\s*\\section\{",text)) != len(ORDER):
            raise ValueError("assembled manuscript differs from the reviewed sections")
    if action == "assemble":
        print(body)
    return body


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("action", choices=("open","finish","assemble","verify"))
    p.add_argument("--base", type=Path)
    p.add_argument("--target", type=Path)
    args = p.parse_args()
    run(**vars(args))
