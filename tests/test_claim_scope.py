"""Schema exercises only. A structurally valid receipt is not a methods review."""
import pytest

from test_continuity import d

scope = d.admission.claim_scope


def comparison(lens="description"):
    claim = {key: f"test {key}" for key in (scope.COMMON + " " + scope.BY_LENS[lens]).split()}
    claim.update(lens=lens, strongest_rival="Rival")
    return {"claim": claim, "selected": "Baseline", "methods": [{"name": "Baseline"}, {"name": "Rival"}]}


def receipts(lens="description"):
    review = {"id": "B", "disposition": "offer", "lens": lens}
    other = dict(review, id="A", lens="identification")
    return {"screen": {"reviews": [other, review]}, "comparison": comparison(lens)}


@pytest.mark.parametrize("lens", sorted(d.admission.contrast.LENSES))
def test_every_screened_lens_has_distinct_obligations(lens):
    prior = receipts(lens)
    doc = prior["comparison"]
    scope.verify(doc, "comparison", prior.__getitem__, "B")
    for key in (scope.COMMON + " " + scope.BY_LENS[lens]).split():
        with pytest.raises(ValueError):
            scope.verify(dict(doc, claim=dict(doc["claim"], **{key: "待補"})), "comparison",
                         prior.__getitem__, "B")


@pytest.mark.parametrize("change", [
    {"strongest_rival": "Baseline"}, {"strongest_rival": "Imaginary"},
    {"decision_rule": "test distinguishing test"}, {"decision_rule": "Rival"},
    {"information_loss": []}, {"lens": "prediction", "time_order": "past", "out_of_sample": "future"},
])
def test_no_lens_switch_unexamined_rival_or_repeated_checks(change):
    prior = receipts()
    doc = prior["comparison"]
    doc["claim"].update(change)
    with pytest.raises(ValueError):
        scope.verify(doc, "comparison", prior.__getitem__, "B")


def test_preserve_decision_rule_and_independent_negative_verdict():
    prior = receipts("prediction")
    claim = prior["comparison"]["claim"]
    rule = claim["decision_rule"]
    read = prior.__getitem__
    scope.verify({"claim": claim.copy()}, "brief", read, "B")
    with pytest.raises(ValueError):
        scope.verify({"claim": dict(claim, out_of_sample="in sample")}, "brief", read, "B")
    scope.verify({"decision_rule": rule}, "challenge", read, "B")
    reviews = [{"id": "B", "lens": "prediction"}]
    defense = dict(reviews=reviews, verdict="recommend", decision_rule=rule, rival_assessment="assessment")
    scope.verify(defense, "defense", read, "B")
    for stage in ("challenge", "defense"):
        with pytest.raises(ValueError):
            scope.verify(dict(defense, decision_rule="changed"), stage, read, "B")
    for changes in ({"reviews": [{"id": "B", "lens": "identification"}]},
                    {"rival_assessment": rule}, {"rival_assessment": None}):
        with pytest.raises(ValueError):
            scope.verify({**defense, **changes}, "defense", read, "B")
    # The admission validator still checks reason, reviews and the return destination.
    scope.verify({"verdict": "revise", "return_to": "comparison"}, "defense", read, "B")
