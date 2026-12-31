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
                and (not gate.get("deliverable") or t.get("guided_delivery"))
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
        linked = bool(review.get("previous_check_sha256")
                      and review["previous_check_sha256"] == out.get("last_check_sha256"))
        chain_stale = event["task"] in stale or (linked and out["last_check_stale"])
        if linked and not chain_stale:
            unresolved.difference_update(review["resolved"])
        unresolved.update(review["issues"])
        unresolved.update(review["unreconciled"])
        manuscript = tasks[tasks[event["task"]]["checking"]]
        pdf, pdf_sha = next((p, h) for p, h in manuscript["result"]["files"].items()
                            if p.lower().endswith(".pdf"))
        out.update(last_check_sha256=review["check_sha256"], last_check_stale=chain_stale,
                   last_check_pdf=pdf, last_check_pdf_sha256=pdf_sha,
                   last_check_target_sha256=review.get("target_sha256"),
                   last_check_path=next((name for name, sha in event.get("files", {}).items()
                                         if sha == review["check_sha256"] and name.endswith(".check.json")), None))
    out["open_issues"] = sorted(unresolved)
    if reviews:
        out["revision_files"] = {p: h for p, h in draft["result"]["files"].items()
                                 if not p.lower().endswith(".pdf")}
    if draft["seq"] in stale or len(pdfs) != 1:
        return dict(out, action="reconcile-version")
    out["pdf"], out["pdf_sha256"] = pdfs[0]
    depth = draft["result"].get("depth")
    if depth and depth["open"]:
        return dict(out, action="develop-chapter", repairs=depth["repairs"])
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


def verify_link(root, panel, state, hashes):
    """Only the current frozen predecessor may retire the journal's prior issues."""
    previous = panel.get("previous_check_sha256")
    if panel.get("closure_checked") is not True:
        if previous is not None or panel.get("resolved") or panel.get("packet_sha256"):
            raise ValueError("comparison needs a verified previous review")
        # A fresh read cannot displace the last panel and strand its open IDs.
        if not set(state["open_issues"]).issubset(panel["issues"]):
            raise ValueError("use a linked recheck or explicitly reopen all prior findings")
        return
    if (state.get("last_check_stale") or not previous or previous != state.get("last_check_sha256")
            or panel.get("base_pdf_sha256") != state.get("last_check_pdf_sha256")
            or (state.get("last_check_target_sha256")
                and panel.get("base_sha256") != state["last_check_target_sha256"])):
        raise ValueError("recheck against the latest current --previous-check and --base-pdf")
    if not all(re.fullmatch("[0-9a-f]{64}", str(panel.get(k))) for k in
               ("base_sha256", "base_pdf_sha256", "response_sha256", "packet_sha256")):
        raise ValueError("missing recheck evidence")
    files = {h: p for p, h in {**state.get("revision_files", {}), **hashes}.items()}
    packet = files.get(panel["packet_sha256"])
    reply = files.get(panel["response_sha256"])
    if not packet or not reply or packet == reply or not resolve(root, reply).read_bytes().strip():
        raise ValueError("attach the frozen recheck delta and response to the revision or review")
    delta = json.loads(resolve(root, packet).read_text("utf-8"), object_pairs_hook=distinct_fields)
    if (not isinstance(delta, dict) or delta.get("status") != "changed"
            or any(not isinstance(delta.get(k), dict) or delta[k].get("sha256") != panel[k + "_sha256"]
                   for k in ("base", "target"))):
        raise ValueError("recheck delta does not match base and target")
    closed = set(panel["resolved"])
    pending = set(state["open_issues"])
    if not closed <= pending or panel["unreconciled"] != sorted(pending - closed):
        raise ValueError("recheck does not reconcile the outstanding issue IDs")


def finding(root, task, hashes, state):
    """Require the existing review artifacts and surface adverse verdicts unchanged."""
    if task["checking"] != state.get("task") or not state.get("pdf_sha256"):
        raise ValueError("manuscript changed; close the obsolete check and inspect the current draft")
    need = task["need"]
    reports = [name for name in hashes if name.endswith(CHECKS[need])]
    if len(reports) != 1:
        raise ValueError("attach one versioned " + CHECKS[need])
    text = resolve(root, reports[0]).read_text(encoding="utf-8")
    # Match the editorial check before handing off, while the reader can still correct a
    # superseded report. A TeX target may have its own hash beside the rendered digest.
    status = re.match(r"Status: (complete|partial|blocked)\s*$", text, re.M)
    if not status or state["pdf_sha256"] not in text:
        raise ValueError("report needs status and exact PDF hash")
    if task.get("lifecycle"):
        header = re.split(r"(?im)^(?:base\b|previous\b|#)", text, 1)[0]
        if not re.search(r"(?<!\w)" + state["pdf_sha256"] + r"(?!\w)", header):
            raise ValueError("place the current exact PDF hash before any base version or section")
    result = dict(status=status[1], report=reports[0])
    if need == "citations":
        # Completing an inventory can expose a contradiction. Require the reader's
        # separate disposition and retain adverse rows even if a heading says pass.
        decisions = re.findall(r"^Disposition:[ \t]*(pass|repair|blocked)[ \t]*$", text, re.M)
        issues = re.findall(r"^Open-issues:[ \t]*(\S[^\n]*)$", text, re.M)
        adverse = re.findall(r"(?im)(?:^|\|)[ \t]*[*_~\x60]*(partially-entailed|not-entailed|"
                             r"contradicted|unverifiable|citation-missing)[*_~\x60]*[ \t]*(?=\||$)", text)
        verdict = decisions[0] if len(decisions) == 1 else "unresolved"
        if verdict == "pass" and (adverse or issues != ["none"] or status[1] != "complete"):
            verdict = "repair"
        return dict(result, verdict=verdict, citation_issues=issues, adverse_rows=adverse)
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
                if row.get("response_sha256") != panel.get("response_sha256"):
                    raise ValueError("recheck response differs from the original record")
                if not isinstance(row.get("resolved"), list):
                    raise ValueError("missing original resolutions")
                for item in row["resolved"]:
                    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                                                             for k in ("id", "locator", "evidence")):
                        raise ValueError("incomplete resolution")
                    issue = item["id"].strip()
                    if issue in resolved:
                        raise ValueError("duplicate resolution")
                    resolved.add(issue)
            elif row.get("resolved"):
                raise ValueError("initial review cannot contain resolutions")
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
            or (panel.get("closure_checked") is True and "resolved" not in panel)
            or not isinstance(panel.get("unreconciled"), list)
            or not all(isinstance(k, str) and k.strip() for k in panel["unreconciled"])):
        raise ValueError("review summary differs from the original findings")
    verify_link(root, panel, state, hashes)
    return dict(result, verdict=panel["verdict"], issues=panel["issues"],
                target_sha256=panel["target_sha256"],
                check_sha256=hashes[checks[0]], resolved=sorted(resolved),
                previous_check_sha256=panel.get("previous_check_sha256"),
                unreconciled=panel["unreconciled"])
