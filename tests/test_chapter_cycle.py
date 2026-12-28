import hashlib
import json
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).parents[1] / "skills/primitives"
writer = runpy.run_path(str(ROOT / "research-writing/scripts/check_depth.py"))
step = runpy.run_path(str(ROOT / "research-workspace-contract/scripts/next_step.py"))["next_step"]
plan, check = writer["plan"], writer["check"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def draft(tmp_path, goal="master"):
    main, form = tmp_path / "main.tex", tmp_path / "map.json"
    row = plan(goal)
    row["goal_source"] = "turn 2"
    body = []
    for k, unit in row["sections"].items():
        unit.update(chapter=k, status="complete", anchor=f"{k} 的主要論證",
                    development=f"因此限制 {k} 的解釋", evidence="A, p.24",
                    assessment="cohort specific", objection="其他群體呢？", response="表二排除跨群推論")
        body.append(unit["anchor"] + "\n\n" + unit["development"])
    main.write_text("\\begin{document}\n" + "\n\n".join(body) + "\n\\end{document}")

    def report(target=goal):
        row["target_sha256"] = sha(main)
        form.write_text(json.dumps(row))
        return check(main, form, target)
    return main, row, report


@pytest.mark.parametrize("goal,n", [("undecided", 7), ("article", 7), ("capstone", 8),
                                     ("master", 10), ("doctoral", 11)])
def test_depth_varies_with_use(tmp_path, goal, n):
    _, row, report = draft(tmp_path, goal)
    result = report()
    assert len(result["locations"]) == n and not result["merit_verified"]
    assert result["coverage"] == "mapped"
    if goal != "doctoral":
        assert "originality" in report("doctoral")["open"]
    if goal == "master":
        del row["sections"]["synthesis"]
        assert report()["open"] == ["synthesis"]


def test_old_label_map_and_padding_do_not_count(tmp_path):
    main, row, report = draft(tmp_path, "article")
    del row["goal"]
    del row["sections"]["framework"]
    body = []
    for k, unit in row["sections"].items():
        unit["anchor"] = r"\label{" + k + "}"
        body.extend([r"\section{" + k + "}" + unit["anchor"], "無關段落。" * 1000])
    main.write_text("\\begin{document}\n" + "\n".join(body) + "\n\\end{document}")
    result = report()
    assert len(result["open"]) == 8
    assert result["locations"] == {} and result["coverage"] == "partial"


@pytest.mark.parametrize("replacement", [
    "% question 的主要論證", r"\section{question 的主要論證}", "Text. % question 的主要論證",
    r"\label{question 的主要論證}", r"\begin{table}question 的主要論證\end{table}",
    "question 的主要論證 question 的主要論證",
])
def test_non_prose_and_duplicated_quotes(tmp_path, replacement):
    main, _, report = draft(tmp_path)
    main.write_text(main.read_text().replace("question 的主要論證", replacement))
    assert report()["open"] == ["question"]


def test_included_chapter_and_single_paragraph(tmp_path):
    main, row, report = draft(tmp_path)
    source = main.read_text().split("\n", 1)[1].split(r"\end{document}")[0]
    chapter = tmp_path / "chapter.tex"
    chapter.write_text(source)
    main.write_text("\\begin{document}\n\\input{chapter}\n\\end{document}")
    for unit in row["sections"].values():
        unit.update(file="chapter.tex", sha256=sha(chapter))
    assert report()["open"] == []
    chapter.write_text(source.replace("\n\n", "\n"))
    with pytest.raises(ValueError, match="stale"):
        report()
    for unit in row["sections"].values():
        unit["sha256"] = sha(chapter)
    assert all("same_paragraph" in t["gaps"] for t in report()["repairs"])
    main.write_text("\\begin{document}\n% \\input{chapter}\n\\end{document}")
    with pytest.raises(ValueError, match="linked"):
        report()


def ready(goal):
    r = dict(destination="paper", paper_goal=goal, goal_source="turn 1",
             interest="reading", use_or_stage="existing data", checks={})
    for key in ("direction", "scan", "topic"):
        r[key] = dict(basis=step(r)["basis"], by="user", source="turn 2",
                      choice="cohort", literature="review", data="source")
    for k in ("literature", "evidence", "design", "analysis"):
        r["checks"][k] = dict(basis=step(r)["basis"], status="checked", receipt=k)
    return r


def test_resume_repair_and_reopen(tmp_path):
    r = ready("master")
    _, row, report = draft(tmp_path)
    sections = row["sections"]
    sections["debate"].update(status="blocked", next="Need access")
    sections["procedure"].update(status="partial", next="Trace exclusion in §3")
    r["checks"]["writing"] = dict(basis=step(r)["basis"], status="developing",
                                  receipt="v1.tex", depth=report())
    r = json.loads(json.dumps(r))
    attempt = step(r)
    assert attempt["function"] == "procedure" and attempt["prompt"] == "Trace exclusion in §3"
    w = r["checks"]["writing"]
    w["last_attempt"] = attempt["attempt"]
    assert step(r)["action"] == "reconcile"
    sections["procedure"]["status"] = "complete"
    w["depth"] = report()
    assert step(r)["action"] == "blocked"
    sections["debate"]["status"] = "complete"
    w["depth"] = report()
    assert step(r)["stage"] == "writing"
    w["status"] = "checked"
    assert step(r)["stage"] == "review"
    r["checks"]["review"] = dict(basis=step(r)["basis"], status="checked", receipt="delta passed")
    rev = r["checks"]["review"]
    assert step(r)["action"] == "reconcile"
    for k in ("ledger_sha256", "target_sha256"):
        rev[k] = w["depth"][k]
    assert step(r)["action"] == "repair"
    rev["synthesis"] = "§3 handles the main confound. §6 limits the claim to the cohort."
    assert step(r)["stage"] == "readback"
    w["depth"]["target_sha256"] = "c"*64
    assert step(r)["action"] == "reconcile"
    r["paper_goal"] = "doctoral"
    assert step(r)["stage"] == "direction" and step(r)["action"] == "reconcile"


def test_explicit_note_keeps_narrow_scope():
    r = ready("note")
    for k in ("writing", "review"):
        r["checks"][k] = dict(basis=step(r)["basis"], status="checked", receipt=k)
    assert step(r)["stage"] == "readback"
