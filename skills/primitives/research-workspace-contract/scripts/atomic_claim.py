"""Claim, seal, verify or release one Research OS target."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


def now() -> str:
    return datetime.now(UTC).isoformat()


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def emit(payload: dict[str, object], status: int = 0) -> int:
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return status


def valid_claim_id(claim_id: str) -> bool:
    return claim_id not in {".", ".."} and bool(re.fullmatch(r"[A-Za-z0-9._-]+", claim_id))


def read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return value


def publish_json_once(
    path: Path, payload: dict[str, object]
) -> tuple[bool, dict[str, object]]:
    """Publish a complete JSON file with an atomic no-replace hard link."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.parent / f".{path.name}.{os.getpid()}.{uuid4().hex}.tmp"
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, path)
            return True, payload
        except FileExistsError:
            return False, read_json(path)
    finally:
        temporary.unlink(missing_ok=True)


def claim_paths(
    state_root: Path, claim_id: str
) -> tuple[Path, Path, Path, Path]:
    active = state_root / ".claims" / f"{claim_id}.claim"
    sealed = state_root / ".receipts" / f"{claim_id}.json"
    terminal = state_root / ".terminals" / f"{claim_id}.json"
    history = state_root / ".claim-history" / claim_id
    return active, sealed, terminal, history


def claim(args: argparse.Namespace) -> int:
    if not valid_claim_id(args.claim_id):
        return emit(
            {"status": "blocked", "reason": "invalid-claim-id", "claim_id": args.claim_id},
            2,
        )
    state_root = args.state_root.resolve()
    # Serialize only admission, never the research work. Closing the handle
    # releases the OS lock even if a claimant exits unexpectedly.
    directory = state_root / ".claims"
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".admission.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        return admit(args, state_root)


def admit(args: argparse.Namespace, state_root: Path) -> int:
    source = args.source.resolve()
    active, sealed, terminal, history = claim_paths(state_root, args.claim_id)

    if not source.is_file():
        return emit(
            {"status": "blocked", "reason": "source-not-found", "source": str(source)},
            2,
        )
    actual = digest(source)
    if actual != args.expected_sha256:
        return emit(
            {
                "status": "blocked",
                "reason": "source-hash-mismatch",
                "expected": args.expected_sha256,
                "actual": actual,
            },
            2,
        )

    # Different attempt IDs must not create concurrent owners. Finalization
    # publishes the terminal before moving the active record into history.
    for other in active.parent.glob("*.claim"):
        try:
            current = read_json(other / "claim.json")
        except FileNotFoundError:
            if other.exists():
                return emit(
                    {"status": "blocked", "reason": "claim-incomplete", "active_claim": str(other)},
                    2,
                )
            continue
        if current.get("source") == str(source) and (other != active or not terminal.is_file()):
            return emit(
                {
                    "status": "already-claimed",
                    "active_claim": str(other),
                    "claim_id": current.get("claim_id"),
                    "current": current,
                },
                3,
            )

    if not terminal.exists():
        for previous in terminal.parent.glob("*.json"):
            record = read_json(previous)
            if (
                record.get("source") == str(source)
                and record.get("source_sha256") == actual
                and record.get("terminal_state") == "sealed"
                and record.get("status") == "complete"
            ):
                return emit(
                    {
                        "status": "already-sealed",
                        "claim_id": previous.stem,
                        "terminal": str(previous),
                        "terminal_payload": record,
                        "public_receipt": str(sealed.parent / previous.name),
                    }
                )

    if terminal.is_file():
        try:
            terminal_payload = read_json(terminal)
        except json.JSONDecodeError:
            return emit(
                {
                    "status": "blocked",
                    "reason": "terminal-receipt-invalid",
                    "terminal": str(terminal),
                },
                2,
            )
        if (
            terminal_payload.get("claim_id") != args.claim_id
            or terminal_payload.get("source") != str(source)
            or terminal_payload.get("source_sha256") != actual
        ):
            return emit(
                {
                    "status": "blocked",
                    "reason": "terminal-version-conflict",
                    "claim_id": args.claim_id,
                    "source_sha256": actual,
                    "terminal_source_sha256": terminal_payload.get("source_sha256"),
                },
                2,
            )
        state = terminal_payload.get("terminal_state")
        return emit(
            {
                "status": f"already-{state}",
                "claim_id": args.claim_id,
                "terminal": str(terminal),
                "public_receipt": str(sealed) if state == "sealed" else str(history / "release.json"),
                "terminal_payload": terminal_payload,
            }
        )

    active.parent.mkdir(parents=True, exist_ok=True)
    try:
        active.mkdir()
    except FileExistsError:
        claim_path = active / "claim.json"
        current = (
            read_json(claim_path)
            if claim_path.is_file()
            else {"status": "claim-incomplete"}
        )
        return emit(
            {
                "status": "already-claimed",
                "claim_id": args.claim_id,
                "active_claim": str(active),
                "current": current,
            },
            3,
        )

    payload = {
        "status": "claimed",
        "kind": args.kind,
        "claim_id": args.claim_id,
        "source": str(source),
        "source_sha256": actual,
        "owner": args.owner,
        "claimed_at": now(),
    }
    claim_path = active / "claim.json"
    try:
        published, _ = publish_json_once(claim_path, payload)
        if not published:
            raise RuntimeError("claim record unexpectedly existed in new claim directory")
    except Exception:
        active.rmdir()
        raise
    return emit({**payload, "active_claim": str(active)})


