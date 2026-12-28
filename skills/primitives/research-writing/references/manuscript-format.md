# Field, venue and review stage

First read [writing decisions](journal-practice.md) for a full paper.
For Taiwanese degrees or an NSTC application switch to [Taiwan formats](taiwan.md).

For full paper drafts, resolve the brief, primary discipline, document class,
language, venue, stage and identity policy before typesetting. Use the current
user or institution template and verified target rules first. Resolve conflicts
before asserting compliance. A degree thesis, proposal, published article or
isolated paragraph does not inherit a journal submission layout.

Use [manuscripts.json](manuscripts.json) for scoped source links and rules.
Reopen the authority and log URL, section and access date on each targeted job.
If the authority cannot be checked, label the local adaptation, keep a useful
draft and leave exact compliance blocked. Never fabricate author information,
anonymous acknowledgments, ethics clearance or disclosures.

## Draft defaults

Use the same scholarly presentation for papers, plans and proposals in
every language. Default to black text and rules on white paper, serif body,
numbered sections, ordinary running paragraphs, page numbers, captions and
managed references. Let the argument flow across pages. Do not insert colored
section banners, summary cards, display counters, dashboard headers or a
forced page break per section. A separate reading companion is optional.
Respect an explicit template or purpose-dependent color in an exhibit.

For example, from research-writing run
`uv run --no-project python scripts/setup_manuscript.py education-psychology --language zh-TW --kind plan --create NEW`.
Use paper, plan or proposal. Proposal seeds a general prospective draft.
English and Traditional Chinese templates use identical typographic defaults.
Chinese needs XeLaTeX, xeCJK and Noto Serif CJK TC. Localize the managed
bibliography as needed. Check both the PDF and a clean rebuild. The academic
profile flags visible color on rendered pages for review, including graphics.
Check legitimate color with the user-supplied format before changing it.

When no venue or guide is specified, use the general academic draft. Do not
wait for style input. Use legible serif text, ordinary paragraphs, page
numbers, clear exhibits and a field-appropriate managed citation system.
The headings in academic.tex are prompts, not a mandatory IMRaD sequence.
For a supplied guide, pin its hash with compose_study.py --style-guide and
apply its actual instructions manually, without running active content.
Use a venue preset only on explicit selection. These
are original working templates for authors, not official publisher files.
The optional finance-review profile borrows the RFS anonymous review layout. Letter paper,
one-inch margins, 12 pt serif and a numbered structure are local choices.
Chinese finance templates use Noto Serif CJK TC with Liberation Serif for
italics. English journal word limits cannot be verified by counting Chinese
characters. Keep a translation and language adaptation distinct from submission.
A named JF target needs a separate disclosure page and identified title page.
For an RFS submission prepare [the cover](../assets/finance-cover.tex)
separately after the author supplies the details.

Use the requested language. Adapt the English education, engineering and history
examples explicitly if translating. Keep proof pages monochrome, use ordinary
paragraphs, consistent heading levels, no branding, colored dividers or workflow
headers. Number pages, explain units, estimation sample, horizon, weighting and
uncertainty in each table note. Set captions above tables, below figures unless
the venue specifies otherwise. Cite and discuss each exhibit. Keep whole tables
legible. Split long tables with repeated headers before reducing type size.

## Build and inspect

For plain one-line LaTeX table rows, copy [the cell ledger](../assets/table-values.json)
for selected estimates and interval endpoints. Run
`uv run --no-project python scripts/check_table_values.py main.tex cells.json`.
Use a unique trimmed row prefix, one-based column and item (1 for a scalar or
lower bound, 2 for the upper bound of [low,high]). Supply a decimal or exact
ratio string in final units and its independent evidence locator. Round only
once, ties away from zero. If the venue requires another rule, check by hand.
Exit 2 indicates an invalid mapping, 3 a display discrepancy. This checks only
the selected source cells. Verify inputs, units, sign, rounding, transformations,
unsupported notation and the rendered PDF separately.

From this skill directory, set OUT to a **new** version directory under the
resolved papers path. Omit --create to inspect options without writing.

```sh
uv run --no-project python scripts/setup_manuscript.py finance-social-science --profile finance-review --create "$OUT"
sh "$OUT/build.sh"
uv run --no-project --script scripts/check_manuscript.py finance-review "$OUT/main.pdf" --rebuilt "$REBUILT"
```

Replace every teaching prompt with evidence. Use managed references. Finance
uses natbib and plainnat for author-date drafting only. Verify journal-specific
punctuation separately. Education and history require enabling the marked
biblatex/Biber lines for substantive work, including APA references or managed
footnotes. IEEE uses the installed IEEEtran class and bibliography via pdfLaTeX.
Other templates use XeLaTeX. If Biber is unavailable, an approved managed
BibTeX alternative may support a draft. Check punctuation and coverage by
hand and explicitly leave exact style compliance open. Install missing dependencies or flag a blocked
build. The build fixes the PDF timestamp for reproduction. Record actual run
times separately. Preserve the first log even on failure.

Rebuild in a separate empty directory from only the packaged sources. Omit
--rebuilt for an initial inspection. Exit 3 means inspect findings by page,
2 means invalid input. The checker samples text spans, baseline distances,
color and layout geometry. Short samples, equations, tables, side notes and
footers can distort estimates. Manually confirm columns, line limits, abstract
word count, subheadings, margins, required files, font substitutions, figures,
rights and anonymity on every page. Record justified exceptions rather than
altering the manuscript to game a metric.

Complete [the review](../assets/manuscript-review.md) on each version and pin it
to the rendered PDF. Reconcile content changes before acceptance. Distinguish
binary identity from equivalent text and 100 dpi page images. Never report a
byte-identical build on visual evidence alone. Include the layout result with
the ordinary scholarly-delivery receipt. Neither replaces the other.
