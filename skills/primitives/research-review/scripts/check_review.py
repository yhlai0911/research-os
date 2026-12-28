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


def check(target, author, records, packet=None):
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
    reports, reviewers = {}, set()
    for path in records:
        row = json.loads(path.read_text("utf-8"), object_pairs_hook=unique)
        reviewer = text(row["reviewer"]).casefold()
        if reviewer in (author, "self") or row["target_sha256"] != sha:
            raise ValueError("author overlap or stale review")
        if row.get("packet_sha256") != packet_sha:
            raise ValueError("wrong comparison packet")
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
            if verdict != "pass":
                for k in ("id", "owner", "retest"):
                    text(result[k])
            reports[axis] = dict(reviewer=reviewer, verdict=verdict, record_sha256=digest(path))
    missing = sorted(set(AXES) - reports.keys())
    worst = "blocked" if missing else max((r["verdict"] for r in reports.values()), key=VERDICTS.index)
    return dict(target_sha256=sha, packet_sha256=packet_sha, missing=missing, axes=reports,
                reviewers=sorted(reviewers), verdict=worst, identity_authenticated=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--author", required=True)
    p.add_argument("--target", required=True, type=Path)
    p.add_argument("--packet", type=Path)
    p.add_argument("records", type=Path, nargs="+")
    args = p.parse_args()
    try:
        result = check(args.target, args.author, args.records, args.packet)
    except (ValueError, AttributeError, TypeError, OSError, KeyError, IndexError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["verdict"] == "pass" else 3)
