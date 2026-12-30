import json
import pytest
from test_continuity import d


def test_evidence_contract(tmp_path):
    rules = d.scholarship
    app = dict(criteria=[dict(id="VERIFY-01", requirement="negative case", retest="recode")])
    task = dict(stage="comparison", field_context=dict(applications={"history":app}))
    policy = rules.contract(task)
    task["scholarship"] = policy
    assert not rules.contract(dict(task, editor_for=12))
    assert rules.contract(dict(need="draft"))["checks"] == {}
    note = tmp_path / "evidence.md"
    note.write_text("The earlier record included three additional cases.")
    sheet = tmp_path / "v1.scholarship.json"
    files = {note.name:"a", sheet.name:"b"}
    row = dict(file=note.name, quote="The earlier record", objection="selection",
               retest="compared dates", consequence="restricted inference", decision="limited")
    def check():
        sheet.write_text(json.dumps({"history/VERIFY-01":row}))
        return rules.verify(tmp_path,task,files)
    with pytest.raises(ValueError, match="owner"):
        check()
    row.update(owner="analyst", withdrawn="broad claim", reopen="get both editions")
    assert check()
    row["decision"] = "return"
    with pytest.raises(ValueError, match="redesign"):
        check()
    row.update(decision="supported", quote="Invented passage here")
    with pytest.raises(ValueError, match="quotation"):
        check()
    with pytest.raises(ValueError, match="attach one"):
        rules.verify(tmp_path,task,{})
    assert not rules.verify(tmp_path,{},files)
