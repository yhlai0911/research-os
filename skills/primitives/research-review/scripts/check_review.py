"""Verify independent review assignments against a frozen manuscript and six axes."""
import argparse
import hashlib
import json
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


def check(target, author, records, packet=None, pdf=None, previous=None, base=None, response=None,
          previous_packet=None, previous_check=None, require_evidence=False):
    author = text(author).casefold()
    sha = digest(target)
    packet_sha = digest(packet) if packet else None
    if packet:
        delta = json.loads(packet.read_text("utf-8"))
        if delta["target"]["sha256"] != sha or delta["status"] != "changed":
            raise ValueError("packet target mismatch or no-op")
        root = target.resolve().parent
        for name, hashes in delta.get("inputs", {}).items():
            part = (root / name).resolve()
            if not part.is_relative_to(root) or (digest(part) if part.exists() else None) != hashes[1]:
                raise ValueError("stale comparison input")
    pdf_sha = digest(pdf) if pdf else None
    if pdf and not pdf.read_bytes().startswith(b"%PDF-"):
        raise ValueError("not a PDF")
    open_ids = set()
    if previous or base or response or previous_packet or previous_check:
        if not all([previous, base, packet, response, pdf]):
            raise ValueError("recheck needs base, previous records, packet, PDF and response")
        if digest(base) != delta["base"]["sha256"]:
            raise ValueError("stale base")
        if bool(previous_packet) != bool(previous_check):
            raise ValueError("supply both previous packet and frozen check")
        prior = check(base, author, previous, packet=previous_packet)
        if prior["missing"]:
            raise ValueError("incomplete initial panel")
        open_ids = set(prior["issues"])
        if previous_check:
            saved = json.loads(previous_check.read_text("utf-8"), object_pairs_hook=unique)
            keys = ("target_sha256", "packet_sha256", "axes", "issues", "missing", "reviewers")
            if saved["closure_checked"] is not True or any(saved[k] != prior[k] for k in keys):
                raise ValueError("previous check does not match the frozen panel")
            if not isinstance(saved["unreconciled"], list):
                raise ValueError("invalid previous issue list")
            open_ids.update(text(issue) for issue in saved["unreconciled"])
    reports, reviewers, issues, resolved = {}, set(), set(), set()
    findings = set()
    if require_evidence:
        if packet and not previous:
            raise ValueError("a release recheck requires the original panel and response")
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
        if previous:
            if row.get("response_sha256") != digest(response):
                raise ValueError("wrong response")
            for item in row["resolved"]:
                issue = text(item["id"])
                text(item["locator"])
                text(item["evidence"])
                if issue not in open_ids or issue in resolved:
                    raise ValueError("unknown or duplicate resolution")
                resolved.add(issue)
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
    if open_ids - resolved and worst == "pass":
        worst = "blocked"
    return dict(target_sha256=sha, packet_sha256=packet_sha, missing=missing, axes=reports,
                previous_check_sha256=digest(previous_check) if previous_check else None,
                pdf_sha256=pdf_sha, resolved=sorted(resolved), issues=sorted(issues),
                unreconciled=sorted(open_ids - resolved), closure_checked=bool(previous),
                reviewers=sorted(reviewers), verdict=worst, identity_authenticated=False,
                quotes_checked=require_evidence, merit_verified=False,
                scope="rendered" if pdf else "source", submission_authorized=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--author", required=True)
    p.add_argument("--require-evidence", action="store_true",
                   help="Locate axis quotes on actual PDF pages (requires pymupdf) or page 1 of a text design.")
    p.add_argument("--target", required=True, type=Path)
    p.add_argument("--packet", type=Path)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--base", type=Path)
    p.add_argument("--previous", action="append", type=Path)
    p.add_argument("--previous-packet", type=Path)
    p.add_argument("--previous-check", type=Path)
    p.add_argument("--response", type=Path)
    p.add_argument("records", type=Path, nargs="+")
    args = p.parse_args()
    try:
        result = check(args.target, args.author, args.records, args.packet, args.pdf,
                       args.previous, args.base, args.response, args.previous_packet, args.previous_check,
                       args.require_evidence)
    except (ValueError, AttributeError, TypeError, OSError, KeyError, IndexError, ImportError, RuntimeError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["verdict"] == "pass" else 3)
