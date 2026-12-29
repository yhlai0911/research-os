# Workpackage ownership and acceptance

Use the resolved workpackage index to identify the current package, version,
SHA-256, attempt and dependencies. Keep the brief's acceptance rules fixed.

## Assign before dispatch

| Role | Owns | Hands back |
|---|---|---|
| Researcher | Scope, risk, resource commitments and consequential changes | Accepted decisions or one unresolved choice |
| Planner (step 4) | Obligation coverage, dependencies, tests and write boundaries | Approved graph and immutable package versions |
| Executor (step 5) | One atomic claim, declared operations, outputs and receipt | Evidence for each threshold, including failures |
| Acceptance reviewer | Check the exact outputs against the pinned criteria | Reviewer ID, observed values, evidence and failed criteria |
| Assistant or direct caller | Inspect the return, decide which branch can advance | One next action with its owner and exit condition |
| Research reviewer (step 6) | Challenge the inference across packages | Findings, repair owners and retests |

Roles describe responsibilities. For a solo run declare `- Acceptance reviewer: self`
and label the recheck as self-review. When independent review is required, put
the actual reviewer ID in place of `self` before approval. Obtain their check on
the exact output versions before sealing complete. A matching ID alone cannot
prove an independent review. Missing required review leaves the task open.

Allow parallel execution only for independent, eligible packages with disjoint
write sets and no write/read conflict. Include directories and shared datasets
when checking overlap. Each executor stages its own evidence. Serialize updates
to the shared claims registry, package index and context through one designated
writer. Re-read current rows before merging and after writing. If coordination
is unavailable, run serially. Never use a different attempt ID to bypass a claim.

## Preflight the execution set

Use one Markdown file per package. Give it a stable heading such as
`# WP01: Coverage`, a single version, status, immutable flag and reviewer as in
the [template](../assets/workpackage.md). Use `- Blocked by: none` or a list
such as `- Blocked by: WP01, WP02`. For any premise a successor assumes true,
add one line per predecessor such as `- Requires support: WP01 H1 H2`.
Each hypothesis in WP01 must have its own physical line using
`- Hypothesis: H1 | report` or `- Hypothesis: H1 | require-support`.
An escaped newline is text and can hide a declaration. Review the tests,
thresholds and outcomes with the researcher before approval.

After approval, freeze each ready record and derive its identity from its bytes.
Run the bundled helper once per record, then once for the entire graph.

```bash
uv run --no-project python <research-workspace-contract>/scripts/atomic_claim.py preflight \
  --source <absolute-package-path> --attempt 1
```

Copy each `index_row` verbatim as a plain line in the current Markdown index.
It contains the ID, version, full SHA-256 and a claim ID such as
`WP01-v2-5b61d9b6-a1`. A package cannot pin its own final digest inside
itself. Reserve these rows for current ready records. Keep historical versions
in a separate index. List proposed or blocked work separately.

```bash
uv run --no-project python <research-workspace-contract>/scripts/atomic_claim.py plan \
  --index <current-index.md> --source <WP01.md> --source <WP02.md>
```

Supply one `--source` per ready file, including completed predecessors still
in use. Both commands are read-only. A checked graph identifies dependencies
and their support conditions. Verify the actual evidence below before execution.
If the planner omitted a row, regenerate the index from the frozen record.
If a frozen record is wrong, preserve it, issue a corrected version and recheck
the graph. Resolve substantive changes with the decision owner. Never use a
new attempt number to evade an active claim.

## Check each dependency

Resolve paths first. Inspect the **current** attempt in the index, including
its source hash, actual inputs and any later invalidation. For each required
predecessor and each returned workpackage run the read-only helper:

```bash
uv run --no-project python <research-workspace-contract>/scripts/atomic_claim.py verify \
  --state-root <resolved-workpackages-directory> --claim-id <current-attempt-id> \
  --source <absolute-package-path> --expected-sha256 <pinned-sha256>
```

Append `--requires-support H1` for each claim that the **receiving** task
assumes true. Unknown, legacy and non-supported claims cannot satisfy that
dependency. Omit the switch for a faithful report of all outcomes. Inspect
`execution_status`, `evidence_status`, `hypothesis_outcomes` and `eligible`
separately. Verified evidence means the recorded files and checks match.
It does not imply a positive scientific finding.

Exit 0 means the execution completed with `continue` and the files match.
Exit 3 preserves a verified outcome that cannot advance the dependent study.
Exit 2 means evidence is missing, inconsistent or unreadable. In all cases inspect
the actual thresholds, reviewer evidence, declared outputs and current index row.
The helper verifies file identities and recorded checks. It cannot judge scientific
validity, authenticate people or detect an unreported input change.

## Route the result

| Observed state | Next action |
|---|---|
| All predecessor checks pass, inputs current, ready and unclaimed | Step 5 can claim one package within authority |
| Active claim | Report the owner and continuation point. Check recovery conditions before any retry |
| Invalid seal, stale inputs or conflicting index | Reconcile the exact mismatch before using the outcome |
| Partial or blocked | Name the missing evidence or permission, owner and observable retry condition |
| Complete with repair | Preserve failure, route the bounded fix to its owner and rerun the failed test on the replacement |
| Complete with kill | Halt dependent scaling, preserve the negative finding and return the affected decision to the researcher |
| Complete with continue and all checks pass | Admit only the covered dependencies |

Apply the strictest unresolved gate on each branch. Continue unrelated eligible
work within scope. If no package is eligible, identify the binding blocker.
Recommend a project-wide step 6 review when every required package is accounted
for and accepted for its purpose. A targeted review of a failed result or an
earlier design remains possible. Keep its scope explicit.
