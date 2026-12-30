# Statistical concepts, design and reporting

Apply STA-001 through STA-004 to a statistical question. Complete the relevant
steps using the subject application's measurement rules. Do not infer that an
interpretive claim needs a significance test.

## Decide what is being estimated

- Population, sampling frame and realized sample can differ. State who could
  have been observed, how selection happened and whose outcome is missing.
- The estimand is the target quantity. The estimator is the procedure. The
  observed estimate and its sampling uncertainty are different objects.
  Define the contrast in the original units before considering a test.
- Observations, independent sampling units and treatment assignment units
  can differ. Repeated measurements do not multiply independent assignments.
  Match uncertainty to the random process under study.
- A confidence interval describes a procedure under stated assumptions.
  Prediction intervals address new observations. A p-value concerns a test
  statistic under its null model. Explain where model assumptions enter.

## Choose by scale and design

| Quantity | Working path | Countercheck |
|---|---|---|
| Distribution or location | Show support, missing values, sample size, quantiles and dispersion. Select the mean, median or other summary from the target. | Inspect tails and influential cases. Changing the summary changes the estimand. |
| Proportion or rate | Give numerator and denominator or exposure time, eligibility window and unit of aggregation. | Check sparse cells, baseline risk and dependence. Keep percentage points distinct from relative percent. |
| Paired change or group difference | Define the sign, assignment, pairing, attrition and relevant variance assumptions. | Compare the paired or clustered contrast to the actual design. Test the difference directly. |
| Regression association | Specify link, reference groups, adjustment rationale, interactions and support. | Check functional form, leverage and dependencies. Explain conditional versus marginal interpretation. |
| Survey quantity | State strata, clusters, inclusion probabilities, calibration weights and target coverage. | Check influential weights, nonresponse and design-based variance. |
| Equivalence or practical adequacy | Justify a meaningful margin independently of observed results. Show the interval and decision rule. | A nonsignificant test against zero cannot establish equivalence. |

## Validate and communicate

Before analysis specify the primary comparison, uncertainty procedure and
multiple-testing family. For planning, derive precision or power from plausible
ranges and design effects. Track alternative assumptions. Do not use observed
power to rescue an ambiguous estimate. For resampling defend exchangeability
or the chosen block, cluster or paired unit. Distinguish unavoidable missing
data from coding errors. Trace how imputation, restriction or weighting
changes the population and uncertainty.

Show a sample-flow reconciliation and a result table for the same analysis
population. State uncertainty in substantive units. Explain whether meaningful
positive and negative effects are both compatible with the data. Mark analyses
added after inspecting results. Independent review should reproduce at least
one denominator or contrast and challenge a load-bearing design assumption.

## Reading paths

Start from the [NIST/SEMATECH e-Handbook of Statistical Methods](https://www.itl.nist.gov/div898/handbook/)
for exploratory analysis, measurement and model diagnostics. Check Wasserstein &
Lazar (2016), *The ASA Statement on p-Values*, DOI 10.1080/00031305.2016.1154108,
for interpretation. Confirm the relevant passage before citing it. For complex
samples retrieve the provider's variance procedures and codebook. For each
specialized estimator inspect its assumptions in primary methodological work.
