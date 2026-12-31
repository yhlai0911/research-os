import runpy
from pathlib import Path

import pytest


def test_joint_uncertainty():
    compare = runpy.run_path(str(Path(__file__).parents[1] /
        "profiles/econometrics/skills/orchestrators/research-econometrics/scripts/contrast.py"))["compare"]
    row = dict(first=2, second=2, se_first=0.5, se_second=2)
    assert "first_minus_second" not in compare(row)
    row["compatible"] = True
    assert "se_difference" not in compare(row)
    row["covariance"] = 0
    with pytest.raises(ValueError, match="justify"):
        compare(row)
    row.update(covariance=0.25, covariance_basis="synthetic joint model")
    assert compare(row)["se_difference"] == pytest.approx(3.75**0.5)
    row.update(covariance=2)
    with pytest.raises(ValueError, match="invalid"):
        compare(row)
    row.update(first=-0.0126853789, second=-0.341128098,
               se_first=0.032374226, se_second=0.16009234,
               covariance=-0.00177853156, covariance_basis="saved WTI paired fit")
    result = compare(row)
    assert result["first_minus_second"] == pytest.approx(0.32844272)
    assert result["se_difference"] == pytest.approx(0.173881313)


inspect = runpy.run_path(str(Path(__file__).parents[1] /
    "skills/primitives/research-knowledge-creator/scripts/check_learning.py"))["inspect"]


def test_external_learning():
    record = dict(failure="vote counting", owner="literature-landscape",
                  trigger="mixed significance", rule="compare estimands",
                  boundary="compatible estimates", handoff="independent review")
    record["sources"] = [dict(kind=k, url="https://example.org/"+k, version="fixture",
                             rights="synthetic", location="example", supports="test")
                         for k in ["skill","authority"]]
    record["cases"] = {k:dict(input=k, expected="revise", observed="revise", evidence="fixture")
                       for k in ["original","counterexample","transfer"]}
    assert inspect(record) == dict(reopen=[], independent_review_required=True)
    row = record["cases"]["transfer"]
    row["observed"] = "accept"
    assert inspect(record)["reopen"] == ["transfer"]
    row["input"] = " ORIGINAL "
    with pytest.raises(ValueError, match="duplicate"):
        inspect(record)
    record["sources"].pop()
    with pytest.raises(ValueError, match="authority"):
        inspect(record)
