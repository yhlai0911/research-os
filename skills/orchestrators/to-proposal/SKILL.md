---
name: to-proposal
description: Turn a research design into a grant, institutional, or project proposal.
---

# To Proposal

For academic plans and papers, after intake use the [advisory worksheet](../../primitives/research-review/references/rubrics.md)
to guide drafting and review. Honor the user's target and final choice. Give
section evidence and revision options. Ratings never gate progress or acceptance.

Apply [prospective writing](../../primitives/render-research-deliverable/references/prospective-writing.md)
to the research argument before adapting to the call.

For Taiwanese NSTC project applications read [Taiwan formats](../../primitives/research-writing/references/taiwan.md).
Use the actual call, division, project type, duration and current attachments.
Preserve unknown approvals and budgets as gaps. A preview never authorizes submission.

Determine whether the requested destination is a `grant proposal`, `institutional proposal`, or `project proposal`. When that choice changes required evidence or structure and is not explicit, use `$research-grilling` to ask exactly one decision question.

Then run `$render-research-deliverable` with the selected proposal profile, current canonical Research Brief, audience or call, format, language, constraints, and requested decision.

This wrapper requires a current canonical Research Brief. If the workspace or brief is missing, stop and recommend `$research-auto` or `$research-2-brief`; do not silently create the prerequisite here.

Stop after readback. Do not invent budget, eligibility, team commitments, partnerships, approvals, facilities, deadlines, or submission status.
