---
name: research-review
description: "Review research as a skeptical journal panel across contribution, theory, identification, measurement and data, evidence, and execution. Use when the user asks for peer review, referee comments, pre-submission audit, red-team review, major-revision risks, or an independent assessment of a paper, brief, model, or proposal."
---

# Research Review

When a commissioned draft arrives, use [independent review](assets/independent-review.json)
and [discrimination](references/discrimination.md). Return a reader report
with issues keyed by persistent ID, decision, reason, and actionable retest.
On each revision reopen the entire changed argument and compare the diff.
Only accept against the new manuscript hash with a located quote. Forward
remaining items to research-writing even when the numerical score is high.

For matched studies include the complete revised section decisions as
`units` in the external report for settle.py. Missing coverage remains open.
For natural commissions inherit the audit pending list and every earlier
report. Assign new IDs for new defects. Include the manuscript hash, exact
passage and independent retest before closing any ID. Author claims alone
cannot close questions. Check the reader identity outside the project.

When a return exposes missing expertise, identify the failed inference,
the smallest counterexample and the skill that owns the decision. Route
these to research-knowledge-creator for external comparison. A frozen
experiment queues this after unblinding. Recheck the original and a transfer
case before recommending adoption. Distinguish unreported procedures from
evidence of absence. Test whether the argument survives its most plausible
alternative, including the abstract, captions and closing recommendation.

Where available inspect synthesis.json, burdens.json, challenges.json and
the version's audit. Reconstruct the nearest comparison, try defeating the
contribution, look for missing questions that the author's plan concealed,
and recompute the method's most failure-prone branch independently. Check
the stated stop criterion, counterargument and downstream claim for every
unit. Return thin summaries and recoverable missing work to the author.
Mark access-limited claims unresolved until scoped honestly.

For full manuscripts and returns load [section review](references/returns.md).
Do not promote a receipt to an academic verdict. In matched trials keep
the original data allowlist through re-review. Missing data remains open.

For quality comparisons and matched trials apply
[discrimination and negative controls](references/discrimination.md).
Keep unresolved substantive objections visible even at high scores.

Read the manuscript unaided first. Restate the question and reconstruct
the main method and result from its pages. List what only the code reveals.
Try to defeat the main interpretation using the closest competing study,
a defensible alternative and at least one adverse observation. Map defects
to owner, location, affected claims, minimum repair and a falsifiable recheck.
Distinguish a failed prerequisite from a cosmetic omission. Do not clear a
critical defect because files match or a limitation was disclosed. A delta
review closes only the reviewed change. Keep prior objections in the handoff.
Follow [return rules](../research-assistant/references/scholarship.md).

For an assigned final journal editor, follow the [fresh editorial reading](references/editor.md)
before opening a manuscript or prior opinions. Freeze the original-question
tests using the [blind criteria](assets/editor-blind.json), then use
[editor_verdict.py](scripts/editor_verdict.py) for the full-version opinion.
This role has separate completion criteria and never replaces the panel or
reference audit.

For topic, defense and manuscript review apply [level and value checks](../research-assistant/references/admission.md). Independently challenge close substitutes before design correctness. Reject cosmetic alternatives and unsupported originality.

For professional_for, use the [independent application review](references/professional.md)
and its supplied template. Review the original commission directly. Test the
strongest objection even if the writer has narrowed the claim. Return a
specialist report separately from editorial, manuscript and citation readings.

At first submission request code, source and edition registers, correction and
sample bridges, model settings, rights, rebuild command and output fingerprints.
Where any are unavailable record the specific scope left unverified. Challenge
selection versus substitution separately and verify working-paper attribution.
For pivotal citations check [edition-specific claims](../literature-landscape/references/editions.md)
against the actual passages. A title can identify a question but cannot
establish a result. For OHLC evidence verify [market diagnostics](../data-feasibility/references/market-data.md)
against the complete observed dates and estimation sample.

