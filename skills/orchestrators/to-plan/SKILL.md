---
name: to-plan
description: Convert a verified Research Brief into an executable academic research plan.
---

# To Research Plan

For academic plans and papers, after intake use the [advisory worksheet](../../primitives/research-review/references/rubrics.md)
to guide drafting and review. Honor the user's target and final choice. Give
section evidence and revision options. Ratings never gate progress or acceptance.

Use [prospective writing](../../primitives/render-research-deliverable/references/prospective-writing.md)
to write the actual academic plan. Do not require completed findings.

Run `$render-research-deliverable` with:

- destination: `academic research plan`;
- source: the current canonical Research Brief;
- audience, format, institutional template, duration, and language from the user's request.

This wrapper requires a current canonical Research Brief whose readiness is sufficient for planning. If the workspace or brief is missing, stop with the exact prerequisite and recommend `$research-auto` for end-to-end development or `$research-2-brief` when the design is already settled. It never initializes the workspace or synthesizes a missing brief; it does not silently inherit that authority.

Stop after the renderer's readback receipt. Do not submit the plan or invent dates, access, resources, partners, or approvals.
