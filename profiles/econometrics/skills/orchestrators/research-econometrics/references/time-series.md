# Time series and dynamic models

Use TS-001 through TS-004 with the econometric model checks. The task determines
whether time orders a description, a forecasting exercise or a structural claim.
Identify which decisions would change under the rival explanation.

## Read and choose

- Trace the closest model and an alternative to primary equations, the
  estimator implementation and its defaults. Record any change in sampling,
  seasonality, horizon or variable definition that would alter the result.
- A stationary conditional mean, evolving conditional variance, multivariate
  prediction, long-run relation and structural shock are distinct targets.
  Justify the model for that target before selecting by fit.
- Useful background includes Hyndman & Athanasopoulos, *Forecasting: Principles
  and Practice*, 3rd ed., ch. 5 on [accuracy](https://otexts.com/fpp3/accuracy.html)
  and [time-series validation](https://otexts.com/fpp3/tscv.html), and ch. 9 on
  [stationarity](https://otexts.com/fpp3/stationarity.html). Match the chapter
  to the actual problem. Verify the primary paper for any model extension.

## Check the clock

Map source timezone, frequency, first release, revision policy, seasonal
adjustment and calendar. Distinguish unavailable observations, closures and
actual zeros. Build lags before outcome-based filtering. Trace the first
eligible prediction to raw timestamps. State when labels become observable.
An overlapping multi-period target induces dependence even with independent
one-period shocks. Resolve clock mismatch before testing predictability.

## Identify the necessary assumptions

| Claim | Inspect | Failure challenge |
|---|---|---|
| Dynamic mean or seasonal model | Plot levels, increments and season profiles. Specify trend, lag search, innovations and initialization. | Compare seasonal or break-aware alternatives. Check roots and residual autocorrelation at justified lags. |
| Integration or equilibrium relation | Explain deterministic terms, null hypothesis, power, cointegrating rank and long-run restrictions. | Reassess break dates and near-unit behavior. Differencing may discard equilibrium information. |
| Lagged predictive content | Match histories, controls and lags. Test the relevant source-lag block jointly under the correct integration assumptions. | Check asynchronous measurement and common shocks. Granger predictability alone cannot establish a structural effect. |
| Conditional volatility | Distinguish innovations from measurement noise. State support, variance recursion, positivity, moments and innovation law. | Inspect standardized residuals, squared residual dependence, tail behavior and response to atypical periods. |
| Structural shock | Specify timing, exclusions, instrument or other identifying restrictions. Report horizon units and response uncertainty. | Reorder or relax plausible identifying assumptions. Explain observationally equivalent shocks. |

Justify the covariance estimator or resampling design for the actual statistic.
A lag correction alone cannot repair a nonstationary regression. For a regime
comparison test the direct contrast using a common definition and account for
break selection. Do not infer change from separate significance labels.

## Report and independently test

Use the forecast worksheet only for forecast claims. Fit feature transforms,
model and hyperparameters inside each admissible window. Freeze forecast
origins, start of evaluation, horizon, loss, benchmark and treatment of failed
fits. Keep comparable dates and matched labels. Explain nested-model and
overlap issues before choosing any forecast test. Present diagnostic
failures and a contrasting subperiod. Assign a reader to replay an origin or
verify a dynamic restriction from the actual output and code.