For degree or independent review use [academic calibration](references/level.md)
and the [original-question challenge](../research-workspace-contract/references/mission.md).
For evidence-bearing checks add --require-evidence to check_review.py. Each axis
needs a one-based page, exact quote from that page, challenge and consequence.
Use page 1 for the whole plain-text design. For a manuscript supply --pdf
and run with uv run --no-project --with pymupdf python. Reviewers of an image-only
copy can provide locators, but verify quotes on the corresponding text PDF after
disclosure controls. Without verifiable text, use manual checks and state limitations.
A structural pass never grants academic approval.

For a requested blind comparison read [blind review](references/blind-review.md).
Keep the key and ordinary author-facing records separate from the reader packet.

For academic plans and papers, after intake use the [advisory worksheet](references/rubrics.md)
to guide drafting and review. Honor the user's target and final choice. Give
section evidence and revision options. Ratings never gate progress or acceptance.

Ask what would make a skeptical reviewer **reject** the work. Keep the six review axes independent so strength on one axis cannot hide failure on another.

For academic manuscript targets, also read the shared [academic-prose contract](../research-writing/references/academic-prose.md). Check connected argument, clear referents, consistent precise terms, the applicable citation style (APA when no field or destination style applies), and preserved uncertainty. Flag slide-like prose and unsupported ASD-STE100 compliance claims with locations and concrete repairs; retain necessary tables, equations, hypotheses, method steps and actionable review structures. A fixed sentence length or controlled-English word list is not an academic acceptance gate, and polished prose cannot offset a validity failure.

## Pin the review target

On a full manuscript test [argument depth](../research-writing/references/article-depth.md).
Use the [chapter cycle](../research-writing/references/chapter-cycle.md) to
test the actual target against its intended use. Report the weakest inference
and locate its consequences. A delta verdict resolves only its scoped issues.
Return any broader gap separately to full-target review without changing the
delta's scope or counting a low advisory score as a failure.
On a plan use the [prospective checks](../render-research-deliverable/references/prospective-writing.md).
Before closing a revision repeat the applicable [counterchecks](../research-writing/references/authoring.md).
Read the mapped passages against their evidence. Challenge a shift from the
opening question to a different outcome, selective counterexamples, unsupported
claims of novelty, unexamined alternative readings and a discussion that only
repeats results. For quantitative tables rederive estimates from the original
scale, then check displayed cells and interval endpoints before closing an issue.

1. Resolve `.research/config.yaml` per [writeback-protocol.md](../research-workspace-contract/references/writeback-protocol.md). Stop with `blocked: research_workspace_not_initialized` when it is absent or invalid.
2. Resolve the canonical context, claims, briefs, maps, plans, papers, proposals, reviews, pilots, and decisions paths from that file. Treat paths such as `.research/CONTEXT.md` and `.research/evidence/claims.yaml` only as baseline defaults; never probe them before resolution.
3. Select one review mode:
   - **full-target** for a first review of one immutable paper, proposal, brief, model, or result set; or
   - **comparison** for a revision, response-to-review, or any request to review changes.
4. In full-target mode, pin one target by path, version, commit, or hash and read it in full. In comparison mode, pin both base and target identities and run `research-workspace-contract/scripts/build_comparison_packet.py` to create one deterministic packet containing both hashes, changed sections, changed claim IDs, changed tables, and the unified diff.
5. If the packet status is `no-op`, register and report a read-back `no-op`; do not invent review findings. Otherwise freeze the packet hash and give the exact same packet plus linked evidence to every axis.
6. Load only the evidence, decisions, pilots, and prior reviews needed to test the full target or packet. Stop when the mode, target, base, packet, or a required resolved path is ambiguous; request workspace repair instead of inventing a parallel path.

Preserve the resolved claims registry's `schema_version`, declared `statuses`, existing claim IDs, status history, and unrelated entries. Use only statuses already declared by that registry; keep axis and overall review verdicts in the review rather than adding them as claim statuses.

## Run six independent attacks

