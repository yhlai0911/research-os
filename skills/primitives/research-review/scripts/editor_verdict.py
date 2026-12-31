"""Freeze a fresh editor's criteria and check a version-specific, advisory opinion."""
import argparse
import hashlib
import html
import json
import re
import subprocess
import unicodedata
from pathlib import Path

TESTS = ("contribution_test", "design_test", "rejection_test")
AXES = ("contribution", "venue", "design", "evidence", "depth", "rejection")
OPTIONS = ("consider-submission", "minor-revision", "major-revision", "reject",
           "insufficient-evidence")
REPORTS = ("-research-review.md", "-citation-audit.md")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(root, name, suffix=""):
    path = Path(name)
    root = Path(root).resolve()
    resolved = (root / path).resolve()
    if (path.is_absolute() or not path.name.endswith(suffix) or not resolved.is_relative_to(root)
            or not resolved.is_file() or (root / path) != resolved):
        raise ValueError(f"expected in-project {suffix} file: {name}")
    return resolved.read_bytes()


def fields(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError("duplicate editor field")
    return row


def record(data):
    row = json.loads(data, object_pairs_hook=fields)
    if not isinstance(row, dict):
        raise ValueError("expected editor JSON object")
    return row


def text(row, key):
    value = row.get(key) if isinstance(row, dict) else None
    if (not isinstance(value, str) or not value.strip() or re.fullmatch(r"<[^>]*>", value.strip())
            or value.strip().casefold() in ("tbd", "todo", "n/a", "none", "...", "待填")):
        raise ValueError(f"missing editor field: {key}")
    return value


def normalize(value):
    return "".join(unicodedata.normalize("NFKC", value).split()).casefold()


def blind(root, path, *, actor, excluded, question):
    data = read(root, path, "-editor-blind.json")
    row = record(data)
    if (text(row, "actor") != actor
            or normalize(actor) in {"self", "author", *map(normalize, excluded)}):
        raise ValueError("use a fresh editor outside the study and prior review teams")
    if text(row, "question") != question:
        raise ValueError("preserve the exact original question")
    if set(row) != {"actor", "question", *TESTS} or len(
            {normalize(text(row, name)) for name in TESTS}) != len(TESTS):
        raise ValueError("record three distinct blind tests before reading the manuscript")
    return dict(actor=actor, question_sha256=digest(question.encode()), blind_sha256=digest(data))


def prepare(root, main, pdf, path, *, evidence, concerns=()):
    """Populate identities and bindings only. Never infer findings from a prior verdict."""
    data = read(root, path, "-editor-blind.json")
    criteria = record(data)
    return dict(actor=text(criteria, "actor"), blind=str(path), blind_sha256=digest(data),
                target_sha256=digest(read(root, main)), pdf_sha256=digest(read(root, pdf)),
                evidence=evidence, journal="", closest_study="",
                axes={key: dict(page=None, quote="", challenge="", finding="", consequence="",
                                state="") for key in AXES},
                concerns={key: dict(axis="", source="", finding="", state="", retest="")
                          for key in concerns},
                recommendation="", rationale="", next_step="")


def pages(data):
    if not data.startswith(b"%PDF-"):
        raise ValueError("need the rendered PDF")
    try:
        import pymupdf
    except ImportError:
        try:
            result = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
                                    input=data, capture_output=True, timeout=90, check=True)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError("need a readable PDF with pymupdf or pdftotext") from exc
        return result.stdout.decode().rstrip("\f").split("\f")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as document:
            return [p.get_text() for p in document]
    except (RuntimeError, ValueError) as exc:
        raise ValueError("unreadable PDF") from exc


