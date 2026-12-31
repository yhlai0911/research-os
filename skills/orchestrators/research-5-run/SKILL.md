---
name: research-5-run
description: Claim and execute one eligible research workpackage with bounded authority, falsification gates, receipts, and readback.
---

# Step 5 - Run a Task

In brokered paired analysis create challenges.json keyed exactly by the
tests in burdens.json. Each row needs code (exact run.py substring),
observation (exact results.csv substring), independent (separate calculation
or counterexample), discrepancy, verdict (supported, refuted or bounded)
and consequence (exact analysis.md passage). Each exact excerpt must have
8+ characters. Preserve adverse results and failed attempts. Repeating
the original software call is not an independent check. Revisit design
and derivative claims whenever an assumption fails.

For daily OHLC series run [market checks](../../primitives/data-feasibility/references/market-data.md)
on the complete permitted data before aggregation. Bind anomalies to actual
observations and compare the refit under the same estimator. Preserve the
report and residual limitations with the sealed work.

Before fitting any design affected by both selection and value repairs, require
[matched-sample evidence](../../primitives/data-feasibility/SKILL.md) for input
and effective estimation keys. Document why any missing contrast is infeasible.
Preserve both effects for review and restrict conclusions accordingly.

> **Mainline step 5 of 6.** Open the first response by telling the user where they are: previous step `research-4-tasks`, next step `research-6-review`.

Use **claim** as the leading concept. Execute exactly one unblocked vertical research slice, prove its result, and update the frontier without letting two agents perform the same package.

Read [execution-contract.md](references/execution-contract.md) before claiming, recovering, or sealing a package.

## Resolve and select

Resolve `.research/config.yaml` per [writeback-protocol.md](../../primitives/research-workspace-contract/references/writeback-protocol.md). Resolve context, briefs, workpackages, claims, decisions, pilots, reviews, papers, proposals, and handoffs from the canonical entries. Read the current package index and the minimum artifacts needed to verify blockers.

Apply the [workpackage gates](../../primitives/research-workspace-contract/references/workpackage-gates.md) before dispatch and after sealing. Verify every required predecessor. A named package must pass the same checks. If it cannot run, report its blocker and stop. Otherwise respect the requested target or select the first eligible package. If multiple eligible packages imply materially different cost, risk, or external authority, recommend one and ask exactly one decision.

Pin the package ID, file SHA-256, brief version, input versions, completion criterion, falsifier, allowed reads and writes, and expected receipt.

**Complete when:** one current eligible package and its immutable execution envelope are explicit.

## Claim before work

