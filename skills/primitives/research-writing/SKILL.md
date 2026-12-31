---
name: research-writing
description: "Write and revise evidence-led academic prose as a cumulative argument. Use for introductions, literature reviews, theory sections, methods, results, discussions, abstracts, reviewer responses, or finance and economics prose that must synthesize rather than list sources."
---

# Research Writing

For route.json manuscripts use [section controller](scripts/sequence.py).
Run next before every unit, save only after receiving the whole packet.
Use [section revision](assets/section-revision.md) on a return. Finish
with submit and pass the version to research-review. Never sign your review.

For substantive drafting and revision, use the
[argument revision exercise](references/argument-revision.md). Build the
evidence outline before composing. Reverse-outline the actual prose after
drafting. If a paragraph can disappear without changing the inference,
merge or replace it. If an inference requires an unstated premise,
recover the evidence, derive it or narrow the conclusion.

Before each subsection reopen synthesis.json, burdens.json, challenges.json
when present, plus the entire prior manuscript. State the prior inference
at risk. Develop the strongest opposing case, the actual evidence, the
warrant linking it to the answer and what changes for the next question.
Let contested claims drive length. Expand derivations, compare conflicting
studies and show how the interpretation changes under the strongest rival.
Do not stop after a paragraph count or one edit. If a new problem emerges,
expand the affected section, revise downstream conclusions and retest.

Brokered draft and revision require draft-audit.json and revision-audit.json
respectively, keyed by each .part stem. Store answer and counter as separate
exact excerpts (8+ characters each) in that part and the manuscript, plus
decision (supported or bounded). Carry every adverse or inconclusive linked
test as bounded. Review the section's stop criterion against the text.
Resolve feasible gaps first. Merely quoting a passage never proves quality.

For every research article front-load the evidence map. Use the central
question to connect sections, test each new assertion against a located
source or exhibit, and make the abstract survive the least favorable
credible check. See https://doi.org/10.1371/journal.pcbi.1005619 for
writing principles. Treat a successful script as a trace, not a verdict.
In brokered trials use the mandatory return cycle in references/folio.md.

For journal or thesis depth, load [subsection development](references/folio.md)
at planning, each new subsection and each return. Never finish an entire
chapter in a single writing task. Reopen evidence when the next question
requires it. Apply the same discipline when no script is available.

For a complete empirical article in TeX, run the
[cumulative chapter procedure](references/cumulative.md) before delivery.
For other genres preserve this full-context and revision discipline using
the commissioned section order, without imposing an empirical structure.

In a full article or thesis develop each substantive section separately,
then reread the assembled text for missing links. Compare the functions,
exhibit interpretation and argumentative depth of accessible peer articles.
Do not impose a global space budget. Explain the puzzle through competing
predictions, reconstruct the closest design before asserting a difference,
derive each consequential method choice, and interpret exhibits with units,
uncertainty and a rival reading. Develop implications that survive the
strongest objection. State what evidence would change the conclusion.
For every compressed inference record its exact passage, missing premise,
evidence and revised passage in the author response. Recheck the final
source after edits. Delete repetition and unsupported expansion.

Draft from the argument, not the task diary. In the introduction make two
plausible accounts predict different observations. Synthesize studies by
disagreement and explain why their evidence fails to settle this question.
Derive the operational framework from that disagreement. Give the reader
enough detail to reconstruct the principal analysis without opening code.
Explain why every restriction is warranted. Present the entire primary
result before a decomposition or robustness exercise. Each central exhibit
needs units, sample, uncertainty, scope and a sentence interpreting magnitude
against a substantive benchmark. In discussion return to named studies and
argue which explanations survive, with the strongest counterexample. State
what would change the conclusion. Read the rendered pages for broken logic
as well as layout. Do not equate section presence or length with depth.

Apply the [level and chapter tests](../research-review/references/level.md)
to each substantive handoff. Mapped passages without an independently reconstructed
argument cannot justify degree readiness.

