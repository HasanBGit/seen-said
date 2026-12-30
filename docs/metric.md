# Metric and analysis definitions

Status: draft. Nothing here is a result. Items marked **open** need the supervisor's answer before any code uses them.

## Words

- **Report label** ("said"): the label a benchmark took from the radiology report for a finding on a scan. Positive or negative. A finding the report does not mention counts as negative in CT-RATE.
- **Read** ("seen"): one radiologist's answer for a finding, from the images alone. Positive, negative or uncertain.
- **Indication**: the reason the scan was ordered. The radiologist does not see it.
- **Important finding**: a finding tagged `important` in the frozen catalogue. The others are `non_important`.

## Reading activity (implemented, shown to the study team)

The app shows activity only. The comparisons below are computed in `analysis` but not served or shown.

- **Time on a scan:** from the moment the scan is on screen until it is submitted, counted only while the browser tab is visible.
- **Time on a finding:** while that finding's card is on screen, added up over visits. The first look at a scan counts toward the first finding.
- **Typical time:** the median over the reads that have a time. Reads made before timing have none.
- Idle time with the tab visible is not detected.

## Outcomes per scan, finding and reader (implemented)

Comparing the report label with one reader's read gives five outcomes. Uncertain reads are kept apart so they do not count for either side.

| Report label | Read | Outcome |
|---|---|---|
| positive | positive | `both_positive` |
| negative | negative | `both_negative` |
| negative | positive | `image_only` (the report left it out) |
| positive | negative | `report_only` |
| any | uncertain | `uncertain` |

## Under-reporting by importance (implemented per reader)

For each reader and each importance tag: the number of `image_only` outcomes divided by the number of findings the reader called positive (`both_positive` + `image_only`). This answers the supervisor's third comment. It is computed per reader, so it does not need a consensus rule.

## Reader agreement (implemented)

For each finding, over scans read by both radiologists: raw agreement and Cohen's kappa on positive vs negative. Uncertain answers are excluded from kappa and counted separately.

## Consensus rule (open)

A rule that turns two reads into one "seen" value. Options to put to the supervisor:

1. Positive only if both are positive. Anything else is negative or disputed.
2. Positive if either is positive.
3. Disagreement is sent to a third read or discussion, and the scan-finding pair is excluded until then.

No code uses a consensus value until this is chosen.

## Indication-aware accuracy (open)

The aim, from the supervisor: a simple accuracy that takes the indication into account.

A shape to discuss, not a decision: accuracy over scan and finding pairs, where `catalogue/indications_v1.yaml` says which findings are relevant to each indication, and a pair counts only (or counts more) when its finding is relevant to the scan's indication.

Questions for the supervisor:

1. Do irrelevant findings drop out, or count with a lower weight?
2. Is relevance yes or no, or graded?
3. Is the score about the report labels against the image reference, about a model against the image reference, or both?
4. How are uncertain reads handled in the denominator?

When the definition is agreed, add it here with three worked examples that can be checked by hand. They become unit tests for `analysis/metrics.py`.
