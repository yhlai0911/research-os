from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
HELPER = SKILLS / "primitives/research-workspace-contract/scripts/atomic_claim.py"
TEMPLATE = SKILLS / "orchestrators/research-5-run/assets/execution-receipt.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Package:
    def __init__(self, root, reviewer="review-b"):
        self.root = root
        self.source = root / "WP-01.md"
        self.source.write_text(f"# WP-01\n- Acceptance reviewer: {reviewer}\n")
        self.sha = digest(self.source)
        self.input = root / "sample.csv"
        self.input.write_text("id\n1\n2\n3\n4\n")
        self.output = root / "counts.txt"
        self.output.write_text("4 records")
        self.receipt = root / "run.json"
        self.data = json.loads(TEMPLATE.read_text())
        self.data.update(
            claim_id="WP-01-a01",
            source_sha256=self.sha,
            owner="agent-a",
            status="complete",
            domain_verdict="continue",
            inputs=[{"path": str(self.input), "sha256": digest(self.input)}],
            outputs=[{"path": str(self.output), "sha256": digest(self.output)}],
            readback={
                "artifact_index": "coverage v1",
                "reviewer": reviewer,
                "review_evidence": "review B, count verified",
            },
        )
        for check in self.data["checks"]:
            check["result"] = "pass"
            check["evidence"] = "4 out of 4 present"

    def run(self, command, *, attempt="WP-01-a01", owner="agent-a", code=0, kind=None, support=()):
        args = [
            sys.executable,
            str(HELPER),
            command,
            "--state-root",
            str(self.root),
            "--claim-id",
            attempt,
        ]
        if command in ("claim", "verify"):
            args += ["--source", str(self.source), "--expected-sha256", self.sha]
        if kind:
            args += ["--kind", kind]
        for key in support:
            args += ["--requires-support", key]
        if command != "verify":
            args += ["--owner", owner]
        if command == "release":
            args += ["--reason", "handover"]
        if command == "seal":
            self.receipt.write_text(json.dumps(self.data))
            args += ["--receipt", str(self.receipt), "--result", self.data["status"]]
        result = subprocess.run(args, check=False, capture_output=True, text=True, timeout=10)
        if code is not None:
            assert result.returncode == code, result.stdout + result.stderr
        return json.loads(result.stdout)


@pytest.fixture
def claimed(tmp_path):
    package = Package(tmp_path)
    assert package.run("claim")["status"] == "claimed"
    return package


@pytest.mark.parametrize("mode", ["require-support", "report"])
def test_signed_rules_and_claim_specific_readiness(tmp_path, mode):
    task = Package(tmp_path)
    with task.source.open("a") as f:
        f.write(f"- Hypothesis: H1 | {mode}\n- Hypothesis: H2 | report\n")
    task.sha = digest(task.source)
    task.data["source_sha256"] = task.sha
    task.run("claim")
    assert task.run("seal", code=2)["reason"] == "missing-hypothesis"
    item = {"id": "H1", "outcome": "inconclusive", "evidence": "CI [-2, 3]",
            "interpretation": "No directional finding"}
    task.data["hypotheses"] = [item, item]
    assert task.run("seal", code=2)["reason"] == (
        "unsupported-required-hypothesis" if mode == "require-support" else "undeclared-or-duplicate-hypothesis"
    )
    task.data["hypotheses"][1] = dict(item, id="H2", outcome="supported",
                                     evidence="CI [1, 2]", interpretation="positive")
    if mode == "require-support":
        assert task.run("seal", code=2)["reason"] == "unsupported-required-hypothesis"
        task.data["domain_verdict"] = "kill"
        task.data["checks"][1]["result"] = "fail"
    task.run("seal")
    result = task.run("verify", code=0 if mode=="report" else 3)
    assert result["execution_status"] == "complete" and result["evidence_status"] == "verified"
    assert result["hypothesis_outcomes"] == {"H1":"inconclusive","H2":"supported"}
    assert task.run("verify", code=3, support=["H1","H2"])["unsupported_dependencies"] == ["H1"]
    assert task.run("verify", code=3, support=["unknown"])["eligible"] is False
    if mode == "report":
        assert task.run("verify", support=["H2"])["eligible"] is True


def test_legacy_receipt_does_not_assert_positive_evidence(claimed):
    claimed.run("seal")
    assert claimed.run("verify", support=["H1"], code=3)["hypothesis_outcomes"] == {}