def nonempty(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value.strip())
        and not re.fullmatch(r"<[^>]+>", value.strip())
    )


def file_error(files: list, role: str, source: Path) -> str | None:
    for item in files:
        if not isinstance(item, dict) or not nonempty(item.get("path")):
            return f"invalid-{role}"
        path = Path(item["path"])
        if not path.is_absolute() or not path.is_file() or path.samefile(source):
            return f"invalid-{role}-path"
        if digest(path) != item.get("sha256"):
            return f"{role}-hash-mismatch"
    return None


def hypothesis_error(receipt: dict, source: Path) -> str | None:
    """The frozen package, never the observed sign, defines the stopping rule."""
    required = {}
    for line in source.read_text("utf-8").splitlines():
        if not line.strip().startswith("- Hypothesis:"):
            continue
        match = re.fullmatch(r"- Hypothesis:\s*([\w.-]+)\s*\|\s*(report|require-support)", line.strip())
        if not match or match[1] in required:
            return "invalid-hypothesis-declaration"
        required[match[1]] = match[2]
    rows = receipt.get("hypotheses", [])
    if not isinstance(rows, list):
        return "invalid-hypotheses"
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not nonempty(row.get("id")):
            return "invalid-hypothesis"
        key = row["id"]
        if key not in required or key in seen:
            return "undeclared-or-duplicate-hypothesis"
        seen.add(key)
        if row.get("outcome") not in ("supported", "inconclusive", "contradicted"):
            return "invalid-hypothesis-outcome"
        if not nonempty(row.get("evidence")) or not nonempty(row.get("interpretation")):
            return "missing-hypothesis-evidence"
        if (required[key] == "require-support" and row["outcome"] != "supported"
                and receipt["domain_verdict"] == "continue"):
            return "unsupported-required-hypothesis"
    if seen != required.keys():
        return "missing-hypothesis"
    return None


