"""Verify independent review assignments against a frozen manuscript and six axes."""
import argparse
import hashlib
import json
import re
from pathlib import Path

AXES = ("contribution", "theory", "identification", "measurement", "evidence", "execution")
VERDICTS = ("pass", "minor-revision", "major-revision", "reject", "blocked")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(pairs):
    result = {}
    for key, val in pairs:
        if key in result:
            raise ValueError(f"duplicate field: {key}")
        result[key] = val
    return result


def text(value):
    if not isinstance(value, str) or not value.strip() or value.strip().startswith("<"):
        raise ValueError("expected a nonempty value")
    return value.strip()


def verify_packet(packet, target, base=None):
    delta = json.loads(packet.read_text("utf-8"), object_pairs_hook=unique)
    if delta["target"]["sha256"] != digest(target) or delta["status"] != "changed":
        raise ValueError("packet target mismatch or no-op")
    if base and delta["base"]["sha256"] != digest(base):
        raise ValueError("stale base")
    for name, hashes in delta.get("inputs", {}).items():
        for index, source in enumerate((base, target)):
            if source is None:
                continue
            root = source.resolve().parent
            part = (root / name).resolve()
            if not part.is_relative_to(root) or (digest(part) if part.exists() else None) != hashes[index]:
                raise ValueError("stale comparison input")
    return delta


def read_panel(target, author, records, packet, pdf, require_evidence, response_sha=None):
    author = text(author).casefold()
    sha = digest(target)
    packet_sha = digest(packet) if packet else None
    pdf_sha = digest(pdf) if pdf else None
    if pdf and not pdf.read_bytes().startswith(b"%PDF-"):
        raise ValueError("not a PDF")
    reports, reviewers, issues, resolved = {}, set(), set(), set()
    findings = set()
    if require_evidence:
        if pdf:
            import pymupdf
            with pymupdf.open(pdf) as document:
                pages = [page.get_text() for page in document]
        else:
            pages = [target.read_text(encoding="utf-8")]
    for path in records:
        row = json.loads(path.read_text("utf-8"), object_pairs_hook=unique)
        reviewer = text(row["reviewer"]).casefold()
        if reviewer in (author, "self") or row["target_sha256"] != sha:
            raise ValueError("author overlap or stale review")
        if row.get("packet_sha256") != packet_sha:
            raise ValueError("wrong comparison packet")
        if pdf and row.get("pdf_sha256") != pdf_sha:
            raise ValueError("wrong rendered PDF")
        if packet and (response_sha or row.get("resolved")):
            if response_sha and row.get("response_sha256") != response_sha:
                raise ValueError("wrong response")
            if not isinstance(row.get("resolved"), list):
                raise ValueError("expected a resolution list")
            for item in row["resolved"]:
                issue = text(item["id"])
                text(item["locator"])
                text(item["evidence"])
                if issue in resolved:
                    raise ValueError("duplicate resolution")
                resolved.add(issue)
        elif row.get("resolved"):
            raise ValueError("initial panel cannot resolve prior issues")
        if not isinstance(row["axes"], dict) or not row["axes"]:
            raise ValueError("empty review")
        reviewers.add(reviewer)
        for axis, result in row["axes"].items():
            if axis not in AXES or axis in reports:
                raise ValueError("unknown or duplicate axis")
            verdict = result["verdict"]
            if verdict not in VERDICTS:
                raise ValueError("invalid verdict")
            for k in ("locator", "evidence"):
                text(result[k])
            if require_evidence:
                page = result.get("page")
                quote = "".join(text(result.get("quote")).split())
                finding = "".join(text(result["evidence"]).casefold().split())
                if type(page) is not int or not 1 <= page <= len(pages):
                    raise ValueError("page outside reviewed target")
                if quote not in "".join(pages[page - 1].split()):
                    raise ValueError("quotation absent on specified page")
                if finding in findings:
                    raise ValueError("repeated finding across axes")
                findings.add(finding)
                for field in ("challenge", "consequence"):
                    text(result.get(field))
            if verdict != "pass":
                for k in ("id", "owner", "retest"):
                    text(result[k])
                issue = text(result["id"])
                if issue in issues:
                    raise ValueError("duplicate issue ID")
                issues.add(issue)
            reports[axis] = dict(reviewer=reviewer, verdict=verdict, record_sha256=digest(path))
    missing = sorted(set(AXES) - reports.keys())
    worst = "blocked" if missing else max((r["verdict"] for r in reports.values()), key=VERDICTS.index)
    if issues & resolved:
        raise ValueError("an issue cannot be open and resolved")
    return dict(target_sha256=sha, packet_sha256=packet_sha, missing=missing, axes=reports,
                pdf_sha256=pdf_sha, resolved=sorted(resolved), issues=sorted(issues),
                reviewers=sorted(reviewers), verdict=worst, identity_authenticated=False,
                quotes_checked=require_evidence, merit_verified=False,
                scope="rendered" if pdf else "source", submission_authorized=False)


