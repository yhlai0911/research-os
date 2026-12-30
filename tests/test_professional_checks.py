"""Subject and method checks compose without silently changing the study."""

import hashlib
import json
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "skills/primitives/research-workspace-contract/scripts"
METHOD = ROOT / "profiles/econometrics/skills/orchestrators/research-econometrics"
CHECKS = sorted((ROOT / "profiles").glob("*/skills/*/*/assets/professional-checks.json"))
AUDIT = runpy.run_path(str(METHOD / "scripts/duration_audit.py"))["audit"]
INPUT = (METHOD / "assets/duration-input.json").read_bytes()


def test_professional_checks_have_distinct_ids_and_usable_guides():
    seen = set()
    for path in CHECKS:
        app = path.parents[1]
        content = json.loads(path.read_text())
        stages = {stage for item in content["criteria"] for stage in item["stages"]}
        assert stages == {"idea", "literature", "data", "topic", "design", "analysis", "writing", "review"}
        tracks = json.loads((app / "references/discipline.json").read_text())["tracks"]
        for specialist in content["specialists"]:
            assert specialist["id"] in tracks
            assert (app / specialist["guide"]).read_text().strip()
        for group in [content, *content["specialists"]]:
            for item in group["criteria"]:
                assert item["id"] not in seen
                seen.add(item["id"])
                assert item["requirement"].strip() and item["retest"].strip()


@pytest.mark.parametrize(("text", "expected"), [
    ("ACD estimator", {"duration"}),
    ("MACD indicator", set()),
    ("期貨與自我迴歸條件存續", {"derivatives", "duration"}),
    ("時間序列", {"time-series"}),
    ("假設檢定", {"statistics"}),
    ("機器學習", {"prediction"}),
    ("檔案研究", {"archive"}),
    ("測量恆等", {"psychometrics"}),
])
def test_specialist_topic_cues(text, expected):
    matches = runpy.run_path(str(CONTRACT / "application_contract.py"))["matches"]
    detected = {entry["id"] for path in CHECKS
                for entry in json.loads(path.read_text())["specialists"]
                if matches(text, entry["cues"])}
    assert detected == expected


def test_duration_arithmetic_preserves_scales_and_separates_moments():
    report = AUDIT(INPUT)
    assert report["input_sha256"] == hashlib.sha256(INPUT).hexdigest()
    assert report["criteria"] == ["ACD-003", "ACD-004"]
    assert report["flagged"] == 1
    linear, shifted = report["rows"]
    assert linear["next_mean_D"] == pytest.approx(2.6)
    assert linear["stationary_mean_D"] == pytest.approx(2)
    assert linear["second_moment_factor"] == pytest.approx(0.68)
    assert linear["flags"] == []
    assert shifted["duration_intercept"] == pytest.approx(0.35)
    assert shifted["stationary_mean_D"] == pytest.approx(3.5)
    assert shifted["next_mean_D"] == pytest.approx(2.25)
    assert shifted["probability_D_equals_one"] == pytest.approx(3.5**-0.5)
    assert shifted["second_moment_factor"] == pytest.approx(1.13)
    assert shifted["flags"] == ["finite-stationary-variance-condition-failed"]


def test_no_finite_mean_claim_at_boundary():
    data = json.loads(INPUT)
    data["rows"][0].update(alpha=0.4, beta=0.6)
    row = AUDIT(json.dumps(data).encode())["rows"][0]
    assert row["stationary_mean_D"] is None
    assert "finite-stationary-mean-condition-failed" in row["flags"]
    assert "check-unrounded-coefficients-near-boundary" in row["flags"]


@pytest.mark.parametrize("patch", [
    {"id": "synthetic-1"}, {"source": " "}, {"family": "log-acd"},
    {"omega": 0}, {"alpha": -0.001}, {"kappa": float("nan")},
    {"innovation_variance": 1}, {"duration": 1.5}, {"state": 1}, {"beta": True},
])
def test_invalid_or_ambiguous_fits_fail(patch):
    data = json.loads(INPUT)
    data["rows"][1].update(patch)
    with pytest.raises(ValueError):
        AUDIT(json.dumps(data).encode())


def test_duplicate_columns_fail():
    with pytest.raises(ValueError, match="duplicate JSON field"):
        AUDIT(INPUT.replace(b'"beta":', b'"beta": 0.5, "beta":'))