def verify_evidence(root, evidence, pdf_sha256):
    if not isinstance(evidence, dict):
        raise ValueError("expected frozen evidence paths and hashes")
    reports = {}
    for name, sha in evidence.items():
        data = read(root, name)
        if digest(data) != sha:
            raise ValueError(f"stale editorial evidence: {name}")
        for suffix in REPORTS:
            if not name.endswith(suffix):
                continue
            if suffix in reports:
                raise ValueError(f"ambiguous current report: {suffix}")
            # The review can target TeX. Match the rendered hash before any
            # base-version lines to avoid accepting a superseded PDF.
            header = re.split(r"(?im)^(?:base\b|previous\b|#)", data.decode("utf-8"), 1)[0]
            status = re.match(r"Status: (complete|partial|blocked)\s*$", header, re.M)
            if not status or not re.search(r"(?<!\w)" + pdf_sha256 + r"(?!\w)", header):
                raise ValueError(f"need a current status and exact PDF digest in {name}")
            reports[suffix] = status[1]
    if set(reports) != set(REPORTS):
        raise ValueError("need both current manuscript and citation reviews")
    return reports


def validate_findings(row, rendered, concerns, evidence):
    axes = row.get("axes")
    risks = row.get("concerns")
    if not isinstance(axes, dict) or set(axes) != set(AXES):
        raise ValueError("evaluate all six editorial axes")
    if not isinstance(risks, dict) or set(risks) != set(concerns):
        raise ValueError("address every carried concern by ID, including scope limitations")
    findings, issues = set(), []
    for key, axis in axes.items():
        quote = "".join(text(axis, "quote").split())
        page = axis.get("page")
        if (type(page) is not int or not 1 <= page <= len(rendered)
                or quote not in "".join(rendered[page - 1].split())):
            raise ValueError(f"verify the exact passage and PDF page for {key}")
        if axis.get("state") not in ("supported", "limited", "repair", "unverified"):
            raise ValueError(f"record the state of {key}")
        if axis["state"] in ("repair", "unverified"):
            issues.append(key)
        text(axis, "challenge")
        text(axis, "consequence")
        findings.add(normalize(text(axis, "finding")))
    if len(findings) != len(AXES):
        raise ValueError("distinct editorial findings required")
    for key, risk in risks.items():
        if text(risk, "axis") not in axes or text(risk, "source") not in evidence:
            raise ValueError(f"tie {key} to an editorial axis and a frozen evidence path")
        text(risk, "finding")
        text(risk, "retest")
        if risk.get("state") not in ("resolved", "limited", "open", "unverified"):
            raise ValueError(f"record the disposition of {key}")
        if risk["state"] in ("open", "unverified"):
            issues.append(key)
    return sorted(set(issues))


def check(root, main, pdf, report, *, actor, excluded, question, evidence, concerns=(),
          blind_sha256):
    data = read(root, report, "-editor.json")
    row = record(data)
    seal = blind(root, text(row, "blind"), actor=actor, excluded=excluded, question=question)
    if (seal["blind_sha256"] != blind_sha256 or row.get("blind_sha256") != blind_sha256
            or row.get("actor") != actor):
        raise ValueError("editor or frozen blind record changed")
    rendered = read(root, pdf)
    source_hash, pdf_hash = digest(read(root, main)), digest(rendered)
    if row.get("pdf_sha256") != pdf_hash or row.get("target_sha256") != source_hash:
        raise ValueError("stale editor manuscript binding")
    if row.get("evidence") != evidence:
        raise ValueError("editor must use the exact assigned evidence")
    status = verify_evidence(root, evidence, pdf_hash)
    issues = validate_findings(row, pages(rendered), concerns, evidence)
    decision = text(row, "recommendation")
    if decision not in OPTIONS:
        raise ValueError(f"expected editorial recommendation from {OPTIONS}")
    conflicts = decision == "consider-submission" and bool(
        issues or any(s != "complete" for s in status.values()))
    return dict(seal, target_sha256=source_hash, pdf_sha256=pdf_hash, report=str(report),
                report_sha256=digest(data), journal=text(row, "journal"),
                closest_study=text(row, "closest_study"), recommendation=decision,
                rationale=text(row, "rationale"), next_step=text(row, "next_step"),
                concerns=row["concerns"], open_items=issues, review_status=status,
                recommendation_conflict=conflicts,
                advisory_only=True, academic_approval=False, submission_authorized=False,
                identity_authenticated=False, merit_verified=False)


