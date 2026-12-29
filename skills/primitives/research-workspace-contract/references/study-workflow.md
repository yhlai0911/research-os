# Academic study workflow

For new writing missions follow [research dialogue](research-dialogue.md)
first. From confirmed direction complete survey, gap audit, evidence probe and
independent screening before selection. Deepen reading after selection.
Revisit this boundary at each handoff. The composer lists possible stages,
never permission to run them. [Next step](../scripts/next_step.py) can
identify an unanswered decision or invalidated dependency. For a live guided
mission use --root PROJECT --journal DB for the same handoff as dispatch
status.frontier. Keep the separate JSON snapshot path for standalone checks.

Use for academic research or writing after resolving the project with the
[writeback protocol](writeback-protocol.md). A narrow request enters at the
required function. Keep direct invocations, delegated work and read-only status
within their existing authority. Use the [framework](study-framework.json)
as a map of responsibilities, evidence and acceptance, never as a second index.

## Bind the field before doing the work

1. Recover the question, destination, audience, stage, existing materials and
   explicit field choices. Installation makes a module available. Activate it
   only for the user's selected mission. When authorized to persist a choice,
   maintain one line under Mission in the resolved context, for example
   `- Research modules: education-psychology:intervention computing-engineering:prediction`.
   Order matters. Use `none` to explicitly keep the generic core. Without
   a line the standalone composer uses core. At confirmed intake the assistant
   can match a field from the direction when no choice is recorded.
   A one-off audit does not change the project. Do not copy a selection into
   a new project.
2. Run the read-only [composer](../scripts/compose_study.py) before framing,
   searching, designing, drafting or reviewing. Pass only the applicable options.
   In installed projects pass the actual flat skills root, including for symlinks.

```bash
uv run --no-project python <research-workspace-contract>/scripts/compose_study.py \
  --skills-root <installed-skills-root> --context <resolved-context-file> \
  --destination plan --data provided --data search --stage literature --stage data
```

   For a new or temporary choice replace `--context` with repeatable
   `--module field[:track]`. Omit the skills root for a source checkout.
   Omit unknown destination or data routes. With no Python, read the framework
   and selected sibling `research-<field>/references/discipline.json` directly.
   A missing or malformed selected module blocks that adaptation. Identify
   the missing piece and proceed only with independent work. Do not silently
   substitute another discipline. No command here executes a study.
3. Apply the primary field's framing, search vocabulary, evidence practice,
   argument sequence, voice and citation suggestion. Use the track's question,
   terms, methods and writing moves where they fit the actual topic. Secondary
   fields supply complementary sources, tests and local method exposition.
   Apply each only to its own strand. For mixed methods state how results
   connect and what to do if they disagree. Never stitch together competing
   whole-paper outlines.
4. Calibrate to the real task. Inspect supplied templates, venue instructions
   and relevant comparable papers when available. Record locators and distinguish
   binding rules, observed patterns and provisional defaults. Check typical
   research questions, source types, terminology, organization, tense, citation
   practice and evidence displays. Reuse conventions without copying prose.
   User and verified institutional requirements take precedence over suggestions.
   Surface actual conflicts before claiming compliance. If evidence for a custom
   is absent, label it provisional. Neither prestige nor custom overrides evidence,
   ethics, disclosure or a user's exclusions.
5. Carry the selected IDs, track, module hashes, applicable tests and deviations
   with existing handoffs and the brief. Apply the same choices in the receiving
   workflow. A change reopens only affected decisions, evidence and chapters.
   Recheck upstream validity before restyling. When no field is selected use
   the core and actual destination requirements.

## Work from the available entry point

Apply the relevant checks at their stage, reusing existing records.
For substantive [literature work](../../literature-landscape/references/close-reading.md)
identify the comparison that changes the design. At [method selection](../../methodology-designer/references/inference-audit.md)
choose a discriminating check before seeing results. On execution reconcile
the main finding independently. For [writing](../../research-writing/references/section-revision.md)
follow the argument from conclusion back to its sources and revise the
weakest link. Keep the human-readable evidence with the research artifacts.

- **Idea and topic.** With no starting point, ask the first necessary question
  about interest, setting or access. Once grounded, vary the question or
  explanatory logic across plausible candidates. Compare substantive stakes,
  closest answer, unresolved issue, lawful evidence, scope, cost and failure
  condition. Keep the original puzzle, research question, title and researcher
  decision separate. A data-first request begins with inspection. A draft-first
  request begins with its current claims and missing evidence.
- **Literature and data.** Iterate these two checks before accepting the topic.
  Search using field terms and alternatives, inspect evidence and record actual
  coverage with the [search and evidence worksheet](../assets/evidence-worksheet.md).
  Update the literature map, data review and claims through their owners. Return
  infeasible questions for reframing. A narrowed question can change the search.
- **Design and execution.** Link each question to evidence, inference, rival
  test and ethics. For interpretive work a contrary passage or alternative
  reading can require revision. For theoretical work use assumptions, derivation
  and counterexamples. Keep decisions in the single brief. Use steps 3–5 and
  the [workpackage gates](workpackage-gates.md) for execution. Separate pilot,
  full study and post hoc exploration. A failed premise reopens its dependents.
- **Writing and review.** Route verified designs to the appropriate output.
  A plan or proposal can precede execution. Read analysis checks prospectively
  in plans, proposals and blueprints. For an empirical short report inside an
  approved workpackage use `--destination note`. Report observations and limits
  even if the hypothesis failed. Omission of a destination does not classify
  the work as a plan or confer execution authority. Write supported sections while other work
  is pending. For existing evidence inspect provenance before requiring any rerun.
  Use the [section worksheet](../assets/section-worksheet.md) for chapter-level
  handoffs, including revision after review. Finish only the requested scope.

## Domain audit return

For an explicitly requested domain audit, use the current review for that field,
topic and target, or register one in resolved reviews. Include scope, stage,
target versions, selected conventions and evidence for each applicable test.
For every defect name the claim, owner, repair evidence and retest. Return
`advance` only for a supported next action, `repair` for a remediable failure,
or `blocked` for a missing essential input or authority. Read back the audit
and its index row. Keep this verdict separate from the index status. Routine
module use embeds relevant checks in the owning artifact without another audit.