def evidence_error(receipt: dict, source: Path) -> str | None:
    verdict = receipt["domain_verdict"]
    if verdict not in ("continue", "repair", "kill", "blocked"):
        return "invalid-domain-verdict"
    if receipt["status"] != "complete":
        if not nonempty(receipt.get("reason")) or not nonempty(receipt.get("next_action")):
            return "missing-stop-details"
        return None
    if verdict == "blocked":
        return "unresolved-domain-gate"

    readback = receipt["readback"]
    if not isinstance(readback, dict) or not nonempty(readback.get("artifact_index")):
        return "missing-index-readback"
    reviewers = re.findall(
        r"^[ \t]*- Acceptance reviewer:[ \t]*(.*)$", source.read_text("utf-8"), re.MULTILINE
    )
    reviewer = reviewers[0].strip() if reviewers else "self"
    if len(reviewers) > 1 or not reviewer:
        return "ambiguous-acceptance-reviewer"
    if reviewer == "self":
        reviewer = receipt["owner"]
    elif reviewer == receipt["owner"]:
        return "reviewer-must-differ-from-owner"
    if readback.get("reviewer") != reviewer or not nonempty(readback.get("review_evidence")):
        return "missing-or-mismatched-review"

    if not receipt["outputs"]:
        return "missing-output"
    inputs = receipt.get("inputs", [])
    if not isinstance(inputs, list):
        return "invalid-input"
    problem = file_error(inputs, "input", source) or file_error(
        receipt["outputs"], "output", source
    )
    if problem:
        return problem

    gates = set()
    for check in receipt["checks"]:
        if (
            not isinstance(check, dict)
            or not nonempty(check.get("gate"))
            or check.get("result") not in ("pass", "fail")
            or not nonempty(check.get("evidence"))
        ):
            return "invalid-check"
        if check["result"] == "fail" and verdict == "continue":
            return "failed-check-cannot-continue"
        gates.add(check["gate"])
    if not {"local", "falsifier", "project"} <= gates:
        return "missing-required-check"
    return hypothesis_error(receipt, source)


def validate_execution_receipt(
    receipt_source: Path,
    claim_id: str,
    owner: str,
    result: str,
    source_sha256: str,
    source: Path,
    kind: str,
) -> tuple[dict[str, object] | None, dict[str, object] | None]:
    if not receipt_source.is_file():
        return None, {
            "status": "blocked",
            "reason": "execution-receipt-not-found",
            "receipt": str(receipt_source),
        }
    try:
        raw = receipt_source.read_bytes()
        execution_receipt = json.loads(raw.decode("utf-8"))
        if not isinstance(execution_receipt, dict):
            raise TypeError("receipt must be an object")
    except (TypeError, ValueError):
        return None, {
            "status": "blocked",
            "reason": "execution-receipt-invalid-json",
            "receipt": str(receipt_source),
        }
    required = {
        "claim_id",
        "owner",
        "status",
        "source_sha256",
        "domain_verdict",
        "outputs",
        "checks",
        "readback",
    }
    missing = sorted(required - set(execution_receipt))
    if missing:
        return None, {
            "status": "blocked",
            "reason": "execution-receipt-schema-invalid",
            "missing_fields": missing,
        }
    expected = {
        "claim_id": claim_id,
        "owner": owner,
        "status": result,
        "source_sha256": source_sha256,
    }
    mismatches = {
        key: {"expected": value, "actual": execution_receipt.get(key)}
        for key, value in expected.items()
        if execution_receipt.get(key) != value
    }
    if mismatches:
        return None, {
            "status": "blocked",
            "reason": "execution-receipt-mismatch",
            "mismatches": mismatches,
        }
    if not isinstance(execution_receipt["outputs"], list) or not isinstance(
        execution_receipt["checks"], list
    ):
        return None, {
            "status": "blocked",
            "reason": "execution-receipt-schema-invalid",
            "detail": "outputs and checks must be lists",
        }
    if kind == "workpackage":
        reason = evidence_error(execution_receipt, source)
        if reason:
            return None, {"status": "blocked", "reason": reason}
    # Hash exactly the bytes that were validated.
    result_fields = {
        "domain_verdict": execution_receipt["domain_verdict"],
        "execution_receipt_sha256": hashlib.sha256(raw).hexdigest(),
    }
    if kind == "workpackage" and result == "complete" and execution_receipt.get("hypotheses"):
        result_fields["hypothesis_outcomes"] = {
            row["id"]: row["outcome"] for row in execution_receipt["hypotheses"]
        }
    return result_fields, None


