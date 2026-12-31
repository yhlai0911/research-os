# Fresh editorial reading

Use this procedure for a final journal opinion after the current panel and
citation audit. The editor reads the whole manuscript, even after a successful
comparison. Prior reviewers can close their own issues. An editor can identify
different concerns or still recommend a major revision. Do not reopen an
unchanged study to chase a favorable outcome.

Treat the original commission as controlling. Before reading the manuscript,
state what would count as substituting an easier question, unit, model or
population. Test these conditions explicitly against the implemented study.
When reviewing the evidence index, inspect the independent application report,
including contrary findings. Address disagreements with the underlying evidence.
No automated score or earlier panel can settle that judgement.

## Before opening the paper

1. Assign a fresh context to an editor who had no role on the study, including
   earlier versions and review. A new label for the same context is inadequate.
   Disclose simulated roles, access limits and any accidental unblinding. If a
   fresh reader is unavailable, keep this check pending and explain why.
2. Use only the original direction, confirmed question, journal and level from
   `dispatch.py prompt --actor E`. Before reading findings, history, briefing,
   directions from an author, or manuscript files, fill [editor-blind.json](../assets/editor-blind.json)
   as a new `*-editor-blind.json` under the returned project-relative
   `output_dir` (a dot means the project root). Use exclusive creation,
   e.g. Python's file mode `x`. Do not inspect directory listings, guess a
   reviews path or write it to a scratch directory. Preserve
   the exact `question` and actor. Relate three distinct, concrete tests to
   `confirmed_question`. What would add value over the nearest paper? What
   would distinguish rival explanations? What could merit rejection even
   after corrections?
3. Freeze this record with `dispatch.py blind --actor E --file PATH`. Use the
   same project and journal throughout. Immediately run `dispatch.py advance`
   under the same actor. Use only the returned assignment's briefing.
   Do not issue a separate briefing, checkpoint, history or status request.
   Wait for the actual editorial
   assignment before inspecting the work. Preserve the original file. A
   failed, withdrawn or stale assignment requires a fresh context, a new
   editor and new frozen tests.

## Read independently

Open only the current PDF and source named in the assignment's `briefing`.
Disclose any identifying details. Revisit the original question, then
form a provisional judgement before consulting the author response and earlier
opinions. Read the assigned evidence, prior full-text and reference reports,
chapter history and any challenges the authors limited or left unanswered.
Test the strongest objection, including a concrete check of decisive evidence.
Judge the journal's real audience and comparable material within access limits.
State which references could only be checked from an abstract. Use specific
articles and locators when available. Missing comparable evidence should remain
explicit. Do not infer content from a title, count, score, page total or layout.

After the independent reading, retrieve only the editor's task from
`dispatch.py status` under `tasks[EDITOR_TASK_NUMBER]`. Save that task as
the local inputs JSON for the following tools. Its `editorial` object supplies
the evidence hashes and concern IDs. Run from the project root with relative paths.
Use unique, new output names and preserve previous records.

```bash
uv run --no-project python "$REVIEW/scripts/editor_verdict.py" prepare \
  --main "$MAIN" --pdf "$PDF" --blind "$BLIND" --inputs "$INPUTS" > "$NEW_TEMPLATE"
```

Save a completed copy as `*-editor.json`. Keep all generated identities and
hashes. Supply the journal and closest competing work with a traceable locator,
or the attempted search and reason for uncertainty. For each axis enter the
one-based physical PDF page, an exact informative quote on it, the challenge,
a distinct evidence-based finding, consequence for the claim and state
(`supported`, `limited`, `repair`, `unverified`). When something is missing,
anchor the criticism to the affected claim. Address the three frozen tests.

| Axis | Read against |
| --- | --- |
| contribution | Closest study, distinguishing result and why it matters |
| venue | Scope, actual audience, comparable papers and unresolved fit |
| design | Divergent predictions, identification assumptions and sampling process |
| evidence | Reconstruction of central finding, uncertainty and contrary cases |
| depth | Weakest passage or chapter, omitted reasoning, effect on later claims |
| rejection | Strongest credible reason to decline, author counterargument and residual risk |

For each carried concern use the supplied ID, an applicable axis, a source
path from evidence, the finding with an exact locator, and the retest that
would change the judgement. Choose `resolved`, `limited`, `open` or
`unverified`. A narrower claim may leave a methodological problem unresolved.
Describe its surviving consequence. Record new problems on the affected axes.
Do not drop negative findings after a successful formatting or citation check.

## Decision and handoff

Give the recommendation, rationale and concrete next step in the reader's
language. Use one of `consider-submission`, `minor-revision`, `major-revision`,
`reject`, `insufficient-evidence`. Separate what the authors corrected from
what the evidence now supports. Explain disagreements with previous readers.
Return all open matters to the author. Identify any test requiring a new
research decision. Keep optional ratings advisory, leave next steps to the user.

For a local check, add the assigned actor, excluded actors (array), original
question and frozen blind_sha256 to the inputs object and run:

```bash
uv run --no-project --with pymupdf python "$REVIEW/scripts/editor_verdict.py" check \
  --main "$MAIN" --pdf "$PDF" --report "$REPORT" --inputs "$INPUTS"
```

For a Traditional Chinese Markdown handoff use `render` in place of `check`,
with identical arguments. Redirect to a new file, then read back the opinion
and source fingerprints. `--inputs` also accepts an assignment containing
`editorial` with the same data. Supply the exclusion list and actor from
the actual assignment for a local check or rendering. If the opinion
conflicts with outstanding concerns, retain and disclose both.

Finish the assigned task with the original completed JSON record. For the
writer's readback, retain the literal recommendation, every `open_items`
identifier, and the hashes in the checkpoint binding. Explain the remaining
limitations and any disagreement. The researcher decides whether to revise.

The dispatcher uses its own assignments and hashes. The tool checks version links,
coverage and quotations, with pdftotext as a fallback. It cannot verify actual
identity, absence of prior knowledge or the judgement itself. Report the
opinion as simulated when applicable. No result confers acceptance, permission
to submit or authority to make the user's decision.
