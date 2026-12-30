# Cumulative chapter procedure

Let BOOK point to research-writing/scripts/chapters.py. Work in a clean root.
Freeze the question, literature comparisons, design and outputs first. Writing
order is distinct from analysis order. Never represent exploratory analysis as
prespecified. Use draft-book for the first pass. During revision use revision-book
and add --base draft-book to every command with the independent review.md in cwd.

1. Invoke python "$BOOK" draft-book open. It returns the next section name,
   objective and **all** accepted earlier text, plus original section and review
   on revision. Read it in full before writing, including exhibits. If truncated,
   read successive portions from the .open record. Do not use a summary or
   generate the entire paper before opening the sections. Work one section per turn
   of the tool loop. Keep private reasoning private.
2. Write draft-book/NAME.tex starting with one unstarred section. Keep the
   introduction, literature, method, findings, discussion and conclusion separate.
   Develop a claim with traceable evidence, a rival and its resolution. Test one
   weak inference and revise it before proceeding. Use as much space as needed.
3. Write draft-book/NAME.json with claim and answer (verbatim different passages
   of at least 12 characters in that order), challenge, check (specific evidence
   or correction), links (object mapping **each** earlier name to [exact prior
   quote of 10+ characters, implication for this section]). First links is {}.
   Revision adds response for each section and retested describing renewed checks
   when retaining a section after a predecessor changed.
4. Run python "$BOOK" draft-book finish. Fix errors before moving on. Repeat
   until all six sections are closed. Never overwrite a closed section. To reopen
   preserve this pass, start a new folder and revalidate every dependency in order.
   Compose abstract and front matter last. Insert the literal output of assemble
   between front matter and bibliography, use starred headings for back matter.
   Run verify --target draft.tex. Repeat for revision-book and main.tex. Attach
   passages, logs, prior versions and unresolved issues for independent review.
   Checks verify textual bindings only. No word count or receipt can confer merit.
