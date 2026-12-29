# Workpackage execution contract

## State machine

```text
proposed → ready → claimed → complete | partial | blocked
                       ↘ released
```

`claimed` is a concurrency lock, not evidence of work. Claim IDs include package ID, version, source-hash prefix, and attempt ID. `complete`, `partial`, and `blocked` require a sealed receipt for that exact immutable version and attempt. A research-domain verdict such as `continue`, `repair`, or `kill` is carried inside that receipt and must not be confused with execution status.

## Immutable execution envelope

Pin before claiming:

- package ID and SHA-256;
- source brief and decision versions;
- input artifact and dataset versions;
- allowed reads and writes;
- explicit external actions not authorized;
- procedure;
- package-local acceptance criterion;
- falsifier and stop thresholds;
- required project-level integration check;
- expected outputs and receipt path.

A material envelope change invalidates the claim. Stop, supersede the package through the planning workflow, and claim the replacement instead of editing the active target around a failure.

## Stale claims

Elapsed time alone does not prove abandonment. Inspect the owner or task, package state, output paths, and logs. Prefer an acknowledged release. The owner may use `atomic_claim.py release` with a reason; the helper atomically fixes `released` as the only terminal state, moves the claim into history, and writes a release receipt. A later attempt uses a new attempt ID. When the owner cannot be reached, record the recovery decision, preserve the former claim in history, and use a new package version or explicit administrative recovery; never silently delete the lock.

## Receipt minimum

- package, versioned claim ID, owner, start and end timestamps;
- pinned hashes and actual input versions;
- commands or procedures and environment;
- outputs with paths, IDs, versions, and hashes;
- failure and retry history;
- package-local and project-level gate results;
- falsifier result and research-domain verdict;
- external actions and authorization receipts, if any;
- claim, decision, and Artifact-index updates;
- final `complete|partial|blocked` and readback evidence.

Start from the [receipt shape](../assets/execution-receipt.json). Replace example values with observed facts, add the provenance above and use a new path per attempt. List immutable local inputs under `inputs` with absolute `path` and `sha256` for rechecking. Keep other source versions in provenance. Inspect all paths against the approved envelope before running the helper.

- For `complete`, list at least one immutable output with absolute path and actual SHA-256. For a non-file result, save a versioned evidence record. Keep mutable registries in readback. Record the Artifact index row identity, reviewer ID and review evidence tied to the output versions. With `self` or a legacy package lacking a reviewer line, use the owner ID and disclose self-review.
- Record each required test with gate, `pass` or `fail`, and evidence. Include at least `local`, `falsifier` and `project`. A falsifier passes when the predeclared stop condition did not fire. Preserve failed checks with `repair` or `kill` when the procedure finished. A completed negative result can inform a redesign.
- For `partial` or `blocked`, keep available evidence, use empty lists for absent outputs or checks, and include `reason` and `next_action` with the owner and retry condition. Use verdict `blocked` for unavailable evidence. These receipts never clear a dependency.
- Preserve older receipts. When evidence is insufficient for verification, reconcile or supersede the affected package with a documented recheck. Never backfill an old seal.

For every frozen `- Hypothesis:` line add one item in `hypotheses`, for example
`{"id":"H1","outcome":"inconclusive","evidence":"Table 2, CI [-1,2] crosses 0","interpretation":"Withdraw a directional conclusion"}`.
Allowed outcomes are supported, inconclusive, contradicted. Keep this empty for
tasks without hypotheses. A report-only null result can pass the procedure
gate when tested and disclosed. A failed stop rule remains a failed check and
cannot continue. A downstream task assuming H1 must verify with
`--requires-support H1`, even when the report itself was eligible.

For lifecycle 3 papers include [measured diagnostics](empirical.md) in
the eligible execution outputs. Precheck their bindings before sealing.

Use [workpackage gates](../../../primitives/research-workspace-contract/references/workpackage-gates.md) for post-seal verification and routing.
