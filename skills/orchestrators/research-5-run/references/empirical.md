# Execution diagnostics and empirical repair

Read before sealing a lifecycle 3 paper package, including upstream data work.
First honor the frozen procedure and authorization. A failed acceptance check,
a triggered stop rule or a changed design stays with the original package
gate. No narrative response overrides that gate.

## Before sealing

1. For an otherwise eligible package, write one versioned `*-diagnostics.json`
   with the exact claim ID. Use the [estimation template](../assets/estimation-diagnostics.json)
   for a quantitative fit or comparison. Use the
   [non-estimation template](../assets/non-estimation-diagnostics.json)
   for data acquisition, qualitative coding, source review or other work
   without estimation. Explain why and quote a sealed observation identifying
   this work. Do not classify an estimated null as non-estimation.
2. List the diagnostics file and every file it references as immutable
   outputs in the execution receipt. Use unique paths relative to the project
   root in the diagnostics, absolute paths in the atomic receipt. Evidence
   locators are `file`, one-based integer `line` and literal `excerpt` in
   UTF-8. Keep confidential inputs local. Obtain authority for added writes.
3. Check the live files using
   [check_empirical.py](../scripts/check_empirical.py). Fix packaging errors
   before sealing. Preserve all real findings. The guided dispatcher repeats
   the calculations from the verified receipt at finish and re-entry.

```bash
uv run --no-project python <research-5-run>/scripts/check_empirical.py \
  --root <project> --receipt <execution.json>
```

Use native CSV exports where possible. For an adapted table, preserve the
extraction code, source linkage and reconciliation of rows and failures.
A reviewer must verify the use of the entire intended population, the
screening choices and exemptions. Report omissions. Script success checks
mechanics only. During a data-only slice, do not run the estimator early.

## Choose applicable checks

- Record how and when the limits were selected in `rationale`. Use the
  design's actual units, tolerances and support requirements. Separate
  procedural minima from additional caution flags and flag any post hoc
  choices. Never invent field-wide cutoffs or tune them to the result.
- `fits` contains one row per primary fit attempt at the reporting level
  (for example, each training window). `key` names the unique, nonempty
  CSV column. Keep the convergence column as 0/1 or true/false. Failed rows
  may lack estimates and count as failures. For an analytic fit omit this
  column reference and set `convergence_exemption`. For a comparison
  with no fitted model use `"fits": {"reason": "..."}`.
  When dispatch returns named_methods, declare `fits.parameters` as a
  nonempty list of parameter column names in each estimation table, excluding
  row keys and convergence flags. Include actual parameter estimates in the
  sealed CSV. Distinguish primary and rival fits by unique keys. Exemptions
  and non-estimation packages cannot establish a fitted model in review.
- Each bound tests one coefficient or a sum of named columns against
  numeric `min`, `max` or both, with optional nonnegative `atol`
  (default 1e-8). Export other constrained functions as audited columns.
  Include all relevant restrictions, especially stationarity or persistence
  caps. Use `bounds: []` only with an explicit `bounds_exemption`.
- `observations` uses the complete effective sample, with a unique `key`
  per unit and positive integer `min_n`. For events provide a binary
  `event` column and integer `min_events`. For dependence groups provide
  `cluster` and a numeric `max_share` strictly between 0 and 1. The share
  is of events if declared, otherwise of rows. A signed `effect` column
  means comparable additive paired score differences, one per row.
  A sign change including crossing to or from zero on dropping a single
  term triggers a check. This does not refit the estimator or estimate a
  causal effect. For inapplicable columns omit each and provide the
  corresponding `event_exemption`, `cluster_exemption` or `effect_exemption`.
- For any design, add unresolved concerns to `concerns` as objects with
  a `finding` and a literal `evidence` locator. Examples include conflicting
  coders, failed alternative fits, dependence instability or source drift.
  Absence of a machine flag never proves a clean design.

## When the dispatcher routes empirical-repair

Read the sealed package and affected dependencies. Keep the original
estimand, denominator, estimation limits, result, and failed attempts.
Respond to **every** issue ID from the latest check in a new
[`*-repair.json`](../assets/empirical-repair.json), using the assigned actor,
the receipt hash, and `preserve_primary: true`. Attach the separate new
evidence files at finish. Choose one response per issue.

- `recheck` records a fresh `procedure`, `comparison`, `post_hoc: true`,
  `evidence` and surviving `claim`. Fit plausible alternate constraints,
  trace the objective and failed starts, and repeat paired predictions
  at the same horizons. For sparse outcomes assess uncertainty or precision
  at the fixed support. For influential cases check raw measurements and
  deletion effects, distinguishing an omitted score from a full refit.
  Preserve negative and infeasible tests. Never replace the primary result.
- `limit` or `withdraw` requires a `reason`, concrete new scope evidence
  and a precise remaining `claim`. Limit inference when further work
  is infeasible, unauthorized or unable to resolve the weakness. A failed
  optimizer requires rechecking or withdrawing affected estimates. For
  a substantive change of scope, escalate before estimating the new target.

Append `--repair <file> --actor <name>` to the command for local validation.

## Independent repair-review

Someone other than the executor and repair author must inspect the original
and fresh artifacts. For each discrepancy redo a relevant calculation or
independently check the source. Verify assumptions and whether the claim
is limited enough. Write a separate
[`*-repair-review.json`](../assets/empirical-repair-review.json) with
the repair JSON hash and one decision per ID. Use `accept-check` only for
an independently verified recheck, `accept-limit` for a justified restriction
or withdrawal, and `revise` otherwise. Attach a fresh review result with a
locator for each finding. Append `--review <file> --reviewer <name>` to the
previous command for a local check.

Also perform the normal independent six-axis result review against the
original receipt. Hand in both records, their evidence and the checked
panel. A negative response from either review returns the issue to repair.
In a chain of packages, check each flagged upstream package before using it
and carry its restrictions forward. Reconcile all contributing packages
during terminal review. Preserve current and previous diagnostics for
writing and editorial assessment. A limited result cannot silently satisfy
a successor that relied on an unrestricted claim. Never infer submission
permission.

### Preserve a specific frozen use

An `accept-limit` blocks every positive dependency by default. Leave
`retained_support` empty unless the independent reviewer has checked that an
already supported hypothesis still meets the receiving package's exact
premise. A change of question, threshold or estimand needs a new decision.
Do not use this exception after any withdrawal, an unresolved convergence
failure or a request to revise.

For each eligible use, add one object to the review's `retained_support`.
Copy the **receiving** attempt and full digest from the frozen index. Explain
the effect of every `accept-limit` by its exact issue ID. Attach fresh
independent evidence for the surviving scope.

```json
{
  "claim_id": "<receiving claim ID>",
  "source_sha256": "<receiving package SHA-256>",
  "hypothesis": "H1",
  "scope": "Only the four records in the original archive",
  "limits": {"<upstream issue ID>": "The receiver checks local coverage only."},
  "evidence": {"file": "crosswalk.txt", "line": 3, "excerpt": "Four local IDs match"}
}
```

For a local review check append `--index <index.md>` and one
`--source <package.md>` per ready package. This reads the graph and the
original seal. It grants no permission. Both independent reviews must pass.
The dispatcher carries the original claims and findings in `limitations`.
Other hypotheses, receivers and versions need their own checks.
