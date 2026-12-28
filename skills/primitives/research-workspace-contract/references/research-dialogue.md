# From an uncertain request to a chosen study

Use the current messages and resolved project decisions before asking.
For a new end-to-end writing request, find the deliverable **before** asking
about a topic, picking a module, opening a workspace or planning a search.
If unknown, ask only “你現在想寫研究計畫書，還是學術論文？” and wait.
If both are requested, establish order and reuse one question and evidence base.
Do not force a standalone edit, literature task or explicit intermediate output
through a new mission interview. A thesis is a paper. A grant is a proposal.

## One useful exchange at a time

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
   Then do a small factual scan of the nearest work and attainable evidence.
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
6. Only then run the full search, evidence assessment and design. At any step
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
