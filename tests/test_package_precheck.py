"""Exercise planner-to-executor handoff using the same helper at each boundary."""

import json
import runpy
import subprocess
import sys

import pytest

from test_workpackage_gates import HELPER, Package, digest

api = runpy.run_path(str(HELPER))
plan = api["preflight_plan"]
verify = api["verified_execution"]


def cli(*args, code=0):
    cmd = [sys.executable, str(HELPER), *map(str, args)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    assert result.returncode == code, result.stdout + result.stderr
    return json.loads(result.stdout)


def write(path, package="WP01", blocked_by="none", extra="", *, crlf=False):
    text = (
        f"# {package}: 台灣產業\n- Status: ready\n- Version: 2\n- Immutable when ready: yes\n"
        f"- Blocked by: {blocked_by}\n- Acceptance reviewer: review-b\n{extra}"
    )
    path.write_text(text, encoding="utf-8", newline="\r\n" if crlf else "\n")
    return path


def row(path):
    key = path.read_text().split(":")[0][2:]
    sha = digest(path)
    return f"{key} v2 {sha} {key}-v2-{sha[:8]}-a1\n"


def test_plan_is_read_only_and_pins_exact_bytes(tmp_path):
    first = write(tmp_path / "1.md", extra="- Hypothesis: H1 | report\n", crlf=True)
    result = cli("preflight", "--source", first)
    assert result["claimed"] is False and result["index_row"] + "\n" == row(first)
    attempt = cli("preflight", "--source", first, "--attempt", "02")
    assert attempt["claim_id"] == result["claim_id"][:-1] + "02"
    second = write(tmp_path / "2.md", "WP02", "WP01", "- Requires support: WP01 H1\n")
    graph = tmp_path / "graph.md"
    graph.write_text(row(first) + row(second))
    other = tmp_path / "brief.md"
    other.write_text("# Brief\n- Status: ready\n")
    assert plan([other]) == []
    before = {p: p.read_bytes() for p in tmp_path.iterdir()}
    checked = cli("plan", "--index", graph, "--source", second, "--source", first)
    assert checked["claimed"] is False and checked["packages"] == plan([other, graph, first, second])
    root, successor = checked["packages"]
    assert root["source"] == str(first.resolve()) and root["index"] == str(graph.resolve())
    assert root["hypotheses"] == {"H1": "report"}
    assert successor["blocked_by"] == ["WP01"]
    assert successor["requires_support"] == {"WP01": ["H1"]}
    assert {p: p.read_bytes() for p in tmp_path.iterdir()} == before


@pytest.mark.parametrize(("bad", "reason"), [
    ("attempt WP01-v2-a1\n", "move-attempt-id-to-index"),
    (r"stop rule\n- Hypothesis: H1 | report", "literal-newline-in-package"),
    ("- Hypothesis: H1 | yes\n", "invalid-hypothesis-declaration"),
    ("- Hypothesis: H1 | report\n- Hypothesis: H1 | report\n", "invalid-hypothesis-declaration"),
    ("- Requires support: WP03 H1\n", "invalid-support-dependency"),
    ("- Acceptance reviewer: self\n", "ambiguous-acceptance-reviewer"),
    ("- Version: 3\n", "invalid-version"),
])
def test_bad_package_rejected_before_lock(tmp_path, bad, reason):
    source = write(tmp_path / "WP01.md", extra=bad)
    attempt = f"WP01-v2-{digest(source)[:8]}-a1"
    args = ("--source", source, "--expected-sha256", digest(source), "--claim-id", attempt)
    state = tmp_path / "absent"
    assert cli("preflight", *args, code=2)["reason"] == reason
    assert cli("claim", *args, "--state-root", state, "--owner", "A", code=2)["reason"] == reason
    assert not state.exists()


def test_block_wrong_owner_attempt_or_digest_before_claim(tmp_path):
    source = write(tmp_path / "WP01.md")
    state = tmp_path / "absent"
    args = ("claim", "--source", source, "--state-root", state)
    attempt = f"WP01-v2-{digest(source)[:8]}-a1"
    for sha, key, owner, reason in (
        (digest(source), "WP01-v2-a1", "A", "attempt-identity-mismatch"),
        (digest(source), attempt, "Review-B", "reviewer-must-differ-from-owner"),
        ("0" * 64, attempt, "A", "source-hash-mismatch"),
    ):
        actual = cli(*args, "--claim-id", key, "--owner", owner, "--expected-sha256", sha, code=2)
        assert actual["reason"] == reason
    assert not state.exists()


def test_incomplete_duplicate_or_stale_graph(tmp_path):
    first = write(tmp_path / "WP01.md")
    graph = tmp_path / "graph.md"
    graph.write_text(row(first))
    with pytest.raises(ValueError, match="missing-ready-source"):
        plan([graph])
    with pytest.raises(ValueError, match="missing-or-ambiguous-index-row"):
        plan([first])
    for text, reason in (
        (row(first) * 2, "ambiguous-index-row"),
        (row(first).replace(" v2 ", " v3 "), "index-version-mismatch"),
        (row(first).replace("-" + digest(first)[:8], ""), "attempt-identity-mismatch"),
        (row(first).replace(digest(first), "0" * 64), "source-hash-mismatch"),
    ):
        graph.write_text(text)
        with pytest.raises(ValueError, match=reason):
            plan([graph, first])


@pytest.mark.parametrize(("primary", "secondary", "extra", "reason"), [
    ("WP02", "WP01", "", "cyclic-dependencies"),
    ("none", "WP03", "", "missing-dependency"),
    ("none", "WP01", "- Requires support: WP01 H2\n", "undeclared-support"),
])
def test_depends_on_known_non_circular_premises(tmp_path, primary, secondary, extra, reason):
    first = write(tmp_path / "WP01.md", "WP01", primary, "- Hypothesis: H1 | report\n")
    second = write(tmp_path / "WP02.md", "WP02", secondary, extra)
    graph = tmp_path / "graph.md"
    graph.write_text(row(first) + row(second))
    with pytest.raises(ValueError, match=reason):
        plan([first, second, graph])


def test_legacy_index_and_inline_pin_are_checked(tmp_path):
    first = write(tmp_path / "one.md")
    attempt = row(first).split()[-1]
    pin = f"{attempt} 需 verify continue，SHA {digest(first)}"
    second = write(tmp_path / "two.md", "WP02", pin)
    graph = tmp_path / "index.md"
    graph.write_text(row(first).strip() + "，完成。\n" + row(second))
    assert plan([graph, second, first])[1]["blocked_by"] == ["WP01"]
    graph.write_text(graph.read_text().replace(attempt, attempt[:-1] + "2"))
    with pytest.raises(ValueError, match="stale-dependency"):
        plan([first, second, graph])


def test_report_does_not_give_successors_positive_support(tmp_path):
    task = Package(tmp_path)
    write(task.source, extra="- Hypothesis: H1 | report\n")
    task.sha = digest(task.source)
    attempt = cli("preflight", "--source", task.source)["claim_id"]
    task.data.update(claim_id=attempt, source_sha256=task.sha, hypotheses=[
        dict(id="H1", outcome="inconclusive", evidence="CI [-1, 2]", interpretation="uncertain")
    ])
    with pytest.raises(ValueError, match="seal-incomplete"):
        verify(task.source, attempt, task.sha)
    task.run("claim", attempt=attempt)
    task.run("seal", attempt=attempt)
    report = verify(task.source, attempt, task.sha)
    assert report == task.run("verify", attempt=attempt) and report["eligible"]
    finding = verify(task.source, attempt, task.sha, {"WP01": ["H1"]})
    assert finding == task.run("verify", attempt=attempt, support=["H1"], code=3)
    assert finding["unsupported_dependencies"] == ["H1"] and not finding["eligible"]
    task.output.write_text("5 records")
    with pytest.raises(ValueError, match="hash-mismatch"):
        verify(task.source, attempt, task.sha)
