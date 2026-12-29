# Before a journal paper leaves the author

Use for a full journal manuscript, including revision to a named venue.
For older projects keep their recorded contract. A journal article differs
from a degree thesis in audience, contribution and the evidence readers
will expect. An essay, ordinary article, abstract, edit or grant does not
inherit this contract solely by citing the venue.

## Determine scope before drafting

1. Retrieve the accepted research question, comparison, audience, strongest
   competing explanation, field guidance, unresolved sources and empirical
   concerns. Use [comparable articles](../../journal-fit/references/comparables.md)
   to create comparison.json with a dated, traceable chapter plan. Distinguish
   an unavailable primary policy from a verified rule. Present that distinction
   to the student. Retain uses and transfer limits in any local draft.
2. For each top-level section specify what the reader must be able to
   understand or reproduce, evidence, planned scope and its rationale. Plan
   the actual intellectual work, including background missing from a compact
   draft. A printed page median, score and provisional space allocation prompt
   investigation. None sets an acceptance threshold.
3. Use `--plan journal` for seven common functions and five further tests.
   Develop the debate through conflicting findings, walk a concrete observation
   or derivation through competing treatments, synthesize across sections,
   distinguish the contribution from the closest precedent, and show what
   changes for a reader of the chosen journal. Place these arguments where
   they belong. Functions can share a chapter. Do not put review labels in
   academic prose. Keep sources, uncertainty and limiting comparisons visible.

## Writer and reader commands

For guided lifecycle 3 the outlet analyst returns comparison.json in the
resolved reviews folder. The assigned chapter writer copies it unchanged
beside before.tex, before.md or before.txt in the new version folder, then
returns both files under their own task. The assigned reader returns a
completed *-chapters.json there under their own chapter-review task. The
author cannot make this submission on behalf of the reader. Use the exact
assigned filenames in all commands, including any later revisions.

Resolve the workspace and the supplied skill folders first. Work inside the
new version folder under resolved papers. Set WRITING and FIT to the absolute
research-writing and journal-fit skill directories. Use version-local paths,
ordinary files and new names throughout. Do not overwrite earlier evidence.

```sh
uv run --no-project python "$FIT/scripts/compare.py" comparison.json
uv run --no-project python "$WRITING/scripts/check_depth.py" --plan journal > plan.json
```

Write the sections, investigate gaps and keep a readable draft before
critique, for example before.tex. For TeX use unique literal chapter headings
or, without chapters, ordinary unstarred section headings. Keep the heading
and its prose in the same source. Markdown uses level-one headings or level
two under one title. Plain text uses the planned headings on their own lines.
Use the literal heading text for both the comparison chapter key and each
function's chapter. Avoid extrapolating a machine check to macro-generated
or unsupported layouts. When needed retain a faithful reviewable text export,
bind it to the delivered version and verify against the PDF.

**Reader.** Assign a separate research reader, distinct from the author and
the eventual editor. Someone who just wrote the text cannot supply an
independent opinion. The reader may consider all chapters in one sitting.
Use the actual author and reviewer actor identifiers, shown here as A and K.
Keep a separate transcript of the assignment, reading and return. If this
cannot be performed, disclose the gap and leave the map partial.

```sh
uv run --no-project python "$WRITING/scripts/journal_cycle.py" prepare \
  comparison.json before.tex --author A --reviewer K > reading-form.json
```

The reader opens each assigned passage, the chapter plan and sources, then
saves a completed copy as reader-chapters.json. Keep generated identifiers and
hashes unchanged. For each chapter use a unique literal prose quote on
one line, a concrete objection, and a test or evidence locator that could
change the reading. Give one decision per chapter.

- `revise` requires a specific change to reasoning, exposition or evidence.
- `retain` means the reader tested an objection and found the passage defensible.
- `unresolved` identifies missing evidence or a question still requiring review.

Examine what the best competing paper can explain, where two designs diverge,
whether uncertainty limits the result and what changes downstream. Quote
the vulnerable line, not just a heading. Refer research defects back to the
owning skill before an author tries to solve them in prose. A reader cannot
supply the author's answer.

**Writer.** Read every objection and re-open the evidence. Add needed
comparisons, derivations or counterexamples. Preserve qualified findings
that survive the challenge. If an objection cannot be answered, narrow the
claim or return to the relevant research stage. Keep superseded drafts.
Re-read any unresolved chapter with a separate reader after repair, saving
a distinct before2.tex and reader2-chapters.json. Repeat the preparation step with
the new names before the new reading.

```sh
uv run --no-project python "$WRITING/scripts/journal_cycle.py" reply \
  comparison.json reader-chapters.json > replies.json
```

Append later reading files to that command in chronological order for
multiple rounds. Each response points into the next reviewed draft, or the
delivered source for the last round. Fill the exact resulting passage, the
new or rechecked evidence and locator, and a reply explaining the inference.
In scope_review assess each chapter against the original question and planned
substance. Explain omissions, justified brevity or additional research needs.
For a revision point to genuinely new text. Keep prior disagreements visible.
Unresolved work on the last reading stays open. Do not invent a favorable
assessment or pad the paper.

Place the filled replies object under `journal` in a copy of plan.json.
Complete the usual function records with paired excerpts in their named
chapters, target and included file hashes. Use an actual goal source and
writer ID. Save as a versioned file ending in -depth.json under resolved
reviews. Check it against the delivered source, e.g. main.tex.

```sh
uv run --no-project python "$WRITING/scripts/check_depth.py" main.tex "$LEDGER" \
  --goal journal --author A
```

For the guided handoff supply the ledger, current main source and PDF.
The verifier also binds the local comparison, reading records, earlier drafts
and included sources. Retain private working files outside the public manuscript
package. On a new version use a fresh folder, preserved evidence and renewed
review of changed material. Recheck the original chapter plan against actual
scope and write back the current journal fit. Explain any gaps in substance,
new limitations or justified brevity in the chapter responses.

## Read the whole version

Read the manuscript continuously and state the strongest reason a skeptical
editor might decline it. Return the same version for the formal panel,
citation audit and separate editorial reading. The chapter checks locate
passages and hash evidence. They cannot establish a reader's identity,
verify a citation's meaning, grade the contribution or authorize submission.
Counts are approximate source indicators. Read the rendered prose and any
applicable venue counting rule before interpreting them.
