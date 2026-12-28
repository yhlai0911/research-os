---
name: research-humanities-history
description: Apply source criticism checks to historical, textual or archival scholarship when the user chooses this optional Research OS module.
---

# Humanities and History

## Trigger and scope

Before shaping the question or writing, load the selected practice and topic track from [discipline.json](references/discipline.json). Apply them to the current task in the user's language. Use the [field worksheet](assets/evidence-record.md) in the owning artifact when gathering or checking evidence. Its example is illustrative.

Use **source criticism** to review an archival interpretation, a textual comparison or a historiographic argument. Exclude standalone translation or proofreading. Match the user's language and preserve their actual choices.

Start from the primary witness and its historical or textual context. Allow argument-led chapters and critical editions. Retain language variants and translation choices.

## Workflow

1. Read only `.research/config.yaml` first. Use the installed sibling `research-workspace-contract/references/writeback-protocol.md` to resolve the context, claims, reviews and linked inputs, then load its `study-workflow.md`. In a checkout those references are under `skills/primitives/research-workspace-contract/references/`. Resolve supplied canonical paths such as `pilots/...` through the configured binding before opening a file. If the contract or dependency is unavailable, report the missing prerequisite and stop without creating workspace paths.
2. Pin the current question, destination, artifact version and applicable stages. Apply [discipline checks](references/discipline.json) through the shared workflow. For planned work, identify tests still to run. For reported work, inspect evidence. Never invent observations or grant access, collection or publication authority.
3. Follow the shared domain audit return rules. Report each failed condition with the affected inference, repair owner, required evidence and next core action. Never invoke another user-only workflow or create a second brief.

## Acceptance

Finish when the target, observations, unresolved issues, verdict and next check read back in the review and its index row. A completed audit can still require a repair. If access or permission prevents the review, report the specific blocker.