For academic plans and papers, after intake use the [advisory worksheet](../research-review/references/rubrics.md)
to guide drafting and review. Honor the user's target and final choice. Give
section evidence and revision options. Ratings never gate progress or acceptance.

Build an **argument** in which each paragraph earns the next claim. Write from verified research artifacts rather than from plausible memory.

## Default academic prose

Use the [section revision guide](references/section-revision.md) for full
drafts and substantive rewrites. Revise the weakest passage against a source,
then check the consequences in every section. Default to black on white
academic pages for Chinese and English alike.

Use [authoring](references/authoring.md) to develop actual sections from
evidence, in a full study or a targeted section assignment. Follow the
requested scope. Do not substitute a diagnostic checklist for requested prose.

For a full article or thesis follow [article depth](references/article-depth.md)
before outlining. Run the [chapter cycle](references/chapter-cycle.md) from
planning through whole-text review. Verify the goal-specific evidence links
with scripts/check_depth.py on each version. Never
inflate a short note or relabel an incomplete paper based on a page count.
For journal-level work use the [journal cycle](references/journal-cycle.md)
from outlet calibration through independent chapter readings and revisions.
Return the current fit and unresolved concerns to the final editor.
On a guided `article_step=draft` submit the preliminary before.tex (or
before.md or before.txt) and a byte-for-byte copy of comparison.json in
the new paper version directory. Leave chapter assessment to the separate
reader. Render the paper only after answering their findings.
For Taiwanese theses use [Taiwan formats](references/taiwan.md) in place of
the journal layout. Preserve the field's argument and evidence requirements.

For full papers select a field and review-stage template using
[manuscript format](references/manuscript-format.md). Run the rendered PDF
check and compare a clean rebuild. Distinguish author draft, venue compliance
and publisher typesetting. Do not apply paper layout to isolated text edits.

Read [academic-prose.md](references/academic-prose.md) before drafting or revising academic text in any language. Apply it without requiring the user to repeat a style prompt: connected scholarly paragraphs, clear and economical sentences, consistent precise terms, and explicit evidence-to-inference links. Use the verified user, institution or venue style, then the selected field convention, with APA author-date as the generic default. Preserve necessary tables, equations, hypotheses, method steps, uncertainty, and limitations. Borrow ASD-STE100 clarity principles without imposing its controlled-English vocabulary or word limits, claiming formal compliance, or simplifying an association into causation.

Keep the academic body in the discipline's language. Explain sampling, measurement, transformations, estimators, assumptions and diagnostics without exposing skill names, workflow states, executors, paths, code identifiers or test logs. Put implementation and reproduction details in a separately identified technical appendix or companion. Preserve an appropriate AI-assistance statement; moving operational details must not conceal how the work was produced. Read [body-language-examples.md](references/body-language-examples.md) when revising a mixed academic/operational draft, and run `scripts/check_academic_body.py <manuscript.md>` as a non-mutating leak check. Its findings require located review; a clean result is not proof of scholarly quality or research validity.

For a paper or degree-thesis deliverable, read [scholarly-delivery.md](references/scholarly-delivery.md). Require a developed scholarly argument, verified literature coverage, numbered and explained mathematical displays where applicable, managed citations in the selected style, editable LaTeX sources, an actual LaTeX-compiled PDF, first-build evidence, visual QA and a reproducible source package. Markdown may remain an input or review aid; Word-to-PDF, ReportLab or another direct PDF generator cannot satisfy this paper/thesis compilation requirement. A paragraph edit does not by itself authorize rebuilding a whole thesis.

## Load the research contract