def prior_issues(base, author, previous, previous_packet, previous_check, base_pdf, require_evidence):
    """Recompute the immediate predecessor before accepting its outstanding IDs."""
    if require_evidence and not (previous_check and base_pdf):
        raise ValueError("an evidence recheck needs --previous-check and --base-pdf")
    response_sha = None
    if previous_check:
        saved = json.loads(previous_check.read_text("utf-8"), object_pairs_hook=unique)
        if saved["closure_checked"] is not bool(previous_packet) or saved["quotes_checked"] is not require_evidence:
            raise ValueError("invalid previous evidence mode or --previous-packet")
    if previous_packet:
        if not previous_check:
            raise ValueError("supply the frozen check for the previous packet")
        delta = verify_packet(previous_packet, base)
        if require_evidence:
            if saved.get("base_sha256") != delta["base"]["sha256"] or not all(
                    re.fullmatch("[0-9a-f]{64}", str(saved.get(k)))
                    for k in ("previous_check_sha256", "base_pdf_sha256", "response_sha256")):
                raise ValueError("previous revision is not linked to its frozen evidence")
            response_sha = saved["response_sha256"]
    prior = read_panel(base, author, previous, previous_packet, base_pdf, require_evidence, response_sha)
    if prior["missing"]:
        raise ValueError("incomplete prior panel")
    ids = set(prior["issues"])
    if not previous_check:
        return ids
    if not isinstance(saved["unreconciled"], list):
        raise ValueError("invalid previous issue list")
    carried = {text(issue) for issue in saved["unreconciled"]}
    if sorted(carried) != saved["unreconciled"]:
        raise ValueError("invalid ordering or duplicated previous issue IDs")
    if not previous_packet and (carried or saved["previous_check_sha256"] is not None):
        raise ValueError("initial review cannot inherit issues or a prior check")
    if carried & set(prior["resolved"]):
        raise ValueError("previous resolution still listed as open")
    if carried and prior["verdict"] == "pass":
        prior["verdict"] = "blocked"
    # Structural historical checks without a base PDF cannot attest to its pages.
    if not base_pdf:
        prior.pop("pdf_sha256")
        prior.pop("scope")
    if any(saved[k] != value for k, value in prior.items()):
        raise ValueError("previous check does not match the frozen panel")
    return ids | carried


def check(target, author, records, packet=None, pdf=None, previous=None, base=None, response=None,
          previous_packet=None, previous_check=None, require_evidence=False, base_pdf=None):
    if packet:
        verify_packet(packet, target, base)
    if require_evidence and packet and not previous:
        raise ValueError("a release recheck requires the original panel and response")
    open_ids = set()
    if any(x is not None for x in (previous, base, response, previous_packet, previous_check, base_pdf)):
        if not all([previous, base, packet, response, pdf]):
            raise ValueError("recheck needs base, previous records, packet, PDF and response")
        open_ids = prior_issues(base, author, previous, previous_packet, previous_check,
                                base_pdf, require_evidence)
    if response and not response.read_bytes().strip():
        raise ValueError("empty author response")
    result = read_panel(target, author, records, packet, pdf, require_evidence,
                        digest(response) if response else None)
    if not set(result["resolved"]) <= open_ids:
        raise ValueError("unknown resolution")
    pending = sorted(open_ids - set(result["resolved"]))
    if pending and result["verdict"] == "pass":
        result["verdict"] = "blocked"
    result.update(previous_check_sha256=digest(previous_check) if previous_check else None,
                  unreconciled=pending, closure_checked=bool(previous))
    if previous:
        result.update(base_pdf_sha256=digest(base_pdf) if base_pdf else None,
                      base_sha256=digest(base), response_sha256=digest(response))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--author", required=True)
    p.add_argument("--require-evidence", action="store_true",
                   help="Locate axis quotes on actual PDF pages (requires pymupdf) or page 1 of a text design.")
    p.add_argument("--target", required=True, type=Path)
    p.add_argument("--packet", type=Path)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--base", type=Path)
    p.add_argument("--base-pdf", type=Path, help="Original rendered PDF of the immediately preceding review.")
    p.add_argument("--previous", action="append", type=Path)
    p.add_argument("--previous-packet", type=Path)
    p.add_argument("--previous-check", type=Path, help="Frozen prior check, including on the first recheck.")
    p.add_argument("--response", type=Path)
    p.add_argument("records", type=Path, nargs="+")
    args = p.parse_args()
    try:
        result = check(args.target, args.author, args.records, args.packet, args.pdf,
                       args.previous, args.base, args.response, args.previous_packet, args.previous_check,
                       args.require_evidence, args.base_pdf)
    except (ValueError, AttributeError, TypeError, OSError, KeyError, IndexError, ImportError, RuntimeError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["verdict"] == "pass" else 3)
