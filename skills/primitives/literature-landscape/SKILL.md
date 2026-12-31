---
name: literature-landscape
description: "Map a literature into theories, mechanisms, methods, data, findings, and disputes. Use when the user needs a literature landscape, research stream map, conceptual synthesis, boundary search, or an evidence-backed view of what a field already knows."
---

# Literature Landscape

Resolve identifiers with Crossref, inspect the publisher version and seek
authorized repository or working versions via OpenAlex, institutional archives
and field indexes. Match authors, sample, equations and version dates before
borrowing details. Record query, access outcome, page/table and next route.
Synthesize by competing predictions, explain disagreement using measurement,
design and scope, and record a result that would reverse each synthesis.
Treat abstracts as discovery evidence only. Never upgrade missing detail to absence.

Before writing a synthesis, align each study's unit, comparison, outcome
definition, horizon, design and uncertainty. Separate incomparable questions
and repeated estimates from one sample. Explain disagreement by changing
one assumption at a time. Never infer consensus by tallying significant
results. State what observation would distinguish explanations and why the
current study can supply it. For interpretive work compare source selection,
historical position and competing readings instead of forcing effect sizes.

Organize by competing explanations, not author lists. Follow citations,
alternate terms and working versions. Compare variables, timing, sample,
identification and conclusions side by side. Explain apparent conflicts
through design differences. Log searches, rejected matches and unresolved
access. Metadata cannot establish findings. Record DOI and exact version.

Brokered paired survey requires synthesis.json (see gap-audit). In studies
map each distinct work ID to file (frozen top-level txt or json filename),
quote (exact source substring of 8+ characters), access (full, abstract or
metadata), version (unique bibliographic identity), design, result, limit.
Use at least two substantive works to make a comparison. Continue until
the nearest objection and strongest rival are represented or flag blockage.

For journal and thesis work, log exact queries, dates, rejected near matches
and retrieval failures. Search by mechanism, outcome, local vocabulary and
opposing finding. Follow references backward and citations forward. For the
closest work reconstruct unit, design, comparison and inference from a located
passage and exhibit. Seek public working versions, comparing author, title,
sample and revisions. Separate abstract-only support. Write which decision
changed, what would reverse it and what remains unknown. Return unsupported
novelty claims to the survey owner even when the bibliography is long.

Build a claim-level comparison before recommending a topic. Trace the defining
work and corrections, the closest empirical implementation, opposing evidence
and a credible rival. For each, identify the exact passage, unit, assumption,
result, limitation and what decision it changes here. Distinguish author
evidence from your inference. Document unavailable originals and remaining
search routes. A missing paper is not a gap. State the strongest existing
answer, then a discriminating observation that could overturn the proposed
increment. Reject a gap supported solely by geography, date or a new tool.

Before topic offers complete the landscape in [admission](../research-assistant/references/admission.md). Revisit the chosen question in a second pass.

When the request names a method or model, start with its definition and
research traditions before narrowing the application. Follow the
[method-led survey](references/model-survey.md) on both passes. Submit
the [model record](assets/model-survey.json) alongside the admission
receipt. Run [model_survey.py](scripts/model_survey.py) against the
original request and actual editions. Carry differences in constructs,
units, assumptions, competing explanations and unresolved sources through
the data check, learner choice, design, analysis and independent review.

At the first survey and focused return, pin the exact propositions that
could change the question, design or argument. Follow the [edition trail](references/editions.md)
immediately if a pivotal passage is missing. Inspect lawful alternatives
before drafting. Send the actual edition, locator, comparison, contrary
evidence, unresolved differences and affected claims to design, writing and audit.
For substantive project work run `uv run --no-project python scripts/editions.py --register EDITIONS.csv --claims CLAIMS.json`
from this skill on the [claim inventory](assets/edition-claims.json).
Keep unresolved needs visible even if the corresponding sentence is dropped.
An abstract supports at most a provisional account of what it says. A title
supports discovery only. Neither counts as a reconstructed finding.

Distinguish search exhaustion from evidence sufficiency. A zero-screen search
requires new vocabulary, a different collection or explicit unresolved access.
For a degree mission identify the nearest rival, a local or contrary witness and
a methods source, with locators and a design consequence or an explicit limitation.
Read originals for load-bearing use. Continue independent work when access is limited.

For academic studies use [close reading](references/close-reading.md).
Trace the nearest comparison and strongest challenge to their exact versions
and carry the resulting scope change into the design and manuscript.

Build a **map** of the field's structure, not a chronological list of papers.

## Protect the workspace contract

