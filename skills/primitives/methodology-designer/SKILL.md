---
name: methodology-designer
description: "Align research questions, estimands, constructs, data, models, assumptions, diagnostics, baselines, and evaluation. Use when designing an empirical or theoretical method, choosing among models, translating equations into estimable form, or checking that every hypothesis has an observable test."
---

# Methodology Designer

Start from the intended inference. Name the independent unit and dependence
structure before choosing a test. Specify the smallest meaningful change in
natural units where justified, its practical implication and what uncertainty
would leave undecided. Do not invent a threshold. A diagnostic p-value alone
does not choose a model. Compare the prespecified analysis with a justified
alternative on common support, then vary support separately. Mark exploratory
changes and identify which conclusion each change can overturn.

Before estimating, translate active disciplinary guidance into concrete
failure tests. Define estimand, observations, transformations, timing,
derivation, identifying assumptions, counterexample, independent calculation
and the decision if a result fails. Prefer a rival that could change the
interpretation. Do not hard-code one discipline's method in the core.

Build plan.json from the unresolved questions, not a section count. Split
each distinct controversy, derivation, diagnostic and implication into its
own question when it needs separate evidence. Stress-test omitted questions
from a hostile reader's perspective. Preserve abandoned directions and
conditions that would reopen them. No quota or word ceiling.

Brokered design requires burdens.json with delta copied from synthesis.json,
tradeoff, rejected, reopen, tests and questions. Map tests by ID to distinct
strings origin (exact design.md excerpt), assumption, rival, procedure,
failure, consequence. Map every plan question verbatim to purpose, evidence,
objection, stop (specific observable closure criterion), test (test ID).
Assign all tests. Make purposes and stop conditions unique.

Before fixing a procedure, write the strongest rival explanation and the
observation that separates it from the proposed interpretation. Trace each
construct to its measurement, sampling unit, transformation, procedure,
uncertainty and stopping condition. For formal methods specify every
relationship and restriction, the estimable form, parameter interpretation
and an implementation crosswalk. For interpretive work expose selection,
coding, negative cases and the inferential leap. Use the installed method
application to choose diagnostics. Compare a defensible alternative using
the same evidence base. A failed necessary condition reopens the design.
Do not preserve the method name by quietly substituting a weaker question.

For lifecycle 3 papers plan [empirical checks and responses](../../orchestrators/research-5-run/references/empirical.md)
before execution. On `empirical-repair`, read the measured issues and frozen
receipt first. Return one versioned `*-repair.json` with fresh linked evidence,
preserving the primary estimate and restrictions for an independent reader.

Apply the [comparison contract](../research-assistant/references/admission.md) after the focused survey. Explain which rival each method can separate and why a simpler one might suffice.

For full studies use the [design challenge](../research-workspace-contract/references/mission.md).
Include a simpler comparator, rival, discriminating observation, parameter and
effective sample budget, timing, dependence, multiplicity, sensitivity and explicit
interpretation of null or inconclusive evidence where applicable. Separate a
difference test from two within-period tests. Never infer causal effect from
forecast precedence. For interpretive studies challenge witness selection and
alternative readings instead of adding irrelevant estimators.

Use the [inference audit](references/inference-audit.md) before outcomes
are inspected and after execution. Bind diagnostics to possible changes of
conclusion. Preserve exploratory labels and any changed target.

Use **alignment** as the gate: require an unbroken chain from question to observable evidence, not merely a fashionable method.

## Load the research contract

1. Resolve `.research/config.yaml` per [writeback-protocol.md](../research-workspace-contract/references/writeback-protocol.md). Stop with `blocked: research_workspace_not_initialized` when it is absent or invalid.
2. Resolve the canonical context, claims, briefs, maps, reviews, and decisions paths from that file. Treat paths such as `.research/CONTEXT.md` and `.research/evidence/claims.yaml` only as baseline defaults; never probe them before resolution.
3. Read the resolved context and claims registry, followed by the active brief, identification design, construct definitions, equations, data-feasibility review, falsification plan, and relevant decisions at their resolved paths.
4. Separate confirmatory questions from exploratory questions. Stop when the primary question, target claim, unit of analysis, or a required resolved path is missing; request workspace repair instead of inventing a parallel path.

Preserve the resolved claims registry's `schema_version`, declared `statuses`, existing claim IDs, status history, and unrelated entries. Use only statuses already declared by that registry; keep methodology progress and alignment outcomes in the methodology artifact rather than adding them as claim statuses.

## Build the alignment matrix

Apply the [academic study workflow](../research-workspace-contract/references/study-workflow.md) at design. Use the selected topic's method as a candidate, justify its fit against a viable alternative and specify what observations or arguments would overturn the inference.

Create one row per hypothesis, proposition, estimand, or model implication:

`question → claim → estimand or target → construct → observable → data → method → assumptions → diagnostic → baseline → evaluation rule`

Then:

1. Define what observation would support, weaken, or contradict each row.
2. Choose the simplest method that can answer the row under defensible assumptions.
3. Compare credible alternatives. Explain why the selected method dominates for this question and data.
4. Translate equations into estimable or computable objects without changing their semantics.
5. Specify preprocessing, sample construction, model fitting, uncertainty, validation, and sensitivity steps in dependency order.
6. Include naive and domain-relevant baselines. Prevent a complex model from winning only against a weak comparator.
7. Define diagnostics for every load-bearing assumption.
8. Define evaluation metrics, uncertainty intervals, multiplicity handling, and decision thresholds before seeing confirmatory outcomes.
9. Separate robustness checks from alternate research questions.

Delegate unresolved counterfactuals to `$identification-design`, measurement to `$construct-design`, equations to `$equation-builder`, data premises to `$data-feasibility`, and decisive failure tests to `$falsification-first`.

## Decide and write back

Reuse the current registered methodology artifact for the same topic, or create `<artifact-id>-methodology.md` under the resolved briefs directory. Begin it with `Status: complete|partial|blocked`, `Updated`, and scope. Include the alignment matrix, method comparison, executable sequence, assumptions, diagnostics, baselines, and evaluation rules. Update the relevant entries in the resolved claims registry with their observable tests and methodology pointer. Record only hard-to-reverse method choices under the resolved decisions directory.

Register the outcome and read it back per the writeback protocol.

Set artifact status `complete` only when every in-scope alignment row and required dependency passes; use `partial` for unresolved nonfatal diagnostics or choices, and `blocked` when the target or a load-bearing data, construct, identification, or path dependency is unavailable.

## Stop conditions

- Stop when a hypothesis has no observable implication.
- Stop when the chosen method requires data, variation, or measurement not yet verified.
- Stop when an estimator is selected before the estimand.
- Stop when exploratory tuning is being presented as confirmatory evidence.
- Return a dependency list instead of filling gaps with conventional defaults.

## Completion criteria

Finish only when:

- every in-scope claim has one complete alignment row;
- every load-bearing assumption has a diagnostic or explicit blocker;
- every model has meaningful baselines and a predeclared evaluation rule;
- confirmatory and exploratory analyses are visibly separated;
- all method choices preserve the declared estimand and construct semantics;
- the methodology artifact and affected claim entries cross-reference each other;
- no row contains an unresolved silent dependency;
- the saved methodology artifact, affected claim and decision records, and Artifact-index row are re-read and agree on IDs, paths, dependencies, and status; and
- the run is reported `complete` only after that readback passes, otherwise `partial` or `blocked` according to the status rule above.

## Local resource routing

Run applicable checks and retain output: [check_contrast.py](scripts/check_contrast.py).
Use matching templates or fixtures before handoff: [contrast.json](assets/contrast.json).
