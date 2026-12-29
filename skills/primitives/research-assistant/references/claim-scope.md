# Defend a scoped claim before analysis

Use with [admission](admission.md) on a new guided paper, plan or proposal
at master, doctoral, journal or proposal level. The AI prepares this record
from the reviewed choice and focused reading. Explain to a beginner which
observation would change the conclusion. Ask only for consequential unknowns.
A validated record checks consistency. Scientific judgment stays with the
independent reviewer and the learner retains the decision.

## Compare methods

In `comparison` add a `claim` object with these text fields.

- `lens` copies the chosen offer's independent screen classification. If it
  no longer fits, reopen the options and screen before using a stronger claim.
- `unit` identifies a single observation or case. `population` bounds the
  population, corpus, eligible dates or situations to which the claim applies.
- `limit` states the stronger claim the design cannot support.
  `uncertainty` specifies how to gauge sampling, measurement, model or
  interpretive uncertainty under the relevant dependence and selection.
- `strongest_rival` names the strongest other method in `methods[]` exactly.
  Its own `rival` field explains the competing account. Compare on common
  evidence and justify any unavoidable asymmetry.
- `distinguishing_test` specifies a case or pattern separating their
  predictions. `decision_rule` states when to retain, narrow or abandon the
  claim, including an inconclusive outcome. Fix it before examining results.

Add the applicable pair inside `claim`. Give separate, concrete answers.

| Lens | Required fields | What to examine |
|---|---|---|
| description | `measurement_value`, `information_loss` | Consequential insight beyond a summary, evidence the summary discards |
| measurement | `validity`, `reliability` | Construct correspondence, stability across measurements |
| association | `dependence`, `alternative_explanation` | Shared sources of variation, what else explains the pattern |
| prediction | `time_order`, `out_of_sample` | Information available at each origin, untouched evaluation or explicit limits on forecast claims |
| mechanism | `process_trace`, `competing_pathway` | Observable intermediate steps, alternative channel |
| identification | `counterfactual`, `confounding` | Untreated comparison, threats to identification and tests |
| decision | `loss_function`, `constraints` | Consequences of error, feasible actions |
| interpretation | `context`, `negative_case` | Historical or textual warrant, disconfirming material |
| theory | `premises`, `counterexample` | Necessary assumptions, case where the account fails |
| design | `requirements`, `failure_case` | Performance objective, conditions that invalidate it |
| replication | `reference_result`, `tolerance` | Published benchmark and locator, justified agreement criterion |

For sector rotation, persistence of the leaders can mask reversals below
the cutoff. Compare what competing measures reveal about the same periods.
A predictive question might justify conditional Granger tests. Establish
timing, common exposures, lag choice, dependence and multiplicity first.
Test the change in predictive links directly. Out-of-time forecast value
requires a chronological evaluation against a baseline. Neither a date split
nor a predictive link identifies the causal effect of AI.

## Carry the claim through review

- `brief` carries the exact `claim` object. A change reopens comparison.
- `challenge` carries the exact `decision_rule` at top level. Try to overturn
  the preferred result with the strongest rival. Document what failure
  implies for the existing stopping and repair instructions.
- A recommended `defense` carries the same top-level `decision_rule`.
  Include the reviewed `lens` in the single review row. Add top-level
  `rival_assessment` explaining whether the rival and test genuinely
  discriminate, including any remaining ambiguity. Judge contribution,
  feasibility and level separately. For `revise`, record the review, reason
  and earlier stage to repair without endorsing a flawed rule.
