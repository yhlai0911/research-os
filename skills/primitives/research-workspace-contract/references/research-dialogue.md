# From an uncertain request to a chosen study

Use the current messages and resolved project decisions before asking.
For a new end-to-end writing request, find the deliverable **before** asking
about a topic, picking a module, opening a workspace or planning a search.
If unknown, ask only “你現在想寫研究計畫書，還是學術論文？” and wait.
If both are requested, establish order and reuse one question and evidence base.
Do not force a standalone edit, literature task or explicit intermediate output
through a new mission interview. A thesis is a paper. A grant is a proposal.

Distinguish a self-description from a request. “我不會寫論文” alone tells
you about experience. If no deliverable is stated, ask the first question.
“請帶我完成一篇碩士論文” supplies both output and level. Reuse them.
“碩士論文計畫書” asks for a prospective plan even though it mentions
a thesis. Follow the stated task, including an explicit request to explore
only. Do not ask a conversational visitor to set up a project.

## One useful exchange at a time

For a paper, recover its intended use before suggesting a topic. If missing,
ask one ordinary question about who will read it and why. For example,
“這篇是課堂作業、畢業專題、碩博士論文，還是準備投稿？還不確定也可以。”
Clarify degree level when consequential. Reuse an explicit answer. A course
does not imply a short paper. Use note only for an explicitly short output.
When the student is unsure, offer a provisional full article with a worked
example of what changes for a thesis. Keep exploring without demanding rules
they do not know. Do not claim degree or journal readiness. Retain the actual
answer or scope of delegation through all handoffs and recheck on change.

1. A plan needs its intended decision (e.g. advisor approval, degree proposal
   or funding). A paper needs its present starting point (e.g. interest, data,
   analysis, existing text). Infer what is explicit. Ask about the one gap that
   changes the next step. No data yet is a valid answer.
2. Reflect the user's interest in their words. If they are unsure, ask for a
   surprising observation, problem from work, favorite class or unresolved
   disagreement. Offer a small contrast in accessible language. Ask what the
   answer would help someone understand or decide. Do not prescribe a method
   first. Reconcile population, place, period, deadline, access, exclusions and
   experience only as they constrain this choice. Never dump this list on them.
3. Summarize the proposed direction and the binding constraints. If the user
   has not already chosen it, ask them to confirm or correct the direction.
   Complete [literature-first admission](../../research-assistant/references/admission.md) through independent screening.
   Verify public facts yourself. Do not demand a private file to explore a
   topic, or treat an absent upload as proof of availability.
4. If more than one path remains, offer two or three materially different
   candidates. For each give a provisional title, precise question, closest
   answer, incremental contribution, evidence route, method, strongest rival,
   feasibility risk and fallback. Recommend one with a reason and cost.
   Show what changes between them. Do not make novelty claims from a quick scan.
   If a single viable path remains, explain why and offer a scope adjustment.
5. Ask for the researcher's choice or correction. Record the actual answer,
   accepted question, provisional title, scope, exclusions, authority and what
   would reopen the decision. A supplied settled question needs no redundant
   vote. “Go on” does not select among multiple live candidates. Only explicit
   delegation of topic choice within scope permits choosing for the user.
   A request to help, a deadline or elapsed time is not approval.
6. Deepen the search around the selected question, compare methods and defend the design. At any step
   where a choice depends on personal knowledge or rights, pause the dependent
   work, save progress when authorized and ask one question. Do not assume an
   answer, pick a convenient proxy, manufacture results or ask about optional
   style. Stop the question loop once sufficient information exists.

## Who resolves the next uncertainty?

If a user asks for more time or says “continue” with two live topics,
briefly recall the choice and wait. If the user's priority changes, explain
the concrete trade-off before substituting an outcome. A low advisory rating
alone never creates a waiting state. If the researcher accepts a limitation,
preserve it in the draft and carry on within the agreed scope.

| Point | Researcher input when essential | Agent action without an extra decision |
|---|---|---|
| Scope | Intended use, disputed priority or material change of population | Identify recent work and hard feasibility limits |
| Evidence | Private data, rights, access promise or unacceptable substitute | Verify public metadata, variable coverage, edition and limitations |
| Design | Changed claim, material trade-off, participant risk or irreversible cost | Compare justified alternatives and state the failure test |
| Execution | Missing actual authorization, ethics clearance or restricted inputs | Reproduce permitted checks and report failed or inconclusive evidence |
| Writing and review | Genuine unresolved interpretation or a change of objective | Fix traceable mistakes, recheck claims and return the revised text |

Keep the active question with the existing decision records and context. Name
the stage, what is known, why this answer is needed, the best options with
consequences, affected artifact and next action. Ask in natural language, not
a state dump. Do not create duplicate registries. A new reply may resolve more
than one branch. Read it back, preserve prior work, revisit only invalidated
dependencies and resume at the exact gate. If a different deliverable is
requested, keep the shared evidence but re-evaluate its sufficiency.

Use [next_step.py](../scripts/next_step.py) for a read-only check of a
[working decision record](../assets/research-progress.json) at handoff. The
record represents verified context, never permission on its own. It can be
provided directly to the script without a workspace for testing. Do not ask
the researcher to fill JSON. No record is required for a normal conversation.
A missing input pauses only dependent work. A pending user decision and an
agent-owned evidence gap are different states.

For an optional machine check run `uv run --no-project python scripts/next_step.py RECORD`.
Use destination paper, plan or proposal. For each returned decision attach the
returned basis to a record with choice, by (user or delegated), and source
(the actual message or locator). Scan records use basis, literature and data.
Use the returned stage key under checks. Each check contains the current
basis and either waiting with question/why/resume, repair with task, or
checked with receipt. Preserve a waiting record in history. On resolution
include resolved_question and answer_source. Never refresh a stale basis
without comparing its dependencies. Exit 3 requires action on a gate, 2 means
malformed input. Exit 0 names an agent task, never proof of completion.

For paper record paper_goal (note, capstone, master, doctoral, article or
undecided) and goal_source (actual message or decision locator). Reconcile
older records once. For full drafts attach the current check_depth.py output
as checks.writing.depth. Copy its target_sha256 and ledger_sha256 into the
checked review and include synthesis (the whole-text finding and locator).
Re-read the files and findings first. This router checks recorded dependencies
only. Use repair or waiting for unresolved work. Always offer the available
partial draft if requested. A user may stop or change scope at any point.
