"""External review checks for subsection scope. Never infer scholarly merit."""
from pathlib import Path
import json
import sys


def inspect(book, rows):
    parts = {p.stem:p.read_text() for p in Path(book).glob("*.part") if not p.is_symlink()}
    if not parts or set(parts)!=set(rows):
        raise ValueError("reader must assess every unit")
    pending = []
    for name, body in parts.items():
        row = rows[name]
        if not all(isinstance(row.get(k),str) and row[k].strip() for k in ("quote","reason","test","verdict")):
            raise ValueError("missing assessment "+name)
        if len(row["quote"])<8 or row["quote"] not in body:
            raise ValueError("locate the passage in "+name)
        if row["verdict"] not in ("adequate","return","unresolved"):
            raise ValueError("unknown verdict")
        if row["verdict"]!="adequate":
            pending.append(name)
    return dict(count=len(parts),pending=pending,advisory=True)


if __name__=="__main__":
    print(json.dumps(inspect(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))))
