# Literature before commitment

Use for every new direction without a settled question, including a new degree study, a proposal or a materially changed question. A supplied question starts with an audit of its assumptions and closest work. Never force existing drafts or bounded help through an invented vote. Preserve a user's explicit decision to explore a weaker option, record the warning and keep that path provisional. Do not issue a reviewed recommendation for it. No numerical cutoff confers acceptance.

## Before suggesting anything

Confirm deliverable, actual user level, interest and constraints. If the learner has only a direction, stop narrowing. Do not suggest a favorite indicator or require technical preferences. Use an authorized journal with dispatch.py intake "master confirmed direction and source" (course, master, doctoral, journal, proposal or other). Pin the real project and reviewer roles. For a read-only conversation carry the same evidence in context and disclose the lack of durable checks.

For a full commission include --deliverable paper, plan or proposal on intake.
After start, reuse the original request by giving only the level. Record each
required method literally with --method. Apply the
[model survey](../../literature-landscape/references/model-survey.md) at both
literature stages. Include model_checks on every access route. Preserve
method identity even when the best data are inaccessible. If no compatible
route remains, reopen evidence gathering before offering options.
Use [field selection](field-fit.md) and follow [guided delivery](guided-delivery.md).
For master, doctoral, journal and proposal commissions apply [claim scope](claim-scope.md)
from comparison through defense. Record the rival, discriminating evidence
and decision rule before seeing results.

Run status after a restart, a review, a scope change and each handoff. Use
frontier for the current action. Inspect the installed instructions and
actual artifacts before accepting finish. Attach one versioned *.admission.json
alongside the actual artifacts. A fresh intake preserves history and starts
an empty decision chain. If a choice changes, start a new intake and retire
affected receipts before further execution.

## Preserve fixed scope

At lifecycle 3 intake keep the user's exact words in the confirmed direction.
Mark only explicit requirements, such as a topic, population, method, outlet
or level, with one `--require` per excerpt. Keep a preference, example or
analyst assumption open. Omit the flag when nothing is fixed.

```bash
uv run --no-project python "$ASSISTANT/scripts/dispatch.py" --root "$ROOT" --journal "$DB" \
  --actor guide intake "journal teacher turnover using panel data" --deliverable paper \
  --require "teacher turnover" --require "panel data"
```

When excerpts exist, include a requirements array on **every** options row
and independently on every screen reviews row, including rejected designs.
For each excerpt give one requirement, status and reason. This example
documents a missing data check in a proposed study.

```json
{"requirements":[
  {"requirement":"teacher turnover","status":"addressed","reason":"Outcome records exits from teaching, excluding transfers between schools."},
  {"requirement":"panel data","status":"uncertain","reason":"The register has yearly totals. Stable teacher IDs remain unverified."}
]}
```

Use addressed for a supported fit, uncertain for an unresolved dependency,
and incompatible for a concrete conflict. Explain how the actual design,
measurement, method and sources meet or miss the requirement. The independent
reader checks the original request and artifacts afresh. Inspect substance
even when a title repeats every word in the request.

Only offer IDs assessed as addressed on all excerpts by both roles and
supported by the ordinary review. Compute single_survivor after filtering.
Discuss exclusions separately and keep those IDs out of the choice prompt.
If no option survives, return to the relevant research stage with reasons.
Keep the fixed scope and seek another defensible design or evidence source.
Report any remaining infeasibility. Reopen scope as a separate intake only
on the researcher's explicit request, carrying all still-active requirements.

## Evidence and ownership

Every receipt has stage and level. After selection also carry choice. Values are substantive strings except the named lists of objects. The receipt is a compact index to inspectable work, never a replacement for reading.

1. landscape — literature-landscape. searches[] with source, query, date, result. works[] with family, url, access (full or abstract), locator, method, finding, limitation. Add synthesis, disagreement, limits, stopping. Search independent channels in relevant languages, local theses, newest work, seminal work, counterexamples and backward/forward links. Inspect the nearest local and international answers. Record inaccessible/negative routes. Link SSRN, EconPapers, NBER and repository versions to one family. Separate metadata from readings and pin pages to the edition read. Stop on documented diminishing returns or declare a bounded scan. Two sources and two families are structural minima, never proof of coverage.
2. gaps — gap-audit. gaps[] with id, closest (family), known, unknown, stakes, killer. Attempt to kill each gap with the closest substitute. A new country/date, a null search or an unavailable article alone carries no contribution.
3. access — data-feasibility. routes[] with id, source, probe, coverage, rights, bias, fallback. Inspect real records or texts. Check population, clock, revisions, missingness and power before promising a question.
4. options — design-research-three-ways in direction mode. options[] with id, title, question, target, gap, route, theory, method, rival, risk, cost, explanation. Link real gap and route IDs. Add contrast. Vary the phenomenon or inferential target. Frequency, threshold and estimator swaps belong inside one candidate. Preserve rejected paths. Never invent an alternative to fill a quota.
5. screen — research-review in a separate context. Inspect original sources, differences and feasibility before presenting any menu. Return cosmetic variants even if their strings differ. Use the review contract below. Explain the recommendation, costs, alternatives and uncertainty in plain language. Show only supported choices as viable. Offer defer, reframe or reject all. With one survivor explain why. End with one question and wait.
6. choice — use ask and reply. Use select A --task REPLY_SEQ for an explicit selection such as A or 我選 A followed by a reason. Preserve the actual reply. If an unconditional choice includes a question about meaning, first explain the concept, its limits and an example. At explain use select A --task REPLY_SEQ --answer "actual explanation delivered" to retain the original choice. If there is doubt, a condition, a withdrawal or a new reply, ask for clarification. Never infer a vote from silence. On rejection record reasons and reopen intake. Do not ask a novice to pick an estimator.
7. question — research-1-grill. Record question, limits, decision in the learner's terms. Test their interpretation without coaching the answer.
8. focused — literature-landscape. Same schema as landscape plus delta. Follow up contrary evidence, measurement and identification for this question. If already answered, reopen the gap.
9. comparison — methodology-designer. methods[] with name, target, assumptions, diagnostics, rival, failure. Add selected (exact name), reason, baseline, sensitivity. Use at least two defensible alternatives. Decide by the question and evidence. For interpretive work compare readings, warrants and disconfirming texts.
10. brief — research-2-brief. Record question, contribution, design (selected name), limits alongside the canonical brief. Keep it provisional.
11. challenge — research-3-falsify. Record counterevidence, stopping, repair before examining outcomes.
12. defense — research-review. Independently inspect design, literature, rival explanations, evidence, analysis plan and the falsifiers. Ready only releases the next existing workflow, including its original permissions and checks.