def archive_active(active: Path, history: Path) -> tuple[bool, str | None]:
    history.parent.mkdir(parents=True, exist_ok=True)
    if history.exists():
        if active.exists():
            return False, "active-and-history-both-exist"
        return True, None
    if not active.exists():
        return False, "active-claim-missing"
    try:
        os.replace(active, history)
    except OSError as exc:
        return False, str(exc)
    return True, None


def seal(args: argparse.Namespace) -> int:
    if not valid_claim_id(args.claim_id):
        return emit(
            {"status": "blocked", "reason": "invalid-claim-id", "claim_id": args.claim_id},
            2,
        )
    state_root = args.state_root.resolve()
    active, sealed, terminal, history = claim_paths(state_root, args.claim_id)
    receipt_source = args.receipt.resolve()

    if terminal.is_file():
        terminal_payload = read_json(terminal)
        expected_receipt_hash = (
            digest(receipt_source) if receipt_source.is_file() else None
        )
        if (
            terminal_payload.get("terminal_state") != "sealed"
            or terminal_payload.get("owner") != args.owner
            or terminal_payload.get("status") != args.result
            or terminal_payload.get("execution_receipt_sha256")
            != expected_receipt_hash
        ):
            return emit(
                {
                    "status": "blocked",
                    "reason": "terminal-state-conflict",
                    "terminal": terminal_payload,
                },
                4,
            )
    else:
        claim_path = active / "claim.json"
        if not claim_path.is_file():
            return emit(
                {
                    "status": "blocked",
                    "reason": "active-claim-not-found",
                    "active_claim": str(active),
                },
                2,
            )
        current = read_json(claim_path)
        if current.get("owner") != args.owner:
            return emit(
                {
                    "status": "blocked",
                    "reason": "claim-owner-mismatch",
                    "expected_owner": current.get("owner"),
                    "actual_owner": args.owner,
                },
                3,
            )
        source = Path(str(current.get("source", "")))
        if not source.is_file():
            return emit(
                {
                    "status": "blocked",
                    "reason": "claimed-source-not-found",
                    "source": str(source),
                },
                2,
            )
        current_source_hash = digest(source)
        if current_source_hash != current.get("source_sha256"):
            return emit(
                {
                    "status": "blocked",
                    "reason": "claimed-source-changed",
                    "claimed_source_sha256": current.get("source_sha256"),
                    "current_source_sha256": current_source_hash,
                },
                2,
            )
        evidence, receipt_error = validate_execution_receipt(
            receipt_source,
            args.claim_id,
            args.owner,
            args.result,
            current_source_hash,
            source,
            current.get("kind", "workpackage"),
        )
        if receipt_error:
            return emit(receipt_error, 2)
        terminal_payload = {
            **current,
            "status": args.result,
            "terminal_state": "sealed",
            "terminal_at": now(),
            "execution_receipt": str(receipt_source),
            **evidence,
        }
        won, existing = publish_json_once(terminal, terminal_payload)
        if not won:
            if existing != terminal_payload:
                return emit(
                    {
                        "status": "blocked",
                        "reason": "terminal-state-conflict",
                        "terminal": existing,
                    },
                    4,
                )
            terminal_payload = existing

    published, existing_sealed = publish_json_once(sealed, terminal_payload)
    if not published and existing_sealed != terminal_payload:
        return emit(
            {
                "status": "blocked",
                "reason": "sealed-receipt-conflict",
                "receipt": str(sealed),
            },
            4,
        )
    archived, archive_error = archive_active(active, history)
    if not archived:
        return emit(
            {
                "status": "partial",
                "reason": "terminal-published-archive-incomplete",
                "terminal": str(terminal),
                "receipt": str(sealed),
                "archive_error": archive_error,
            },
            5,
        )
    return emit(
        {
            **terminal_payload,
            "terminal": str(terminal),
            "receipt": str(sealed),
            "claim_history": str(history),
        }
    )


