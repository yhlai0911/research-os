# Conditional duration research

Use ACD-001 through ACD-006 for a requested duration model or a claim driven
by event waiting times. Verify the meaning of an acronym in its field. A model
name and an outlet do not specify events, instrument, horizon, clock or sample.
Keep the original request visible when evaluating any change.

## ACD-001 · Survey the model before the application

1. Search the expanded model name, its native-language equivalents and the
   acronym separately. Separate a named variant from a generic repetition of
   the word "conditional". Do not assume a particular model based on a keyword.
2. Locate primary definitions through publisher or author copies. One starting
   point for ACD is Engle & Russell (1998), DOI 10.2307/2999632. Follow
   backward and forward references to the closest extension, a competing
   mechanism, contrary results and work in the specified market or venue.
   Search RePEc/EconPapers, SSRN, author repositories, local journal archives
   and dissertation indexes where accessible. Reconcile working and published
   versions explicitly. An abstract supports a lead, never an unseen equation.
3. For each relevant family map version, page/equation, duration unit, support,
   conditioning set, recursion, innovation or observation law, estimator,
   assumptions, diagnostic, main evidence, rival and what the new design tests.
   For example, changing the innovation law, modeling a log conditional mean,
   adding covariates, and using a latent state are different changes. Select by
   implications for the question. Do not require an arbitrary menu of variants.
4. Have the independent reader compare each option to the original, including
   any loss of meaning. Describe missing data and lawful alternatives separately
   from scholarly value. Put any substantive substitution to the researcher.
   A simulated learner cannot manufacture a preference to clear a gate.

### Primary reading routes

For the multiplicative innovation assumption check Cavaliere et al.,
[working paper v3, equation 1.2](https://arxiv.org/abs/2208.02098v3).
For a discrete duration extension with a different distribution check
Bień-Barkowska (2020), DOI 10.12693/APhysPolA.138.48, pp. 51–52.
For the linear negative-binomial INGARCH parameterization compare
Andrews & Balakrishna, [working paper v1](https://arxiv.org/abs/2501.10655v1),
equations 2.10 and 2.15, with n = 1 / kappa. These are distinct model
families. Fit none by default. Read the version actually used in the study.

## ACD-002 · Verify the observation process

Check the provider's data dictionary, exchange rulebook or primary register
for timestamp precision, event identification, corrections, accessibility,
coverage and permitted use. Audit duplicate timestamps, ordering ties, auctions,
overnight gaps, closures, contract changes and time-zone conventions as applicable.
Preserve an audit trail from raw events to ordered durations. Is a zero a valid
count, simultaneous trades, aggregation or rounding? Declare time rescaling,
seasonality adjustment, first observations and censoring. Fit transformations
using only allowed information. A calendar of aggregate observations cannot
reconstruct individual event timestamps. A different clock, proxy event or
forecast target needs an explicit decision and its own reference model.

## ACD-003 · Identify the actual model

For the classical multiplicative ACD(1,1) define positive intervals D, conditional
mean psi, unit-mean independent innovations e and the available history:

```text
D_i = psi_i e_i
psi_i = w + a D_(i-1) + b psi_(i-1)
```

Distinguish a distributional likelihood from a quasi-likelihood. Explain
the innovation normalization and restrictions. With w > 0 and a,b >= 0,
finite stationary mean needs a+b < 1. For a positive slope a, a finite
second moment also needs (a+b)^2 + a^2 Var(e) < 1. Unit-mean exponential
innovations give Var(e)=1. Derive conditions afresh for extensions.

For integer intervals, state the probability law and shift explicitly.
A linear negative-binomial INGARCH on X = D - 1 with conditional mean m,
Var(X | past) = m + kappa m^2 and m_next = w + a X + b m has an ACD-shaped
mean recursion for D with intercept 1+w-a-b. The scaled error's support
depends on the history. Sharing the recursion does not establish classical
iid innovations. With a > 0, finite stationary variance requires
(a+b)^2 + kappa a^2 < 1. This follows from total variance. A failed condition
limits long-run interpretation without invalidating every bounded score.
Check model-specific stationarity, time-varying parameters and the moments
needed for inference separately. Do not infer market variance from a fitted
fixed-parameter extrapolation.

## ACD-004 · Estimate and expose uncertainty

Report the likelihood or estimating equations with initialization, censoring
and any truncated contribution. Show effective counts and sample losses.
Expose a parameter table with units, uncertainty method, admissible region,
persistence if meaningful, likelihood and failures. Include all coefficients
and the actual parameterization. For rolling estimates retain the full
paths. A range across overlapping windows cannot substitute for an interval
estimate. Check optimizer gradients, start sensitivity, boundary solutions,
identification and robustness to the clock. When usual asymptotics are
questionable, justify alternatives and leave unsupported uncertainty open.

For **only** the two linear families above a reviewer can run the local
[moment and recursion check](../scripts/duration_audit.py) after inspecting
its code. From the installed application directory run:

```bash
uv run --no-project python scripts/duration_audit.py INPUT.json
```

Copy the [synthetic input](../assets/duration-input.json) outside the skill,
replace every row with verified estimates and link each locator to its source.
Use one row per fitted window. For "multiplicative" supply innovation_variance,
and for "shifted-nb" supply kappa with omega on X. Optional state and duration
give the previous conditional mean and observed interval, both on D. The tool
prints arithmetic and stability flags to stdout. It cannot validate the
model family, data, identification, likelihood fit or applicability. A tier
with a failed moment condition needs substantive review. Never interpret
a successful process exit as an academic verdict.

## ACD-005 · Probe the distribution

- For multiplicative models inspect standardized innovations, dependence and
  remaining diurnal patterns. For a correctly specified continuous distribution
  check the fitted probability integral transform. For discrete durations use
  a randomized transform between adjacent CDF limits, record seeds and assess
  randomization sensitivity. Handle censored observations explicitly.
- Inspect remaining serial dependence at prespecified lags, conditional fit
  by clock regime, tails and plausible rival distributions. Distinguish
  estimation effects on diagnostic reference laws. Explain how failed checks
  constrain interpretation. For forecast claims evaluate the targeted quantity
  on held-out observations with comparable histories and dependence-aware
  uncertainty. For full duration claims assess the actual waiting-time law.

## ACD-006 · Check the model's contribution independently

A fresh reader selects an event sequence, reconstructs its clock, checks
an update and an objective contribution, then traces the resulting model
output to the central table and conclusion. For incremental prediction
compare matched baseline and augmented forecasts using the estimated
duration state available at the decision time. A raw lag, a smoothed count
and a fitted state carry different information. Distinguish a descriptive
frequency from model evidence. A negative result can be informative.
Return a missing core comparison, unsupported clock or incorrect model
identity to design. Preserve unresolved limitations and original decisions.
