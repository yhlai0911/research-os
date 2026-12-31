# Co-write a full manuscript with a beginner

Use for full academic articles, capstones and theses, including expansion of a
short draft. Leave a requested note, single passage, blueprint, proposal or
proofread in its own scope. Never ask the student to run scripts, select a
statistical test by name, grade chapters or supply a review form.

## Agree on the destination and the size of the work

1. Reuse the paper decision and source from intake. Ask who will read it if
   still unknown. Keep undecided provisional. Give one concrete example of
   the difference a choice makes. For a degree, ask about required structure
   only if it changes the work. Accept “I don't know”. Apply the field module
   to the substance and use ordinary academic typography by default.
2. Use applicable rules or accessible comparable work if available. Record
   what a reader must learn, the observed or provisional scope of each
   chapter (questions, exhibits, sources, indicative space), and why. State
   which items count toward a supplied limit. Without a reliable comparison,
   build the scope from the argument and mark it provisional. Never invent
   university minima. A full request stays full across tool and token limits.
3. Show a short plan in ordinary language. For each chapter give a question,
   what we can already show, the unresolved issue and what follows from it.
   Explain the recommended choice and its consequence. Pause only for a
   consequential decision, a missing private fact, rights or access. Offer
   choices the novice can understand. Never simulate their consent.
4. In the resolved handoff record the plan, brief and goal source. Use
   `uv run --no-project python scripts/check_depth.py --plan master`
   from research-writing to generate a working map. Select journal for the
   [journal cycle](journal-cycle.md), or article, capstone, master, doctoral
   or undecided for their own goals. The map's functions can share chapters or
   run across chapters. Reuse the existing handoff and populate the map as
   prose develops. Never reset the student's accepted decisions on resume.

## Work in passes with an actual reader

For each chapter or coherent unit, start with the hardest missing evidence.
Use the section worksheet and primary field practice. A chapter is not a row
in the worksheet. Write its sustained argument in the manuscript.

- **Recover.** Read the current version and user edits. Compare each planned
  question with its actual answer. Keep valid material. Distinguish a missing
  locator from missing reasoning and missing research.
- **Investigate.** Read the closest source and its strongest disagreement
  at the relevant passage. Show how their different measures, assumptions or
  interpretations change the answer. If the question needs evidence the
  project lacks, use the repair routes below before expanding the prose.
- **Draft.** Write connected paragraphs with a puzzle, evidence, reasoning,
  a credible objection, a qualified answer and a transition to the next
  dependency. Vary order by discipline. Explain each material exhibit and
  why the alternative matters. Write the abstract and title reconciliation
  last. Neither a synopsis of every chapter nor instructions to the novice
  satisfy a request for manuscript prose.
- **Teach.** Show the novice a short excerpt, what it means, why a tempting
  stronger sentence would fail and the actual improved passage. Offer an
  optional plain-language rehearsal. If their reply changes the research
  question or supplies unique experience, record it and trace affected work.
  Do not require a quiz or a new approval after every paragraph.
- **Critique and revise.** Read as a skeptical reader. Locate the weakest
  inference. Record the objection, actual change or defended decision and
  its evidence. Check how it alters the preceding and following chapters.
  Preserve the old text and show the meaningful change. A fresh reader is
  required for an independent verdict. Label self-checks honestly.
- **Resume.** Update the existing handoff with version, completed questions,
  unresolved evidence, next owner, next exact passage, dependencies and any
  pending user question. Continue authorized units without waiting for routine
  approvals. If interrupted, return the available text and this next action.

## Depth depends on use

An article develops all seven common functions. Journal work also develops
the debate, procedure, synthesis, originality and audience-specific stakes.
For a capstone also demonstrate
how the result informs a concrete application and identify an unsafe use.
A master's or doctoral thesis additionally needs these developed arguments:

- Reconstruct a dispute through its origins, closest current and contrary
  evidence and relevant local context. Explain how this changes the design.
- Walk one real observation, passage or derivation through selection, competing
  treatment and interpretation. Explain a failure or excluded case. Trace it
  to evidence a reader can inspect within the access rules.
