# Carry a commission through writing and review

For a new project see [project through review](lifecycle.md) for the entry,
learner sign-off, diagnostics, journal chapter cycle and final editorial opinion.

Use after the user delegates a full paper, academic plan or application.
Explain choices to the researcher in their own words. Prepare the technical
records yourself. For read-only work use the same reasoning and identify
what could not be checked. Never pretend an operation ran.

## One research conversation

For independent readers follow the [restricted handoff](dispatch.md) before
sharing anyone else's findings. At other handoffs give the receiving AI the
learner's own puzzle, purpose and level, current question, field guidance,
evidence versions, strongest objection,
bounded task, allowed actions and return test. Reuse the journal and project
records. On return, inspect the work itself. Show the learner what was learned,
what remains uncertain and why the next step follows. Let them correct a
premise. Do not ask for a model name, a rating, a skill or a command.

Example: “台股大漲時，很多產業其實沒跟上” could concern **breadth**
or **lead and lag**. Before recommending either, seek work that answers
each, look for a local counterexample, and test which histories are available.
One broad index and one sector can rise together from a common shock.
For a prediction question, ask if past information improves a forecast on
unseen periods. For a breadth question, compare cross-sectional distributions
and weighting. Explain what would change the answer. Neither a ranked list
nor a named estimator establishes a master's contribution.

## Read the next handoff

Use [dispatch](dispatch.md) with the confirmed --deliverable. Follow
status.frontier. In a shared workspace the read-only equivalent is
research-workspace-contract/scripts/next_step.py --root PROJECT --journal DB.
The standalone snapshot checker remains for work without a live journal.
Do not mix the two or maintain parallel progress logs. A wait identifies a
decision or repair for the AI to handle. Ask the user only if their authority
or information is actually missing.

| Trigger | Receiving skill and return test |
|---|---|
| Direction confirmed | [Admission](admission.md) through independent design review. Apply [field checks](field-fit.md) to actual work and report where they changed a decision. |
| Design reviewed, plan or application requested | to-plan or to-proposal. Separate intended evidence from observed facts. Attach a single reviewable .md, .txt or .tex body. Use a text export if necessary. |
| Design reviewed, paper requested | research-4-tasks. Translate the frozen comparison, uncertainty and decision rule into the work. A package can support archival work or interpretation. Attach the index and all ready packages together. |
| Eligible package | research-5-run. Verify authority first. Use the assigned actor, source, index and attempt in package. Recheck dependency evidence. Preserve nulls and failures. Attach the execution receipt and matching .receipts seal. |
| Result branch or plan ready | research-6-review. The coordinator can arrange the panel. Have separate readers challenge the evidence. Submit the checked panel described below. |
| Result findings addressed | to-paper with research-writing. Draft and inspect each chapter. Attach the mapped source, chapter record and rendered manuscript together. |
| Manuscript mapped | Assign separate research-review and citation-audit readings of the same version. The writer reads adverse findings before revision. Follow the revision chain in [dispatch](dispatch.md). |

## Evidence, failures and recovery

- For research literature use [edition checks](../../literature-landscape/references/editions.md)
  during survey and focused reading. Before choosing a gap, try legitimate
  alternative versions of pivotal evidence and explain how access limits it.
  Pass claim locators and the version register to the citation reviewer.
- For daily OHLC records apply [market checks](../../data-feasibility/references/market-data.md)
  in feasibility, execution and result review. Re-run on the full sample.
  Carry the calendar, basis, independent-source attempts, observation dependencies
  and refit results with the sealed evidence. Retain uncertainty if an upstream
  price cannot be independently confirmed.
- Use [operation records](operations.md) for version-bound readback after
  the author reads the final reviews. Never make a separate progress log.

- For package work follow the workspace contract's workpackage gates. For each
  terminal branch include an inspectable local text result among sealed outputs
  (csv, tsv, txt, md, log, tex or json). Preserve original formats too.
  When only the report is required, retain an inconclusive result. When a
  successor requires support, stop on unsupported-dependency. Never change
  a hypothesis after seeing its outcome to unlock a successor.
  Read `limitations` before relying on any restricted upstream result.
  Only an [explicit independent review](../../../orchestrators/research-5-run/references/empirical.md#preserve-a-specific-frozen-use)
  can retain an already supported premise for the specified frozen use.
  Carry the original claims, review findings and scope into the work and
  the final report. Check execution authority separately.
- For a result or prospective review, use research-review/scripts/check_review.py
  with --target from the handoff, --author and --require-evidence. Read the
  actual exhibits, code and competing explanations. For a result, target is
  the execution receipt. In the original evidence axis, quote the finding
  from checks[].evidence or hypotheses[].evidence. Add observation with
  output_sha256, line (1-based integer), excerpt (exact text on that line)
  and implication (what it changes). Verify the observation against the sealed
  output and discuss remaining uncertainty. Attach raw axis files and one
  *-check.json or *.check.json. Inspect all axes and the qualitative report.
  For plans challenge feasibility, alternatives and the applicable call.
- For a paper follow the research-writing chapter cycle. Attach one
  *-depth.json from check_depth.py's working map, the corresponding .tex,
  .md or .txt body, and one PDF. Use a clean body export for other editors.
  Inspect the PDF against that source. The checker locates passages and
  limitations. Judge whether the argument actually follows from the evidence.
  On develop-chapter, use repairs to route each missing function to its
  appropriate skill. Read the repaired passage, then open a new assembly
  with dependencies on the fixes. Never pad, relabel the goal or count pages
  as an argument. Keep partial work available when evidence runs out.
- On reconcile-pending restore the exact input or have its owner fail the
  obsolete task before reopening it. On repair-packages, repair-execution or
  repair-results inspect the failed attempt and findings, preserve every
  version and open a corrected plan of work only when warranted. If the
  question or inference changes, return to admission. On read-findings or
  read-proposal explain unresolved issues and offer revisions. Reopen the
  applicable assembly for a new version. A clean check never authorizes release.
