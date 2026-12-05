# Creativity ratings by story origin

This analysis addresses Arianna's student-chosen question about whether expert and non-expert creativity ratings differ between human-written and AI-written stories.

## Descriptive results

The shared pool contained 273 stories. Each story contributed one cleaned mean of two expert ratings and one median of five filtered non-expert ratings. Actual origin came from the source story metadata.

| Reference | Actual origin | Stories | Mean | SD | Median | Q1 | Q3 | Min | Max |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Expert mean | Human | 132 | 3.606 | 0.782 | 3.5 | 3 | 4 | 1.5 | 5 |
| Expert mean | AI | 141 | 2.376 | 0.551 | 2.5 | 2 | 2.5 | 1.5 | 4 |
| Non-expert median | Human | 132 | 2.455 | 0.765 | 2 | 2 | 3 | 1 | 4 |
| Non-expert median | AI | 141 | 3.645 | 0.776 | 4 | 3 | 4 | 2 | 5 |

## Origin regressions

Each unadjusted regression used one outcome per story, with human-written stories as the baseline. Intervals use HC3 standard errors and the normal approximation. The AI-minus-human coefficients equal the respective differences in group means.

| Reference | Term | Estimate | HC3 SE | 95% CI | R² |
|---|---|---:|---:|---|---:|
| Expert mean | Intercept | 3.606 | 0.068 | [3.472, 3.740] | 0.457 |
| Expert mean | AI minus human | −1.230 | 0.083 | [−1.392, −1.068] | 0.457 |
| Non-expert median | Intercept | 2.455 | 0.067 | [2.323, 2.586] | 0.375 |
| Non-expert median | AI minus human | +1.191 | 0.094 | [1.007, 1.374] | 0.375 |

In this pool, AI-written stories received lower expert mean ratings and higher non-expert median ratings. These are associations with actual origin. The two regressions describe separate outcomes and use different within-story summaries.

## Within-group agreement

Exact-match percentage and absolute differences were calculated from actual rater pairs within each story and then averaged equally across stories.

| Group | Stories | Distinct raters | Pairs per story | Total pairs | Exact match | Mean absolute difference |
|---|---:|---:|---:|---:|---:|---:|
| Experts | 273 | 2 | 1 | 273 | 37.36% | 0.821 |
| Non-experts | 273 | 90 | 10 | 2,730 | 28.72% | 1.075 |

## Limitations

The shared pool reflects source filtering, and the matching pinned raw non-expert file is unavailable for full reconciliation. The local source hashes establish the recorded repository snapshot. The remote dataset release revision remains unverified. The creativity scores are bounded and ordinal. The human questionnaire was unavailable, so identical verbal anchors across raters or with other rubrics are unconfirmed. Repeated writers and raters can induce dependence across stories that HC3 does not account for, which limits the precision that can be inferred from these intervals.

Unrounded results are in [descriptive.csv](descriptive.csv), [regressions.csv](regressions.csv) and [agreement.csv](agreement.csv), produced by [analyze.py](analyze.py).
