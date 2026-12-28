# Blind comparison of research drafts

Use only when comparing versions or when identity masking is requested.
Honor the applicable review policy. Never send a confidential work to a
third party without permission. A normal author-facing advisory review
does not require a blinded experiment.

## Before reading a draft

1. Freeze the assignment, input digests, primary question, comparison, allowed
   evidence access, rubric, outcome, repetition count and handling of failures.
   Use fresh authors. Keep every run. Record prior exposure and timing. Run order
   and reviewer order are distinct potential confounders.
2. A coordinator generates random opaque codes independent of condition. Keep
   the key, timing, original names and workspace outside the reader's materials.
   With two readers per pair, use opposite within-pair orders and interleave
   unrelated documents. Do not describe the proposed improvements to readers.
3. Inspect the visible paper before releasing it. Normalize typography in
   advance. Remove identity and version cues from headers, filenames, captions,
   self-references and supplements without changing the argument. Keep required
   disclosures separately for the editor. Resolve any conflict with venue rules.

## Release and review

From research-review run
`uv run --no-project --script scripts/blind_copy.py MAIN.pdf NEW_FOLDER`.
Use an opaque code as NEW_FOLDER. The directory contains only page images in
a PDF and a text transcript for search. The printed receipt belongs to the
coordinator. Compare the rendered pages to the original. The transcript can
contain hidden or out-of-order text, so inspect both artifacts for leaks,
including names in URLs. The script cannot anonymize printed identity or
guarantee anonymity. Never expose the original file, logs or crosswalk.
Distribute only inspected copies. For accessible review supply a verified
reading order or another accessible copy as needed.

Give readers the same neutral task and evidence. Have them independently
rate each criterion with evidence and a concrete improvement, record unresolved
concerns and their own uncertainty, and report possible unblinding. Request
neither guesses about the version nor a ranking in advance. Never ask an
author to assess their own work as an independent reader. A shared filesystem
with scoped instructions provides procedural masking, not access isolation.

## Freeze, repair and decode

Bind reader ID, blind code, packet digest, ratings and issue IDs in an
immutable snapshot before disclosing the key. Retain ties, disagreement and
unrated items. Reconcile evidence errors, never overwrite scores to create
agreement. Send the author the issues and supporting evidence. Compare the
revision against the same issues under the same masking and capture a separate
review, with the response, original and revised targets traceable by digest.
Count initial judgments as the comparison. Report repair separately.
Compare within reader, question and pair. Never treat repeated ratings of the
same text as independent studies. State who knew the key, any identity leaks,
timing, missing cases, and which conclusions the design permits.

Only after freezing all independent reports, fill the [paired manifest](../assets/paired-review.json)
outside the blind workspace. Bind each source or transcript and each completed
score_review.py form by file digest. Use the same reader IDs on both sides of
a pair. Preserve the original anonymous responses and code assignment separately.
Run `uv run --no-project python scripts/compare_ratings.py MANIFEST`.
The tool checks file identities, comparable questions and matching readers.
It reports higher, equal, lower and unrated within reader, without substituting
an average or treating a missing criterion as a zero. It cannot verify a
reader's identity, prior exposure, originality or independence.
