---
name: research-4-tasks
description: Split a research brief into dependency-aware tracer workpackages.
---

# Step 4 - Split into Tasks

For daily OHLC observations plan [market checks](../../primitives/data-feasibility/references/market-data.md)
before analysis. Freeze the return basis and define the observation-to-date
mapping, the refit without exposed rows and the consequence of a reversal.

> **Mainline step 4 of 6.** Open the first response by telling the user where they are: previous step `research-3-falsify`, next step `research-5-run`.

Use **tracer study** as the leading concept. Decompose a ready research brief into small, end-to-end workpackages that reduce uncertainty and leave independently verifiable artifacts.

## Workspace resolution

- Resolve `.research/config.yaml` per [writeback-protocol.md](../../primitives/research-workspace-contract/references/writeback-protocol.md). If it is absent, stop and recommend that the user invoke `research-setup`; do not invoke it yourself.
- Before reading any other workspace artifact, resolve `canonical.context`, `canonical.briefs`, `canonical.decisions`, `canonical.pilots`, `canonical.reviews`, `canonical.claims`, and `canonical.workpackages` from the config. Resolve relative values against the repository root and preserve absolute values.
- Bind the resolved paths as `CONTEXT`, `BRIEFS`, `DECISIONS`, `PILOTS`, `REVIEWS`, `CLAIMS`, and `WORKPACKAGES`. Read and write only through these bindings.
- Treat the setup baseline paths as defaults only, never as fallback targets. If a required key is missing, invalid, or has a file/directory type collision, stop as `blocked`; do not probe or write a default path.

## Guardrails

- After path resolution, read `CONTEXT`, `CLAIMS`, the canonical brief in `BRIEFS`, and relevant records in `DECISIONS`, `PILOTS`, and `REVIEWS`.
- Refuse to decompose a brief whose status is `blocked` or whose load-bearing decisions are unresolved.
- Verify technical and factual dependencies yourself. Ask the user to decide priorities, acceptable risk, resource commitments, and package boundaries.
- Never invoke another user-invoked skill.
- Write the package index and package records only in `WORKPACKAGES`.

## Stage 1 — Trace obligations

Use the design and analysis checks in the [academic study workflow](../../primitives/research-workspace-contract/references/study-workflow.md) to turn applicable domain risks into evidence tasks and predeclared checks. Distinguish a proposed collection protocol from authority to execute it.

Extract every obligation from the brief: claim, evidence requirement, dataset, construct, estimand, method, falsifier, ethical control, reproducibility artifact, and output. Give each a stable identifier and link it to its canonical source.

**Complete when:** every brief obligation is represented exactly once and missing prerequisites are explicit.

## Stage 2 — Design the first tracer

Make the first workpackage the smallest end-to-end study that can traverse:

```text
question → evidence/data → construct → method → result → falsifier → recorded verdict
```

Prefer a package that can expose fatal data, measurement, identification, or execution problems before expensive scale-up.

**Complete when:** the tracer has observable output, a reproducible procedure, and predeclared kill/repair/continue criteria.

## Stage 3 — Slice the remaining work

Use the [workpackage template](../../primitives/research-workspace-contract/assets/workpackage.md) and [ownership and acceptance rules](../../primitives/research-workspace-contract/references/workpackage-gates.md). Assign each obligation one accountable package. List reuse as dependency edges. Declare who decides, executes, checks, writes shared state and repairs failures. Pin a test, observable threshold, evidence location and failure route for each gate.

Create vertical workpackages rather than separate literature, data, coding, and writing silos. For each package specify:

- identifier, objective, and research uncertainty reduced;
- canonical inputs and outputs;
- blocking edges and external dependencies;
- method, checks, and reproducibility requirements;
- acceptance criteria and failure threshold;
- claim and brief obligations covered;
- status and responsible decision owner;
- a context envelope containing immutable input pointers, allowed reads and writes, completion criterion, stop branches, and expected receipt.

Size each package to fit one focused agent session when practical. Use staged expand–migrate–contract packages for a cross-cutting infrastructure change that cannot remain valid as a vertical slice.

**Complete when:** every package is independently verifiable, its mutation boundary is explicit, and every dependency edge reflects a real prerequisite.

## Stage 4 — Confirm the graph

Present the proposed frontier, package granularity, critical path, parallel opportunities, and highest-risk dependency. Investigate factual objections; ask the user to approve priorities and resource commitments.

Reject cycles, orphan packages, duplicated obligations, and packages that produce activity without a decision-relevant result. Resolve overlapping writes or write/read hazards by ordering packages or separating outputs before promising parallel work.

**Complete when:** the user approves the graph and every brief obligation maps to at least one package output.

## Stage 5 — Write the execution set

Write one canonical package index plus one record per package in `WORKPACKAGES`. Use this lifecycle:

```text
proposed → ready → claimed externally → sealed receipt
              ↘ blocked
```

After graph approval, mark a package `ready` only when its blockers, immutable inputs, context envelope, acceptance checks, falsifier, and expected receipt are complete. Keep it `proposed` while a design choice remains and `blocked` when an external prerequisite is unavailable.

Before approval declare each tested hypothesis as a line `- Hypothesis: H1 | report` or `- Hypothesis: H1 | require-support`. Bind its threshold, adverse interpretation and action to the ID. Use report for descriptive tasks that must deliver even null findings. Use require-support for a load-bearing premise. Pin predecessor IDs needing support in the dependent task.

A ready package record is immutable execution input. If its question, procedure, input versions, authority, or thresholds change, supersede it with a new version and hash instead of editing it in place. Claim and outcome state live in atomic claims and sealed receipts; do not rewrite the package merely to say `claimed` or `complete`.

Run the [read-only preflight](../../primitives/research-workspace-contract/references/workpackage-gates.md#preflight-the-execution-set) before handing off. Derive each attempt ID from the final bytes with `atomic_claim.py preflight`. Copy its `index_row` into the Markdown graph only. Check the full graph with `atomic_claim.py plan`. Attach this index and all current ready package files together. Return failures to the planner with the file and reason. Do not claim work during planning.

**Complete when:** the index pins each current package version and hash. Distinguish design readiness from eligibility using verified predecessor verdicts and active claims. Record the reason and responsible role for each waiting branch.

## Register and verify

For every terminal outcome reached with a readable workspace, write or update the canonical package index and package records through `WORKPACKAGES`, then register every created or updated current artifact or outcome in `CONTEXT` per the writeback protocol.

Keep package substance and graph state in `WORKPACKAGES`. Read back the package index, every package record this workflow created or updated, and `CONTEXT`.

Resolve the index status against the package set: `complete` when the whole set and all of its rows read back; `partial` when a usable set exists but a non-load-bearing decision or verification remains; `blocked` when the brief is not ready or a load-bearing resource, permission, path, or write fails. Package readiness and stop states stay in `WORKPACKAGES`.

## Stop branches

- Hand off as `ready` only when the graph reads back and an eligible package exists. Name it and `research-5-run`, then stop. Otherwise report the blocking edge, owner and retry condition.
- Stop as `brief-not-ready` when decomposition would encode unresolved research choices.
- Stop as `blocked` when a required resource, permission, or dataset is unavailable.
- Stop as `needs-decision` when multiple valid package graphs imply materially different cost or risk.
- Never start a package or invoke another user workflow as part of decomposition.
