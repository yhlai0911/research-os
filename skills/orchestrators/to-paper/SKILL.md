---
name: to-paper
description: Draft an academic paper from verified research artifacts.
---

# To Paper

Use [degree and release tests](../../primitives/research-review/references/level.md)
for full and provisional products. Expose restrictions before describing readiness.

For full papers and thesis revisions use the [chapter cycle](../../primitives/research-writing/references/chapter-cycle.md).
Recover the intended use and its source. Pass the goal, chapter plan and
open questions to the renderer. Inspect its goal-specific depth report and
whole-text finding before calling a draft complete.
For [guided delivery](../../primitives/research-assistant/references/guided-delivery.md)
return the manuscript body, *-depth.json and PDF for the same version.
Show the passage, its evidence and the strongest objection for each repair.

For new journal-level work start the [journal cycle](../../primitives/research-writing/references/journal-cycle.md)
before drafting. Use goal `journal`. Read the current outlet evidence and
plan, commission a separate reader for the chapters, answer the findings
and replay all rounds against the actual manuscript. On revision repeat the
cycle on the new version. Recheck fit and give the final editor the current
limitations. Keep publication page comparisons advisory.
In guided lifecycle 3, assemble only after the assigned chapter reader
returns their *-chapters.json. Preserve it and the preliminary draft in
this version. Use the reader's recorded identifier in the depth ledger.
Continue a legacy project under its recorded contract.

For full research apply [article depth](../../primitives/research-writing/references/article-depth.md).
For a Taiwanese degree use [Taiwan formats](../../primitives/research-writing/references/taiwan.md)
instead of a journal preset. Keep school, degree, language and delivery medium separate.

For a manuscript load [manuscript format](../../primitives/research-writing/references/manuscript-format.md)
before typesetting. Default to ordinary academic typography with the field's
research and writing conventions. Use a supplied template when one exists.

Run `$render-research-deliverable` with:

- destination: `paper blueprint` when required analyses or results are missing;
- destination: `manuscript draft` only when completed results and provenance exist;
- source: the current canonical Research Brief and registered result artifacts;
- journal, language, format, and style from the user's request.

For paper/thesis delivery, require the renderer's scholarly-delivery contract: developed academic prose and verified literature, explained numbered equations where applicable, managed citations in the selected style (APA by default), editable LaTeX, an actual LaTeX-compiled PDF, first-build evidence, visual QA and a source package. Missing compilation or evidence means partial/blocked delivery, not permission to substitute Word-to-PDF or invent sources. A blueprint remains a blueprint even when its PDF compiles.

This wrapper requires a current canonical Research Brief. If the workspace or brief is missing, stop and recommend `$research-auto` or `$research-2-brief`; do not silently create the prerequisite here.

Stop after readback. Never fill a results section with expected, simulated, or plausible findings unless they are explicitly labeled as such and the requested artifact permits them.
