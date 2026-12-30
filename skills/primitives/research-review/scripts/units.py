"""External review checks for subsection scope. Never infer scholarly merit."""
from pathlib import Path
import json
import sys


def inspect(book, rows):
    parts = {p.stem:p.read_text() for p in Path(book).glob("*.part") if not p.is_symlink()}
    if not parts or set(parts)!=set(rows):
        raise ValueError("reader must assess every unit")
    pending = []
    returns = {}
    bounded = []
    for name, body in parts.items():
        row = rows[name]
        if not all(isinstance(row.get(k),str) and row[k].strip() for k in ("quote","reason","test","verdict")):
            raise ValueError("missing assessment "+name)
        if len(row["quote"])<8 or row["quote"] not in body:
            raise ValueError("locate the passage in "+name)
        if row["verdict"] not in ("adequate","return","unresolved"):
            raise ValueError("unknown verdict")
        cycles = Path(book)/(name+".cycles")
        if cycles.exists():
            rounds = json.loads(cycles.read_text())["rounds"]
            if not rounds or rounds[-1]["decision"] not in ("file","bounded"):
                raise ValueError("unfinished section "+name)
            if rounds[-1]["decision"]=="bounded":
                bounded.append(name)
                scope = row.get("scope")
                if scope not in ("repairable","unavailable","outside-question"):
                    raise ValueError("assess the residual objection in "+name)
                if scope=="repairable" and row["verdict"]!="return":
                    raise ValueError("return the feasible repair in "+name)
            if row["verdict"]=="return":
                if not isinstance(row.get("issue"),str) or not row["issue"].strip():
                    raise ValueError("link to a review issue in "+name)
                returns[name] = dict(issue=row["issue"],test=row["test"],
                                     remaining=rounds[-1]["remaining"])
        if row["verdict"]!="adequate":
            pending.append(name)
    return dict(count=len(parts),pending=pending,bounded=bounded,
                returns=returns,advisory=True)


if __name__=="__main__":
    print(json.dumps(inspect(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))))