def release(args: argparse.Namespace) -> int:
    if not valid_claim_id(args.claim_id):
        return emit(
            {"status": "blocked", "reason": "invalid-claim-id", "claim_id": args.claim_id},
            2,
        )
    state_root = args.state_root.resolve()
    active, _, terminal, history = claim_paths(state_root, args.claim_id)

    if terminal.is_file():
        terminal_payload = read_json(terminal)
        if (
            terminal_payload.get("terminal_state") != "released"
            or terminal_payload.get("owner") != args.owner
            or terminal_payload.get("release_reason") != args.reason
        ):
            return emit(
                {
                    "status": "blocked",
                    "reason": "terminal-state-conflict",
                    "terminal": terminal_payload,
                },
                4,
            )
    else:
        claim_path = active / "claim.json"
        if not claim_path.is_file():
            return emit(
                {
                    "status": "blocked",
                    "reason": "active-claim-not-found",
                    "active_claim": str(active),
                },
                2,
            )
        current = read_json(claim_path)
        if current.get("owner") != args.owner:
            return emit(
                {
                    "status": "blocked",
                    "reason": "claim-owner-mismatch",
                    "expected_owner": current.get("owner"),
                    "actual_owner": args.owner,
                },
                3,
            )
        terminal_payload = {
            **current,
            "status": "released",
            "terminal_state": "released",
            "terminal_at": now(),
            "release_reason": args.reason,
        }
        won, existing = publish_json_once(terminal, terminal_payload)
        if not won:
            if existing != terminal_payload:
                return emit(
                    {
                        "status": "blocked",
                        "reason": "terminal-state-conflict",
                        "terminal": existing,
                    },
                    4,
                )
            terminal_payload = existing

    archived, archive_error = archive_active(active, history)
    if not archived:
        return emit(
            {
                "status": "partial",
                "reason": "terminal-published-archive-incomplete",
                "terminal": str(terminal),
                "archive_error": archive_error,
            },
            5,
        )
    release_path = history / "release.json"
    published, existing_release = publish_json_once(release_path, terminal_payload)
    if not published and existing_release != terminal_payload:
        return emit(
            {
                "status": "partial",
                "reason": "release-receipt-conflict",
                "terminal": str(terminal),
                "release_receipt": str(release_path),
            },
            5,
        )
    return emit(
        {
            **terminal_payload,
            "terminal": str(terminal),
            "claim_history": str(history),
            "release_receipt": str(release_path),
        }
    )


