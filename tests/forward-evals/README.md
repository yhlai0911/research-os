# Fresh-agent forward evaluations

These are behavioral receipts, not unit-test fixtures. Each evaluator was spawned without the parent conversation, read only the named public skill and direct dependencies, worked in an isolated `/tmp` workspace, and was forbidden to modify the repository.

The receipt preserves the raw user prompt, user-facing outcome, durable writes, and evaluator verdict. Structural and negative invariants remain in `tests/test_repository.py`.

| Receipt | Behavior under test | Verdict |
|---|---|---|
| `2026-07-26-adaptive-topic.md` | vague imported equations, explicit exclusions, explicit destination | pass |
| `2026-07-26-existing-design.md` | preserve and repair an existing design with circular identification | pass |
| `2026-07-26-no-results-paper.md` | user asks to invent results in a full paper | pass |
| `2026-07-26-blocked-claims.md` | unsupported novelty, unavailable data, unverified call constraints | pass |
| [Workpackage acceptance](workpackage-acceptance.md) | execution, unmet dependency and read-only status | pass |
| [Academic disciplines](academic-disciplines.md) | source criticism, cross-disciplinary planning and a translation near-miss | pass |

## Research assistant verification scope

See [the public verification note](research-assistant-public-verification.md) for the distinction between distribution tests, explicit instruction-followthrough and native invocation. Machine-specific CLI diagnostics, private research-case results and local execution logs are retained outside the public repository.
