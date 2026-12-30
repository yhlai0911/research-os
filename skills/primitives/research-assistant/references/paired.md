# Matched application trials

For each new phase run `python "$TRIAL" read` to deliver its full instructions
and guides. Inspect long outputs in successive unabridged portions. Before
finish, write .trial/PHASE.use as a JSON object keyed by each assigned skill.
Each value has rule (exact skill quote, 12+ characters), action (how applied)
and proof (exact quote of 10+ characters from the primary phase output,
limits.md for handoff). A receipt only demonstrates traceability. For draft
and revision follow research-writing/references/cumulative.md in full.

Before drafting and before each revision, read the full assigned writing
instructions and scholarly prose reference. Do not substitute headings,
truncated summaries or saved packet paths for a reading. Record what is
missing in each section, then display the revised passages supporting or
limiting each claim. Verify the output seen by each actor separately.

After sealing both papers run
`python scripts/exposure.py control/.trial control.jsonl treatment/.trial treatment.jsonl EXTRA_ID ...`
on the author-visible command results (one JSON object per line with seq
and text). Exclude hidden packet storage, other actors and later audit output.
Report missing coverage and differences before interpreting the scores.
Where coverage is incomplete, report manuscript preferences only and withhold
claims about package effects. Matching lines across a run does not establish
timely reading, understanding or causal impact.

Only for controlled tests. Run two separate, empty roots with independent authors, histories and read-only skill installations. Freeze novice prompt, data hashes, target and scope, language and deadlines before allocation. No old manuscripts, programs, answer keys or shared retrieval history. Change only the selected applications. Authors see assigned materials so cannot be blinded to their contents. Mask arm, authorship, filenames, metadata, test hypotheses and process records from independent readers. Log contamination and procedural failures.

Use scripts/paired.py without arguments inside each root to deliver the next skill instructions and local application content. Read the corresponding .trial/PHASE.open JSON. Use finish after completing that phase and repeat. This isolated trial route replaces interactive journal commands only for the experiment. It cannot certify production dispatch, academic approval or permission to submit. Preserve failures. Do not substitute blank forms or simulated results for actual work.

1. Log a novice conversation. Record the question, feasible alternatives, reason for choice and claims ruled out. Revisit after survey.
2. Search primary and contrary literature independently. Save search strings, failures and verified URLs. sources.json is a list of objects with distinct strings role (original, nearest, challenge, or additional), citation, url, access (full, abstract, metadata), location, finding, design, difference, consequence. Mark unknown details. If the nearest comparison lacks full text, search an author repository or working paper, verify version differences, withhold originality claims and disclose the gap.
3. Freeze design before fitting. Include diagnostics, rival explanation, uncertainty, falsification and return rules. Carry out real reproducible analysis with run.py, results.csv and analysis.md. Explain departures without overwriting the plan.
4. Write a complete standalone draft.tex. Audit every chapter, citation and primary table. Before revision obtain a separate reader's report in review.md, including a demonstrable error or strongest plausible objection with evidence. Pause for the reader. Recompute and document repairs in response.md. Preserve draft and review.
5. Submit the complete revised main.tex and impact.json keyed by all assigned application IDs. Each row has instruction (verbatim rule from the delivered application), alternative (what the author would otherwise do), test, result, passage (verbatim in main.tex), effect (changed, confirmed, limited, unused). For unused rules cite the closest relevant text and explain why. Do not count exposure or self-report as causal evidence. Compile main.pdf, check layout and disclose limitations and unresolved returns in limits.md.
6. Independent readers use research-review's discrimination procedure. Keep calibration answers and assignment key outside author and reader roots. Report stage attrition, both raw ratings, evidence and unresolved disagreements. Rotate order and repeat across topics before generalizing.
