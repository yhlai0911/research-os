# From a requested method to a defensible design

Use on the initial and focused landscape passes whenever a named method is
locked. Revisit on new evidence, model substitution or changed data access.
A request to look up a citation can stay a lookup.

## Read before proposing an application

1. Copy the locked wording. Distinguish the learner's words from operational
   permission, genre, venue and your own suggestions. Treat an abbreviation
   as unresolved until the evidence supports a reading. Explain competing
   meanings and their observable implications. Never have a simulated learner
   volunteer a setting, population, outcome or preferred answer.
2. Reconstruct the reference definition, full assumptions, support, unit,
   mechanism and estimating equation or operative rule. Search the original
   term, alternative spellings, extensions, contrary interpretations and
   empirical usage. Use local and international sources. Look for corrections
   and citations in both directions. Follow [the edition trail](editions.md).
3. Contrast the defining specification with its closest material extension
   and a credible rival. Identify which restrictions change, which predictions
   coincide, and an observable test that would separate them. A shared symbol,
   recurrence or score cannot establish equivalence of two full models.
   Record what would make the proposed explanation fail. For a nonnumeric
   method, record its reproducible procedure, applicable cases and negative
   evidence in the analogous fields.
4. Reconstruct a real application from the paper's methods and results.
   Separate sample, measurement and estimation from conclusions about
   transfer. Compare prior work in the requested context. If none is located,
   identify that gap with the search boundary and explain limits of the
   closest precedent. Explain how both positive and negative findings could
   matter. Avoid choosing a subject merely because its data are convenient.
5. Explain the genuine choices and tradeoffs to the learner in plain language.
   Keep the question open until an informed choice is recorded. Check the
   intended mechanism, evidence and applicability independently before
   offering any option. Reopen a choice if the user would be answering
   a different question.

## Reuse inspected editions

Under the resolved maps directory save a new versioned
`*-model-survey.json` using [the template](../assets/model-survey.json).
Keep the exact initial `intent` across revisions. Copy every method label
from the locked request into one `models` entry. Reuse stable variant IDs
within each method. Include one `reference`, one or more `extension`
specifications, and at least one `rival`. The last is a comparison only.
Use each variant's `distinction` to name the affected claim.

If no credible extension is found after an actual extension search, omit
only that variant. Add the following `extension_limit` object to that
model, copying the relevant search rows exactly from the admission log.
Supply `--survey` to verify the log. The limitation stays open. This
cannot waive the reference, rival or empirical precedent.

```json
{
  "extension_limit": {
    "reason": "<what remained unavailable after screening>",
    "consequence": "<what cannot be claimed or compared>",
    "searches": [
      {"source": "<channel>", "date": "<date>", "query": "<actual extension query>", "result": "<observed result>"}
    ]
  }
}
```

The `register` and `claims` fields are project-relative paths to the
actual [edition register](../assets/editions.csv) and
[reading inventory](../assets/edition-claims.json) in survey mode.
The inventory's own `extract.file`, if used, stays relative to that
inventory and private. A reading can instead use a verifiable printed
locator with field notes when the source may not be copied. Supply
publication identifiers and the inspected revision. Keep search logs
and claim notes in the registered project. Do not import code from it.

- `original` names the claim ID in `needs` for the founding work.
  If the original passage cannot be confirmed, preserve the gap and
  real alternate searches in `alternatives`. A lawful accessible version
  can support its own result. Label any remaining difference under
  `original_limit`. A separate exposition can support a reference
  definition but cannot be attributed to an unread original.
- Each `claim` points to a retained body passage or table in the inventory.
  Include its exact family and edition URL as a full-access work in the
  corresponding admission receipt. Use distinct IDs for distinct
  propositions even in the same text. Separate defining, comparative and
  empirical claims. Record actual locators, limitations and challenges.
- If these materials are unavailable, preserve the partial map, state
  which propositions are unsupported and pursue independent work. Never
  invent a variant, precedent, source or claim to obtain a receipt.
- On the focused pass revisit the chosen variant and closest rival.
  Carry the chosen variant's exact ID, role, name, construct, unit,
  support, equation and assumptions. If the science requires a change,
  disclose the difference and reopen the decision. A reused name does
  not preserve a mathematical or substantive definition.
  Preserve the initial scope and any unverified source in the history.
  Communicate material changes before the design is locked.

## Match theory to access

Copy [model checks](../../data-feasibility/assets/model-route.json) into
each access receipt's route. Try a reference route for each method. Keep
a blocked route in the record along with the next lawful source, a concrete
request for existing user data or the minimum alternative observation needed.
Keep actual source probes, rights, accessible precision and definitions in
the normal access evidence.

For an independently verified source use `fidelity=same` only if the
evidence measures the surveyed variant's construct and unit. Repeat the
exact surveyed labels in that case and document the mapping to actual
fields in `reason`. For `changed` or `unknown`, describe the discrepancy
and set that route's `verification` to `blocked`. A partial route still
needs matching construct and unit, plus the usual test for incomplete
coverage. A comparison-only rival cannot replace a requested method.
Include all requested methods once in each usable route. If different
sources are needed, describe their joint route and alignment. A route
for an extension needs its own probe and must be identified to the
learner as an extension. No automatic fallback is authorized.

For example, a study of individual retention might find only annual
cohort counts. The individual-level route remains blocked. A separate
group-level specification requires a distinct survey entry, comparison
of inference limits and explicit choice. A second lawful source of the
same individual trajectories may instead repair the original route.
If all routes fail, the compatibility map is empty. Ask about supplying
evidence or changing scope before doing dependent work.

## Local verification

From the installed literature-landscape skill, replace the example paths
and method with actual project values. Omit `--access` before data
preflight. Repeat `--method` for every required method.

```sh
uv run --no-project python scripts/model_survey.py \
  .research/maps/v1-model-survey.json --root "$PROJECT" \
  --intent "$ORIGINAL" --method "$METHOD" \
  --survey .research/maps/v1.admission.json \
  --access .research/reviews/access-v1.admission.json
```

Attach the survey to the corresponding survey finish. The dispatcher
uses hashes of the actual survey, edition register, claims and optional
private extracts. The receipt reports unresolved work and route
compatibility. It grants no authority to change scope and certifies
neither source identity, coverage nor scholarly validity. Reconcile it
with the human-readable map, application-specific checks and independent
reading before presenting a recommendation.