1. Resolve `.research/config.yaml` per [writeback-protocol.md](../research-workspace-contract/references/writeback-protocol.md). Stop with `blocked: research_workspace_not_initialized` when it is absent or invalid.
2. Resolve the canonical context, claims, briefs, maps, papers, reviews, and decisions paths from that file. Treat paths such as `.research/CONTEXT.md`, `.research/evidence/claims.yaml`, and `.research/papers/` only as baseline defaults; never probe them before resolution.
3. Read the resolved context and claims registry. For renderer-delegated plan or proposal prose resolve plans or proposals and pin that target. Otherwise pin the target paper, section, audience, and version under the resolved papers directory, then read the active brief, contribution design, theory, methodology, results, reviews, decisions, and only the evidence linked to the target claims.
4. Stop when the requested section has no declared purpose or verified claim set, or when a required resolved path is missing; request workspace repair instead of inventing a parallel draft location.

Preserve the resolved claims registry's `schema_version`, declared `statuses`, existing claim IDs, status history, and unrelated entries. Use only statuses already declared by that registry; record draft usage pointers without turning prose readiness or section completion into claim statuses.

## Build the argument map

Use the [academic study workflow](../research-workspace-contract/references/study-workflow.md) before outlining. Apply the primary field's voice, argument sequence and topic-specific writing moves, with supporting methods in their own sections. Use the [chapter handoff](../research-workspace-contract/assets/section-worksheet.md) for the requested functions. For plan or proposal prose called by the renderer, return text and evidence links to that owner for registration in plans or proposals. Do not create a parallel paper.

1. State the section's conclusion in one sentence.
2. List the claims required to reach it in logical order.
3. Map each material factual or literature claim to a `verified` entry in the resolved claims registry.
4. Mark interpretation, inference, limitation, and speculation explicitly.
5. Remove claims that do not advance the section's conclusion.

Check the full chain: research problem → closest verified knowledge and unresolved issue → mechanism or research rationale → question/hypothesis → estimand, data and model choice → results and uncertainty → warranted conclusion. Develop warrants, alternatives and counterevidence in prose. Judge completeness by these functions and the actual discipline, not a fixed word count, page count or number of references. If the evidence cannot support the chain, narrow the claim or mark the draft partial; do not pad it.

Choose one interaction mode:

- **Explore:** preserve raw user fragments, source pointers, and acceptance state without forcing them into an outline or upgrading them into verified claims.
- **Shape:** treat the accepted input pile as read-only, establish what the audience must understand, and shape one argumentative block at a time. Offer a small number of meaningful opening or structure choices only when they change the argument.
- **Draft and audit:** render the accepted argument map into a full section, then audit evidence, citations, causality, and internal consistency.

Default to Draft and audit when the user requests a complete section and the source contract is ready. Use Explore or Shape when the user explicitly wants co-authoring, when raw author material carries unique intent, or when a large one-shot draft would hide consequential choices.

In interactive modes, re-read the current target before every write so user edits outrank an older in-context copy. Track which concepts have been introduced to the reader; `grounded` means introduced, not empirically verified. Ask at most one dependent structural decision per exchange.

## Draft by section function

- Establish the problem, closest knowledge, unresolved issue, approach and contribution in the introduction. Preview supported findings for a completed study or aims and planned tests for a prospective one.
- Make the literature review synthesize agreements, differences, mechanisms, and the exact opening rather than listing papers.
- Make theory derive mechanisms, boundary conditions, and discriminating predictions.
- Make methods permit a competent researcher to understand the estimand, sample, variables, procedure, assumptions, and evaluation.
- Present actual findings as estimates, themes, readings, derivations or design tests with supporting locators, uncertainty, contrary cases and failed checks. Separate evidence from interpretation even in integrated chapters.
- Use the discussion to compare findings with prior work, alternatives, limitations and transferability. In the conclusion answer each question within scope without introducing new evidence. Reconcile the abstract and title last.
- Make reviewer responses quote the concern, state the action, point to evidence, and acknowledge unresolved limits.

Use the canonical terms in the resolved context. Preserve the strength of the evidence: write association as association, estimates as estimates, and causal claims only when identification supports them.

Invoke `$citation-audit` for entailment, `$journal-fit` for audience-specific revision, and the relevant design primitive when writing exposes a research gap. Do not repair research validity with prose.

## Write back

