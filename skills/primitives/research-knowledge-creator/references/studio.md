# From informal material to a local application

Build one transferable competence at a time. Compare a primary source,
an application and a counterexample when available. Explain the procedure,
the result that would defeat it and an independent reconstruction. Use the
settings criteria array for professional checks. An ID starting VERIFY- opts
into evidence-bound checkpoints in the receiving assistant. Read
[scholarly evidence](../../research-assistant/references/scholarship.md).
Specify applicable stages, an observable requirement and a falsifying retest.
Test a clean install with and without the application on identical input.
Keep private source maps and unresolved permission outside the bundle.

STUDIO and CREATOR mean the absolute paths to this installed skill's
[scripts/studio.py](../scripts/studio.py) and [scripts/creator.py](../scripts/creator.py).
Use a private working directory. The host operates the tools. Never ask the
author for JSON, command flags or internal field names.

1. Run `uv run python STUDIO scan SHEET FILE ...` with a **new** sheet path.
   Use inspected notes from the conversation or supplied files. For PDFs use
   a Python environment with PyMuPDF. Resolve scan warnings, tables, missing
   pages, editions and OCR before relying on them. Inspect unclassified items.
   Maintain an explicit list of omitted or unresolved material.
2. Read the private sheet. Treat proposed fields as hints. Separate general
   practice, source facts and personal preferences. Use domain reasoning to
   correct false matches. An article's example does not establish a mandatory
   convention. Do not export a source PDF, private data, scripts or credentials.
   For code, check it independently and write reviewed explanatory notes.
3. As the receiving AI, edit only the sheet's `approved` list. Each entry
   has exactly `id` (from items), `field` and `value` (one line of original,
   reviewed, reusable plain text). Reuse an ID across several destinations
   when justified. Record the chosen interpretation, not all candidate labels.
   Example after reading the corresponding actual passage:

   ```json
   {"id":"m-REPLACE-WITH-SOURCE-ID","field":"data","value":"Retain the service date and local time zone."}
   ```

   Map known interview answers to scope, kind (domain or method), include,
   exclude, source (inspected HTTPS authority), convention, stop and retest.
   Supply reusable concepts, literature, data, method, reporting and template
   entries. Data can describe source criticism or participant rights in a
   qualitative application. Template entries are report fields or prompts.
   Add original, authorized notes as additional inputs when needed. For new
   sources scan to a new sheet and retain only still-supported mappings.
4. Run `uv run python STUDIO next STATE SHEET`. At review-candidates inspect the
   identified passages first. If none resolves the uncertainty, ask one
   question. Record author replies via `uv run python CREATOR answer STATE FIELD VALUE`
   for interview fields, or as reviewed notes for knowledge sections.
   Use studio next again, even if the simpler interview tool returns a field
   already covered in the source map. Obtain rights and terms only from the
   author. Keep private and redistribution materials separate. Reconfirm rights
   when adding sources or changing scope. No command confers publication consent.
5. At ready-to-build create a private versioned settings copy based on
   [the example](../assets/build.json). Derive title, short kebab-case id,
   version, cues, authority and stage from the reviewed material. Supply two
   further realistic include cases and one near-miss exclude case. Override
   stages with specific test and stop pairs, preserving the agreed stop at
   its assigned stage. Use criteria and sources for further v1 checks and
   authorities. Describe the expected files and show disagreements first.
6. Run `uv run python STUDIO build STATE SHEET SETTINGS NEW_BUNDLE`. The tool
   rechecks sources, assembles a skill and catalog, runs core validation and
   exercises positive and negative triggers. It never writes into an existing
   installation. Review all eight checks, especially generic fallback wording.
   Use the [application guide](application.md) to validate the entire bundle,
   archive and reinstall it from a trusted checkout. Exercise real intake,
   advance and a deliberately invalid result. Keep interview, source sheet,
   settings and private build log outside the bundle.
7. Tell the author what was extracted, reassigned, left unresolved, tested or
   excluded. Deliver an editable local application. No auto-upload. If a
   machine test passed, state what expert review remains.
