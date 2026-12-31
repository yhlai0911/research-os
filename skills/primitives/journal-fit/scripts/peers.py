"""Compute descriptive page spans and verify full-text comparison anchors."""
import json
from pathlib import Path
from statistics import median
import sys


def profile(rows, root):
    spans, ids, examples = [], set(), {}
    for row in rows:
        locator = row["url"]
        if not locator.startswith("https://") or locator in ids or not row["title"].strip():
            raise ValueError("distinct peer records required")
        ids.add(locator)
        if row["access"] not in ("abstract", "metadata", "full"):
            raise ValueError("access")
        if row["target"]:
            start, end = row["pages"]
            if not 0 < start <= end:
                raise ValueError("page range")
            spans.append(end-start+1)
        if row["access"] != "full":
            if row.get("anchors"):
                raise ValueError("cannot infer article structure from metadata")
            continue
        path = root / row["text"]
        if path.is_symlink() or not path.is_file() or path.resolve().parent != root.resolve():
            raise ValueError("use local peer text")
        pages = path.read_text().split("\f")
        if not row["anchors"]:
            raise ValueError("locate peer evidence")
        for page, passage in row["anchors"]:
            if not 1 <= page <= len(pages) or not passage.strip() or passage not in pages[page-1]:
                raise ValueError("unverified peer example")
        examples[locator] = row["anchors"]
    return dict(target_spans=sorted(spans), median_pages=median(spans) if spans else None,
                examples=examples, advisory=True)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    print(json.dumps(profile(json.loads(src.read_text()), src.parent), ensure_ascii=False))
