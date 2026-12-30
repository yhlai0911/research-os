"""A review can trigger a plan repair. It cannot change a frozen premise."""
from copy import deepcopy

import pytest

from test_continuity import d


def graph(version):
    def package(name, requires):
        return dict(package_id=name, reviewer="self", source=f"{name}-{version}.md",
                    claim_id=f"{name}-{version}", version=version, index=f"index-{version}.md",
                    hypotheses={"H": "require-support"}, blocked_by=list(requires), requires_support=requires)
    return [package("data", {}), package("analysis", {"data": ["H"]})]


def journal():
    packages = graph("1")
    agenda = dict(seq=1, lifecycle=4, need="packages", status="finish", depends=[],
                  result=dict(packages=packages))
    run = dict(seq=2, actor="A", need="execute", status="finish", depends=[1], package=packages[0],
               result=dict(execution=dict(eligible=True, execution_receipt="sealed.json",
                                          diagnostics=dict(issues=[{"id": "m1"}]),
                                          hypothesis_outcomes={"H": "supported"})))
    repair = dict(seq=3, need="method", status="finish", repair_for=2, depends=[1, 2],
                  result=dict(repair=dict(source="response.json",
                                          decisions=[dict(id="m1", action="limit", claim="snapshot only")])))
    panel = dict(seq=4, need="challenge", status="finish", assesses=3, depends=[1, 2, 3],
                 result=dict(panel=dict(verdict="pass"), assessment=dict(
                     verdict="pass", restricted=True, files={"reader.json": "hash"},
                     decisions=[dict(id="m1", finding="cannot reconstruct vintages", decision="accept-limit")])))
    return {t["seq"]: t for t in (agenda, run, repair, panel)}


def route(tasks, stale=()):
    return d.continuation.empirical(tasks, list(tasks.values()), None, stale)


def test_handoff_replans_without_consuming_restricted_evidence(tmp_path, monkeypatch):
    tasks = journal()
    step = route(tasks)
    assert step["action"] == "inspect" and step["need"] == "packages"
    assert step["required"] == "replan-limited-dependency"
    assert step["depends"] == [1, 2, 3, 4] and "reader.json" in step["files"]
    new = graph("2")
    monkeypatch.setattr(d.continuation, "plan", lambda root, files: new)

    def finish():
        return d.continuation.verify_delivery(tmp_path, step, {}, tasks, "journal")

    for p in new:
        (tmp_path / p["source"]).write_text("m1 snapshot only", encoding="utf8")
    assert finish()["packages"] == new
    frozen = deepcopy(new)
    for field, value in (("requires_support", {}), ("hypotheses", {"H": "report"}), ("reviewer", "new"),
                         ("version", "1"), ("index", "index-1.md"), ("claim_id", "analysis-1")):
        new[1][field] = value
        with pytest.raises(ValueError):
            finish()
        new[:] = deepcopy(frozen)
    (tmp_path / new[1]["source"]).write_text("m1 without the limit", encoding="utf8")
    with pytest.raises(ValueError, match="remaining claim"):
        finish()
    new.pop()
    with pytest.raises(ValueError, match="retain every"):
        finish()


def test_no_replanning_loop_or_route_around_an_adverse_result():
    tasks = journal()
    assert route(tasks, [4])["required"] == "repair-results"
    tasks[1]["limited_replan"] = {"prior": True}
    assert route(tasks)["required"] == "unsupported-dependency"
    del tasks[1]["limited_replan"]
    tasks[2]["result"]["execution"]["hypothesis_outcomes"]["H"] = "not-supported"
    assert route(tasks)["required"] == "unsupported-dependency"
    tasks[2]["result"]["execution"]["hypothesis_outcomes"]["H"] = "supported"
    tasks[3]["result"]["repair"]["decisions"][0]["action"] = "withdraw"
    assert route(tasks)["required"] == "unsupported-dependency"
