---
name: research-humanities-history
description: Check provenance, textual witnesses, interpretation and archival scholarship for humanities and history research. Exclude standalone translation or copyediting.
---

# Humanities and History

When drafting or reviewing, load the [writing and return guide](references/writing.md).
Apply it with the other installed disciplines. Keep conflicting interpretations visible.

## Trigger and scope

Load [sources and conventions](references/application.json) and the active
[stage and track](references/discipline.json) before shaping the question or
writing. Verify the edition, access and local fit of each source used. The
source list gives starting points only. Record the outlet's actual practice
before adapting the default. For archival work apply [archival criticism](references/archive.md). For an edition or a historiographic dispute compare original language, translation and the strongest contrary reading at a recoverable locator. Preserve uncertain readings.

Use the [field worksheet](assets/evidence-record.md) within the owning artifact.
Load the [professional checks](assets/professional-checks.json) for this stage
and every applicable specialist. Distinguish planned checks from observed
results. A topic match does not authorize new data access or a change of aim.
In formal review keep the assigned IDs, exact excerpt and source locator,
reason, independent retest and consequence. Justify inapplicable checks with
evidence from the design. A successful run alone cannot settle validity.

Use **source criticism** to review an archival interpretation, a textual comparison or a historiographic argument. Exclude standalone translation or proofreading. Match the user's language and preserve their actual choices.

Start from the primary witness and its historical or textual context. Allow argument-led chapters and critical editions. Retain language variants and translation choices.

## Workflow

1. Read only `.research/config.yaml` first. Use the installed sibling `research-workspace-contract/references/writeback-protocol.md` to resolve the context, claims, reviews and linked inputs, then load its `study-workflow.md`. In a checkout those references are under `skills/primitives/research-workspace-contract/references/`. Resolve supplied canonical paths such as `pilots/...` through the configured binding before opening a file. If the contract or dependency is unavailable, report the missing prerequisite and stop without creating workspace paths.
2. Pin the current question, destination, artifact version and applicable stages. Apply [discipline checks](references/discipline.json) through the shared workflow. For planned work, identify tests still to run. For reported work, inspect evidence. Never invent observations or grant access, collection or publication authority.
3. Follow the shared domain audit return rules. Report each failed condition with the affected inference, repair owner, required evidence and next core action. Never invoke another user-only workflow or create a second brief.

## Acceptance

Finish when the target, observations, unresolved issues, verdict and next check read back in the review and its index row. A completed audit can still require a repair. If access or permission prevents the review, report the specific blocker.
