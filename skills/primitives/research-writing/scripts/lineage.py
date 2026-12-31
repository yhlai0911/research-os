"""Locate cross-version drift and reopen findings when their basis changes."""
import hashlib
import json
from pathlib import Path
import sys


def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()


def audit(old, new, items, author, reader):
    if not author.strip() or not reader.strip() or author.casefold().strip()==reader.casefold().strip():
        raise ValueError("independent reader required")
    if not items or not old or set(old)!=set(new):
        raise ValueError("keep a nonempty comparable chapter map and issue register")
    seen=set()
    changes=[k for k in old if old[k]!=new[k]]
    results=[]
    for item in items:
        key=item["id"]
        if not key.strip() or key in seen:
            raise ValueError("unique issue IDs required")
        seen.add(key)
        owner=item["section"]
        before=item["before"]
        if not before.strip() or before not in old[owner]:
            raise ValueError("unlocated original issue " + key)
        if not item["question"].strip() or not item["test"].strip():
            raise ValueError("retain the research decision and reopening test")
        decision=item.get("decision","pending")
        if decision not in ("pending","revise","retain","withdraw"):
            raise ValueError("unsupported disposition")
        affected=set(item["depends"]) | {owner}
        if not affected <= old.keys():
            raise ValueError("unknown dependency")
        after=item.get("after","")
        basis={k:fingerprint(new[k]) for k in sorted(affected)}
        located=bool(after.strip()) and after in new[owner]
        if decision=="withdraw":
            located=located and before not in new[owner]
        if decision=="revise" and before==after:
            located=False
        status="pending"
        review=item.get("review") or {}
        if decision!="pending" and located and item.get("reason","").strip():
            status="needs-review"
            if review.get("basis")==basis and review.get("reader")==reader and review.get("result","").strip():
                if review.get("verdict") in ("confirmed","return"):
                    status=review["verdict"]
        if review and review.get("basis")!=basis:
            status="reopened"
        results.append(dict(id=key,status=status,basis=basis,disappeared=before not in new[owner],
                            affected_changes=sorted(affected.intersection(changes))))
    return dict(changed=changes,items=results,
                unresolved=[r["id"] for r in results if r["status"]!="confirmed"])


if __name__=="__main__":
    old,new,ledger=sys.argv[1:]
    def chapters(path):
        return {p.stem:p.read_text() for p in Path(path).glob("*.tex") if not p.is_symlink()}
    print(json.dumps(audit(chapters(old),chapters(new),**json.loads(Path(ledger).read_text())),
                     ensure_ascii=False,indent=2))
