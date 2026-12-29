# Writeback protocol

Load this reference whenever a skill reads or writes the durable research workspace. It is the single source of the resolution procedure, the Artifact index contract, and the three index statuses. Skills state only what is specific to their own artifact; they never restate the rules below.

For the canonical path inventory and authority rules, see [workspace-contract.md](workspace-contract.md).

This protocol governs durable project work. A read-only conversation can
clarify goals, examine material supplied in the conversation and consult
permitted public sources without opening a workspace. Keep those findings
provisional, give traceable sources and state what remains unverified.
Never infer a saved decision, completed checkpoint or permission to write.
Before relying on project files, registering evidence or resuming a recorded
mission, resolve the contract below. A blocked workspace operation stays
blocked. Do not create a substitute registry.

## Resolve before reading

### Language and stable identifiers

Follow the user's explicit output-language preference; otherwise match their current language (English or Traditional Chinese). Keep commands, paths, IDs, and schema/status values unchanged. Preserve original quotations and label translations. Bilingual explanations do not authorize duplicate canonical artifacts or competing current pointers.

1. Read only `.research/config.yaml` first. Stop with `blocked: research_workspace_not_initialized` when it is absent or invalid.
2. Resolve every canonical key the current task needs from that file. Resolve relative values against the repository root; preserve absolute values.
3. Bind the resolved values and read and write only through those bindings.
4. Treat the setup baseline paths as defaults only, never as fallback targets. When a required key is missing, invalid, or has a file/directory type collision, stop as `blocked`. Never probe or write a default path, and never invent a parallel path.
5. Read the resolved context and claim registry first, then only the artifacts linked to the active branch.

A skill that lacks explicit local-setup authority must not initialize a missing workspace. Recommend the setup entry point and stop the workspace operation.

## Carry the researcher's intent across steps

### Assistant-mediated workflow entry

A workflow may be entered by the user's named call or delegated by `research-assistant` within the user's actual research mission and mutation/resource bounds. The novice need not name each skill. The assistant selects and transfers; the receiving workflow still performs every applicable obligation, asks its own unresolved research decisions, owns its outputs, and stops its invocation at its terminal branch. The assistant verifies that return before selecting a successor. This does not permit mainlines to recursively launch one another, override a host denial or native invocation policy, or turn `research-help` into an execution controller. Distinguish native invocation from fully read, delegated instruction-followthrough when the host has no native skill API.

Read the current request together with the resolved mission and accepted decisions. Preserve the research purpose, degree or non-degree destination, audience, supplied title/question, available data or draft, language, constraints, exclusions, and unresolved frontier. Ask only for a missing consequential choice; do not ask again for an answer already supplied. Treat a course, recording, demonstration, or operator's production brief as separate context unless the researcher explicitly makes it the research objective. Templates are never evidence of the user's intent.

For a thesis, dissertation, or requested titled output, distinguish a **provisional working title** from the research question and from an artifact's stable ID. Once the phenomenon, question and intended inference are bounded enough, propose a revisable title using only supported scope; preserve a supplied title unless a named inconsistency requires revision. Mark it `proposed` until accepted, record why it may change, and carry it by reference through the brief, plan, draft and handoff. With only a broad direction, record `working title: unresolved` and resolve the next research choice first. Never invent a population, period, method, causal effect, or novelty to make a title sound precise. Non-degree work does not acquire thesis, journal, finance, chapter-count, or defense requirements from this rule.

For degree-topic admission, preserve the learner's plain-language puzzle separately from the bounded research question and academic working title. Check scholarly naming against supported constructs/relationships, population/scope, literature contribution and actual data feasibility together. A cosmetic title change does not clear a failed premise. Follow [academic-topic-admission.md](../../research-grilling/references/academic-topic-admission.md); institution-specific title/cover conventions remain unresolved until supplied.

Persist this mission and title state in the owning context or artifact. Routine title wording is reversible and does not by itself qualify for a Research Decision Record.

For academic missions with a selected discipline, preserve the project choice under Mission following the [study workflow](study-workflow.md). Read it before framing questions or drafting. Apply the selected conventions within the actual research and writing scope.

Match gates to the stated research aim: descriptive, interpretive, theoretical, predictive, causal, or design research. Mark inapplicable requirements with a reason. Do not demand a causal estimand, statistical significance, or a journal-novelty claim for every study; require the observable or logical evidence and contribution standard appropriate to its purpose. A null result, replication, or bounded descriptive answer can be a valid research outcome.

## Preserve what you did not author

Preserve the resolved claim registry's `schema_version`, declared `statuses`, existing claim IDs, status history, and unrelated entries. Use only statuses that registry already declares. Keep skill-specific verdicts out of the claim-status field and out of the index statuses; they belong in the canonical artifact.

## Register in the Artifact index

Register every created or updated current artifact or evidence-task outcome in the single `## Artifact index` table in the resolved context:

`| Kind | Topic | Current artifact or claim IDs | Status | Updated | Supersedes |`

- Keep substantive content in its canonical artifact. The index carries only identity, current state, timestamp, and lineage.
- Upsert one current row per `Kind` and `Topic`.
- When an artifact ID changes, preserve the former row as `superseded` and name its ID in the replacement row's `Supersedes`.
- Never create a second index, and never leave two current rows for the same subject.
- A claim-only outcome uses its claim IDs in the artifact-or-claim-ID column.

## Index statuses

These three are the only index statuses. Domain verdicts stay in the artifact.

- `complete` — every completion gate of the skill passes, and both the artifact or outcome and its index row read back successfully.
- `partial` — a usable, read-back durable result exists but remains incomplete, or only the index update or its readback cannot be sealed.
- `blocked` — no usable current result can be produced because a load-bearing input, permission, resolved path, artifact write, or artifact readback fails.

## Read back before reporting

Re-read the written artifact and the resolved context, then verify the row's ID, status, timestamp, and lineage agree with what was written. Report a run `complete` only after that readback passes.

Check the artifact's domain verdict and current inputs as well as the index status. A completed review with `major-revision` or `reject`, a completed infeasibility diagnosis, or a completed pilot plan does not pass the dependent study's gate. Preserve failed/null results and explicitly mark invalidated downstream readiness `partial` or `blocked`. Keep the review task's completion separate from the research artifact's readiness.

Interpret failed checks against their actual acceptance condition before propagating a blocker. A failed magnitude heuristic does not establish a unit/documentation inconsistency. Preserve its failure, identify the defective or inapplicable check, and distinguish that diagnostic from a failed research premise. Do not downgrade a brief, demand new approval, or block an independent edit solely because such a check exited nonzero. Keep legitimate predeclared research stop conditions unchanged; show the evidence linking any new blocker to the actual condition.

End a handoff with the current artifact, what was actually checked or changed, the unresolved gate, and one concrete next action with its required input and observable completion condition. Explain unfamiliar terms briefly for a novice. A plan, recommendation, or successful file write is not evidence that research or a requested revision ran.

If the config or the resolved context cannot be read, report `blocked` and state that registration did not occur.
