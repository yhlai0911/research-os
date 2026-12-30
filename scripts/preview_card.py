"""Render a local, script-free application handoff for a nontechnical reader."""
import argparse
from html import escape
import json
from pathlib import Path


def render(card):
    review = card["review"]
    rows = (("適用情境", "purpose"), ("限制", "limits"), ("文獻依據", "source"),
            ("適用案例", "positive"), ("容易誤用的案例", "near_miss"),
            ("缺少資料時", "missing"), ("獨立複查", "retest"), ("使用條款", "terms"),
            ("審查者", "reviewer"), ("檔案 SHA-256", "sha256"))
    sections = "".join(f"<dt>{label}</dt><dd>{escape(review[key])}</dd>"
                       for label, key in rows)
    return f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>研究能力包預覽</title><style>
body{{max-width:46rem;margin:5vh auto;padding:1rem;color:#193234;background:#faf9f4;
font:18px/1.7 system-ui;overflow-wrap:anywhere}}dt{{font-weight:bold;color:#126051}}
dd{{margin:0 0 1em}}blockquote{{margin:0;padding:1em;background:#dfefe8}}
</style><header>Research OS　／　離線能力包</header>
<h1>{escape(card['profile'])}　{escape(card['version'])}</h1>
<p>把壓縮檔和這張卡片交給研究助理，直接說</p>
<blockquote>請先檢查來源、版本、授權與安全性，告訴我適不適合這個研究。等我確認後才安裝，保留原來的版本。</blockquote>
<p>這張卡片只列出提供者的聲明。請從可信管道另行核對檔案指紋。</p>
<dl>{sections}</dl></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path)
    parser.add_argument("page", type=Path)
    args = parser.parse_args()
    page = render(json.loads(args.card.read_text("utf8")))
    with args.page.open("x", encoding="utf8") as out:
        out.write(page)
