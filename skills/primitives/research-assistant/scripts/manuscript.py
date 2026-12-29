"""Track independent readbacks for a single version. No grading or release authority."""
import json
import re

from admission import distinct_fields, require
from mission import resolve

AXES = {"contribution", "theory", "identification", "measurement", "evidence", "execution"}
WRITERS = {"write", "paper", "render"}
CHECKS = {"review": "-research-review.md", "citations": "-citation-audit.md"}
VERDICTS = ("pass", "minor-revision", "major-revision", "reject", "blocked")


def progress(gate, tasks, stale):
    if gate.get("next") != "ready" or gate.get("protocol") != 2:
        return {}
    defense = gate["completed"]["defense"]
    versions = [t for t in tasks.values() if t["need"] in WRITERS
                and defense in t["depends"] and t["status"] in ("finish", "replace")
                and any(p.lower().endswith(".pdf") for p in t["result"]["files"])]
    if not versions:
        return {}
    draft = max(versions, key=lambda t: t["result"]["seq"])
    pdfs = [(p, h) for p, h in draft["result"]["files"].items() if p.lower().endswith(".pdf")]
    out = dict(task=draft["seq"], next=None, checks={}, academic_approval=False)
    # Keep adverse findings even when an old PDF or report becomes stale.
    unresolved = set()
    version_ids = {v["seq"] for v in versions}
    reviews = [t["result"] for t in tasks.values() if t.get("checking") in version_ids
               and t["need"] == "review" and t["status"] in ("finish", "replace")]
    for event in sorted(reviews, key=lambda e: e["seq"]):
        review = event["finding"]
        if (event["task"] not in stale and review.get("previous_check_sha256")
                and review["previous_check_sha256"] == out.get("last_check_sha256")):
            unresolved.difference_update(review["resolved"])
        unresolved.update(review["issues"])
        unresolved.update(review["unreconciled"])
        out["last_check_sha256"] = review["check_sha256"]
    out["open_issues"] = sorted(unresolved)
    if draft["seq"] in stale or len(pdfs) != 1:
        return dict(out, action="reconcile-version")
    out["pdf"], out["pdf_sha256"] = pdfs[0]
    for t in tasks.values():
        if t.get("checking") == draft["seq"] and t["status"] == "finish" and t["seq"] not in stale:
            out["checks"][t["need"]] = t["result"]["finding"]
    out["next"] = next((k for k in CHECKS if k not in out["checks"]), None)
    out["action"] = "inspect" if out["next"] else "read-findings"
    return out


def check_reader(tasks, draft, actor, defense):
    stack = [draft] + [i for i, t in tasks.items() if t["need"] in WRITERS
                       and defense in t["depends"] and t["status"] in ("finish", "replace")]
    seen = set()
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        t = tasks[i]
        if t["need"] in WRITERS and t["actor"].strip().casefold() == actor.casefold():
            raise ValueError("use a non-author for manuscript checks")
        stack.extend(t["depends"])


def finding(root, task, hashes, state):
    """Require the existing review artifacts and surface adverse verdicts unchanged."""
    if task["checking"] != state.get("task") or not state.get("pdf_sha256"):
        raise ValueError("manuscript changed; close the obsolete check and inspect the current draft")
    need = task["need"]
    reports = [name for name in hashes if name.endswith(CHECKS[need])]
    if len(reports) != 1:
        raise ValueError("attach one versioned " + CHECKS[need])
    text = resolve(root, reports[0]).read_text(encoding="utf-8")
    status = re.match(r"Status: (complete|partial|blocked)\s*$", text, re.M)
    if not status or state["pdf_sha256"] not in text:
        raise ValueError("report needs status and exact PDF hash")
    result = dict(status=status[1], report=reports[0])
    if need == "citations":
        return result
    checks = [name for name in hashes if name.endswith(".check.json")]
    if len(checks) != 1:
        raise ValueError("attach one *.check.json from check_review.py")
    panel = json.loads(resolve(root, checks[0]).read_text(encoding="utf-8"),
                       object_pairs_hook=distinct_fields)
    if (not isinstance(panel, dict) or panel.get("pdf_sha256") != state["pdf_sha256"]
            or panel.get("quotes_checked") is not True or panel.get("missing") != []
            or not isinstance(panel.get("axes"), dict) or set(panel["axes"]) != AXES):
        raise ValueError("need checked six-axis evidence for this PDF")
    reader = task["actor"].casefold()
    sources = {sha: p for p, sha in hashes.items() if p.endswith(".json") and p not in checks}
    records, seen, issues, resolved = {}, set(), set(), set()
    for name, axis in panel["axes"].items():
        if (not isinstance(axis, dict) or axis.get("reviewer") != reader or reader == "self"
                or not isinstance(axis.get("record_sha256"), str) or axis["record_sha256"] not in sources):
            raise ValueError("attach the assigned reader's original axis records")
        source = sources[axis["record_sha256"]]
        if source not in records:
            row = json.loads(resolve(root, source).read_text(encoding="utf-8"),
                             object_pairs_hook=distinct_fields)
            if (not isinstance(row, dict) or str(row.get("reviewer", "")).strip().casefold() != reader
                    or not re.fullmatch("[0-9a-f]{64}", str(row.get("target_sha256")))
                    or any(row.get(k) != panel.get(k) for k in ("target_sha256", "pdf_sha256", "packet_sha256"))
                    or not isinstance(row.get("axes"), dict)
                    or any(k not in AXES or k in seen for k in row["axes"])):
                raise ValueError("stale or inconsistent review record")
            records[source] = row
            seen.update(row["axes"])
            if panel.get("closure_checked") is True:
                if not isinstance(row.get("resolved"), list):
                    raise ValueError("missing original resolutions")
                for item in row["resolved"]:
                    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                                                             for k in ("id", "locator", "evidence")):
                        raise ValueError("incomplete resolution")
                    resolved.add(item["id"].strip())
        raw = records[source]["axes"].get(name)
        if (not isinstance(raw, dict) or raw.get("verdict") not in VERDICTS
                or raw["verdict"] != axis.get("verdict")):
            raise ValueError("axis verdict differs from the original record")
        require(raw, "locator evidence quote challenge consequence")
        if type(raw.get("page")) is not int or raw["page"] < 1:
            raise ValueError("expected a page in the reviewed PDF")
        if raw["verdict"] != "pass":
            require(raw, "owner retest")
            issue = raw.get("id")
            if not isinstance(issue, str) or not issue.strip() or issue.strip() in issues:
                raise ValueError("missing or duplicate review issue")
            issues.add(issue.strip())
    worst = max((v["verdict"] for v in panel["axes"].values()), key=VERDICTS.index)
    if worst == "pass" and panel.get("unreconciled"):
        worst = "blocked"
    if (panel.get("verdict") != worst or panel.get("issues") != sorted(issues)
            or panel.get("resolved", []) != sorted(resolved) or resolved & issues
            or not isinstance(panel.get("unreconciled"), list)
            or not all(isinstance(k, str) and k.strip() for k in panel["unreconciled"])):
        raise ValueError("review summary differs from the original findings")
    return dict(result, verdict=panel["verdict"], issues=panel["issues"],
                check_sha256=hashes[checks[0]], resolved=sorted(resolved),
                previous_check_sha256=panel.get("previous_check_sha256"),
                unreconciled=panel["unreconciled"])
