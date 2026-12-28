import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1] / "skills/primitives"
LIT = ROOT / "literature-landscape"
METHOD = ROOT / "methodology-designer"
WRITING = ROOT / "research-writing"


def run(script, *args, code=0):
    p = subprocess.run([sys.executable, script, *args], capture_output=True, text=True)
    assert p.returncode == code, p.stderr + p.stdout
    if code != 2:
        return json.loads(p.stdout)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def test_local_trace(tmp_path):
    text = tmp_path / "passage.txt"
    text.write_text("group A used recall\non day one. Another group differed.")
    trace = tmp_path / "trace.json"
    row = dict(id="trial", sample="cohort", version="2020", url="https://example.org",
               central=True, roles=["closest", "challenge"], file=text.name,
               sha256=digest(text), access="full", locator="Table 2",
               anchor="used recall on day one", contrast="recall vs recognition",
               challenge="alternate population", consequence="narrow the answer")
    rows = [row]

    def check(code=0):
        trace.write_text(json.dumps(dict(scope="reading", works=rows)))
        return run(LIT / "scripts/check_trace.py", trace, code=code)

    assert not check()["entailment_verified"]
    rows.append(dict(row, id="TRIAL"))
    check(2)
    rows[1]["id"] = "secondary"
    assert check(3)["shared_samples"] == [["trial", "secondary"]]
    rows.pop()
    row.update(access="abstract", limit="no appendix")
    assert check(3)["limited_central"] == ["trial"]
    row.update(access="metadata")
    assert "closest" in check(3)["missing_full_roles"]
    row.update(access="full", file="../passage.txt")
    check(2)
    row.update(file=text.name, anchor="absent")
    check(2)
    row.update(anchor="group")
    check(2)
    row["anchor"] = "Another"
    text.write_text("Another text")
    check(2)
    trace.write_text('{"scope":"a","scope":"b","works":[]}')
    run(LIT / "scripts/check_trace.py", trace, code=2)


def test_contrast(tmp_path):
    form, design, data = [tmp_path / name for name in ("record", "design", "data")]
    design.write_text("frozen")
    data.write_bytes(b"observations")
    a = dict(n=9, estimate=1.0, se=0.3, method="matrix", locator="analysis.py")
    b = dict(a, method="moments", locator="crosscheck.py")
    record = dict(design_sha256=digest(design), data_sha256=digest(data),
                  primary=a, crosscheck=b, tolerance=1e-8,
                  target="association", unit="years", uncertainty="independent observations",
                  rival="selection", diagnostic="within school",
                  flow=dict(input=10, retained=9, excluded={"withdrawal": 1}),
                  sensitivity=[dict(change="restricted sample", same_target=False,
                                    interpretation="different population")])

    def check(code=0):
        form.write_text(json.dumps(record))
        return run(METHOD / "scripts/check_contrast.py", form, design, data, code=code)

    assert check()["different_targets"] == ["restricted sample"]
    b.update(n=10, se=0.4, estimate=0.1, method="matrix")
    assert check(3)["discrepancies"] == ["denominator", "duplicate-method", "estimate", "se"]
    b.update(n=9, se=0.3, estimate=1.0, method="moments")
    record["flow"]["input"] = 11
    assert check(3)["discrepancies"] == ["sample-flow"]
    record["flow"]["input"] = 10
    for bad in (True, float("nan"), float("inf"), -1, "1"):
        b["se"] = bad
        check(2)
    b["se"] = 0.3
    record["sensitivity"] = []
    assert check(3)["discrepancies"] == ["untested"]
    design.write_text("changed after inspection")
    check(2)


@pytest.mark.parametrize("lang", ["en", "zh-TW"])
@pytest.mark.parametrize("kind", ["paper", "proposal", "plan"])
def test_scholarly_layout(tmp_path, lang, kind):
    out = tmp_path / "v1"
    args = ["education-psychology", "--language", lang, "--kind", kind, "--create", out]
    spec = run(WRITING / "scripts/setup_manuscript.py", *args)
    assert spec["kind"] == kind and not spec["venue_verified"]
    tex = (out / "main.tex").read_text()
    assert "hidelinks" in tex and r"\color" not in tex and "12pt,a4paper" in tex
    assert ("xeCJK" in "".join(line for line in tex.splitlines()
                               if line.startswith(r"\usepackage"))) == (lang == "zh-TW")
    assert ("預期成果" in tex or "Anticipated contributions" in tex) == (kind != "paper")
    run(WRITING / "scripts/setup_manuscript.py", *args, code=2)


def test_color_rule_on_rendered_page(tmp_path):
    fitz = pytest.importorskip("pymupdf")
    script = WRITING / "scripts/check_manuscript.py"
    for color in ((0, 0, 0), (0, 0.3, 0.2)):
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((80, 110), "A long descriptive title for the article", fontsize=12)
        page.draw_line((50, 60), (550, 60), color=color, width=1)
        pdf = tmp_path / ("color.pdf" if color[1] else "mono.pdf")
        doc.save(pdf)
        doc.close()
        findings = run(script, "academic", pdf, code=3)["findings"]
        assert ("1:color-review" in findings) == bool(color[1])
        assert "1:nonblack-text" not in findings


def test_blind_packet_removes_metadata_and_links(tmp_path):
    fitz = pytest.importorskip("pymupdf")
    original = tmp_path / "source.pdf"
    output = tmp_path / "78149"
    tool = ROOT / "research-review/scripts/blind_copy.py"
    with fitz.open() as doc:
        page = doc.new_page(width=300, height=400)
        page.insert_text((30, 60), "A visible answer")
        page.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(30, 45, 140, 68),
                          "uri": "https://example.org/identity"})
        doc.set_metadata({"author": "Identity", "title": "private"})
        doc.save(original)
    result = run(tool, original, output)
    assert result["source_sha256"] == digest(original)
    assert result["pdf_sha256"] == digest(output / "paper.pdf")
    assert result["human_inspection_required"] and not result["identity_verified"]
    assert "A visible answer" in (output / "paper.txt").read_text()
    with fitz.open(output / "paper.pdf") as copy, fitz.open(original) as source:
        assert not copy.metadata["author"] and not copy[0].get_links()
        assert copy[0].get_pixmap(dpi=144).samples == source[0].get_pixmap(dpi=144).samples
    run(tool, original, output, code=2)
    assert digest(output / "paper.pdf") == result["pdf_sha256"]
