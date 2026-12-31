---
name: research-econometrics
description: Check a named econometric model, estimating equation or identification strategy against the requested construct, evidence, diagnostics and inference. Apply for econometrics research and specialist review. Exclude personal advice and routine statistical software help.
---

# Econometric model review

When drafting or reviewing, load the [writing and return guide](references/writing.md).
Apply it with the other installed disciplines. Keep conflicting interpretations visible.

## Trigger and ownership

Load this application when the model or inference design carries a research
claim. Combine it with the subject application for institutions, source access,
field interpretation and outlet practice. Keep a single research question,
shared data record and core workflow. A matched model does not choose a market,
population, event, estimator variant, benchmark or benefit for the researcher.

## Workflow

1. Read the project’s `.research/config.yaml` first. Resolve canonical paths and
   register evidence through the sibling installed core's
   `research-workspace-contract/references/writeback-protocol.md`. In a checkout
   it is under `skills/primitives/`. Report missing setup or dependency before
   writing. Preserve the original request, scope amendments and versioned inputs.
2. Read [sources and conventions](references/application.json) and the relevant
   [practice, track and stage](references/discipline.json). Verify live editions,
   access and applicability. Follow the core's study workflow without creating
   a competing brief or invoking another user-only workflow.
3. Apply [professional checks](assets/professional-checks.json) at the requested
   stage. Use applicable guides independently or together.
   - [Statistical concepts and procedures](references/statistics.md) for estimands,
     sampling, inference, measurement and practical uncertainty.
   - [Time series](references/time-series.md) for dynamics, temporal validation,
     structural restrictions and dependence.
   - [Conditional duration](references/duration.md) for event clocks and model
     families. For linear (1,1) cases, the optional
     [duration check](scripts/duration_audit.py) uses the
     [input example](assets/duration-input.json) with verified estimates.
   - For causal identification, specify variation, assignment and an alternative
     mechanism. State the strongest exclusion, overlap or timing threat and a
     falsification or bound on interpretation. Use the corresponding discipline
     track and the core identification-design guidance.
   A named model needs primary equations, nearby families and rivals before
   narrowing the question. Record data access separately from model suitability.
4. Use the [evidence worksheet](assets/evidence-record.md) in the owning
   artifact. Preserve initialization, restrictions, estimator, parameter
   uncertainty, residual checks and claim-specific comparisons. Use only
   authorized inputs. Label planned work and all post hoc repairs.
   Use the [estimation report](assets/estimation-report.md) to connect
   parameters to conclusions and the [forecast report](assets/forecast-report.md)
   to reconstruct out-of-time comparisons.
5. A fresh reviewer should first derive a failure test from the original
   request, then inspect the actual model and a pivotal result. Challenge a
   substantively wrong answer even when every artifact is reproducible.

## Acceptance

Return criterion IDs, versioned locators, excerpts, reasoning, residual risk
and retest in the shared review. Unsupported claims stay open. Justify each
inapplicable test from the design. Distinguish a negative result from an
unexecuted check. Return missing evidence, changed constructs or model
substitution to the appropriate owner with a concrete repair. A favorable
recommendation does not grant permission to publish or trade.

## Local resource routing

Run applicable checks and retain output: [contrast.py](scripts/contrast.py).