For simulated manuscript review, request an independent fresh non-author context
before revision. Send the frozen target, evidence and task without the author's
verdict. Separate axes when feasible. The reviewer writes the [review record](assets/independent-review.json)
in resolved reviews, one or more axes per assigned reviewer. Each axis appears
once per panel. Authors respond separately. Recheck changed evidence in a new
record on the revision, linking the same frozen delta as citation review.
Use [check_review.py](scripts/check_review.py) from this skill:

```bash
uv run --no-project --with pymupdf python scripts/check_review.py --require-evidence --author AUTHOR --target MAIN.tex --pdf MAIN.pdf RECORD.json > INITIAL.check.json
uv run --no-project --with pymupdf python scripts/check_review.py --require-evidence --author AUTHOR --base MAIN.tex --base-pdf MAIN.pdf --previous RECORD.json --previous-check INITIAL.check.json --target NEW.tex --pdf NEW.pdf --response REPLY.md --packet DELTA.json RECHECK.json > REVISED.check.json
```

Set packet_sha256 to the exact packet digest for comparison, null on first read.
For a compiled manuscript set pdf_sha256 on every pass. On initial-to-revised
comparison pin response_sha256, repeat --previous for all first-panel records
and include each closed ID once across the panel in resolved, each with id,
locator and evidence. Leave unresolved items open. A historic source-only
check does not verify the PDF or closure. Use --previous-check and --base-pdf
even on the first evidence recheck. The initial review has no previous packet.
On later revisions use the immediately preceding source, PDF, records and
check as the base and add --previous-packet PRIOR_DELTA.json. Match the exact
prior file digest to status.manuscript.last_check_sha256 before checking.
Preserve the original JSON bytes even on exit 3 (revision or blocked).
Use a new output file on every pass. Exit 2 means the inputs failed checks.
Attach the frozen delta and author response as files at dispatch finish
for the revised manuscript or its review. Their digests must match the panel.
To migrate an unlinked first recheck, repeat verification against the
preserved initial evidence in a fresh chain. Never edit a journal or a hash.
An unlinked fresh reading can only carry outstanding IDs as open findings.
To retire any of them, use a linked recheck.
The check matches prior record digests and carries forward unresolved IDs.
Verify the archived outputs against the frozen chain separately. The tool
cannot authenticate prior files or independently judge the repairs.
Apply [the manuscript review](../research-writing/assets/manuscript-review.md)
to check actual venue layout, denominators and timing, closest-study column
and outcome definitions, and inference on dependent estimates.
Use repeated `--include rows.tex --include refs.bib` with build_comparison_packet.py
for shared relative inputs. Inspect changed sections, tables, displayed equations,
citations and input changes against the rendered documents, including inline
math and macro expansions. Do not rely on a no-op if file coverage is incomplete.
Exit 2 rejects invalid identity or evidence. Exit 3 requires repair or missing
axes. Exit 0 checks recorded passes, not reviewer authenticity or scholarship.
If no reviewer is available, label self-review and leave independence unverified.

Apply the [academic study workflow](../research-workspace-contract/references/study-workflow.md) at review. Inspect field-specific evidence and the actual genre, including contested interpretations, failed tests and conflicts between subfields. Challenge convention-based assumptions. Test the required functions even if chapter titles differ.

Review these axes in separate contexts or parallel subagents when available. In comparison mode, every axis must acknowledge the same packet ID and hash and may inspect unchanged context only to understand a changed item:

1. **Contribution** — test novelty, material delta, importance, and the closest competing work.
2. **Theory** — test mechanism, actors, incentives, boundary conditions, and discriminating predictions.
3. **Identification** — test estimand, counterfactual, timing, assumptions, rival explanations, and causal language.
4. **Measurement and data** — test construct validity, provenance, coverage, missingness, alignment, and licensing.
5. **Evidence** — test whether results, citations, robustness, and uncertainty support every material claim.
6. **Execution** — test reproducibility, internal consistency, completeness, ethics, and whether the promised study was actually run.

Require each axis to report:

