# /// script
# dependencies = ["pymupdf==1.26.5"]
# ///
"""Read the rendered draft and compare a rebuild. Never certify a venue."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from statistics import median

import pymupdf

CATALOG = Path(__file__).resolve().parents[1] / "references/manuscripts.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(pdf):
    with pymupdf.open(stream=pdf, filetype="pdf") as doc:
        if not doc.is_pdf or not doc.page_count or doc.needs_pass:
            raise ValueError("expected a readable, nonempty PDF")
        text = []
        images = []
        for page in doc:
            text.append(page.get_text())
            pix = page.get_pixmap(dpi=100, alpha=False)
            images.append((pix.width, pix.height, digest(pix.samples)))
        return text, images


def has_chroma(page):
    # Inspect painted output too. Colored rules and shaded panels have no text spans.
    pix = page.get_pixmap(dpi=100, colorspace=pymupdf.csRGB, alpha=False)
    rgb = pix.samples
    return not (rgb[0::3] == rgb[1::3] == rgb[2::3])


def inspect(pdf, profile, spec, rebuilt=None):
    findings = []
    details = []
    sizes, leading = [], []
    anonymous = spec["anonymous"]
    financial = profile.startswith("finance-")
    first_body = spec["body_page"]
    with pymupdf.open(stream=pdf, filetype="pdf") as doc:
        if not doc.is_pdf or not doc.page_count or doc.needs_pass:
            raise ValueError("expected a readable, nonempty PDF")
        if anonymous and (doc.metadata.get("author") or "").strip():
            findings.append("author-metadata")
        if doc.page_count < first_body or doc.page_count > spec.get("max_pages", doc.page_count):
            findings.append("page-count")
        pages = []
        for i, page in enumerate(doc, start=1):
            text = page.get_text()
            pages.append(text)
            width, height = page.rect.width, page.rect.height
            if profile == "academic" and has_chroma(page):
                findings.append(f"{i}:color-review")
            if not text.strip():
                findings.append(f"{i}:empty-or-image-only")
            if (financial or profile == "education-apa") and (
                    abs(width-612) > 1 or abs(height-792) > 1):
                findings.append(f"{i}:draft-letter-size")
            lines = [line for block in page.get_text("dict", flags=0)["blocks"]
                     for line in block.get("lines", [])]
            content = []
            baseline = []
            columns = [0, 0]
            for line in lines:
                spans = [s for s in line["spans"] if s["text"].strip()]
                if not spans:
                    continue
                y = spans[0]["origin"][1]
                value = "".join(s["text"] for s in spans).strip()
                if any(s["color"] != 0 for s in spans):
                    findings.append(f"{i}:nonblack-text")
                if value.isdigit() and (y < 65 or y > height-100):
                    continue
                if profile == "education-apa" and y < 65:
                    continue
                if i >= first_body:
                    baseline.append(y)
                    if spec["columns"] == 2 and len(value) >= 14:
                        if line["bbox"][2] < width / 2:
                            columns[0] += 1
                        if line["bbox"][0] > width / 2:
                            columns[1] += 1
                    if len(value) >= 14:
                        sizes.extend([round(s["size"], 1) for s in spans if len(s["text"]) > 5])
                        if line["bbox"][2] - line["bbox"][0] > width * .45:
                            content.append(y)
                if financial:
                    left, _, right, _ = line["bbox"]
                    margin = 108 if profile == "finance-jf" else 72
                    if left < 68 or right > width-68 or y < margin-3 or y > height-margin+4:
                        findings.append(f"{i}:text-margin")
            rows = []
            for y in sorted(baseline):
                if not rows or y - rows[-1] > 6:
                    rows.append(y)
            if len(rows) > spec.get("max_lines", len(rows)):
                findings.append(f"{i}:line-count")
            content.sort()
            leading.extend(b-a for a, b in zip(content, content[1:]) if 8 < b-a < 35)
            details.append({"page": i, "size": [width, height], "body_rows": len(rows)})
            if spec["columns"] == 2:
                details[-1]["column_lines"] = columns
        if spec["columns"] == 2 and not any(min(d["column_lines"]) >= 3 for d in details):
            findings.append("two-columns-or-insufficient-sample")
        if anonymous and re.search(r"[\w.+-]+@[\w.-]+\.\w+|致謝|acknowledg[e]?ments?", "\n".join(pages), re.I):
            findings.append("possible-identity")
        if financial and not re.search(r"摘\s*要|abstract", pages[0], re.I):
            findings.append("abstract-page")
        if financial and re.search(
                r"^\s*(?:(?:1|I|一)[.、]?\s*)?(?:緒論|前言|引言|研究問題與文獻|introduction)\s*$",
                pages[0], re.I | re.M):
            findings.append("body-on-abstract-page")
        if profile == "finance-jf" and (len(pages) < 2 or not re.search(
                r"揭露|disclosure", pages[1], re.I)):
            findings.append("disclosures")
        if profile == "education-apa" and (len(pages) < 2 or "Abstract" not in pages[1]):
            findings.append("abstract-page")
        if profile == "engineering-ieee" and not re.search(r"Index\s+Terms", pages[0], re.I):
            findings.append("index-terms")
        if re.search(r"研究題名|作者全名與機構|填入期間|Study Title|Paper Title|Word count including notes\s*\n\s*Abstract",
                     "\n".join(pages)):
            findings.append("unfilled-template")
    if not sizes or median(sizes) < spec["minimum_pt"] - .25:
        findings.append("body-size-or-insufficient-sample")
    if spec["columns"] == 1:
        # In the generic 12pt article setspace multiplies a 14.5 TeX point
        # baseline by 1.241. PDF coordinates use 72, not 72.27, points per inch.
        # Allow one hundredth of a PDF point for coordinate rounding.
        threshold = 18 if profile == "finance-jf" else 22
        if profile == "academic":
            threshold = 14.5 * 1.241 * 72 / 72.27 - 0.01
        if not leading or median(leading) < threshold:
            findings.append("leading-or-insufficient-sample")
    comparison = None
    if rebuilt is not None:
        text, images = snapshot(pdf)
        second_text, second_images = snapshot(rebuilt)
        comparison = {"sha256": digest(rebuilt), "bytes": pdf == rebuilt,
                      "text": text == second_text, "pixels_100dpi": images == second_images}
        if text != second_text or images != second_images:
            findings.append("rebuild-content")
    return {"profile": profile, "pdf_sha256": digest(pdf), "catalog_sha256": digest(CATALOG.read_bytes()),
            "pages": details, "median_text_pt": median(sizes) if sizes else None,
            "median_leading_pt": round(median(leading), 2) if leading else None,
            "comparison": comparison, "findings": sorted(set(findings)),
            "manual": spec["manual"], "venue_verified": False}


if __name__ == "__main__":
    specs = json.loads(CATALOG.read_text(encoding="utf-8"))
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=specs)
    cli.add_argument("pdf", type=Path)
    cli.add_argument("--rebuilt", type=Path)
    args = cli.parse_args()
    try:
        report = inspect(args.pdf.read_bytes(), args.profile, specs[args.profile],
                         args.rebuilt.read_bytes() if args.rebuilt else None)
    except (OSError, ValueError, RuntimeError) as exc:
        cli.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(3 if report["findings"] else 0)
