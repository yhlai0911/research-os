# Route and evidence record

Use [mission.py](../scripts/mission.py) with --need from [signals](../assets/signals.tsv).
Default implicit selection excludes manual entry points. Use --mode explicit for
an actual instruction and --mode guided for an authorized mission. Use --missing
or --excluded on an unmet input or scope mismatch. Inspect is a recommendation.
Classify meaning first. Do not infer permission from a keyword or a helper exit.

## Guided work

Use the dispatch journal as the sole progress record for guided tasks.
Keep scientific decisions and claim state in the workspace contract. Attach
executed checks, failed tests and independent review to their actual deliverables.
Never transcribe the journal to another tracker. Use dispatch checkpoint
with the same project and private journal after a restart, question, correction
or failed attempt. Inspect active owners, waiting questions, stale dependencies,
retired tasks, failed attempts and the latest returned artifact. Read history
for exact older replies. Read the original evidence before relying on a result.
Do not promote a task load, file check or reviewer label to academic approval.

After read-findings or read-proposal, read the actual reports. Repair any
open issues on a new version and repeat the appropriate checks. For a final
handoff with no unresolved reviews, checkpoint.binding lists the exact writer
task, actor, target, reports and evidence hashes. The writer makes a new
private Markdown or text note in the resolved handoffs recording what changed,
which claims remain limited, the intended audience, open questions outside
that scope and the full binding.evidence hashes. This note stays out of
the academic body. Re-open the deliverable and verify each fingerprint.
With the same dispatch arguments use
`readback "specific remaining limitation and next action" --task WRITER_SEQ --file NOTE`.
Then run checkpoint again. A current readback covers that version only.
Changing a report, output, topic or decision requires renewed inspection.
Revisions stay available after readback-recorded. A user may receive an
explicitly limited or partial draft earlier. Never label it checked because
of a note, suppress a contrary review, or infer authority to submit.

## Standalone and historical traces

Use this format only for independent operations outside the dispatch journal.
Keep append-only JSON lines in resolved handoffs when authorized. One event
per observed action, unique id, skill, need, mode, actor, why, input (a version or
message locator), state and handoff (next action, scope and owner). Allowed states:
selected, attempted, waiting, excluded, executed, failed, verified. For a reply
give answers (waiting ID) and answer_source. Preserve the actual failed attempt.
Execution requires operation, interface (native or followthrough), instruction_sha256
of installed SKILL.md and project-relative output, output_sha256. Bind native_receipt
and native_sha256 for host claims. Verification adds reviewer, finding, acceptance
(readback file) and acceptance_sha256. Preserve immutable versions. A current pointer
is not a snapshot. Use a distinct immutable input locator for each version.

Use previous to link to the exact prior event ID, never by time proximity,
shared topic, similar input or matching actor alone. Keep skill, need, mode,
input and version identical. Use selected → attempted → executed → verified.
A selection may go directly to execution or exclusion. After a failed
selection or attempt, append a fresh attempted event pointing to that failure.
Only verification may change actor. It repeats the operation and exact evidence.
Failures stay visible. A new version starts a new chain. An unverified
execution can be read back but has no verified result.

For old unlinked records, inspect the original inputs and evidence. Supply
optional --links PATH to --audit, with a separate JSON line for each proven
edge, e.g. `{"id":"try2","previous":"fail1","why":"same frozen sample and version"}`.
This overlay cannot replace a recorded link. Never change old records, invent
links for missing events, or infer clearance of unrelated open questions.
Leave uncertain histories open. Use rejection reasons to fix the source.

Run uv run --no-project python scripts/mission.py --audit LOG --root PROJECT from
the installed assistant. Inspect pending questions and changed evidence on resume.
Compare actual inputs, accepted decisions and receiver acknowledgements separately.
Use next_step.py --root PROJECT RECORD for receipt-aware progression. Supply relative
receipt paths and receipt_sha256. For the review use the checked panel JSON and
target_sha256, ledger_sha256 and pdf_sha256 where applicable. Historical text-only
records cannot clear this audit. For master and doctoral designs use the evidence
panel JSON as the design receipt, with target_sha256, verdict and question_challenge
(the finding on original intent). Only a pass clears this independent route.
Keep any explicit override in decisions, with limited maturity. Legacy
receipts remain guidance. Inspect the underlying assigned panel, live files,
version chain and academic findings even after mechanical checks succeed.