- Synthesize across chapters. Identify which conclusion would change if the
  weakest assumption failed. Explain what remains if findings conflict.
- For a doctorate distinguish the original intellectual contribution from a
  change of sample or setting. Test it against the strongest predecessor and
  rival. Separate the student's own contribution in collaborative work.

For historical research this might require competing readings of a dated
source and a missing voice. In engineering it may require a fair baseline,
ablation and a failure case. In education, connect the construct to actual
measurement, attrition and plausible competing explanations. In finance,
distinguish repricing from fund flows and trace timing, dependence, trading
assumptions and uncertainty. Never impose an irrelevant empirical test.

## Repair the underlying problem

| Finding | Return to | Observable change |
|---|---|---|
| Locator missing but argument present | writer | Recover exact passages without rewriting valid prose |
| Bibliography lists authors without a dispute | literature-landscape and evidence-research | Read competing evidence, compare measures and state the implication for this study |
| Mechanism asserts a cause the design cannot identify | theory-builder and methodology-designer | Derive a discriminating prediction or narrow the inference |
| A necessary comparison is missing | research-4-tasks then authorized research-5-run | Trace a new result or negative case, mark post hoc work and preserve the original |
| Data inaccessible or a personal choice remains | data-feasibility or research-assistant | Offer a legal fallback with trade-off, ask one necessary question |
| A result is merely restated | research-writing | Connect it to the closest counterclaim, explain the boundary and revise the conclusion |

Route through the owning workflow. Never add an unapproved analysis or imply
it was planned. After repair re-read affected sections and repeat the check.
If work stalls on the same missing input, stop only that dependency and state
the smallest evidence or decision that would unblock it.

## Two separate readbacks

For a delegated full manuscript keep the owning workflow active while any
authorized repair can advance it. Between units use the existing progress
record from research dialogue. In checks.writing set status developing,
basis, receipt (latest saved version) and depth (fresh checker output).
Use next_step.py to select an open function. Re-read the identified evidence
before routing. Record the returned attempt as last_attempt after work,
refresh the map and run again. The same task against unchanged files calls
for diagnosis, never another identical retry. Mark a dependency blocked
with a concrete next action, continue independent chapters, and ask one
question only when the researcher owns the missing decision. Switch to
checked after reading back the developed work. Then review the whole text.
If review reopens a substantive issue, return to developing and invalidate
the affected review. A checkpoint is a continuation point, not a final answer.
No unattended scheduling, external actions or new authority are implied.

Store the goal-specific map under resolved reviews. Use the [map template](../assets/depth.json)
through the planner. For each complete function supply an exact single-line
body excerpt for the claim and one for its development in a different paragraph
of the same source, a verified evidence ID and locator, reader objection,
response with location and assessment. For an included chapter supply file
relative to the main source and its sha256. Record open work as partial or
blocked with a specific owner and next action. Do not fabricate an excerpt
for a missing argument.

1. Run `uv run --no-project python scripts/check_depth.py main.tex depth.json --goal master`
   using the actual goal. Exit 3 lists open work, 2 means invalid input.
   A legacy six-link map needs renewed reading. The tool checks literal local
   TeX inputs and excerpts. It cannot expand macros or validate meaning.
   For unsupported layouts check the rendered passages manually with page
   locators and report the automation limit. Do not rewrite prose for a parser.
2. Read the whole current draft against the original purpose, planned scope,
   field expectations, claims and sources. Compare actual development with
   the plan. Explain any material shortfall or excess and fix omitted reasoning.
   Identify the weakest inference with page, consequence, decision and retest.
   Check that the question, method, evidence, answer and title still agree.
   Record this synthesis with the source and map hashes in the existing review.
   Resolving an earlier list of edits alone cannot replace this reading.

Report the actual use, completed text, source restrictions, open work and
next revision. Keep the full draft partial while required substance is
missing. Give the user the current work whenever requested. A lower score or
shorter length alone never blocks delivery. Honor scope changes explicitly.
Separate research maturity, independent review, technical build and permission
to submit. The student retains the final decision.
