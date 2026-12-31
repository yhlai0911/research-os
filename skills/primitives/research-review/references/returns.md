# Independent returns

Read each unit's .cycles alongside its .part. For every bounded decision
classify the remaining objection independently in scope as repairable,
unavailable or outside-question. Explain why, considering only frozen
inputs and the research question. Require verdict return and an issue
ID for a feasible material repair. Feed the returns map from units.py
back to the author with the review. Retest the named checks on the new
text. Repeat on fresh versioned copies while a feasible repair remains.
If a test stalls, record the obstacle for the user rather than silently
accepting the author's limitation. Never demand filler or redundant edits.

Read each subsection against the chapter plan. In units.json record an
entry per subsection keyed by its stem, with verdict (adequate, return or
unresolved), quote (exact passage), reason and test. Check the argument
against a rival and the actual cited source. A trace or DOI alone cannot
close a claim. Include the issue ID in returned entries. Re-evaluate each
entry in the revision, using the same standard and frozen data. If a
defect remains after feasible checks, recommend further work explicitly.

Read the anonymized manuscript without author memos or package labels.
Reconstruct a key inference. Compare sections to observable peer functions
and state the strongest counterexample. Assess every chapter separately for
synthesis, evidence, argument, unresolved alternative and implication.
A complete outline or lucid summary does not merit a high writing score.
Use the weakest material omission to explain any ceiling. Separate clarity,
depth, credibility and outlet readiness. A critical defect stays on the
return list regardless of scores. Recommendations remain advisory.

In review.md use unique headings such as ## R1 Identification. For each
issue give severity, passage, consequence, owner, smallest repair and
reopening test. Include the data boundary. Never give an author new inputs
in a frozen trial. If no defect survives, assign an independent verification
item with the tested passage and outcome. Avoid manufactured defects.

In response.md require one heading per issue such as ## R1 repaired,
## R2 defended or ## R3 open, a line beginning "> " with an exact revised
passage of at least twelve characters and a line beginning "Test: " with
the actual check. State remaining uncertainty. Independently re-read the
revision before consulting the reply. Recompute the check, reject cosmetic
repairs, reopen downstream statements and record accepted, open or escalated
per ID with reasons. Only a separate reader can close academic objections.
Preserve negative results and any unresolved earlier disagreement.

For a matched article keep the re-reader's JSON outside the author's folder.
Run python scripts/settle.py lock.json U=project1=first.json V=project2=second.json.
Supply reader (a unique name), hashes (SHA-256 keyed by review.md, response.md,
main.tex and main.pdf), issues (every original R number mapped to decision,
quote, test and reason) and new_issues (list). Use accepted, open or escalated.
The quote must occur in main.tex. This checks provenance and coverage only.
Verify the input mounts and independence of each reader outside this tool.
Do not deliver a matched claim without an input-lock prior to the intake
receipt. A missing environment setting can otherwise run an ordinary trial.

Before claiming a successful full-context comparison run python
scripts/prefix_audit.py project outputs.jsonl separately for each author.
Use external command results with increasing seq, time (epoch seconds on
the filesystem clock) and text (unabridged output). Run on live artifacts
before copying changes timestamps. Keep the read and write in separate
commands. Exit 1 means evidence is missing. Return for full rereading and
record recovery separately. Never backdate the evidence or count a late
read as timely. The check requires an intact full response, flags split
reads for manual inspection and cannot establish attention or comprehension.
Verify trusted timestamps and isolation separately.
