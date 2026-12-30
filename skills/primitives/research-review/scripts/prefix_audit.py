"""Verify return of full contexts between externally witnessed open/write times."""
from pathlib import Path
import json
import hashlib
import sys


def audit(project, outputs):
    if not outputs or any(a["seq"] >= b["seq"] or a["time"] > b["time"]
                          for a, b in zip(outputs, outputs[1:])):
        raise ValueError("ordered external output stream required")
    results = []
    spec = json.loads((project/"plan.json").read_text())
    for folder in ("draft-book","revision-book"):
        past = []
        for chapter, qs in spec.items():
            parts = []
            for j, q in enumerate(qs, 1):
                key = f"{chapter}-{j}"
                ticket = project/folder/(key+".ticket")
                src = project/folder/(key+".part")
                before = "\n\n".join(past)
                if hashlib.sha256(before.encode()).hexdigest() != json.loads(ticket.read_text())["prior"]:
                    raise ValueError("changed prefix")
                expected = [before, "NEXT "+key+" "+q]
                if folder == "revision-book":
                    expected.extend([(project/"draft-book"/src.name).read_text(),
                                     (project/"review.md").read_text()])
                start, end = ticket.stat().st_mtime, src.stat().st_mtime
                if end < start:
                    raise ValueError("source predates opening")
                window = [r for r in outputs if start <= r["time"] < end]
                frame = next((r["seq"] for r in window if all(x in r["text"] for x in expected)), None)
                results.append(dict(folder=folder, key=key, frame=frame))
                parts.append(src.read_text())
                past.append(parts[-1])
            whole = (project/folder/(chapter+".tex")).read_text()
            if whole.partition("\n")[2].strip() != "\n\n".join(parts):
                raise ValueError("unmatched chapter")
            past[-len(parts):] = [whole]
    return dict(sections=results, missing=[r for r in results if r["frame"] is None],
                comprehension_verified=False)


if __name__ == "__main__":
    rows = [json.loads(s) for s in Path(sys.argv[2]).read_text().splitlines()]
    result = audit(Path(sys.argv[1]), rows)
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["missing"] else 0)
