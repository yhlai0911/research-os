"""Keep the reviewed question, rival method and decision rule aligned before execution."""
import re
import unicodedata


COMMON = "lens unit population limit uncertainty strongest_rival distinguishing_test decision_rule"
BY_LENS = {
    "description": "measurement_value information_loss",
    "measurement": "validity reliability",
    "association": "dependence alternative_explanation",
    "prediction": "time_order out_of_sample",
    "mechanism": "process_trace competing_pathway",
    "identification": "counterfactual confounding",
    "decision": "loss_function constraints",
    "interpretation": "context negative_case",
    "theory": "premises counterexample",
    "design": "requirements failure_case",
    "replication": "reference_result tolerance",
}


def _normalized(text):
    if not isinstance(text, str):
        return ""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).casefold())


def _require(row, fields):
    for key in fields.split():
        if not isinstance(row, dict) or _normalized(row.get(key)) in {
                "", "todo", "tbd", "na", "none", "unknown", "待補", "待定", "不適用"}:
            raise ValueError("explain claim scope: " + key)


def _comparison(doc, screen, choice):
    claim = doc.get("claim")
    _require(claim, COMMON)
    lens = claim["lens"]
    review = next((r for r in screen["reviews"] if r["id"] == choice), None)
    if (not review or review["disposition"] != "offer" or lens not in BY_LENS
            or review.get("lens") != lens):
        raise ValueError("match the independently screened lens or reopen the question")
    _require(claim, BY_LENS[lens])
    _require(doc, "selected")
    methods = doc.get("methods")
    if not isinstance(methods, list):
        raise ValueError("supply methods for the claim comparison")
    for method in methods:
        _require(method, "name")
    names = {method["name"] for method in methods}
    if (doc["selected"] not in names or claim["strongest_rival"] not in names
            or _normalized(doc["selected"]) == _normalized(claim["strongest_rival"])):
        raise ValueError("name a distinct strongest_rival from the compared methods")
    checks = ("distinguishing_test decision_rule " + BY_LENS[lens]).split()
    values = {_normalized(claim[key]) for key in checks}
    if len(values) != len(checks) or values.intersection(map(_normalized, names)):
        raise ValueError("explain the distinguishing test, decision rule and lens checks separately")


def verify(doc, stage, prior, choice):
    """Check receipt consistency. The reviewer still assesses scientific sufficiency."""
    if stage == "comparison":
        _comparison(doc, prior("screen"), choice)
        return
    if stage == "defense" and doc.get("verdict") == "revise":
        # A rejection must remain possible even when the claim itself is unsound.
        return
    claim = prior("comparison")["claim"]
    if stage == "brief":
        if doc.get("claim") != claim:
            raise ValueError("carry the exact claim or reopen comparison")
        return
    if doc.get("decision_rule") != claim["decision_rule"]:
        raise ValueError("challenge and review the commissioned decision_rule")
    if stage == "defense":
        _require(doc, "rival_assessment")
        if _normalized(doc["rival_assessment"]) in {
                _normalized(claim[k]) for k in ("strongest_rival", "distinguishing_test", "decision_rule")}:
            raise ValueError("judge the rival against the proposed test")
        reviews = doc.get("reviews")
        if (not isinstance(reviews, list) or len(reviews) != 1 or not isinstance(reviews[0], dict)
                or reviews[0].get("id") != choice or reviews[0].get("lens") != claim["lens"]):
            raise ValueError("review the commissioned claim lens or return for repair")
