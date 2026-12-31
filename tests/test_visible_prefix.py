from pathlib import Path
import runpy
import hashlib
import json
import os

audit = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                           "skills/primitives/research-review/scripts/prefix_audit.py"))["audit"]


def test_late_or_suppressed_read(tmp_path):
    (tmp_path/"plan.json").write_text('{"one":["why"]}')
    (tmp_path/"review.md").write_text("challenge")
    rows = []
    for j, folder in enumerate(["draft-book", "revision-book"], 1):
        p = tmp_path/folder
        p.mkdir()
        ticket = p/"one-1.ticket"
        ticket.write_text(json.dumps({"prior":hashlib.sha256(b"").hexdigest()}))
        src = p/"one-1.part"
        src.write_text("first")
        (p/"one.tex").write_text("chapter\nfirst")
        os.utime(ticket,(10*j,10*j))
        os.utime(src,(10*j+4,10*j+4))
        rows.append(dict(seq=j, time=10*j+1, text="NEXT one-1 why"))
    assert len(audit(tmp_path,rows)["missing"]) == 1
    rows[-1]["text"] += " first challenge"
    assert not audit(tmp_path,rows)["missing"]
    rows[-1]["time"] = 25
    assert len(audit(tmp_path,rows)["missing"]) == 1
