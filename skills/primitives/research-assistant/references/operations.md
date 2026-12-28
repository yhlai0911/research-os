# Route and evidence record

Use [mission.py](../scripts/mission.py) with --need from [signals](../assets/signals.tsv).
Default implicit selection excludes manual entry points. Use --mode explicit for
an actual instruction and --mode guided for an authorized mission. Use --missing
or --excluded on an unmet input or scope mismatch. Inspect is a recommendation.
Classify meaning first. Do not infer permission from a keyword or a helper exit.

Keep append-only JSON lines in resolved handoffs when authorized. One event
per observed action, unique id, skill, need, mode, actor, why, input (a version or
message locator), state and handoff (next action, scope and owner). Allowed states:
selected, attempted, waiting, excluded, executed, failed, verified. For a reply
give answers (waiting ID) and answer_source. Preserve the actual failed attempt.
Execution requires operation, interface (native or followthrough), instruction_sha256
of installed SKILL.md and project-relative output, output_sha256. Bind native_receipt
and native_sha256 for host claims. Verification adds reviewer, finding, acceptance
(readback file) and acceptance_sha256. Preserve immutable versions. A current pointer
is not a snapshot. Use separate records for a revised run.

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