def verify(args: argparse.Namespace) -> int:
    """Recheck one pinned dependency without creating or repairing any state."""

    def blocked(reason: str) -> int:
        return emit(
            {"status": "blocked", "eligible": False, "claim_id": args.claim_id, "reason": reason}, 2
        )

    if not valid_claim_id(args.claim_id):
        return blocked("invalid-claim-id")
    source = args.source.resolve()
    if not source.is_file() or digest(source) != args.expected_sha256:
        return blocked("source-hash-mismatch")
    active, sealed, terminal, history = claim_paths(args.state_root.resolve(), args.claim_id)
    if active.exists() or not all(p.is_file() for p in (terminal, sealed, history / "claim.json")):
        return blocked("seal-incomplete")
    record = read_json(terminal)
    original = read_json(history / "claim.json")
    if (
        record != read_json(sealed)
        or record.get("terminal_state") != "sealed"
        or record.get("claim_id") != args.claim_id
        or record.get("source") != str(source)
        or record.get("source_sha256") != args.expected_sha256
        or record.get("kind", "workpackage") != "workpackage"
        or not nonempty(record.get("owner"))
        or not nonempty(record.get("execution_receipt"))
        or original.get("status") != "claimed"
        or any(
            record.get(k) != original.get(k)
            for k in ("claim_id", "owner", "source", "source_sha256", "claimed_at", "kind")
        )
    ):
        return blocked("seal-identity-mismatch")
    status = record.get("status")
    if status not in ("complete", "partial", "blocked"):
        return blocked("invalid-execution-status")
    evidence, error = validate_execution_receipt(
        Path(record["execution_receipt"]),
        args.claim_id,
        record["owner"],
        status,
        args.expected_sha256,
        source,
        "workpackage",
    )
    if error:
        return blocked(error["reason"])
    if any(record.get(k) != v for k, v in evidence.items()):
        return blocked("execution-receipt-changed")
    outcomes = evidence.get("hypothesis_outcomes", {})
    if record.get("hypothesis_outcomes", {}) != outcomes:
        return blocked("execution-receipt-changed")
    unsupported = sorted(key for key in set(args.requires_support) if outcomes.get(key) != "supported")
    eligible = status == "complete" and record["domain_verdict"] == "continue" and not unsupported
    return emit(
        {
            "status": "verified",
            "claim_id": args.claim_id,
            "eligible": eligible,
            "execution_status": status,
            "evidence_status": "verified" if status == "complete" else "incomplete",
            "hypothesis_outcomes": outcomes,
            "unsupported_dependencies": unsupported,
            "domain_verdict": record["domain_verdict"],
            "execution_receipt": record["execution_receipt"],
        },
        0 if eligible else 3,
    )


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser()
    commands = root.add_subparsers(dest="command", required=True)

    claim_parser = commands.add_parser("claim")
    claim_parser.add_argument("--kind", choices=("workpackage", "decision"), default="workpackage")
    claim_parser.add_argument("--state-root", type=Path, required=True)
    claim_parser.add_argument("--claim-id", required=True)
    claim_parser.add_argument("--source", type=Path, required=True)
    claim_parser.add_argument("--expected-sha256", required=True)
    claim_parser.add_argument("--owner", required=True)
    claim_parser.set_defaults(handler=claim)

    verify_parser = commands.add_parser("verify", help="Check a sealed workpackage dependency")
    verify_parser.add_argument("--state-root", type=Path, required=True)
    verify_parser.add_argument("--claim-id", required=True)
    verify_parser.add_argument("--source", type=Path, required=True)
    verify_parser.add_argument("--expected-sha256", required=True)
    verify_parser.add_argument("--requires-support", action="append", default=[], metavar="ID")
    verify_parser.set_defaults(handler=verify)

    seal_parser = commands.add_parser("seal")
    seal_parser.add_argument("--state-root", type=Path, required=True)
    seal_parser.add_argument("--claim-id", required=True)
    seal_parser.add_argument("--owner", required=True)
    seal_parser.add_argument(
        "--result", choices=("complete", "partial", "blocked"), required=True
    )
    seal_parser.add_argument("--receipt", type=Path, required=True)
    seal_parser.set_defaults(handler=seal)

    release_parser = commands.add_parser("release")
    release_parser.add_argument("--state-root", type=Path, required=True)
    release_parser.add_argument("--claim-id", required=True)
    release_parser.add_argument("--owner", required=True)
    release_parser.add_argument("--reason", required=True)
    release_parser.set_defaults(handler=release)
    return root


def main() -> int:
    args = parser().parse_args()
    if hasattr(args, "owner") and not args.owner.strip():
        return emit({"status": "blocked", "reason": "missing-owner"}, 2)
    try:
        return args.handler(args)
    except (OSError, TypeError, ValueError) as exc:
        return emit({"status": "blocked", "reason": "unreadable-state", "detail": str(exc)}, 2)


if __name__ == "__main__":
    raise SystemExit(main())
