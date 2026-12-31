"""Exercise an approved plan against local paper passages and contrasting examples."""
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys


def check(plan, cases, library):
    evidence = {}
    for row in cases:
        stage = row["stage"]
        if stage in evidence or stage not in plan["stages"]:
            raise ValueError("ambiguous stage")
        source = plan["sources"][row["source"]]
        p = library / row["file"]
        if not p.is_file() or p.is_symlink() or p.resolve().parent != library.resolve():
            raise ValueError("invalid local paper")
        quote = row["quote"].strip()
        if not quote or quote not in p.read_text() or not row["locator"].strip():
            raise ValueError("missing paper passage")
        criterion = next((c for c in plan["criteria"] if c["id"] == row["criterion"]
                          and stage in c["stages"]), None)
        if not criterion or row["test"] != plan["stages"][stage]["test"]:
            raise ValueError("unbound test")
        if not row["rationale"].strip() or not row["repair"].strip():
            raise ValueError("explain transfer and repair")
        # Only declarative comparisons. Never evaluate user expressions.
        key = row["field"]
        target = row["expected"]
        def accepts(sample):
            value = sample[key]
            if type(target) in (int, float):
                return (type(value) in (int, float) and math.isfinite(value)
                        and math.isfinite(target) and math.isclose(value, target, abs_tol=1e-10))
            return type(target) is str and bool(target.strip()) and value == target
        if not accepts(row["good"]) or accepts(row["bad"]):
            raise ValueError("failed negative control")
        evidence[stage] = dict(url=source["url"], locator=row["locator"],
                               digest=hashlib.sha256(p.read_bytes()).hexdigest(),
                               criterion=criterion["id"], transfer=row["rationale"],
                               field=key, expected=target, good=row["good"], bad=row["bad"],
                               repair=row["repair"])
    if set(evidence) != set(plan["stages"]):
        raise ValueError("missing stage examples")
    return {"status":"fixture-checked; requires independent field review", "checks":evidence}


if __name__ == "__main__":
    answers, plan, cases, library, dest = map(Path, sys.argv[1:])
    api = runpy.run_path(str(Path(__file__).with_name("assemble.py")))
    spec = json.loads(plan.read_text())
    record = check(spec, json.loads(cases.read_text()), library)
    api["build"](dest, json.loads(answers.read_text()), spec)
    (dest/"assets/qualification.json").write_text(json.dumps(record, ensure_ascii=False, indent=2))
    with (dest/"SKILL.md").open("a") as stream:
        stream.write("\nBefore analysis use [qualification cases](assets/qualification.json). "
                     "Recompute the positive result, reject the near miss and document why. "
                     "Escalate unverified field assumptions.\n")
    print(record["status"])
