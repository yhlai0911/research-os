# Search from a consequential disagreement

Use for a paper, plan or substantive review. Scale to the claim at risk. A
request for a citation lookup does not require a landscape. Reuse inspected
work and preserve the user's original question.

## Build a search that can change the draft

1. Write the current answer in one sentence, its most credible rival, and
   what evidence would change the answer. Split into population, mechanism,
   exposure, outcome, time, and measurement terms. Also search a local-language
   term and the data creator's original terminology when relevant.
2. Run distinct lines of inquiry. Find the closest direct comparison, a rival
   account or contrary finding, and an examination of how the construct was
   measured. Try the same dataset or corpus by name and a broader analogue.
   Search a disciplinary index or repository as well as a general discovery
   source. Treat mirrors of one paper as one study.
3. Log query, endpoint, date, screened items, exclusions with reasons, access
   failures and which argument each pass changed. Follow the pivotal study's
   bibliography and find later citations, corrections and final versions. If
   a service fails, try the DOI, publisher, author or institutional repository
   and a different index. A bibliography is a backward trail. Keyword overlap
   does not establish a forward citation. State the unresolved branch.
4. Stop on the existing coverage rule. Name what could still overturn the
   synthesis. Never pad the bibliography or block a bounded draft over an
   optional search. Ask only if a necessary private text or scope choice
   remains after public alternatives are exhausted.

## Revisit the least supported sentence

Use the [edition trail](editions.md) as soon as the question depends on
an inaccessible result. Recheck it at the focused survey and before writing.
Keep the original need visible when revising a paragraph down to a title or
topic. A more cautious sentence does not fill the missing comparison.

Before drafting, separate consulted full texts from abstracts, metadata and
unavailable works. Compare sample labels as well as studies. Identify the
sentence most sensitive to a missing table, definition or rival result.
Follow that exact dependency through a legal alternate route, such as an
author manuscript or institutional repository. If blocked, search for an
independent study that measures the disputed quantity. Check the version
again. A related study cannot supply the missing paper's estimate.

For each limited central, closest, challenge or measurement entry add a
`follow_up` string recording the route, outcome and replacement or narrowing.
Use `limit` for the claim still out of reach. For example, an abstract may
compare authorized and unauthorized absence without defining a missed day.
Seek the coding appendix. If unresolved, remove any conversion to hours,
keep the reported contrast and state which interpretation remains open.
Report unfinished branches with the draft. Counts describe access only.

## Reconstruct a finding before relying on it

For each pivotal comparison, open the exact version, read the surrounding
argument, table notes and exclusions, then do a second check from the
manuscript sentence back to the passage. Read at least the most dangerous
neighboring contrast when one exists. Capture the following in the current map.

| Record | Check |
|---|---|
| Work and sample | Version, persistent locator, overlapping sample or archive, corrections |
| Denominator | Recruited, assigned, observed, modeled, subgroup and why these differ |
| Comparison | Reference group, exposure unit, outcome, timing, scale and adjustment |
| Evidence | Table, row, column, interval and uncertainty or exact passage and witness |
| Challenge | Adjacent row or contrary reading that changes the scope |
| Consequence | The defensible sentence, limitation and the design or paragraph it changes |

For archival work separate date of composition, publication, later insertion
and editorial reconstruction. Re-read without the disputed passage. For
empirical work, a difference in significance is insufficient evidence of
a difference in effects. An abstract may support its own explicit statement.
Do not transfer an unobserved coefficient, sample definition or method from it.
Metadata alone supports bibliographic claims only.

When citing neighboring models, reconstruct each column separately before
combining sentences. Check the equation, footnote, scaling, observation count
and fixed quantities. Holding total hours fixed while increasing hours on one
task reallocates time. It cannot by itself describe adding an hour. Never
transfer a within-person comparison to a separate between-person model.
Distinguish measured event dates from an estimated time window. Check every
claim about precision against the reported uncertainty on comparable scales.
For example, a coefficient closer to zero can have a smaller standard error.

In the literature section let studies answer each other. Establish the best
current answer, identify the exact disagreement left by different measurements
or designs, then explain what the present comparison can resolve. If full text
is unavailable narrow the affected claim and retain the access note. Replace
“few studies exist” with the precise unresolved contrast or drop it.

## Optional trace check

Use the [worksheet](../assets/reading-trace.json) beside local UTF-8 extracts
kept within an authorized private directory. Bind a short unique fragment to
each consulted text and its file digest. Keep extracts local. One entry per
study version family, with an explicit statement about repeated samples.
Use additional entries for genuinely different material. Set access to full,
abstract, metadata or unavailable. Mark indispensable items central. Include
a challenge role or explicitly record an unresolved search. A challenge may
be an alternative interpretation within the same work.

Run `uv run --no-project python scripts/check_trace.py TRACE.json`.
Exit 2 indicates malformed or stale evidence, 3 indicates limited coverage.
A valid record never certifies entailment, independence or novelty. Review
the passage manually. The agent maintains the worksheet, never the researcher.