## Challenge the shared measurement

Before searching, write the learner's words without adding a specific proxy. Search at least two distinct accounts of the phenomenon, including one outside the first measurement family. Compare their strongest direct studies. A search entirely about an assumed indicator is incomplete. Reopen landscape when an overlooked approach could change which questions are viable. For finance distinguish relative performance, predictive links, common exposures and economic value. Do not prescribe an estimator from its reputation.

At screen the independent reviewer must classify the **actual** primary test of every candidate, including rejects. For master, doctoral, journal and proposal recommendations record these fields. Use [contrast.py](../scripts/contrast.py) with options, landscape and screen JSON paths to check the same rules separately.

- Each reviews row adds lens (description, measurement, association, prediction, mechanism, identification, decision, interpretation, theory, design, replication), basis (membership, order, magnitude, timing, relationship, event, text, artifact, experiment, simulation, argument, other), anchor (survey family), locator (passage supporting that approach or documenting its limits).
- At top level add alternative_search (what outside the initial lens was read), lost_information (information discarded by shared transformations), contrast_test (a concrete case separating competing explanations). Identify a genuine direct comparison with a different operationalization. A rank threshold, its tail, persistence, overlaps and co-membership are all membership when the rest of the observations are discarded. Changing group labels or adding an auxiliary regression does not change the primary test.
- Compare the actual offers after filtering, not a diverse list padded with known rejects. If one survives, explain why in single_survivor and offer to reopen. If only variations of a ranking or membership proxy were investigated, return earlier. For a user-fixed narrow task honor that scope outside broad topic generation. Codes cannot detect misclassification. Verify the designs against the original sources, data and equations. For a revision return the earlier stage and reason without inventing missing fields.

## Protocol 2

New intake records carry protocol 2. Keep older journals on their recorded chain. To rerun under this protocol use a fresh intake, preserve originals and recheck sources. Every finish here needs both the receipt and actual work. For master, doctoral, journal and proposal add these fields to the rows above.

- access.routes[] — verification (verified, partial or blocked), selection (who or what drops out), unchecked (residual exposure). For partial add stress_test, including a change capable of reversing the conclusion. Keep blocked routes visible but off the menu.
- options.options[] — basis and lens using the screen vocabulary, observable (raw quantity or material), discarded (information lost). A menu consisting entirely of membership/order transformations or one basis and lens returns to landscape. Investigate a distinct inferential question. Never relabel a proxy to pass. If the user fixed a narrow measure, audit the supplied question directly outside this menu.
- screen and defense — for a recommendation each offered reviews[] row names evidence, retest and the appropriate level field. Use replication for master, originality for doctoral, venue for journal and feasibility for proposal. Include evidence_limit for partial access. The reviewer classifies the observable independently and checks against the proposal before recommending. Return disputed classifications for repair. Even a rejected alternative needs a surveyed anchor and locator to count toward diversity for a lone offer.
- focused — include the closest family from the selected gap, name the strongest counter_family from works, state counterevidence and set gap_status to survives, uncertain or answered. An answered question reopens gaps and clears the menu and selection. Record new evidence in the updated survey if the closest family changed.
- comparison.methods[] — family from focused works, locator and adaptation separating published procedure from proposed change. For abstract access add abstract_limit and independently verify any implementation assumptions. Compare distinct targets, assumptions, diagnostics or failure conditions.
- defense — on recommendation copy the exact brief design into design and give scope_limit. For an uncertain gap add provisional_scope. Report remaining uncertainty to the learner.

## Review contract

Provide reviews[] with id, contribution, level_fit, inference, alternative, weakness, disposition (offer or return) for every option at screen or just the chosen one at defense. Include verdict (recommend with recommendation equal to one offered ID, or revise with return_to equal to an earlier task stage) and reason. On revision recheck affected descendants. Require evidence and a concrete repair test in every assessment.

- Course: defensible description, correct handling and honest limits.
- Master: explain the nearest answer, why a rival could overturn a meaningful inference, what evidence discriminates, what the baseline misses, uncertainty, sensitivity and a feasible independent replication. A correct descriptive computation alone cannot establish these. A descriptive thesis can qualify through a consequential measurement or theory contribution.
- Doctoral: additionally challenge originality, generalizability and the new theoretical, methodological or empirical knowledge against strongest substitutes.
- Journal: inspect actual venue and readership, relevant accepted work and scope of advance.
- Proposal: apply the relevant call and disciplinary criteria, feasibility, milestones and contingency. Separate planned evidence from completed results.

At manuscript review reopen this same contribution test using actual results including null findings. Inspect each chapter and the original empirical/interpretive evidence. Neither an earlier recommendation, a structurally valid file, a long manuscript nor the use of a difficult method establishes quality. Record whether independence was real, simulated or unavailable.
