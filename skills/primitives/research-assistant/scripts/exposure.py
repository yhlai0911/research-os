"""Compare paired trial materials with actual visible outputs, not author claims."""
import hashlib
import json
from pathlib import Path
import sys

from paired import ROUTE


def coverage(document, outputs):
    # A packet may be printed as escaped JSON, over several overlapping reads.
    lines = set(s.strip() for s in document.splitlines() if s.strip())
    matches = {}
    for line in lines:
        encoded = json.dumps(line, ensure_ascii=False)[1:-1]
        for seq, text in outputs:
            if line in text or encoded in text:
                matches[line] = seq
                break
    return dict(lines=len(lines), located=len(matches), events=sorted(set(matches.values())),
                sha256=hashlib.sha256(document.encode()).hexdigest())


def audit(root, outputs):
    documents = {}
    for phase, names, _ in ROUTE:
        p = root / (phase + ".open")
        obj = json.loads(p.read_text())
        receipt = json.loads(p.with_suffix(".json").read_text())
        if obj["phase"] != phase or set(names.split()) != set(obj["skills"]):
            raise ValueError("wrong stage or skill selection")
        if receipt["phase"] != phase or set(receipt["apps"]) != set(obj["applications"]):
            raise ValueError("mismatched application list")
        for kind in ("skills", "applications"):
            for k, doc in obj[kind].items():
                key = kind + "/" + k
                if key not in documents:
                    documents[key] = coverage(doc, outputs)
                expected = documents[key]["sha256"]
                if (not doc.strip() or expected != hashlib.sha256(doc.encode()).hexdigest()
                        or kind == "applications" and receipt["apps"][k] != expected):
                    raise ValueError("unverified or changing instruction " + key)
    return documents


def compare(control, treatment, extras):
    shared = set(control) & set(treatment)
    if set(control) - shared or set(treatment) - shared != {"applications/" + x for x in extras}:
        raise ValueError("the declared package difference does not match the trial")
    changed = sorted(k for k in shared if control[k]["sha256"] != treatment[k]["sha256"])
    incomplete = sorted({k for arm in (control, treatment) for k,v in arm.items()
                         if v["located"] != v["lines"]})
    return dict(changed_common=changed, incomplete_output=incomplete,
                comparable_output=bool(extras) and not changed and not incomplete,
                control=control, treatment=treatment, comprehension_verified=False)


if __name__ == "__main__":
    # Each JSONL line is a visible output with increasing integer seq and text.
    def read(root, log):
        rows = [json.loads(s) for s in Path(log).read_text().splitlines()]
        events = [(r["seq"], r["text"]) for r in rows]
        if not events or [i for i,_ in events] != sorted(set(i for i,_ in events)):
            raise ValueError("supply ordered unique events")
        return audit(Path(root), events)

    a, log_a, b, log_b, *extras = sys.argv[1:]
    print(json.dumps(compare(read(a, log_a), read(b, log_b), extras), indent=2))
