# Build a section at a time

Start from the protected brief and candidates.md. In benchmark.md compare
actual peers by access level, explain what each section must accomplish and
how a reader could refute it. Record unresolved source needs, including the
closest paper. A sample is not a length quota. Seek an independent return
on content even when arithmetic and formatting pass.

For a matched empirical TeX article, design plan.json before estimating.
Keys in order are introduction, literature, method, findings, discussion,
conclusion. Each value is a list of distinct questions, one per subsection
(two or more per chapter except the conclusion). Adapt to the evidence.
For other genres use the relevant structure and the same work cycle.

1. For each question run python scripts/folio.py draft-book open. Read the
   entire returned text, prior decisions and original evidence. Identify
   the live disagreement, needed derivation or exhibit and the strongest
   alternative. If evidence is missing, retrieve allowed sources or narrow
   the claim. Never invent a placeholder result.
2. Write just this unit on stdin to python scripts/folio.py draft-book write.
   Begin with a TeX subsection heading and develop distinct paragraphs.
   Explain evidence, reasoning, qualification and what the next unit must
   resolve. Do not pre-generate a manuscript and split it up. Reopen before
   writing the next unit. When context overflows read every part in batches.
3. At CHAPTER follow cumulative.md. Open chapters.py before assembly.
   Use one section heading line followed by the numbered .part texts in
   order separated by two newlines. Check each unit for redundant claims,
   unsupported jumps and peer-specific omissions. Reconcile every previous
   chapter. Finish chapters.py, then return to folio.py open.
4. Verify the draft, send it to a separate reader. Repeat with revision-book,
   keeping the frozen plan and using --base draft-book for chapters.py.
   Respond to every referee issue. An unchanged unit needs an explanation.
   Recheck the abstract and claims against the final estimates. For each
   further return preserve both passes and reopen a fresh version using
   the latest draft as baseline. Preserve the original study for audit.
5. Verify both assemblies. Skill receipts cover traceability only. Keep
   academic status partial until independent reassessment. An unresolved
   request for outside data must stay visible even at delivery.
