# Advisory assessment for academic writing

After clarifying the product and before drafting, describe the evaluation in
plain language. Respect the researcher's chosen standard, including a local
form, different ambition or qualitative comments only. Use level 3 as a
disclosed editable suggestion if unspecified. Do not interrupt to demand a
score preference. Use the same criteria across versions and show changed
judgments with reasons. Keep assessments outside the manuscript.

## Match the sources to the task

- For a plan use the plan rows in [the worksheet](../assets/rubrics.json).
  For NSTC use the [form and discipline lookup](nstc.md) alongside them.
  Assess the proposed test, feasibility and value under adverse outcomes.
  Never deduct points for missing future results. Separate the investigator
  from the text. Mark record inapplicable for an advisor-only plan.
- For an empirical paper use the paper rows. [PLOS ONE publication criteria](https://journals.plos.org/plosone/s/criteria-for-publication)
  1–2 inform original research and duplication, 3–4 design, evidence, findings
  and warranted conclusions, 5–7 clarity, ethics and reporting. Do not demand
  novelty of impact or significant results. Check actual destination policy.
- [AERA empirical reporting standards](https://www.aera.net/Portals/38/docs/12ERv35n6_Standard4Report%20.pdf)
  §§1–8 link formulation, design, evidence, measurement, analysis, generalization,
  ethics and reporting. Test construct validity and inference for education.
  For software experiments use the relevant method at [ACM SIGSOFT](https://www2.sigsoft.org/EmpiricalStandards/).
  Check fair baselines, environment, repetitions and scope.
- For historical interpretation use [AHA professional standards](https://www.historians.org/resource/statement-on-standards-of-professional-conduct/)
  on sources and competing interpretations and [AERA humanities standards](https://www.aera.net/Portals/38/docs/481-486_09EDR09.pdf)
  where applicable. Test provenance, mediation, context and contrary readings.
  A warranted textual inference takes the place of a statistical estimate.

These are source-informed questions. The four levels and target are local
editorial aids, neither validated scales nor official weights. For a user's
own criteria keep their scale and wording in a separate equivalent table.

## Assess each applicable function

Offer the [editable Traditional Chinese workbook](../assets/review.zh-TW.xlsx)
when helpful. The first two sheets compare versions. The third is an optional
normalized calculation for the listed forms. Always retain original units
and verify the applicable edition in the review record.

| Level | Evidence anchor | Example for a conclusion |
|---|---|---|
| 1 | Essential argument missing or contradicted | Claims a causal effect from an association |
| 2 | Plausible but a material link remains open | Narrows the claim but omits the main rival |
| 3 | Clear, supported, limited to defensible scope | Gives size, population and a binding limitation |
| 4 | Withstands a specific challenge and explains residual risk | Shows what a competing reading changes and why the narrower answer survives |

In each row give a precise locator, the evidence and its effect on the judgment,
and a concrete edit or preservation instruction with a recheck. Explain missing
material or inapplicability without scoring it. Prioritize the most consequential
change. A reviewer must read the text and evidence. No word counts, automatic
quality inference, compensating totals or pass marks.

From the review skill directory run the following with paper or plan.

```bash
uv run --no-project python scripts/score_review.py paper MAIN.tex --target 3 > ratings-v1.json
uv run --no-project python scripts/score_review.py paper MAIN.tex ratings-v1.json
```

Fill location, evidence and advice on every row. Use rated with level 1–4 or
unassessed / not_applicable with null. An optional --target on the second call
changes only the comparison. Exit 2 means malformed or stale evidence. All
valid ratings exit 0. Present advice with the user's options to keep the draft,
revise selected parts or revisit scope. Record their actual decision separately.
Never block work, rerun automatically, or replace an author's decision because
of a low score. Disclose unsupported claims and outstanding review issues even
if accepted. A score cannot establish facts, permissions or independent review.
