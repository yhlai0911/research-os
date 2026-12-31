from pathlib import Path
import json
import runpy
import hashlib
import pytest

root = Path(__file__).resolve().parents[1]/"skills/primitives"
seq = runpy.run_path(str(root/"research-writing/scripts/sequence.py"))
delivery = runpy.run_path(str(root/"research-writing/scripts/delivery.py"))
check = runpy.run_path(str(root/"research-knowledge-creator/scripts/qualify.py"))["check"]


def test_cumulative_receipt(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_RECEIPTS", str(tmp_path))
    key, packet, _ = seq["replay"](tmp_path, "survey")
    body = "supported text"
    record = dict(prefix=hashlib.sha256(packet.encode()).hexdigest(), body=body)
    (tmp_path/(key+".json")).write_text(json.dumps(record))
    delivery["issue"](tmp_path, packet[:3].encode(), 1)
    with pytest.raises(ValueError):
        seq["replay"](tmp_path, "survey")
    delivery["issue"](tmp_path, packet.encode(), 2)
    assert body in seq["replay"](tmp_path, "survey")[1]
    with pytest.raises(ValueError):
        seq["replay"](tmp_path, "new survey")


def test_source_and_counterexample(tmp_path):
    (tmp_path/"a").write_text("quoted")
    plan = dict(stages={"data":{"test":"trace date"}}, sources=[{"url":"https://example.org"}],
                criteria=[dict(id="T", stages=["data"])])
    row = dict(stage="data", source=0, file="a", locator="line 1", quote="quoted",
               criterion="T", test="trace date", rationale="date match", repair="align",
               field="offset", expected=1, good={"offset":1}, bad={"offset":2})
    assert check(plan, [row], tmp_path)["checks"]["data"]["field"] == "offset"
    for change in (dict(quote="missing"), dict(bad=row["good"]), dict(test="do good work")):
        with pytest.raises(ValueError):
            check(plan, [{**row, **change}], tmp_path)