def render(root, main, pdf, report, **context):
    """Render the same verified report without changing the stored verdict."""
    result = check(root, main, pdf, report, **context)
    data = read(root, report)
    row = record(data)
    prior = read(root, row["blind"])
    if digest(data) != result["report_sha256"] or digest(prior) != result["blind_sha256"]:
        raise ValueError("record changed during rendering")
    before = record(prior)
    axes = {"contribution": "研究貢獻", "venue": "期刊適配", "design": "研究設計",
            "evidence": "主要證據", "depth": "章節深度", "rejection": "最強退稿理由"}
    decisions = dict(zip(OPTIONS, ("可考慮送審", "小幅修改", "大幅修改", "建議退稿", "證據不足")))
    states = {"supported": "有據", "limited": "限縮", "repair": "需修正",
              "unverified": "未核實", "open": "待處理", "resolved": "已處理"}

    def plain(value):
        return re.sub(r"([\\*_\x60\[\]])", r"\\\1", html.escape(" ".join(value.split())))

    lines = ["# 期刊編輯模擬終評", f"**{decisions[result['recommendation']]}**",
             "本模擬僅供作者決策，無送審授權。程序查核無法證實評閱者的真實身分或學術判斷。",
             f"評閱角色　{plain(result['actor'])}", f"目標期刊　{plain(result['journal'])}",
             f"原始提問　{plain(before['question'])}", f"最接近的研究　{plain(result['closest_study'])}",
             f"評判理由　{plain(result['rationale'])}", f"下一步　{plain(result['next_step'])}"]
    if result["recommendation_conflict"]:
        lines.append("**需複核**　送審建議仍有未決疑慮或未完成的前置檢查，請逐一確認。")
    lines.append("## 開稿前記下的判斷依據")
    for key, label in zip(TESTS, ("貢獻", "設計", "退稿條件")):
        lines.append(f"**{label}**　{plain(before[key])}")
    for key, title in axes.items():
        axis = row["axes"][key]
        lines.extend([f"## {title}　{states[axis['state']]}",
                      f"> 第 {axis['page']} 頁　{plain(axis['quote'])}",
                      f"質疑　{plain(axis['challenge'])}", f"判斷　{plain(axis['finding'])}",
                      f"對主張的影響　{plain(axis['consequence'])}"])
    if row["concerns"]:
        lines.append("## 前序疑慮與限縮事項")
        for key, item in row["concerns"].items():
            lines.extend([f"### {plain(key)}　{axes[item['axis']]}　{states[item['state']]}",
                          plain(item["finding"]), f"再檢查方式　{plain(item['retest'])}",
                          f"依據　{plain(item['source'])}"])
    lines.extend(["## 核對版本", f"稿件 PDF SHA-256　{result['pdf_sha256']}",
                  f"作者原稿 SHA-256　{result['target_sha256']}",
                  f"盲判紀錄 SHA-256　{result['blind_sha256']}",
                  f"終評紀錄 SHA-256　{result['report_sha256']}"])
    return "\n\n".join(lines)


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check", "render"))
    parser.add_argument("--root", default=".")
    for name in ("main", "pdf", "inputs"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--blind")
    parser.add_argument("--report")
    args = parser.parse_args()
    try:
        context = record(read(args.root, args.inputs))
        if isinstance(context.get("editorial"), dict):
            context = {**context, **context["editorial"]}
        kwargs = dict(evidence=context["evidence"], concerns=context.get("concerns", []))
        if args.action == "prepare" and args.blind:
            output = prepare(args.root, args.main, args.pdf, args.blind, **kwargs)
        elif args.action in ("check", "render") and args.report:
            run = render if args.action == "render" else check
            output = run(args.root, args.main, args.pdf, args.report, **kwargs,
                         actor=context["actor"], excluded=context["excluded"],
                         question=context["question"], blind_sha256=context["blind_sha256"])
        else:
            parser.error("prepare needs --blind, check and render need --report")
    except (ValueError, TypeError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(output if isinstance(output, str) else json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cli()