- one verdict: `pass`, `minor-revision`, `major-revision`, `reject`, or `blocked`;
- findings tied to exact claims, sections, tables, equations, or artifacts;
- why each finding matters;
- the smallest evidence or change that would resolve it; and
- what was checked when no issue was found.

Assign stable finding IDs. For each required repair, also name the decision or execution owner, affected artifact and dependencies, observable acceptance test, and recommended return workflow. Keep findings `open`, `resolved`, `accepted-limitation`, or `blocked` in the review. A review-only request ends with actionable feedback and does not authorize silently changing the target. A requested revision is complete only after the actual changed artifact and the failed gate are checked; a proposed edit or response letter alone cannot resolve a finding.

When a repair changes the reviewed artifact, name comparison-mode `research-review` with the pinned original and revised targets as its return workflow. Do not recommend first-review full-target mode for that revision or close a finding from proposed prose alone.

Justify repair dependencies from the target's actual claim and acceptance condition. Removing an unsupported causal statement can proceed before producing new results, provided the revision makes no unexecuted result claim. A broken magnitude-based unit validator is a diagnostic finding, not by itself proof that documented units are inconsistent or a reason to block every other repair. Preserve its failed receipt and route the defective check separately; never manufacture a research stop gate from its exit code.

Invoke `$citation-audit`, `$identification-design`, `$data-feasibility`, or `$ethics-reproducibility` only when an axis needs their deeper procedure.

## Aggregate without masking

Present all six reports separately. Do not average scores or discard minority findings. Derive the overall verdict from the worst load-bearing axis, then distinguish fatal defects from repairable work.

Reuse the current registered review for the same target and mode, or create `<target-id>-research-review.md` under the resolved reviews directory. Begin it with `Status: complete|partial|blocked`, `Updated`, review mode, pinned target identity, base identity and comparison-packet identity when applicable, and scope. Update affected claims in the resolved claims registry to reflect newly verified contradictions or blockers without erasing provenance or prior status history. Do not rewrite the reviewed target.

Register the outcome and read it back per the writeback protocol.

Set artifact status `complete` for a fully executed `pass`, `minor-revision`, `major-revision`, or `reject` review; these verdicts describe the target, not task completeness. Use `partial` when a non-load-bearing check remains open and `blocked` when a missing target, source, or load-bearing axis prevents a defensible overall verdict.

## Stop conditions

- Stop an axis at `blocked` when its evidence or source artifact is unavailable.
- Stop and repin when the target, base, or comparison packet changes during review.
- Stop `no-op` when base and target hashes are identical.
- Never infer that an omitted check passed.
- Never let stylistic polish lower the severity of a validity failure.

## Completion criteria

Finish only when:

- all six axes have independent verdicts and coverage statements;
- full-target or comparison mode is explicit; comparison reviews pin base, target, one delta packet, and matching acknowledgements from every axis;
- every material target claim is covered by at least one axis;
- every finding has a precise target, consequence, evidence, and repair test;
- conflicts between axes remain visible;
- the overall verdict follows from the worst load-bearing failure;
- the saved review and all affected claim records cross-reference the pinned target;
- the saved review, comparison packet when present, affected claim records, and Artifact-index row are re-read and agree on base/target identity, packet hash, IDs, paths, verdict, and status; and
- the run is reported `complete` only after that readback passes, otherwise `partial` or `blocked` according to the status rule above.

## Local resource routing

Read relevant guidance before deciding: [nstc.md](references/nstc.md).
Run applicable checks and retain output: [blind_copy.py](scripts/blind_copy.py), [compare_ratings.py](scripts/compare_ratings.py), [discriminate.py](scripts/discriminate.py), [prefix_audit.py](scripts/prefix_audit.py), [score_review.py](scripts/score_review.py), [settle.py](scripts/settle.py), [units.py](scripts/units.py).
Use matching templates or fixtures before handoff: [paired-review.json](assets/paired-review.json), [review.zh-TW.xlsx](assets/review.zh-TW.xlsx), [rubrics.json](assets/rubrics.json).
