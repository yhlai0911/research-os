"""Audit independent masked reports. Never turn a score into approval."""
from pathlib import Path
import json
import sys

AXES = ("contribution", "literature", "method", "evidence", "robustness", "writing")


def compare(key, reports, texts):
    if len(texts) != 2 or len(reports) < 2 or not key or len(set(key.values())) < 4:
        raise ValueError("two papers, two readers and distinct calibration cases required")
    codes = sorted(texts)
    readers, orders, preferences, returns = set(), set(), [], []
    totals, cautions = {}, []
    for report in reports:
        reader = report["reader"].strip().casefold()
        order = report["order"]
        if not reader or reader in readers or sorted(order) != codes:
            raise ValueError("duplicate reader or invalid order")
        readers.add(reader)
        orders.add(tuple(order))
        if report["calibration"] != key:
            cautions.append(reader + ": calibration failed")
        scores = totals[reader] = {}
        for code in codes:
            paper = report["papers"][code]
            total = 0
            for axis in AXES:
                row = paper[axis]
                value = row["score"]
                if type(value) is not int or not 0 <= value <= 4:
                    raise ValueError("invalid score")
                if not row["quote"].strip() or row["quote"] not in texts[code]:
                    raise ValueError("missing exact quote for " + axis)
                if not row["reason"].strip() or not row["repair"].strip():
                    raise ValueError("justify the rating and next test")
                if value == 4 and not row.get("reconstruction", "").strip():
                    raise ValueError("show the reconstruction")
                if value > 2 and row.get("unverified"):
                    raise ValueError("limit unverified evidence")
                total += value
            scores[code] = total
            if paper["returns"]:
                returns.append([reader, code, paper["returns"]])
        if min(scores.values()) == 4 * len(AXES):
            cautions.append(reader + ": ceiling")
        preferred = report["preference"]
        if preferred not in codes + ["tie"] or not report["contrast"].strip():
            raise ValueError("explain direct comparison")
        preferences.append(preferred)
    if len(orders) < 2:
        cautions.append("order not reversed")
    if len(set(preferences)) != 1 or "tie" in preferences:
        cautions.append("no consensus")
    if any(code == preferences[0] for _,code,_ in returns):
        cautions.append("preferred manuscript has a substantive return")
    return dict(totals=totals, returns=returns, cautions=cautions,
                preference=None if cautions else preferences[0], advisory=True)


if __name__ == "__main__":
    def read(path):
        return json.loads(Path(path).read_text())
    key, a, b, *reviews = sys.argv[1:]
    print(json.dumps(compare(read(key), [read(p) for p in reviews],
                             {"A":Path(a).read_text(),"B":Path(b).read_text()}),
                     ensure_ascii=False, indent=2))
