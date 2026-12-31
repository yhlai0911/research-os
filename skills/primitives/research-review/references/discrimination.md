# Discrimination and negative controls

Run `python scripts/discriminate.py key.json A.txt B.txt first.json second.json`
after independent reading. Freeze each calibration response separately before
delivery, and compare against the report when unmasking. The key maps case IDs
to distinct labels. The checker validates reported labels and quoted text,
not actual blinding or the reasoning. Each reader supplies JSON with reader,
order (array of codes), calibration (case map), preference (A, B or tie),
contrast, and papers keyed by A and B. Each paper includes returns (list)
and contribution, literature, method, evidence, robustness and writing.
Each axis contains score, exact quote, reason, repair, unverified (boolean)
and reconstruction for top ratings.

Before seeing manuscripts classify separate masked test passages. Include a faithful control, a misquoted source, an invalid method and an inference contradicted by results. Require both the defect and its consequence. Freeze answers first. A missed critical defect or false alarm on the control disqualifies a ranking. Keep the underlying reviews. Never award points for length, formatting, package vocabulary or checklist completion.

Read independently and in opposite order. Score each of contribution versus nearest study, literature fidelity, method validity, evidence and uncertainty, robustness against a rival, and exposition from 0 to 4. Anchor each score to an exact passage or page and the next unmet standard.

0 absent or contradicted. 1 asserted without adequate support. 2 partially developed with a material untested premise. 3 demonstrated with appropriate scope, traceable evidence and an examined rival. 4 independently reconstructed and robust to a credible alternative, or transparently bounded after a decisive negative test. A 4 requires an actual reconstruction or a documented attempted refutation. Unverifiable evidence cannot exceed 2 on its axis.

Return any invalid central inference, untraceable core result or material misattribution to its owner regardless of total. Explain the smallest repair and reopening test. After individual reports compare the strongest rival passages directly. Preserve ties, divergent judgments and revision severity. When reviewers disagree on direction, calibration fails or both saturate the scale, give no winner. Report author-visible exposure separately from measured quality. Apply author preferences to the decision, never silently override the researcher's choice.