For an initial conversation without a project, use only permitted public
or user-supplied material. Show the search terms, sources actually read,
edition, access level, one disagreement and the next evidence gap. Label
this a preliminary scan. Do not register a map, certify coverage or clear
admission. Recheck sources and access when a project is established.

For a project landscape:

- Resolve `.research/config.yaml` and register every outcome per [writeback-protocol.md](../research-workspace-contract/references/writeback-protocol.md). This skill needs the resolved context, claims, and maps paths.
- Use an existing registered landscape; otherwise create `literature-landscape-<topic-slug>.md` under the resolved maps directory.
- Read only the sources and claim entries needed for the current map branch. Add detailed source verification to the claim registry; keep synthesis in the map.
- Keep version notes with the registered map. In admission `works`, use the
  URL, access and locator of the edition studied. Keep title-only records
  and failed routes in the search log. Report remaining dependence on
  abstracts, missing appendices or disputed versions alongside the synthesis.

## Map the landscape

Track actual passes alongside the map using [search-passes.json](assets/search-passes.json).
Declare closest works as canonical seeds. Log both directions per seed and a
genuinely reformulated query, dates, screening counts and locators. List new
material mechanisms, methods or disputes in `new`, not mere duplicate hits.
An inaccessible list is blocked or partial with a reason. Explain real zero hits.
Run `uv run --no-project python scripts/check_coverage.py LEDGER.json` from this skill.
Follow additional_passes before closing a search. If access or scope prevents
completion, label limits and narrow the claim. Also list unresolved external
database or full-text gaps in access_limits with source, query, locator, reason
and impact. A completed local pass can still have restricted coverage. Distinguish
rescreening existing hits from retrieving new works. Never infer novelty from a pass.
Exit 3 lists the next passes after any material addition or interrupted route.
Keep unresolved coverage partial and disclose it in writing. Exit 0 only
checks bounded search closure. Inspect full texts, screening logs, counterevidence
and seed relevance before accepting coverage. Never infer novelty automatically.

Apply the [academic study workflow](../research-workspace-contract/references/study-workflow.md) at the literature stage. Translate the puzzle into concept groups, field synonyms, variant spellings and counter-terms. Search both the closest question and competing explanations. Deduplicate versions by stable identifiers and bibliographic identity. Record actual queries, inspected full text versus abstracts or metadata, screening reasons and coverage limits. If search access is absent, return the protocol and unverified leads only.

1. Declare the focal question, adjacent fields, populations, contexts, period, source types, and inclusion and exclusion rules.
2. Record a reproducible search protocol: databases or venues, queries, date searched, citation chaining, and coverage limits.
3. Locate seminal work, the closest recent work, major reviews, and credible counter-streams. Follow backward and forward citations from the closest sources.
4. Extract each included work into a common matrix:
   - theory and mechanism;
   - question and unit of analysis;
   - constructs and measurement;
   - method and identification;
   - data, setting, and period;
   - findings, limitations, and evidence claim IDs.
5. Cluster works by shared theory, mechanism, method, data, or dispute. Name streams by their substantive logic rather than by author.
6. Map consensus, live disputes, boundary conditions, incompatible definitions, method-dependent results, and genuinely untested combinations.
7. Test the synthesis against the strongest opposing stream. Revise claims that only hold inside one method, setting, or vocabulary.

## Write the map

Begin with `Status: complete|partial|blocked`, `Updated`, and scope. Include the search protocol, source matrix, stream map, consensus, disputes, boundary conditions, coverage gaps, and unresolved searches. Reference claim IDs from the resolved claims registry; do not copy entire claim chains.

## Stop branches

- Mark the map `partial` when access, language, database, or time limits leave a material stream unchecked.
- Mark it `blocked` when an unchecked stream prevents any defensible landscape verdict.
- Stop and repair the domain model when the literature uses the same term for incompatible constructs.
- Reject a gap conclusion based only on an empty query. Hand candidate gaps to `$gap-audit`.

## Complete only when

- Execute every declared search and inspect the primary sources behind every material synthesis claim.
- Characterize every included work with the same extraction fields.
- Include the strongest relevant counter-stream and state the map's coverage ceiling.
- Reach practical saturation: one additional backward/forward citation pass and one reformulated query add no new material stream, mechanism, method, or dispute.
- Re-read the landscape and verify every evidence claim ID against the resolved claims registry.
- Set artifact status `complete` only after all preceding criteria pass.

## Local resource routing

Run applicable checks and retain output: [check_trace.py](scripts/check_trace.py).
Use matching templates or fixtures before handoff: [editions.csv](assets/editions.csv), [reading-trace.json](assets/reading-trace.json).
