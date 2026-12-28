# /// script
# dependencies = ["pymupdf==1.26.5"]
# ///
"""Create a visual reading copy and searchable transcript. Keep stdout private."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(source, destination):
    data = source.read_bytes()
    if destination.exists() or destination.is_symlink():
        raise ValueError("choose a new directory")
    with pymupdf.open(stream=data, filetype="pdf") as original, pymupdf.open() as copy:
        if not original.is_pdf or not len(original) or original.needs_pass:
            raise ValueError("expected a readable PDF")
        pages = []
        for index, page in enumerate(original, 1):
            pages.append(f"[{index}]\n" + page.get_text(sort=True))
            image = page.get_pixmap(dpi=144, alpha=False, annots=False)
            output = copy.new_page(width=page.rect.width, height=page.rect.height)
            output.insert_image(output.rect, pixmap=image)
        pdf = copy.tobytes(garbage=4, deflate=True, no_new_id=True)
    transcript = "\n\n".join(pages).encode("utf-8")
    with TemporaryDirectory(dir=destination.parent) as tmp:
        scratch = Path(tmp)
        (scratch / "paper.pdf").write_bytes(pdf)
        (scratch / "paper.txt").write_bytes(transcript)
        destination.mkdir(exist_ok=False)
        for name in ("paper.pdf", "paper.txt"):
            (scratch / name).rename(destination / name)
    return dict(source_sha256=digest(data), pdf_sha256=digest(pdf),
                transcript_sha256=digest(transcript), pages=len(pages),
                human_inspection_required=True, identity_verified=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    try:
        result = prepare(args.source, args.destination)
    except (OSError, RuntimeError, ValueError) as error:
        cli.error(str(error))
    print(json.dumps(result, indent=2))