Repeat [the plan check](../../primitives/research-workspace-contract/references/workpackage-gates.md#preflight-the-execution-set) against the current graph and frozen files. Use its exact `claim_id`, `source` and `source_sha256` below. Verify each `blocked_by` predecessor with the receiving package's `requires_support` IDs. A successful plan check alone grants no execution authority. On mismatch return the affected package to step 4. Leave outputs untouched until ownership is confirmed.

Use the bundled claim helper, or an equivalent atomic compare-and-set primitive:

```bash
uv run --no-project python <research-workspace-contract>/scripts/atomic_claim.py claim \
  --state-root <resolved-workpackages-directory> \
  --claim-id <package-id>-v<version>-<sha256-prefix>-a<attempt> \
  --source <absolute-package-path> \
  --expected-sha256 <pinned-sha256> \
  --owner <agent-or-task-id>
```

Read the receipt. Continue only on `claimed`. On `already-claimed`, stop or select another eligible package. On `already-sealed`, verify the sealed receipt and return `no-op`. Never delete or steal a stale claim automatically; recover it only after the owner, timeout, and current package state are inspected and the user authorizes the recovery when another actor may still be running.

Keep the ready package byte-for-byte immutable while it is claimed. The atomic claim is the sole ownership record. Read `claim.json` inside the returned `active_claim` directory and recheck the pinned package.

**Complete when:** this execution owns one read-back claim for the pinned package hash.

## Execute the declared slice

Read the pinned hypothesis lines before executing. Record one outcome per ID
as described in the execution contract. Verify every premise required by the
next task with `--requires-support ID`. Report null findings without granting
clearance to any claim that depends on a positive result.

For an empirical short note explicitly required within this workpackage, use `--destination note` in the study composer. Report observed results and limitations within the approved scope. An unspecified destination grants no authority and does not classify an existing result as planned.

Use the analysis guidance in the [academic study workflow](../../primitives/research-workspace-contract/references/study-workflow.md) for the pinned discipline and track. Compare it to the approved envelope. If an unmet requirement changes that envelope, return the decision to planning before executing.

Perform only the package procedure and writes allowed by its context envelope. Verify inputs before use and record commands, source versions, sample or fixture identity, environment, failures, outputs, and zero-cost local transformations needed for reproduction.

Use the narrow model primitives required by the package. For empirical or computational work, establish an independent observable failure before repair when practical. For literature or evidence work, write claim chains rather than uncited summaries. For human-subject, licensed-data, paid, messaging, submission, publication, or other external mutations, stop for the exact missing authority; the package invocation does not imply it.

Do not silently broaden scope. A newly discovered design decision stops execution, persists the decision frontier, and leaves the package `partial` or `blocked`.

**Complete when:** the declared procedure has either produced its expected outputs or reached a named stop condition with preserved evidence.

## Test the package and the project

For a guided lifecycle 3 paper read [empirical diagnostics](references/empirical.md)
before sealing each eligible package. Include exactly one versioned
`*-diagnostics.json` and its inputs as outputs, even for data-only work.
Compute applicable checks on the actual observations. Preserve the findings
for automatic methods routing and independent review.

Run the package-local acceptance checks and its predeclared falsifier. Then run the project-level integration, reproducibility, or consistency check named in the package. Invoke `$research-review` when the package changes a load-bearing contribution, theory, identification, measurement, result, or destination-readiness claim.

Classify the domain result:

- `continue` when the acceptance gate passes and no kill condition fires;
- `repair` when a bounded, predeclared repair can change the failed inference;
- `kill` when the central package obligation is falsified or infeasible;
- `blocked` when required evidence, authority, or access is unavailable.

Do not average away a fatal axis or relabel a failed threshold as a limitation.

## Seal and advance

Keep the ready package immutable. Write a JSON execution receipt containing at least `claim_id`, `owner`, `status`, `source_sha256`, `domain_verdict`, `outputs`, `checks`, and `readback`, plus pinned inputs, actual operations, output hashes, failed attempts, acceptance and falsifier results, costs when any, claim or artifact IDs, and authorization receipts.

Before sealing, obtain the declared acceptance check. Have the designated writer serialize updates to claims, dependent artifacts, the package index and the single current `## Artifact index` row. Read them back and include their hashes or IDs in the execution receipt. Treat registration as provisional until the seal verifies. If sealing fails, report the mismatch and reconcile the provisional rows before any successor runs.

Seal the atomic claim:

```bash
uv run --no-project python <research-workspace-contract>/scripts/atomic_claim.py seal \
  --state-root <resolved-workpackages-directory> \
  --claim-id <package-id>-v<version>-<sha256-prefix>-a<attempt> \
  --owner <agent-or-task-id> \
  --result <complete-or-partial-or-blocked> \
  --receipt <absolute-receipt-path>
```

Re-read the sealed claim receipt, immutable package, outputs, claims, project-level checks and Artifact-index row. Run `verify` on the returned attempt, including on an `already-sealed` no-op. Recompute eligibility using the workpackage gates. Report execution status separately from the research verdict.

If execution stops before sealing, preserve the active claim and exact continuation state unless safe release is explicitly warranted. An acknowledged owner may run the helper's `release` command with an explicit reason; it archives rather than deletes the claim. Never report completion merely because a package file says `Status: complete`.

## Finish only when

- exactly one package was claimed and no concurrent owner was displaced;
- the executed work matches the pinned envelope and source versions;
- every result, failure, and cost has provenance;
- package and project acceptance gates ran;
- claims and downstream readiness were updated without inflation;
- the claim was sealed with a readable receipt;
- the next frontier was recomputed; and
- no commit, push, submission, upload, purchase, message, or institutional commitment occurred without separate authority.

Hand off one eligible package to `research-5-run`, an unresolved gate to its owner, or an accepted set to `research-6-review` according to the routing table. Name the required evidence and stop. Never run either workflow yourself.

## Local resource routing

Run applicable checks and retain output: [check_empirical.py](scripts/check_empirical.py).
Use matching templates or fixtures before handoff: [empirical-repair-review.json](assets/empirical-repair-review.json), [empirical-repair.json](assets/empirical-repair.json), [estimation-diagnostics.json](assets/estimation-diagnostics.json), [execution-receipt.json](assets/execution-receipt.json), [non-estimation-diagnostics.json](assets/non-estimation-diagnostics.json).