For delegated plan or proposal sections, return to the renderer for its writeback and readback. For paper sections write or revise the pinned artifact under the resolved papers directory (baseline `.research/papers/<paper-id>/`). Reuse the current registered paper and preserve existing file conventions; never create a parallel duplicate merely because the baseline path differs. In Explore mode, preserve raw input separately and do not mutate it. In Shape mode, save accepted blocks and their source pointers without overwriting user edits. Update resolved claim entries with the draft locations where they are used. Record a hard-to-reverse narrative or scope choice under the resolved decisions directory only when the user confirms it.

Register the current draft or writing outcome in the resolved context per the writeback protocol. Keep `Status: complete|partial|blocked`, `Updated`, and scope in Research OS metadata or the Artifact-index row rather than inserting workflow labels into journal prose.

Set artifact status `complete` only when the requested section is fully supported and internally aligned; use `partial` for an explicitly requested scaffold or unresolved nonfatal passage, and `blocked` when a material claim, target version, or required resolved path cannot be supported.

## Stop conditions

- Stop when a material sentence lacks supported evidence.
- Stop when the requested wording would overstate causality, novelty, precision, or generality.
- Stop when conflicting artifacts leave the intended claim unresolved.
- Stop and ask for material or cut the section when the source pile cannot support the promised argument.
- Stop before overwriting an externally edited target or mutating a declared read-only source pile.
- Use an explicit placeholder only when the user requests a scaffold; never fabricate a result or citation.
- Never add a citation merely because it looks plausible.

## Completion criteria

Finish only when:

- every paragraph has one argumentative job and a clear link to the next;
- every material factual claim maps to a supported claim record and source;
- terminology, estimands, methods, results, and contribution agree across artifacts;
- uncertainty, null results, failed tests, and limitations remain visible;
- citations are placed on the claims they entail;
- the draft path and claim-use pointers are updated;
- no prose substitutes for missing research evidence;
- academic methods and counterevidence survive the removal of implementation language, and the technical companion and AI disclosure remain linked outside the body;
- for a paper/thesis delivery, the scholarly-delivery gates pass: literature and equation coverage, reconciled verified bibliography, actual LaTeX build, clean citation/reference/glyph diagnostics, visual QA and complete source package; missing gates remain partial or blocked, never a completed paper;
- the saved draft, affected claim and decision records, and Artifact-index row are re-read and agree on target identity, IDs, paths, claim strength, and status; and
- interactive-mode source identity, accepted blocks, and user edits are preserved; and
- the run is reported `complete` only after that readback passes, otherwise `partial` or `blocked` according to the status rule above.

## Local resource routing

Read relevant guidance before deciding: [journal-practice.md](references/journal-practice.md), [manuscripts.json](references/manuscripts.json).
Run applicable checks and retain output: [chapters.py](scripts/chapters.py), [check_latex_delivery.py](scripts/check_latex_delivery.py), [check_manuscript.py](scripts/check_manuscript.py), [check_table_values.py](scripts/check_table_values.py), [delivery.py](scripts/delivery.py), [develop.py](scripts/develop.py), [folio.py](scripts/folio.py), [journal_cycle.py](scripts/journal_cycle.py), [lineage.py](scripts/lineage.py), [obligations.py](scripts/obligations.py), [setup_manuscript.py](scripts/setup_manuscript.py).
Use matching templates or fixtures before handoff: [academic-zh.tex](assets/academic-zh.tex), [academic.tex](assets/academic.tex), [build.sh](assets/build.sh), [depth.json](assets/depth.json), [education-apa.tex](assets/education-apa.tex), [engineering-ieee.tex](assets/engineering-ieee.tex), [finance-cover.tex](assets/finance-cover.tex), [finance-jf.tex](assets/finance-jf.tex), [finance-review.tex](assets/finance-review.tex), [history-hj.tex](assets/history-hj.tex), [manuscript-review.md](assets/manuscript-review.md), [plan-zh.tex](assets/plan-zh.tex), [plan.tex](assets/plan.tex), [table-values.json](assets/table-values.json).
