# Predictive systems under realistic deployment

Use ML-001 through ML-004 when a learned predictor, benchmark or evaluation
pipeline carries the engineering claim. Pair these checks with the stated task.
A method mentioned only as background does not establish a predictive study.

## Versioned sources

Trace the strongest competing system from ACM Digital Library, IEEE Xplore,
field proceedings or journal to its supplement, author repository and exact
checkpoint. Record the dataset publisher, revision, license, label-generation
procedure, duplicate policy, split manifest, evaluator release and metric
implementation. Verify the leaderboard rules in force for that release.
Do not equate a paper's nominal model name with a particular build.

## Evaluation and review

1. Define whom or what the model must generalize to. Split by the deployment
   unit, source, location or time where required. Keep augmented copies and
   related individuals in one partition. Record label and feature time cutoffs.
2. Trace a test item through transformations, pretrained models, tuning,
   stopping and any calibration. Fit preprocessing only on eligible training
   rows. Investigate overlap with pretraining corpora when evidence permits.
   Report unknown exposure and repeated evaluation on the same public test.
3. Compare a strong baseline on the same test units. Match compute, tuning
   opportunities and external data, or separate their effects in ablations.
   Distinguish cold-start and steady-state inference. State hardware, precision,
   batch size, concurrency, warm-up, cost and exclusions when claiming efficiency.
4. Use paired outcomes and a resampling unit that respects repeated observations.
   Report the metric definition, class denominators and error distribution.
   For probabilistic claims examine calibration as well as discrimination.

## Write and retest

Lead the evaluation with the split and resource protocol. Show aggregate
performance alongside per-run spread, failures and a realistic transfer test.
Identify an error pattern with a plausible engineering cause. An independent
reader must be able to reconstruct the central difference from the same cases
and named builds. Move a claim about an untested deployment back to limitations.
