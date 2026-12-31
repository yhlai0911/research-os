# Finance and Social Science application

[繁體中文](README.zh-TW.md) · [Generic core](../../README.en.md)

This separately versioned **0.1.0** extension requires Research OS core **2.0.0** from this checkout. It adds one command, `research-finance-social-science`, for an empirical-design validity audit. Install the core and this subject application separately.

## Install and verify

From the repository root, after `uv sync --locked` and a successful core installation:

```bash
uv run python scripts/install_skills.py --profile finance-social-science --dry-run
uv run python scripts/install_skills.py --profile finance-social-science
uv run python scripts/verify_install.py --profile finance-social-science
```

Use `--harness claude-code` on all three commands for Claude Code. If core uses a custom directory, use the same `--target /absolute/path/to/skills` on all commands. The installer requires a verified core in the same target and harness. The profile writes `.research-os-finance-social-science-install.json`, leaving `.research-os-install.json` untouched. Conflicting existing files stop installation without overwriting them.

## Use

Initialize the project using `research-setup`, then invoke `$research-finance-social-science` in Codex or `/research-finance-social-science` in Claude Code:

> Review my panel-data design in English. I want to study a policy's effect on firm investment. Distinguish the identifying assumptions from the estimator, and list which evidence is still missing. Do not invent results.

The audit adapts to finance, quantitative social science, or qualitative/mixed methods. It checks applicable risks such as point-in-time data, leakage, survivorship, identification, measurement, consent, and reproducibility. It writes into the core's canonical review location and recommends the next core step. It does not run the six-step pipeline automatically, create another brief, or provide investment advice.

## Same repository, separate scope

The [catalog](catalog.yaml) and [skill](skills/orchestrators/research-finance-social-science/SKILL.md) belong to a separately installed subject application. When the research question calls for derivatives expertise, apply the [contract and market checks](skills/orchestrators/research-finance-social-science/references/derivatives.md). When an econometric model is also required, load [econometrics](../econometrics/README.md) alongside finance. Evaluate both sets of criteria against the same project evidence and carry unresolved risks into independent review.

Installation checks verify files. Academic conclusions, regulatory compliance and publication decisions require separate assessment. The repository’s [MIT license](../../LICENSE) applies.