def test_attempt_ids_do_not_bypass_ownership(tmp_path):
    package = Package(tmp_path)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(
                lambda i: package.run("claim", attempt=f"a{i}", owner=f"agent-{i}", code=None),
                [1, 2],
            )
        )
    assert sorted(r["status"] for r in results) == ["already-claimed", "claimed"]
    winner = next(r for r in results if r["status"] == "claimed")
    package.run("release", attempt=winner["claim_id"], owner=winner["owner"])
    assert package.run("claim", attempt="a3")["status"] == "claimed"


def test_verify_is_read_only_and_complete_cannot_be_reclaimed(claimed):
    assert claimed.run("verify", code=2)["reason"] == "seal-incomplete"
    claimed.run("seal")

    def snapshot():
        return {
            p: (p.stat().st_mtime_ns, digest(p) if p.is_file() else None)
            for p in claimed.root.rglob("*")
        }

    before = snapshot()
    assert claimed.run("verify")["eligible"] is True
    assert before == snapshot()
    retry = claimed.run("claim", attempt="WP-01-a02")
    assert retry["status"] == "already-sealed"
    assert retry["claim_id"] == "WP-01-a01"


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("outputs", [], "missing-output"),
        ("outputs", [None], "invalid-output"),
        ("checks", [], "missing-required-check"),
        ("checks", ["passed"], "invalid-check"),
        ("readback", {}, "missing-index-readback"),
        ("domain_verdict", "unknown", "invalid-domain-verdict"),
        ("domain_verdict", "blocked", "unresolved-domain-gate"),
        ("status", "blocked", "missing-stop-details"),
    ],
)
def test_incomplete_evidence_preserves_active_claim(claimed, field, value, reason):
    claimed.data[field] = value
    assert claimed.run("seal", code=2)["reason"] == reason
    assert not (claimed.root / ".terminals").exists()
    assert claimed.run("claim", code=3)["status"] == "already-claimed"


def test_named_reviewer_cannot_be_replaced_with_self_review(claimed):
    claimed.data["readback"]["reviewer"] = "agent-a"
    assert claimed.run("seal", code=2)["reason"] == "missing-or-mismatched-review"


def test_decision_seal_does_not_clear_workpackage_dependency(tmp_path):
    decision = Package(tmp_path)
    decision.run("claim", kind="decision")
    decision.data.update(domain_verdict="resolved", checks=["answer recorded"])
    decision.run("seal")
    assert decision.run("verify", code=2)["reason"] == "seal-identity-mismatch"


def test_template_text_does_not_count_as_evidence(claimed):
    claimed.data["checks"][0]["evidence"] = "<observation vs threshold and pointer>"
    assert claimed.run("seal", code=2)["reason"] == "invalid-check"


def test_executor_cannot_take_named_review_role(tmp_path):
    package = Package(tmp_path, reviewer="agent-a")
    package.run("claim")
    assert package.run("seal", code=2)["reason"] == "reviewer-must-differ-from-owner"


@pytest.mark.parametrize("verdict", ["repair", "kill"])
def test_negative_results_are_preserved_without_advancing(claimed, verdict):
    claimed.data["checks"][-1]["result"] = "fail"
    assert claimed.run("seal", code=2)["reason"] == "failed-check-cannot-continue"
    claimed.data["domain_verdict"] = verdict
    assert claimed.run("seal")["status"] == "complete"
    outcome = claimed.run("verify", code=3)
    assert outcome["domain_verdict"] == verdict and outcome["eligible"] is False


@pytest.mark.parametrize("status", ["partial", "blocked"])
def test_stopped_attempts_can_resume_without_inventing_evidence(claimed, status):
    claimed.data.update(
        status=status,
        domain_verdict="blocked",
        outputs=[],
        checks=[],
        readback={},
        reason="access missing",
        next_action="owner obtains access",
    )
    claimed.run("seal")
    assert claimed.run("verify", code=3)["eligible"] is False
    assert claimed.run("claim", attempt="WP-01-a02")["status"] == "claimed"


@pytest.mark.parametrize(
    ("target", "reason"),
    [
        ("input", "input-hash-mismatch"),
        ("output", "output-hash-mismatch"),
        ("source", "source-hash-mismatch"),
        ("receipt", "execution-receipt-changed"),
        ("public", "seal-identity-mismatch"),
        ("archive", "seal-incomplete"),
    ],
)
def test_readback_rechecks_files(claimed, target, reason):
    seal = claimed.run("seal")
    if target == "public":
        Path(seal["receipt"]).write_text("{}")
    elif target == "archive":
        Path(seal["claim_history"]).rename(claimed.root / "moved")
    else:
        path = getattr(claimed, target)
        path.write_bytes(path.read_bytes() + b" ")
    assert claimed.run("verify", code=2)["reason"] == reason
