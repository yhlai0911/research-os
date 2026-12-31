# Econometric model review writing and review

Which population quantity or historical projection is being estimated?

## Before drafting

Start with the economic object and the information set. Derive each estimating equation, timing, dimensions, identifying restrictions and nested alternative. Distinguish definitions from testable restrictions and specify what breaks them.

## Suggested progression

Object → data-generating assumptions → derivation → estimation and inference → rival specifications → interpretation conditional on tests.

## Return test

For two estimates do not infer a difference from unlike significance
labels. Confirm the estimands, scale, orientation and comparison first.
Use `python scripts/contrast.py` from this pack with JSON on stdin.
Example (synthetic paired estimates):

```json
{"first":2,"second":2,"se_first":0.5,"se_second":2,"compatible":true,
 "covariance":0.25,"covariance_basis":"synthetic joint model"}
```

The difference is zero despite different precision. Omit covariance when
unknown. Never assume independence for overlapping windows. For dependent
data estimate a joint covariance with a defensible dependence model or
refit both estimates in the same resamples, preserving the sampling unit.
Report the contrast's uncertainty under the chosen reference distribution.
The calculator does not choose that distribution or establish causality.
See Gelman and Stern (2006), https://doi.org/10.1198/000313006X152649.

Independently reconstruct the design matrix and time indices at boundary
orders, including zero lagged differences when applicable. For cointegration
residualize changes and lagged levels under the same deterministic terms
and sample, recompute canonical correlations and trace statistics, and
compare rank decisions. Document software version and resolve discrepancies.
For system contrasts preserve cross-equation covariance, inspect leverage,
compare residual corrections and vary lag order separately from deletion
windows. Reopen conclusions sensitive to a single observation or convention.

Reproduce one parameter contrast from raw inputs. Report covariance across equations, lag and deterministic-term sensitivity, dependence, leverage and residual diagnostics. If inference fails, distinguish descriptive fit from structural or predictive conclusions.

## Calibration case

Separate coefficient intervals cannot establish a difference. Estimate the paired contrast with covariance on the same rows, then test a rival specification and restate the abstract.

## Deliverable

For every section record the question, exact locator, inference, closest rival, failed check, revised passage and remaining limitation. Reopen dependent claims after changes. Mark unsupported scope unresolved. Report contrary evidence even if the main finding survives.

Reference for further reading: https://doi.org/10.1257/jep.24.2.3
Use only for its actual scope. This guide is a local editorial design.
