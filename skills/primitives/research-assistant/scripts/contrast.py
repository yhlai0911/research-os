"""Verify the independent screen's comparison, including offers after filtering."""
import argparse
import json
from pathlib import Path

LENSES = {"description", "measurement", "association", "prediction", "mechanism",
          "identification", "decision", "interpretation", "theory", "design", "replication"}
BASES = {"membership", "order", "magnitude", "timing", "relationship",
         "event", "text", "artifact", "experiment", "simulation", "argument", "other"}


def shared_proxy(rows):
    bases = {r["basis"] for r in rows}
    return bases <= {"membership", "order"} or (
        len(bases) == 1 and len({r["lens"] for r in rows}) == 1)


def classify(rows):
    for r in rows:
        if (not isinstance(r.get("lens"), str) or r["lens"] not in LENSES
                or not isinstance(r.get("basis"), str) or r["basis"] not in BASES):
            raise ValueError("classify inference and primary observable")


def validate(options, landscape, screen):
    if screen.get("verdict") == "revise":
        return []
    if not screen.get("verdict") == "recommend":
        raise ValueError("missing screen verdict")
    fields = ("contrast_test", "lost_information", "alternative_search")
    for k in fields:
        if not isinstance(screen.get(k), str) or screen[k].strip().lower() in ("", "-", "tbd", "?"):
            raise ValueError("explain " + k)
    papers = {w["family"] for w in landscape["works"]}
    by_id = {r["id"]: r for r in options["options"]}
    rows = screen["reviews"]
    if {r["id"] for r in rows} != set(by_id) or len(rows) != len(by_id):
        raise ValueError("inspect all alternatives")
    classify(rows)
    eligible = []
    for r in rows:
        proposed = by_id[r["id"]]
        if "basis" in proposed and proposed["basis"] != r["basis"]:
            raise ValueError("measurement disagreement: revise options before recommending")
        if r.get("disposition") == "offer":
            if r.get("anchor") not in papers or not str(r.get("locator") or "").strip():
                raise ValueError("locate the nearest surveyed method for each offer")
            eligible.append(r)
    if not eligible or screen.get("recommendation") not in [r["id"] for r in eligible]:
        raise ValueError("no supported recommendation")
    # A single admissible question is possible, but must not be sold as a choice.
    if len(eligible) == 1:
        if not str(screen.get("single_survivor") or "").strip():
            raise ValueError("explain the surviving path and offer to reopen")
        # Do not use an ungrounded reject to manufacture a broader search.
        pool = [r for r in rows if r.get("anchor") in papers and
                isinstance(r.get("locator"), str) and r["locator"].strip()]
    else:
        pool = eligible
    if shared_proxy(pool):
        raise ValueError("common measurement anchor: return for broader alternatives")
    return [r["id"] for r in eligible]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("options", "landscape", "screen"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    try:
        ids = validate(*(json.loads(p.read_text(encoding="utf-8")) for p in vars(args).values()))
        print(json.dumps({"eligible": ids, "academic_approval": False}))
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))
