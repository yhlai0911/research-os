---
name: research-auto
description: Develop a topic, direction, problem, source, or partial idea through adaptive interviewing, evidence research, reviewer attack, and repair until it becomes a verified Research Brief and the requested research plan, proposal, project brief, paper blueprint, or manuscript draft.
---

# Research Auto

Use the same [mission rules](../../primitives/research-workspace-contract/references/mission.md)
as the guided path. Resolve signal exclusions before selecting the next bottleneck.

For academic plans and papers, after intake use the [advisory worksheet](../../primitives/research-review/references/rubrics.md)
to guide drafting and review. Honor the user's target and final choice. Give
section evidence and revision options. Ratings never gate progress or acceptance.

Run an **adaptive loop**, not a fixed academic checklist. Start from whatever the user actually has, reduce the most load-bearing uncertainty, preserve their constraints, and continue until the requested research artifact is defensible.

Read [adaptive-routing.md](references/adaptive-routing.md) when selecting the next research primitive, handling a route change, or deciding whether alternative designs are needed.

When explicitly invoked from a `research-assistant` handoff, inspect its pinned inputs, evidenced delegation, accepted choices and unresolved gates. Reuse still-valid decisions and bounds; do not restart topic selection or request duplicate permission for authorized reversible work. This explicit mission owns the adaptive loop and applicable primitive selection. A companion recommendation or generated handoff alone does not establish that this workflow was invoked or executed.

## Establish the mission

Use [research dialogue](../../primitives/research-workspace-contract/references/research-dialogue.md)
before a new writing mission and at every decision point. Ask first whether
the researcher wants a plan or paper if unknown. Wait for the reply. Then
clarify one need at a time. Require a confirmed direction before the
[literature-first review](../../primitives/research-assistant/references/admission.md),
and a selected question before launching the full study. Respect explicit
bounded delegation. Reuse known answers and accepted work on resumption.

Extract the seed, desired destination, audience, intended use or decision, constraints, exclusions, available evidence, current stage, language, required template or format, and preferred export path. A seed may be a phenomenon, equation, theory, dataset, policy, draft, reviewer comment, or vague interest. Do not re-ask fields already supplied.

For full papers follow the [chapter cycle](../../primitives/research-writing/references/chapter-cycle.md).
Recover use and degree level at intake. Carry the goal, current chapter,
next repair and whole-text check across pauses. Keep a usable draft partial
when its chapter development or synthesis remains unresolved.

Record an explicit destination directly. Within planning distinguish an
academic plan from a grant proposal by purpose. Respect explicit requests
for intermediate work without forcing a final deliverable choice.

Invoke `$research-workspace-contract` to establish or resolve durable state under the explicitly authorized project. Record the mission and destination without turning the user's hopes into factual claims.

**Complete when:** the destination, audience and use, acceptance standard, hard constraints, available source material, output requirements, and current artifact state are explicit.

## Work one frontier at a time

Apply the [academic study workflow](../../primitives/research-workspace-contract/references/study-workflow.md) at the active stage. Reuse the project's selected field and track, route literature and source discovery before settling the topic, and distinguish prospective plans from executed findings.

At the start of every cycle:

1. read config, resolved context, current Artifact index, decisions, claims, and only artifacts linked to the active branch;
2. identify the single uncertainty or decision that blocks the most downstream work;
3. choose the narrowest research primitive that can resolve it;
4. execute discoverable factual work without asking the user;
5. ask at most one prerequisite human decision, with a recommendation and material trade-off;
6. write and read back the result before recomputing the frontier.

Preserve user exclusions. Do not resurrect a rejected domain, method, dataset, population, or output unless new evidence makes the trade-off materially different and the user accepts reopening it.

If the user answers several live branches at once, persist all resolved decisions and do not ask them again. Batch questions only when the branches are demonstrably independent; never batch a later choice whose options depend on an earlier answer.

Use `$research-grilling` for decisions and `$research-domain-modeling` for canonical terms. Use evidence, literature, gap, contribution, theory, construct, equation, identification, data, methodology, falsification, pilot, review, diagnosis, citation, journal, writing, and ethics primitives only when their trigger is present.

**Complete when:** each live branch is resolved, assigned to a named evidence task, or explicitly blocked; no consequential assumption remains hidden.

## Convert possibility into a research design

For an academic study apply [close reading](../../primitives/literature-landscape/references/close-reading.md)
before design, the [inference audit](../../primitives/methodology-designer/references/inference-audit.md)
at design and execution, and [section revision](../../primitives/research-writing/references/section-revision.md)
when drafting. Ask only where the researcher must resolve a consequential
choice. Revisit the least supported consequential claim before drafting.
Record full-text access, the alternate search and any resulting change in scope.

Clarify what the study will explain, estimate, predict, design, or decide. Require a bounded unit, population, setting, period, construct, estimand or prediction target, mechanism or inferential logic, observable evidence, and failure condition.

