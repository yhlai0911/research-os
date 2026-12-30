# Dispatch and recovery

For a new full commission read [project through review](lifecycle.md) first.
Use start on a confirmed empty project and advance to recover a failed setup.
Use trace for local assignments. From lifecycle 3 onward bind the learner and screened
options to the question even if an older example below omits them.

Apply [admission](admission.md) for new unsettled directions. A guide load
alone is not intake. After recording purpose and direction use intake with
level and source. Do not call open for scope until review and selection.
For a change within the commission reopen the evidence and choice before design.
For a different commission open a separate project. A lifecycle 4 intake
after start takes the level alone plus fixed --method and --require excerpts.
On a full commission missing applications block work. Install from the same
trusted source and use field to refresh. Check again after a choice adds a
previously unmentioned method. See [field recovery](field-fit.md).
For an explicitly user-directed exception document the risk via remember
and keep any unreviewed exploration outside the reviewed chain.

Use [dispatch.py](../scripts/dispatch.py) with Python 3.11+. For a single bounded request use
`preview "actual words"`. The resolver is bilingual and deliberately bounded.
Exclude unrelated work. On ambiguity, resolve from context or ask one
consequential question. Unknown or negative cues grant nothing. For multiple
tasks, preserve the original request, then route one faithful scoped instruction
at a time. Do not launder a user-only request into a named call. Explicit calls
use the user's exact $skill-name. Never infer a field audit from the topic.

After local record permission, use --root PROJECT --journal PRIVATE_DB
--actor ROLE on each call. Keep the journal private and separate from canonical
records, one file per project. Resolve the workspace contract first. This is
an execution receipt, never a competing source of research decisions. Use
status at every restart and before delegating. Re-read canonical context,
claims, decisions and files. Reconcile conflicts before relying on history.

Use checkpoint for the task state and evidence to read back. Use briefing
for a short recovery view. Open, advance and resume rebuild the assignment
briefing from current receipts.
Read the cited tasks and conversation events for exact answers and changes.
Never treat the compact reminder as evidence or copy it into a second plan.
Read applicable_checks on the returned skill. These are conditional prompts
to run real tools. Record the report or reason for non-applicability in the
returned work. Follow [operation records](operations.md) for readback.

For lifecycle 4 discipline, manuscript and citation readings, invite a fresh
context with its own unused --actor. At these handoffs status, briefing,
checkpoint and open "continue" give a new actor a limited view. The assigned
reader keeps that view while pending, including on resume. Look for
`briefing.view` equal to `independent-review`. Use the original commission,
confirmed question, assigned files and evidence. Do not load history, trace,
team summaries or unrelated reviews before forming an independent judgement.
On recheck use the same role's previous files and obtain the frozen delta and
response from the coordinator. Report any missing evidence or prior exposure.
This reduces accidental disclosure only. The journal and project files remain
accessible. The coordinator uses their established ID for full recovery.
For the editor use the separate [precommitment](../../research-review/references/editor.md).

- On intake add --deliverable paper, plan or proposal for full work. Use
  [guided delivery](guided-delivery.md) for the complete sequence including
  package evidence, prospective reviews and chapter repairs. A bounded
  design-only intake without that option retains the original stop at ready.
  For an unresolved field read [field selection](field-fit.md).
- advance (no prompt) opens the next guided instruction after intake, using
  the same commit and skill return as open. Run it after each guided finish.
  Inspect status.frontier.skill and reviewer_required to choose the actor first.
  A wait may require a real reply, a pending task, intake or an explicit choice.
  Select only the latest relevant reply. A return preserves the reason and
  invalidates dependent steps. Use status.frontier again after ready.
  Refresh the workspace view from status and bind topic.option to the choice
  with its current basis. Never infer academic acceptance from ready.
- After a protocol 2 paper, write or render task finishes with one manuscript
  PDF, advance routes review then citation audit for that version. Pass prior
  authorship through --depends and assign non-authors. Use a single assigned
  reader for this guided six-axis panel. For multi-reader panels use the
  separate review workflow. Follow research-review/scripts/check_review.py
  with --pdf and --require-evidence and applicable revision inputs. Attach
  the original axis JSON, its *.check.json and one *-research-review.md.
  Attach *-citation-audit.md for citations. Start both reports with
  Status: complete, Status: partial or Status: blocked and include the exact
  PDF SHA-256. Citations require the distinct Disposition and Open-issues
  headers from [citation-audit](../../citation-audit/SKILL.md). A completed
  inventory alone cannot close the handoff. For a legacy check without a
  disposition request a fresh versioned audit of this target.
  Inspect status.manuscript.checks at read-findings. Preserve
  unresolved issues and route repairs before any release decision. Check
  open_issues across drafts. Only matching original resolutions linked to
  last_check_sha256 retire prior findings in this ledger. Multiple
  PDFs or changed artifacts require reconciling the version first. For
  the first recheck pass --previous OLD_AXES --previous-check OLD_CHECK
  --base OLD_SOURCE --base-pdf OLD_PDF --response REPLY --packet DELTA
  with --target NEW_SOURCE --pdf NEW_PDF --author AUTHOR --require-evidence
  and the new axes. Add --previous-packet when the predecessor itself used
  a delta. Attach DELTA and REPLY at assembly or review finish. Reuse the
  exact predecessor listed in status.manuscript.last_check_path. Actor IDs
  and matching files cannot authenticate independence or demonstrate merit.
- open "request" [--file input] [--depends finished-seq] returns the selected
  SKILL.md and seq after committing. Check input, exclusion and authority
  against signals.tsv before acting. Read applicable references. No shell or
  model work happens automatically. Never count a load as execution.
- ask "question" pauses new work. reply "actual answer + source" --task seq
  binds it once. remember "choice, source, limits and next action" records
  decisions and corrections without erasing prior entries. A human answer
  must come from the human. Label simulations.
- resume --task seq redelivers a pending instruction to its owner. Inspect
  existing output and side effects before retrying. fail "reason" --task seq
  preserves the failure. Retry with a new open. After inspecting a real output,
  finish "operation and limits" --task seq --file result (repeat --file as needed).
  Store versioned artifacts. replace "reason" --task seq retires a finished
  receipt and invalidates descendants. Never reuse stale dependencies.
- history exports chronological records. An open request paused for an answer,
  excluded or ambiguous leaves a routing entry before any new input is opened.
  Use the journal seq from open, never a screenshot number. A pending question
  pauses all open and finish calls in this journal, including separate roles.
  Keep failed attempts, unresolved
  questions, changes and actual acceptance separate. SQLite serializes local
  writers. It does not authenticate actors or attest native host invocations.
  For read-only tasks use preview alone. If unavailable, follow the manual
  handoff rules and explicitly report any missing records.
