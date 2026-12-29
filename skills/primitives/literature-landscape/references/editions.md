# Trace a publication family

## Recover the passage during the survey

Start with the exact proposition and why it matters. Identify the original
record, authors, date, DOI or archive ID, supplements and corrections.
Open the document. A repository landing page can still offer only metadata.
If the needed part is unavailable, vary title fragments, author pairs,
affiliation at the time and older series titles. Follow relevant routes.

- Check author pages, university or agency series, institutional repositories,
  accepted manuscripts and discipline repositories. Follow the actual file
  and revision history. Look for separately hosted appendices.
- For economics try SSRN, RePEc via EconPapers or IDEAS, NBER, CEPR and
  central banks. RePEc mirrors and a publisher listing can point to one study.
- For Taiwan search the National Digital Library of Theses and Dissertations
  in Taiwan (臺灣博碩士論文知識加值系統), university repositories and local
  indexes by Chinese and translated title, author, school and subject.
  Check release restrictions. A related thesis may be an independent comparison.
- For documentary work check finding aids, alternative witnesses, facsimiles,
  edition notes and translations. For technical work look for the cited
  standard revision, proof, appendix or archived release.

Run `uv run --no-project python scripts/editions.py --query "public title"`
from this skill for leads. It performs no searches. Log only actual attempts
with source, public query, date, locator, outcome and unresolved rights.
Choose routes by relevance. Never bypass access controls or submit private
terms. After reasonable alternatives, identify the precise access needed
and continue the unaffected work.

## Reconcile versions

Use [editions.csv](../assets/editions.csv) for distinct versions. Assign
one `anchor` per family, usually the journal record. Mark another version
`linked` after a reliable cross-link or a documented comparison of authors,
dates, distinctive question, sample, design and available results. A similar
title remains `candidate`. Record exclusions as `rejected`. Preserve separate
families when identity is uncertain. Deduplicate mirrors and shared samples.

- Use a unique `edition` ID including series, number and revision. Record
  the version's stable URL, identity evidence and a substantive caveat.
  Use kind journal, working, accepted, preprint, thesis or other.
- Record access as metadata, blocked, abstract or full. Set `claim` to none
  for leads, provisional for abstract accounts, or edition for evidence read
  in the body. Use `-` for unavailable locators. Separate multiple distinct
  locators within one edition with ` | `. Preserve printed and PDF page
  numbers where different. Use an exact section, folio or exhibit for
  unpaginated material.
- Compare samples, definitions, assumptions, results, corrections and
  omitted passages across accessible versions. State unknown differences.
  Pin each claim to the version read. Do not assign a working paper's
  pagination, findings or review status to a journal article or vice versa.
  Reopen dependent claims when a later text changes the comparison.

## Recheck the original need

Keep [edition-claims.json](../assets/edition-claims.json) with the map or
audit under the existing workspace contract. Reuse claim IDs. The agent
maintains this index. Keep any restricted extracts private. For a read-only
conversation carry the same distinctions in context and disclose unchecked
links. A bibliographic lookup alone needs only the edition record.

1. Separate the stable `project` ID and `scope` (question and boundaries)
   from `version` (immutable map or draft revision ID or hash). In `needs`
   pin the family, question, exact target decision or verbatim sentence
   with location and required basis before retrieval. A paragraph number
   alone cannot reveal a stronger inference. Use `table` for a cell, `passage` for
   other evidence including figures, proof steps, sections and witnesses.
   Split distinct comparisons into separate IDs. In `audit` mode add
   `cited` with the edition cited and `cited_locator` if specified, normalized
   to the same convention. Leave a missing citation absent. Use `survey`
   for pre-draft work.
2. Key `readings` by the same IDs. Record the consulted edition, its exact
   URL, date, actual part inspected, decision (retain, revise or withhold)
   and consequence including limits and next action. For `table` or `passage`
   match the locator in the CSV, reconstruct the finding, contrast and
   strongest challenge from [the original context](close-reading.md).
   Only tables need table ID, row and column. Record the exact panel, notes
   and uncertainty. For a passage identify speaker, context, assumptions or
   neighboring evidence as relevant.
   Where private retention is authorized, reuse the local reading trace's
   `file`, `sha256` and unique short `anchor` in the reading's optional
   `extract` object. Use a UTF-8 extract inside the inventory directory.
   The check reports IDs only. If storage is restricted, inspect in place
   and keep the permitted citation locator.
3. If only an `abstract` was read, record its locator and explicit finding
   provisionally. A page number on a title, abstract or metadata record
   still points to front matter. For `metadata` or `blocked` omit finding and locator.
   Keep the original need even when removing the sentence. Record each
   actual alternate route in `alternatives` or use an empty list. Specify
   untried routes and why in the consequence. Never invent a search.
4. Run `uv run --no-project python scripts/editions.py --register EDITIONS.csv --claims CLAIMS.json`.
   Add `--previous PRIOR.json` only for the same project and scope. Both
   inventories need these IDs and their own version. Preserve legacy files.
   If identities are missing, reconstruct them from pinned artifacts or
   disclose a fresh standalone check. For a delta audit compare only the
   pinned in-scope inventories. Changes of draft, mode, claim, citation,
   edition, passage or cell reopen the affected rows. Revisit the actual
   evidence and revised sentence, then record the comparison and disposition
   in the audit. Preserve the difference report even after repair. A later
   timestamp alone cannot clear a change. Exit 2 indicates invalid
   input, 3 reports open questions and 0 leaves the recorded claims ready for
   human readback. No exit establishes identity, coverage or entailment.

For example, if a series paper reports a subgroup estimate in Table 2 but
the journal abstract describes only the whole sample, cite the series paper
for that cell. Keep the journal comparison open if it matters. If the
series appendix is also inaccessible, withhold claims about its exclusions.
Report which conclusions survive, what remains provisional or blocked, and
what access or independent evidence would change them. An independent study
can address the question but cannot verify the missing paper's number.