Do not force three designs. Invoke `$design-research-three-ways` only when the first design is anchoring the project, alternatives have materially different assumptions, or theory-first, identification-first, and data-first routes could change the answer. Otherwise repair the current design directly.

Actively verify literature, data, and method premises. Treat “nothing found” as search coverage, never proof of novelty. Keep causal, predictive, descriptive, and structural claims distinct.

**Complete when:** one current design is economically or substantively meaningful, empirically or logically distinguishable from serious rivals, feasible enough for its next step, and capable of being rejected.

## Attack and repair

Invoke `$falsification-first` before expensive work. Use `$pilot-study` when a small end-to-end tracer can expose feasibility or identification failure.

Invoke `$research-review` on the current design or brief. Keep contribution, theory, identification, measurement/data, evidence, and execution axes independent. Let the worst load-bearing axis control the verdict.

For each major or fatal finding:

1. diagnose the root cause;
2. identify the smallest repair that changes the failed inference;
3. ask the user only when repair changes the question, scope, contribution, commitment, or risk;
4. supersede affected artifacts and rerun the failed gate.

For an explicitly requested revision, pin and preserve the pre-revision target, execute the authorized edits or analysis, and save a finding-by-finding response linking each change to its exact location and evidence. Reuse the accepted mission, title, question and constraints. Reopen a decision only if the repair materially changes it. Record untouched, unresolved and declined findings honestly. A response letter, work plan, or completed review file does not prove that the target changed. Re-review the changed target (comparison mode) and propagate invalidated readiness through its dependent brief, claims and outputs before declaring the repair complete. For a narrow repair, stop after the requested revised target and receipt; do not rebuild unrelated deliverables.

Recheck the gates actually affected by a narrow revision. An unrelated validator failure cannot become a new dependency without a load-bearing link to the requested change and the declared acceptance condition. When a unit checker conflicts with documented scale, distinguish an invalid heuristic from evidence of invalid data; investigate the narrow semantics or leave that independent diagnostic open. Do not require new results merely to remove an unsupported causal sentence, and do not label the resulting partial manuscript as completed research.

Kill or reframe a design that remains non-distinct, infeasible, unsupported, unethical, or unfalsifiable. Do not accumulate rhetorical patches around a failed core.

**Complete when:** every blocking reviewer finding is repaired, accepted as a scope limit, or recorded as a blocker; no rejection reason is hidden by writing quality.

## Seal the Research Brief

Invoke `$synthesize-research-brief`. The Research Brief is the one audience-neutral contract for the research question, evidence, contribution, theory, constructs, identification, data, methods, falsifiers, ethics, scope, decisions, and readiness.

When the brief is `conditional` or `blocked`, do not upgrade it in a downstream artifact. Ask whether the user wants the strongest honest partial output or wants to resolve the named gate first.

**Complete when:** the brief and its Artifact-index row read back, and the user has accepted its question, contribution, inferential strength, scope, and failure criteria.

## Produce the requested artifact

Require [article depth](../../primitives/research-writing/references/article-depth.md)
for full papers and theses. Route Taiwan degrees and NSTC proposals through
[Taiwan formats](../../primitives/research-writing/references/taiwan.md) before
choosing a layout. Do not apply a journal template to those destinations.

For full manuscripts select a review-stage layout before drafting from
[manuscript format](../../primitives/research-writing/references/manuscript-format.md).
Use a simple academic layout when no guide is supplied. Keep the primary
field's research and writing conventions. Record the
authority, adaptations, rendered-page audit and independent rebuild.

For an authorized empirical manuscript with new analysis, apply steps 4 and 5
before drafting findings. Freeze hypotheses and reporting versus stopping rules,
verify the execution receipt and use only supported dependencies. Carry the
literature coverage result into the draft. If simulated review is requested,
preserve the first compiled draft and route it through the independent panel
in `$research-review`, then return the response, revision and comparison check.
When explicitly delegated to choose a field track, record the best fit and
apply relevant secondary tests without changing the project's primary field.

If the destination is the Research Brief or a topic verdict, stop with that accepted artifact and next action. Otherwise invoke `$render-research-deliverable` with the recorded destination, audience, intended use, language, format, export preference, and institutional constraints.

Use a paper blueprint when results do not exist. Use a manuscript draft only when executed results, uncertainty, provenance, and citations are registered. Use a grant or project proposal only within verified call or stakeholder constraints; leave budget and commitments unresolved unless authorized.

Re-read the final artifact, Research Brief, claims, decisions, reviews, and Artifact-index row. Report `complete`, `partial`, or `blocked` from current evidence, not effort.

## Finish only when

- the requested artifact exists at its canonical path and passes its output profile;
- every material factual claim has an inspectable claim-chain pointer;
- the design's contribution, inference, data, method, and failure conditions agree across artifacts;
- reviewer findings and dispositions remain visible;
- planned work is never presented as observed results;
- all writes and pointers read back; and
- the user receives the artifact, status, limitations, and next authorized action.

Never submit, publish, email, upload, purchase, promise third-party participation, or make an institutional commitment without separate explicit authorization.
