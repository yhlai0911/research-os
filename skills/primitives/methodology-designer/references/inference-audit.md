# Make the inference contestable

Use before inspecting outcomes, after estimation and whenever a reviewer
questions the design. For an existing study recover the true sequence
instead of backdating a protocol. Keep the substantive answer independent
of significance or sign. Do not turn a request for association into a
claim about intervention or prediction.

## Before access to outcomes

- In one sentence name the target population, observation, comparison,
  exposure increment, outcome unit and horizon. State the mathematical
  target and which decisions it could inform. If already fixed, honor it.
- Draw a short chronology. Mark variables observed after the exposure,
  proxies for the outcome, possible common causes, selection and cycles.
  Justify adjustment sets by timing and assumptions. A second specification
  with a different target is an alternative question. Label it accordingly.
- Write the strongest rival mechanism. Name its observable implication,
  the analysis that could distinguish it and the conclusion that would
  survive if the evidence went against the preferred account. If no test
  is possible, preserve that ambiguity.
- Predeclare exclusions, missingness and retention rules, the comparison
  group, multiplicity, stop criteria, and the circumstances that would
  require narrowing the claim. Separate additional exploration in the log.
  For a plan, distinguish precision, power against the null and the practical
  decision boundary. Align negative, ambiguous and positive decisions.
- Record the file identities, time of actual freeze, scope of prior exposure
  to outcomes and design changes. Keep the record with the active brief.

## After execution

1. Reconcile starting, eligible and modeled observations by outcome. Explain
   duplicated units, withdrawn records, structural zeros, absent measurements
   and whether incomparable scales are pooled. Show where the data actually
   support the comparison. Report support by relevant subgroup, especially
   in thin tails. Do not delete unexpected values to improve the result.
2. Test a failure mode that would change the interpretation. Examples include
   leverage or leave-unit-out checks, category composition, dependence within
   locations, plausible missing values, alternate editions or contradictory
   witnesses. Select from the study's real threats. Where feasible vary one
   assumption at a time, state what changed, and preserve adverse results.
3. Say what generates the reported uncertainty. A census of the archive has
   no sampling uncertainty about its recorded mean. Any model or resampling
   interval needs a target beyond that description. Address dependence,
   sampling and few clusters explicitly. Robust standard errors alone cannot
   fix selection or establish external validity.
4. Validate the central number by a second computation from the inputs, e.g.
   compare an estimator to its defining moment identity. A rerun of the same
   script checks repeatability only. Compare paired estimates on the same
   resamples or account for covariance. A change in significance is not a
   test of a difference. Reconcile rounding, units and signs with all displays.
5. Write one answer that survives the strongest challenge, one tempting claim
   the design cannot support, and the next observation that could distinguish
   them. Revise the abstract, findings, discussion and conclusion together.

For a numerical study, use the optional [audit form](../assets/contrast.json)
to connect the design and its independent recomputation. Run
`uv run --no-project python scripts/check_contrast.py FORM DESIGN DATA`.
The file hashes bind inputs, not their chronology. Record the actual source
and method for each calculation. Exit 2 means invalid inputs, 3 indicates
a reconciliation issue. The check cannot verify independence, assumptions,
or scholarship and does not assign an editorial verdict. Use the same
reasoning in prose where the research does not estimate a numeric contrast.
