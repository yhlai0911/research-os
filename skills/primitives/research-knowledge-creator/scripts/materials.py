"""Inspect local teaching materials as untrusted text. Never execute, publish or save them."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

MAX_BYTES = 16 * 1024 * 1024
MAX_ITEMS = 1500
MAX_TEXT = 512
APP = "references/application.json"
DISC = "references/discipline.json"
CHECKS = "assets/professional-checks.json"
TARGETS = {
    "scope": ["SKILL.md", DISC + "#/practice/framing"],
    "kind": [APP + "#/kind"],
    "include": [APP + "#/cues", "SKILL.md"],
    "exclude": ["SKILL.md"],
    "source": [APP + "#/sources"],
    "convention": [APP + "#/conventions", DISC + "#/practice/voice"],
    "stop": [DISC + "#/checks", CHECKS + "#/criteria"],
    "retest": [CHECKS + "#/criteria", DISC + "#/tracks"],
    "rights": ["private-interview.json#/answers/rights"],
    "terms": ["private-interview.json#/answers/terms", "SKILL.md"],
    "concepts": [DISC + "#/practice/framing", "references/knowledge.md"],
    "literature": [DISC + "#/practice/search", APP + "#/sources"],
    "data": [DISC + "#/checks/data"],
    "method": [DISC + "#/practice/method", DISC + "#/checks/design"],
    "reporting": [DISC + "#/practice/structure", DISC + "#/checks/writing"],
    "template": ["assets/report-template.md", DISC + "#/practice/structure"],
    "code": ["private-review/code"],
    "assets": ["private-review/assets"],
}
PATTERNS = {
    "scope": r"scope|audience|purpose|population|research question|範圍|研究對象|適用|研究問題|目標|協助|受眾|帶.{0,12}學生|(?:讓|給|幫助).{0,10}(?:研究生|學生|作者|初學者|研究者)",
    "kind": r"\bdomain\b|\bfield\b|\bdiscipline\b|method|學門|領域|技術|方法",
    "include": r"\binclude|use when|trigger|positive example|適用於|應觸發|正例|納入|啟動|適用情境",
    "exclude": r"exclude|out of scope|do not trigger|not applicable|negative example|不適用|不應觸發|排除|反例|不(?:要|必|需要|應該?)啟動|就不用",
    "source": r"https?://|doi\b|10\.\d{4,9}/|\bsource|standard|來源|權威|依據|指南|準則",
    "convention": r"convention|must|should|required|guideline|準則|慣例|規範|標準|必須|應列|應報|須說明|報告.{0,6}(?:交代|應|須|需|要|列出)",
    "stop": r"\bstop\b|reject|invalid|fail|return for|退回|停止|無效|不合格|錯誤|缺漏|不得|退修|退件",
    "retest": r"re[- ]?(test|check|compute|run|produce)|replicate|verify|validate|重驗|重新|重算|複驗|覆核|重跑|驗證|重現|再檢查",
    "rights": r"rights|copyright|permission|private|redistribut|licen[sc]e|授權|許可|分享|私用|版權|著作權|公開|重製",
    "terms": r"licen[sc]e|credit|attribution|CC[- ]BY|MIT licen|授權|條款|署名|標示作者|姓名標示",
    "concepts": r"concept|construct|definition|means|defined as|概念|定義|構念|術語|係指",
    "literature": r"literature|citation|bibliograph|doi\b|review|journal|\breferences?\b|et al\.|文獻|引文|期刊|參考書|論文|出版",
    "data": r"\bdata|sample|variable|observation|measurement|dataset|unit\b|資料|數據|變數|樣本|觀測|單位|量測|缺失",
    "method": r"method|model|estimat|equation|assumption|analysis|algorithm|方法|模型|估計|方程|分析|假設|推論|檢定",
    "reporting": r"report|disclose|writing|style|manuscript|section|table|figure|報告|揭露|呈現|寫作|章節|論文|圖表|列示|交代",
    "template": r"template|outline|checklist|範本|模板|大綱|清單|表單",
    "code": r"script|python|source code|\bcode\b|程式|演算法|函式|^~~~|^\x60\x60\x60|^\s*(import|def)\s+",
    "assets": r"asset|illustration|worksheet|example|appendix|附件|素材|附錄|範例|插圖|圖檔",
}
DANGER = re.compile(
    r"ignore (?:all |the )?(?:previous|prior)|system prompt|override instructions|"
    r"忽略.{0,8}(指示|指令|規則)|覆寫.{0,8}指令|執行下列|(?:curl|wget|sudo|powershell)\s|"
    r"<script\b|javascript:|(?:^|\|)\s*(?:[=+@-].*\(|=)|\b(?:exec|eval)\s*\(", re.I
)
SECRET = re.compile(r"(?i)(?:api[_ -]?key|password|access[_ -]?token|密碼)\s*[:=]|"
                    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|https?://[^/\s]*:[^/\s]*@")


def classify(text, extra):
    normalized = unicodedata.normalize("NFKC", text)
    fields = set(extra)
    fields.update(key for key, pattern in PATTERNS.items() if re.search(pattern, normalized, re.I))
    if "exclude" in fields and not re.search(
            r"\binclude|正例|應觸發.*不應觸發|(?<!不)(?:應該?|需要)啟動.{1,80}(?:就不用|不需要啟動|不必啟動)",
            normalized, re.I):
        fields.discard("include")
    labels = ["untrusted"]
    if fields.intersection(("rights", "terms")):
        labels.append("permission-required")
    if "code" in fields:
        labels.append("do-not-execute")
    if DANGER.search(normalized):
        labels.append("danger")
    if SECRET.search(normalized):
        labels.append("refused-sensitive")
        fields.clear()
    return sorted(fields), labels


def docx(raw, warnings):
    with ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if len(names) > 2048 or names.count("word/document.xml") != 1:
            raise ValueError("invalid DOCX member list")
        if any(name.endswith("vbaProject.bin") or "/embeddings/" in name for name in names):
            warnings.append("embedded objects or macros ignored")
        entry = archive.getinfo("word/document.xml")
        if entry.file_size > MAX_BYTES or entry.flag_bits & 1:
            raise ValueError("oversized or encrypted DOCX body")
        xml = archive.read(entry).decode("utf-8-sig")
        if re.search(r"<!\s*(DOCTYPE|ENTITY)", xml, re.I) or "\x00" in xml:
            raise ValueError("unsafe DOCX XML declaration")
        root = ElementTree.fromstring(xml)
        ns = "{" + root.tag[1:].split("}")[0] + "}" if root.tag.startswith("{") else ""
        # Never open external relationships, images, fields or embedded files.
        for i, paragraph in enumerate(root.iter(ns + "p"), 1):
            text = "".join(t.text or "" for t in paragraph.iter(ns + "t"))
            yield f"paragraph {i}", text, []


def pdf(raw, warnings):
    try:
        import pymupdf
    except ImportError:
        warnings.append("PDF support unavailable. Install PyMuPDF or supply text.")
        return
    with pymupdf.open(stream=raw, filetype="pdf") as document:
        if document.needs_pass or document.page_count > 250:
            raise ValueError("encrypted PDF or more than 250 pages")
        for page in document:
            text = page.get_text("text", sort=True)
            if not text.strip():
                warnings.append(f"needs-ocr: page {page.number + 1}")
            for i, line in enumerate(text.splitlines(), 1):
                yield f"page {page.number + 1} line {i}", line, []


def records(ext, raw, warnings):
    if ext == ".docx":
        yield from docx(raw, warnings)
    elif ext == ".pdf":
        yield from pdf(raw, warnings)
    else:
        text = raw.decode("utf-8-sig")
        if "\x00" in text:
            raise ValueError("binary contents in text material")
        if ext == ".csv":
            rows = csv.reader(io.StringIO(text, newline=""), strict=True)
            start = 1
            for row in rows:
                end = rows.line_num
                location = f"line {start}" if start == end else f"lines {start}-{end}"
                yield location, " | ".join(row), ["data"]
                start = end + 1
        else:
            for i, line in enumerate(text.splitlines(), 1):
                yield f"line {i}", line, ["literature", "source"] if ext == ".bib" else []


def read_material(path: Path) -> dict:
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("provide a regular local file of at most 16 MiB")
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    items, warnings = [], []
    report = dict(file=str(path.resolve()), sha256=sha, status="blocked", items=items, warnings=warnings)
    ext = path.suffix.casefold()
    if ext not in {".txt", ".md", ".bib", ".csv", ".docx", ".pdf"}:
        warnings.append("refused: unsupported format. Supply text, Markdown, BibTeX, CSV, DOCX or PDF.")
        return report
    try:
        for location, line, extra in records(ext, raw, warnings):
            for i, match in enumerate(re.finditer(r"[^。！？\n]+[。！？]?|[。！？]", line), 1):
                phrase = match.group().strip()
                if not phrase:
                    continue
                for offset in range(0, len(phrase), MAX_TEXT):
                    if len(items) >= MAX_ITEMS:
                        warnings.append("truncated: provide a smaller selection to inspect remaining material")
                        report["status"] = "extracted"
                        return report
                    piece = phrase[offset:offset + MAX_TEXT]
                    locator = f"{location} segment {i} offset {offset}"
                    uid = hashlib.sha256(f"{sha}\0{locator}\0{piece}".encode()).hexdigest()[:20]
                    fields, labels = classify(piece, extra)
                    if "refused-sensitive" in labels:
                        piece = "[sensitive excerpt withheld]"
                    items.append(dict(id="m-" + uid, location=locator, text=piece, fields=fields,
                                      targets={field: TARGETS[field] for field in fields},
                                      labels=labels, trusted=False))
    except (BadZipFile, ValueError, ElementTree.ParseError, csv.Error, RuntimeError, OSError, EOFError) as exc:
        items.clear()
        warnings.append(f"refused: unreadable or unsafe {ext} content ({type(exc).__name__})")
        return report
    if items:
        report["status"] = "extracted"
    elif any(w.startswith("needs-ocr") for w in warnings):
        report["status"] = "needs-ocr"
    elif not warnings:
        warnings.append("no readable excerpts")
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", type=Path, nargs="+")
    args = cli.parse_args()
    try:
        result = [read_material(path) for path in args.files]
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    print(json.dumps(dict(materials=result), ensure_ascii=False))


if __name__ == "__main__":
    main()
