"""Synthetic research menus. Check scope links and routing, never topic keywords."""
import pytest

from test_admission import evidence
from test_continuity import call  # noqa: F401
from test_guided_recovery import study  # noqa: F401


FIXED = ["teacher turnover", "panel data"]


@pytest.fixture
def designs(call, study):
    _, step, _ = study
    call("intake", "journal teacher turnover using panel data", requirements=FIXED, deliverable="paper")
    for stage in ("landscape", "gaps", "access"):
        step(stage, level="journal")
    docs = evidence()
    options, screen = docs["options"], docs["screen"]
    for option in options["options"]:
        option["requirements"] = [
            dict(requirement=FIXED[0], status="addressed", reason="Observe departures from teaching."),
            dict(requirement=FIXED[1], status="addressed", reason="Link teachers across years."),
        ]
    for review in screen["reviews"]:
        review["venue"] = "local journal remit"
        review["requirements"] = [
            dict(requirement=FIXED[1], status="addressed", reason="Stable IDs in annual registers."),
            dict(requirement=FIXED[0], status="addressed", reason="Transfers are excluded from exits."),
        ]
    return options, screen


@pytest.mark.parametrize("fixed", [[" "], ["journal"], ["Panel data"], ["panel data", "panel data"]])
def test_only_verbatim_direction_excerpts(call, fixed):
    with pytest.raises(ValueError, match="requirement"):
        call("intake", "journal teacher turnover using panel data", requirements=fixed, deliverable="paper")
    with pytest.raises(ValueError, match="lifecycle"):
        call("intake", "master teacher turnover using panel data", requirements=FIXED)
    assert not call("history")


def test_cover_every_excerpt_on_both_sides_even_for_a_reject(study, designs):
    _, step, _ = study
    options, screen = designs
    mapping = options["options"][0].pop("requirements")
    with pytest.raises(ValueError, match="requirements"):
        step("options", options, level="journal")
    options["options"][0]["requirements"] = mapping
    step("options", options, level="journal")
    rejected = screen["reviews"][1]
    rejected["disposition"] = "return"
    screen["single_survivor"] = "Alternate design lacks annual identifiers."
    checks = rejected["requirements"]
    for invalid in (checks[:-1], [checks[0]] * 2, [checks[0], dict(checks[1], requirement="attrition")],
                    [checks[0], dict(checks[1], status="yes")], [checks[0], dict(checks[1], reason="")]):
        rejected["requirements"] = invalid
        with pytest.raises(ValueError, match="requirement|reason"):
            step("screen", screen, level="journal")


@pytest.mark.parametrize("side", ["options", "screen"])
def test_one_sided_scope_failure_filters_actual_offers(call, study, designs, side):
    _, step, _ = study
    options, screen = designs
    # A matching title cannot rehabilitate an unsupported mapping.
    options["options"][1]["title"] = "Teacher turnover using panel data"
    if side == "options":
        options["options"][1]["requirements"][1].update(status="uncertain", reason="ID format changed.")
    else:
        screen["reviews"][1]["requirements"][0].update(status="incompatible", reason="No linked records.")
    step("options", options, level="journal")
    with pytest.raises(ValueError, match="surviving"):
        step("screen", screen, level="journal")
    screen["single_survivor"] = "Only the first register supplies reliable links."
    with pytest.raises(ValueError, match="recommendation"):
        step("screen", dict(screen, recommendation="B"), level="journal")
    result = step("screen", screen, level="journal")
    assert result["receipt"]["scope_issues"][0]["stage"] == side
    assert result["receipt"]["reviews"] == screen["reviews"]
    assert call("status")["admission"]["options"] == ["A"]
    with pytest.raises(ValueError, match="ineligible"):
        call("ask", "Choose A or B.", learner="learner", task=result["task"])
    ask = call("ask", "Choose A or decline.", learner="learner", task=result["task"])
    reply = call("reply", "B", task=ask["seq"], actor="learner")
    with pytest.raises(ValueError, match="reviewed"):
        call("select", "B", task=reply["seq"])
    ask = call("ask", "Choose A or decline.", learner="learner", task=result["task"])
    reply = call("reply", "A", task=ask["seq"], actor="learner")
    call("select", "A", task=reply["seq"])
    assert call("briefing")["briefing"]["selection_evidence"]["requirements"] == FIXED


@pytest.mark.parametrize("return_to", ["options", "access"])
def test_empty_intersection_keeps_scope_and_returns_to_research(call, study, designs, return_to):
    _, step, _ = study
    options, screen = designs
    options["options"][0]["requirements"][0].update(status="incompatible", reason="Only transfers observed.")
    screen["reviews"][1]["requirements"][0].update(status="uncertain", reason="Panel links not tested.")
    if return_to == "access":
        screen.update(verdict="revise", return_to="access", reason="Probe a different register.")
    step("options", options, level="journal")
    result = step("screen", screen, level="journal")
    assert not result["receipt"]["eligible"]
    state = call("status")
    assert state["admission"]["next"] == return_to and not state["admission"]["options"]
    assert state["frontier"]["action"] == "inspect" and not state["waiting"]
    task = call("advance", "", actor="author")
    assert task["stage"] == return_to and task["automatic"]
    assert task["briefing"]["requirements"] == FIXED
    for detail in ("Only transfers observed.", "Panel links not tested.", screen["reason"]):
        assert detail in task["briefing"]["revisit"]["reason"]
