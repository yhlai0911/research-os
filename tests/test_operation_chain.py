"""A retry must clear exactly one operation, without deleting earlier failures."""
import json
import subprocess
import sys

import pytest

from test_mission_controls import M, P


def event(uid, state, parent=None):
    e = dict(id=str(uid), state=state, need="guide", skill="research-assistant", actor="a",
             input="dataset1@2026-01-01", mode="guided", why="novice request", handoff="check")
    if parent is not None:
        e["previous"] = str(parent)
    return e


def complete(root, uid, previous):
    output = root / f"{uid}.out"
    output.write_text(f"result {uid}")
    execution = dict(event(uid, "executed", previous), instruction_sha256=M["digest"](
        P/"research-assistant/SKILL.md"), operation="produce", interface="followthrough",
        output=output.name, output_sha256=M["digest"](output))
    check = root / f"{uid}.read"
    check.write_text("QA: measured versus predicted")
    return [execution, dict(execution, id=str(uid+1), state="verified", previous=str(uid),
                            actor="b", reviewer="b", finding="bounded", acceptance=check.name,
                            acceptance_sha256=M["digest"](check))]


def test_orphan_verification_does_not_prove_execution(tmp_path):
    _, checked = complete(tmp_path, 2, 1)
    del checked["previous"]
    result = M["audit"](tmp_path, [checked])
    assert not result["receipts"] and result["unlinked"] == ["3"]
    assert result["next"] == "inspect"


def test_90_historical_rows_and_file_mutation(tmp_path):
    rows = []
    for i in range(48):
        n = 10 * i
        rows.append(event(n, "selected"))
        if i < 40:
            rows.append(event(n+1, "attempted", n))
        if i == 0:
            rows.extend([event(n+2, "failed", n+1), event(n+3, "attempted", n+2)])
        rows += complete(tmp_path, n+4, rows[-1]["id"])
    audit = M["audit"](tmp_path, rows)
    assert not audit["pending"] and not audit["unverified"] and audit["failures"] == ["2"]
    assert len(audit["superseded"]) == 90 + 48 and audit["next"] == "readback"
    assert not audit["academic_approval"] and not audit["native_selection_verified"]
    legacy = [dict(item) for item in rows]
    links = [dict(id=item["id"], previous=item.pop("previous"), why="input confirmed")
             for item in legacy if "previous" in item]
    assert len(M["audit"](tmp_path, legacy)["pending"]) == 90
    assert M["audit"](tmp_path, legacy, links) == audit
    log = tmp_path/"ops.jsonl"
    fix = tmp_path/"links.jsonl"
    for path, data in [(log, legacy), (fix, links)]:
        path.write_text("".join(json.dumps(x)+"\n" for x in data))
    result = subprocess.run([sys.executable, P/"research-assistant/scripts/mission.py",
                             "--audit", log, "--links", fix, "--root", tmp_path],
                            check=True, capture_output=True)
    assert json.loads(result.stdout) == audit
    (tmp_path/"4.out").write_text("different")
    assert M["audit"](tmp_path, rows)["next"] == "reconcile"


def test_one_branch_cannot_clear_another_or_close_an_unanswered_question(tmp_path):
    rows = [event(1, "selected"), event(2, "selected"), event(3, "waiting"),
            event(4, "attempted", 2), event(5, "failed", 4)]
    assert M["audit"](tmp_path, rows)["pending"] == ["1", "5"]
    rows.extend([event(6, "attempted", 5), *complete(tmp_path, 7, 6)])
    view = M["audit"](tmp_path, rows)
    assert view["pending"] == ["1"] and view["next"] == "ask" and view["failures"] == ["5"]
    with pytest.raises(ValueError, match="unbound"):
        M["audit"](tmp_path, rows+[dict(event(9, "waiting"), answers="9", answer_source="self")])
    for wrong in (event(10, "attempted", 5), event(9, "verified", 8),
                  event(9, "excluded", 6), event(9, "attempted", 33)):
        with pytest.raises(ValueError):
            M["audit"](tmp_path, rows + [wrong])


@pytest.mark.parametrize("patch", [dict(input="other"), dict(version="2"), dict(actor="other"),
                                    dict(mode="explicit"), dict(skill="other")])
def test_scope_change_requires_new_operation(patch, tmp_path):
    with pytest.raises(ValueError, match="link changed"):
        M["audit"](tmp_path, [event(1, "selected"), dict(event(2,"attempted",1), **patch)])


def test_swapped_verification_and_path_alias(tmp_path):
    done, checked = complete(tmp_path, 2, 1)
    for patch in (dict(operation="other"), dict(output="sibling"), dict(output_sha256="bad")):
        with pytest.raises(ValueError, match="link changed"):
            M["audit"](tmp_path,[event(1,"selected"),done,dict(checked,**patch)])
    with pytest.raises(ValueError, match="separate"):
        M["audit"](tmp_path, [event(1,"selected"),done,dict(checked,acceptance="./2.out")])
