"""A rendered first review, an initial recheck and a further revision in one journal."""
import json
import subprocess
import sys

import pymupdf
import pytest

from test_continuity import BASE, call, load  # noqa: F401
from test_guided_recovery import study  # noqa: F401

review = load("research-review", "check_review")


def save(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def version(root, n, issues=(), resolved=()):
    folder = root / f"v{n}"
    folder.mkdir()
    source = folder / "main.tex"
    source.write_text(f"Version {n}")
    pdf = folder / "main.pdf"
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50, 50), f"Evidence {n}")
        doc.save(pdf)
    axes = {k: dict(verdict="pass", page=1, quote=f"Evidence {n}", locator="first line",
                    evidence=f"{k} test", challenge="alternative", consequence="narrow scope")
            for k in review.AXES}
    for axis, issue in zip(axes, issues):
        axes[axis].update(verdict="minor-revision", id=issue, owner="author", retest="compare text")
    row = dict(reviewer="reader", target_sha256=review.digest(source), pdf_sha256=review.digest(pdf),
               axes=axes, resolved=[dict(id=i, locator="p1", evidence="correction") for i in resolved])
    args = dict(author="author", target=source, pdf=pdf, require_evidence=True)
    if n > 1:
        base = root / f"v{n-1}"
        reply = folder / "reply.md"
        reply.write_text("Revision with evidence")
        packet = save(folder / "delta.json", dict(status="changed",
                      base=dict(sha256=review.digest(base / "main.tex")),
                      target=dict(sha256=row["target_sha256"])))
        row.update(packet_sha256=review.digest(packet), response_sha256=review.digest(reply))
        args.update(base=base / "main.tex", previous=[base / "axes.json"], packet=packet,
                    response=reply, previous_check=base / "panel.check.json", base_pdf=base / "main.pdf")
        if n > 2:
            args["previous_packet"] = base / "delta.json"
    args["records"] = [save(folder / "axes.json", row)]
    return args


def test_initial_and_subsequent_checks_match_dispatch(tmp_path, study, call):
    go, _, _ = study
    go("ready")
    for n, (issues, closed, pending) in enumerate([
        (["R65-T", "E"], [], ["E", "R65-T"]),
        ([], ["R65-T"], ["E"]),
        ([], ["E"], []),
    ], 1):
        args = version(tmp_path, n, issues, closed)
        folder = args["target"].parent
        draft = call("open", "整合全文", actor="author")
        revision = [f"v{n}/delta.json", f"v{n}/reply.md"]
        authored = [f"v{n}/main.pdf"] + (revision if n == 3 else [])
        call("finish", task=draft["seq"], actor="author", files=authored)
        job = call("advance", "", actor="reader")
        assert job["checking"] == draft["seq"]
        # Run the real CLI and keep its exact output, including nonzero review verdicts.
        cmd = [sys.executable, BASE / "research-review/scripts/check_review.py", "--require-evidence"]
        for k, value in args.items():
            if k not in ("records", "require_evidence"):
                cmd.extend(["--" + k.replace("_", "-"), value[0] if k == "previous" else value])
        result = subprocess.run([*cmd, *args["records"]], capture_output=True)
        assert result.returncode == (3 if pending else 0), result.stderr
        panel = json.loads(result.stdout)
        if n > 1:
            assert panel["previous_check_sha256"] == review.digest(args["previous_check"])
            assert panel["unreconciled"] == pending
        report = folder / "v-research-review.md"
        report.write_text("Status: complete\n" + panel["pdf_sha256"])
        files = [f"v{n}/" + p for p in ("v-research-review.md", "axes.json", "panel.check.json")]
        def submit():
            return call("finish", task=job["seq"], actor="reader", files=files)
        output = folder / "panel.check.json"
        if n == 2:
            # A standalone passing panel must not strand the old IDs on a new branch.
            original = args["records"][0]
            raw = original.read_bytes()
            record = json.loads(raw)
            for key in ("packet_sha256", "response_sha256", "resolved"):
                record.pop(key)
            save(original, record)
            standalone = review.check(args["target"], "author", [original], pdf=args["pdf"],
                                      require_evidence=True)
            save(output, standalone)
            with pytest.raises(ValueError, match="linked recheck"):
                submit()
            original.write_bytes(raw)
            output.write_bytes(result.stdout)
            with pytest.raises(ValueError, match="delta and response"):
                submit()
            files.extend(revision)
            for bad in (dict(previous_check_sha256=None), dict(previous_check_sha256="0"*64),
                        dict(base_pdf_sha256="a"*64), dict(base_sha256="b"*64),
                        dict(response_sha256="d"*64), dict(unreconciled=[], verdict="pass")):
                save(output, {**panel, **bad})
                with pytest.raises(ValueError, match="recheck"):
                    submit()
                assert call("status")["manuscript"]["open_issues"] == ["E", "R65-T"]
        output.write_bytes(result.stdout)
        submit()
        state = call("status")["manuscript"]
        assert state["open_issues"] == pending
        assert state["last_check_path"] == f"v{n}/panel.check.json"
        assert state["last_check_pdf"] == f"v{n}/main.pdf"
        assert state["last_check_sha256"] == review.digest(output)
        assert not state["academic_approval"]
    # Stale evidence must never remove an adverse finding.
    for name in ("v1/panel.check.json", "v2/panel.check.json", "v2/reply.md", "v2/delta.json"):
        file = tmp_path / name
        content = file.read_bytes()
        file.write_text("{}")
        stale = call("status")["manuscript"]
        assert stale["open_issues"] == ["E", "R65-T"]
        assert stale["last_check_stale"]
        file.write_bytes(content)
        assert not call("status")["manuscript"]["open_issues"]


def test_frozen_base_and_handoffs_are_required(tmp_path):
    first = version(tmp_path, 1, ["R65-T"])
    initial = review.check(**first)
    old = save(tmp_path / "v1/panel.check.json", initial)
    revised = version(tmp_path, 2, resolved=["R65-T"])
    for bad in (dict(previous_check=None), dict(base_pdf=None), dict(base_pdf=revised["pdf"]),
                dict(previous_packet=revised["packet"]), dict(previous=revised["records"])):
        with pytest.raises(ValueError):
            review.check(**{**revised, **bad})
    for bad in (dict(issues=[]), dict(unreconciled=["X"]), dict(pdf_sha256="0"*64),
                dict(closure_checked=True), dict(quotes_checked=False), dict(verdict="pass")):
        save(old, {**initial, **bad})
        with pytest.raises(ValueError):
            review.check(**revised)
    save(old, initial)
    second = review.check(**revised)
    assert second["verdict"] == "pass" and second["resolved"] == ["R65-T"]
    save(tmp_path / "v2/panel.check.json", second)
    third = version(tmp_path, 3)
    for key in ("previous_packet", "previous_check", "base_pdf"):
        with pytest.raises(ValueError):
            review.check(**{**third, key: None})
    for bad in (dict(previous_check_sha256=None), dict(base_pdf_sha256=None),
                dict(response_sha256="0"*64), dict(base_sha256="b"*64)):
        save(third["previous_check"], {**second, **bad})
        with pytest.raises(ValueError):
            review.check(**third)
    # Archive a fake quote and even alter the frozen record digest to match it.
    raw = first["records"][0]
    record = json.loads(raw.read_text())
    record["axes"]["theory"]["quote"] = "not in the reviewed document"
    save(raw, record)
    for r in initial["axes"].values():
        r["record_sha256"] = review.digest(raw)
    save(old, initial)
    with pytest.raises(ValueError, match="quotation absent"):
        review.check(**revised)
