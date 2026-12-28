# Develop a full article

Use this for a full research paper or thesis, including an existing draft that
reads like a short note. An abstract, copy edit, research note and short
communication retain their requested scope. Read [journal practice](journal-practice.md)
for the primary discipline and any relevant methodological guidance.
Do not assume that a class file selects a suitable journal.

## Before drafting

Record audience, genre, language, venue or absence of a target, known limits
and what the limit counts. Compare the intended argument to the closest
accessible research. State which question the primary analysis actually answers:
a continuous association is different from a comparison of groups, forecasting,
an intervention, or a profitable decision. Match the title, opening question,
estimand or historical proposition, and final answer. Freeze the comparison,
the evidence that could reverse it, and the boundary on interpretation.

## Write through the objections

1. Open with a consequential puzzle and a concrete disagreement. Explain why
   resolving this case affects an interpretation or decision.
2. Organize prior work around competing answers. Trace the nearest study to
   its actual text, exhibit, version or passage. Explain what changes here.
   An abstract supports only what it says. Obtain full text for indispensable
   details, narrow the comparison or mark it unresolved.
3. Establish the chain from evidence to claim. Reconstruct selection, exclusions,
   definitions, provenance and timing. Explain why the chosen comparison can
   distinguish the alternatives and where it cannot. Supply a worked observation,
   source reading or measurement example where ambiguity matters.
4. Interpret each important result beside its exhibit or source. Explain units,
   denominator and uncertainty. For a table derive each cell and endpoint from
   unrounded values, check half ties and inspect the displayed row.
5. Develop the strongest rival account in its own terms. Show what survives an
   actual sensitivity analysis, negative case or counter-reading. Mark new
   splits as exploratory, account for dependence and multiple comparisons, and
   avoid treating a favorable subset as decisive evidence against a general claim.
6. Return to the dispute in the discussion. Separate demonstrated implications
   from conjecture. Specify who, what or which period could fall outside the
   result, what still matters if the finding is null, and what observation
   would change the answer. A repetition of the abstract does not do this.

For a thesis, additionally justify the research program and chapter dependencies,
develop the field's debate in depth, document complete procedures and negative
results and synthesize across chapters. Choose structure by evidence. A
collection of papers needs linking argument, rights and contribution records.
For doctoral work identify the original contribution and show why it survives
the strongest alternative. Never manufacture length, sources or results.

## Accept or return

For each substantive version fill [the review map](../assets/depth.json) in
the resolved reviews directory. Use exact, unique, single-line text fragments
from the main TeX source as anchors. State the check performed and the evidence
locator. Use partial or blocked on an unmet function. In a multi-file manuscript
supply the contributing file relative to the main source. Run
`uv run --no-project python scripts/check_depth.py main.tex depth.json`.
For a changed target refresh the map and compare with the previous one.
This maps coverage, not merit. Reviewers read the actual passages and sources,
flag a thin treatment even when the map is complete, and return it to the
responsible writer or researcher. Record body word or character count, counting
method, note and reference treatment, exhibits and venue limit separately.
A length ceiling is not a target. If evidence supports only a preliminary
note, name the missing full-article work and label the result accordingly.
