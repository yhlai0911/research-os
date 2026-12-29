# Daily market data

Use only for daily open, high, low and close (OHLC) quotes. For close-only
series use [scalar checks](../scripts/audit_series.py) and name the unavailable
tests. Do not ask for market files for unrelated evidence.

## Scope and run

Work locally within existing rights. Freeze originals, hashes, query, vintage,
time zone, currency, units, settlement convention, adjustment method, release
clock, mapping code and permitted uses in the [source register](../assets/source-register.md).
Keep restricted quotes, paths, receipts and discrepancy values private.
Never put credentials in commands. Use synthetic cases only to test the tool.

Run the [audit](../scripts/audit_market.py) from the installed data-feasibility
directory on normalized UTF-8 CSVs. Start with the positional file alone.
Include each available check and record the reason and consequence for each omission.

```sh
uv run python scripts/audit_market.py quotes.csv --calendar sessions.csv \
  --change spread --tolerance 0.01 --reference witness.csv \
  --origins upstream_A upstream_B --lineage provenance.md --sample dependencies.csv
```

- `quotes.csv` has `date,series,basis,open,high,low,close` and all remaining
  payload fields. Use ISO trading dates, stable identifiers and decimal points.
  Split raw, adjusted and total-return series into separate runs. Never mix
  adjusted closes with raw OHL. Resolve rebasing, actions and chain links
  against provider definitions. Account for blank and malformed records in
  the input flow, retaining failures and reconciling every excluded key.
- `sessions.csv` enumerates expected `date,series` keys from an external
  session calendar and point-in-time membership, including holidays, halts,
  listings and exits as appropriate. Without it the observed union can miss
  a day absent for every series and can flag legitimate membership changes.
- Use `--change` only for signed close minus prior session close in the
  same points. Document sign encoding, rounding and the first predecessor.
  Exchange reference resets, percentages and bid-ask spreads require their
  own formulas. The absolute tolerance defaults to zero. Justify it from
  tick size or rounding before seeing results. It applies to change and
  witness comparisons only. Run separately if scales differ.

## Diagnose before repairing

Screen **every** eligible date and series before sampling weeks or events.
Report expected, observed, missing and extra keys. Inspect duplicate keys
separately for identical copies and conflicting values. They have no chosen
winner. Check price bounds on each unambiguous row. Check changes only
on available adjacent session endpoints. Track both sides of a mismatch.
Inspect repeated OHLC vectors across nonadjacent as well as adjacent dates,
per series and across complete panels with identical membership. Spread,
volume and other extras cannot mask OHLC matches. Full-row repeats include
all normalized payload fields except the date. Preserve both sets of groups,
pair counts, member counts and distinct suspect dates. A flat market, low
liquidity or valid rounding can repeat a quote. A flag establishes no cause.

For a second source trace **upstream generation and custody** of each field
to primary records. Require distinct origins, lawful access, independent
acquisition, aligned IDs, sessions, units, adjustments and vintage. Record
locators and evidence in `--lineage`. A mirror, relabeled export, second API
over the same feed or repeated download offers no independent corroboration.
Without evidence omit the witness and label the original values unverified.
The tool rejects identical files and matching origin IDs. It hashes the
lineage file but cannot authenticate independence. The witness needs
`date,series,basis,close` and any available OHL. Report comparable / eligible
OHLC cells, conflicts, unmatched keys, incompatible bases and residual gaps.
Agreement on closes alone leaves OHL unchecked. Resolve discrepancies against
authoritative records before proposing replacements.

## Estimate impact

For authorized estimation, export `observation,date,series,role[,value]` from
the actual transformation and fit. Include **every** fitted observation ID
and all contributing raw keys, including start, end, lag, ranking peers,
lookbacks and outcomes. Reconcile IDs and counts to the fit. A suspect
date need not be an endpoint and one endpoint may affect multiple rows.
Track observations already lost to gaps separately. Preserve the original
calendar so dropping a date never silently creates a longer return.

Review the exact key hits, removed IDs by reason, their union and the broader
whole-day exclusion. For an equal-weight mean repeat the same contribution
as `value` on each dependency of an ID. The tool counts each ID once and
reports the original and retained means and strict sign reversals. Omit
`value` for other estimands. Null results mean uncomputed or no surviving
sample. Check zero crossings and decision thresholds separately.

Rerun the frozen core specification and uncertainty procedure with each
exclusion. Report sample flow by period, estimates, intervals, material
changes and reversals even if few observations move. For recomputed ranks,
rolling windows, regressions or changed membership rebuild all dependencies
and verify the effective sample again. Keep exclusion stress separate from
authorized value repair using the [matched sample](../scripts/matched_sample.py).
If conclusions reverse, narrow or withhold dependent claims pending resolution.
If execution is unavailable, name the missing comparison and keep it pending.

Exit 2 signals invalid inputs. Exit 3 retains a JSON report for anomalies or
coverage gaps. Exit 0 clears only the supplied mechanical checks. Missing
optional checks are null. No exit establishes original truth, complete
dependencies, correction authority or inferential validity.
