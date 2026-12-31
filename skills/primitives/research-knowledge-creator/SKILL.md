---
name: research-knowledge-creator
description: "Create, revise, test or prepare a reusable Research OS domain, method, knowledge, data, writing or review application for sharing. Use when someone wants to teach Research OS their field, make a plugin, 建立領域應用, 把研究方法做成模組 or 分享自製學門技能. Interview the author about missing expertise, boundaries and rights. Exclude conducting a study or installing an existing application."
---

# Research Knowledge Creator

When building a professional package, interview for jurisdiction, specific
decisions, authorized editions and counterexamples. Extract the approved
plan with [assembly](scripts/assemble.py). For each stage prepare a row as in
[qualification](references/qualification.md). Use
`python scripts/qualify.py answers.json plan.json cases.json LIBRARY DEST`
instead of direct assembly. Direct builds remain experimental. Route a
held-out example to research-review before recommending distribution.

Before release, replay the compiled execution sequence with a real example
and a near miss. Check that each source supports its rule and each rule changes
an observable decision. Capture input, output locator, failure, owner, repair
and rerun. Keep the package experimental if a domain step only repeats a
generic instruction. Do not enable implicit execution of community code.

On an unfamiliar technique, repeated weak section, or review finding
attributable to a missing decision rule, proactively search public skills
and authoritative methods guidance using [external practice](references/external-practice.md).
Do this before asking the novice for a technical solution. Return the
verified procedure, counterexample and reopening test to the owning skill.

For a professional pack require a worked [practicum](references/practicum.md).
Keep incomplete material as a private candidate, never describe a successful
trigger check alone as proof of professional competence.

For example papers, follow [paper intake](references/paper-intake.md) before assembly.

Turn a practitioner's expertise into a reusable Research OS application. Work in a
separate authoring folder. Keep the private interview, source material and tests
**outside** the distributable skill. Use the installed $research-workspace-contract
[application API](../research-workspace-contract/scripts/application_contract.py).
Never modify the user's installed skills or a study as part of authoring.

## Interview before building

**Default for authoring a complete application.** Read
[material intake](references/materials.md) and [assembly](references/studio.md).
Use the studio flow for supplied documents or free-form notes, including the
author's initial words. Extract evidence, inspect the candidate destinations
and synthesize an approved mapping. Use studio next before asking. A reviewed
passage can already answer an interview question. Resolve contradictions with
the author. Never derive consent or license from an attachment.

1. Read any existing draft and the author's messages. Use one private state file
   per application. Resolve the [creator](scripts/creator.py) relative to this
   skill, including after installation. In the commands below CREATOR means its
   absolute path and STATE means a new or resumed interview JSON path.
2. Run `uv run python CREATOR next STATE`. Resume the saved answers. Record facts
   already supplied with `uv run python CREATOR answer STATE FIELD VALUE` using
   literal argument values. Each call returns the next missing question from
   [the interview](assets/questions.json). Accept answers in any order. Never
   ask for a file format, identifier, shell command or a fact already known.
3. At `needs-author`, **ask the author the missing question and wait**. Adapt it
   to their language and level. Offer concrete options, explain the consequence
   and allow a different answer. If they lack references, find and inspect public
   candidates, then ask which practice fits. Map plain language to the schema.
   Distinguish verified source facts from decisions reserved to the author.
   Never infer permissions, invent expertise or count silence as consent.
   See [examples and recovery](references/interview.md).
4. Stop before creating files for an application until `ready-to-author`.
   Unclear rights require clarification or removal of affected material.
   Explain the agreed scope, excluded case, evidence, failure and recovery.

## Build and test

For a new complete package use studio build and the shared v1 application
contract. Return the validated bundle, test and source reports to the author.
Offer the archive after rights review. Use the lower-level draft workflow
below for a requested skeleton or editing an existing application.

1. Follow [the fixed layout and release checks](references/application.md).
   For a new application, initialize a separate `research-<id>` skill first.
   Run `uv run python CREATOR scaffold STATE SKILL_DIR --cue 'specific term'`
   with repeated cues as needed. For revisions, copy the trusted draft to a
   fresh directory, preserve its identity and update its version. Skip scaffold.
2. Fill the contracts with field-specific decisions, sources, stop conditions
   and reproducible checks. Use [the writing template](assets/entrypoint.md.in).
   Preserve the core workflow and the researcher's intended construct.
3. Use two fresh matching requests and one near miss in addition to the
   interview pair. Run `uv run python CREATOR check STATE SKILL_DIR --include
   'first request' --include 'second request' --exclude 'near miss'`.
   Fix failures at their source and rerun. The local check tests the contract
   and discovery cues. Review actual behavior separately on a clean install.
4. Report the tested version, evidence, limitations and next action. Share the
   archive only with verified distribution rights and explicit authorization
   for that destination. Preserve a private draft when sharing is unavailable.

## Local resource routing

Run applicable checks and retain output: [check_learning.py](scripts/check_learning.py), [compare_examples.py](scripts/compare_examples.py), [library.py](scripts/library.py), [materials.py](scripts/materials.py), [recall.py](scripts/recall.py), [route_examples.py](scripts/route_examples.py), [studio.py](scripts/studio.py).
Use matching templates or fixtures before handoff: [build.json](assets/build.json).
