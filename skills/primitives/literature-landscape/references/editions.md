# Trace a publication family

1. Resolve journal title, authors, DOI and year, inspect lawful publisher or
   institutional access. If unavailable, try title variants and author pairs,
   SSRN, EconPapers / IDEAS (both index RePEc), NBER, CEPR, central banks,
   institution series, repositories, accepted manuscripts and author pages.
   For local research include thesis repositories and native-language keywords.
   Use [edition leads](../scripts/editions.py) with --query for manual leads.
   Actually inspect results. Record query, date, URL, access, blocks, negatives,
   competing versions and next action. No access bypass or private search terms.
2. Verify a publisher, author or series cross-link, or compare authors, dates,
   distinctive question, sample, design and results. A title match alone stays
   candidate. Keep the newer and earlier results separate, especially changes
   in sign, windows, method or correction. If final text is unavailable, say
   which differences cannot be checked. Do not assume peer review of a draft.
3. Fill [the CSV](../assets/editions.csv) and run the script with --register.
   One anchor (usually the journal record) per family. Other relations are
   linked, candidate or rejected. Use kind journal, working, accepted, preprint,
   thesis or other. Access metadata, blocked, abstract or full. Claim none,
   provisional (at most for abstracts) or edition (read full text, give page,
   table or section). Use - for absent locators. Include identity evidence and
   a substantive caveat. The script checks consistency, not truth.
4. Count a family once. Cite the edition actually read with series, number,
   revision date and stable ID. Separate a journal metadata citation from a
   working-paper claim. Never attach a working-paper page to a journal DOI.
   On later access re-check the passage and invalidate dependent claims as needed.
   Continue citation chaining on rivals and contrary results. Report coverage
   boundaries and unresolved searches. No hits do not establish novelty.
