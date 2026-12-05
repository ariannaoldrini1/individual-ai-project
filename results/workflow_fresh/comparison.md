# Comparison with the earlier human-ratings analysis

The primary analyses agree on the direction of both effects. The earlier expert estimate is identical up to floating-point rounding. The earlier non-expert estimate is 0.127 points larger because it summarizes the five non-expert ratings on each story with a median. Reproducing the earlier outcome definitions and HC3 standard errors recovered all 56 compared numeric cells across its descriptive, regression, and agreement tables within a tolerance of 10⁻¹².

## Pool, cleaning, and aggregation

- **Pool.** The fresh primary pool requires valid ratings from both groups. The earlier pool requires non-expert ratings and an automatic-metric record. All 273 non-expert stories matched the metric file, had finite DSI, and had expert ratings. Both rules selected the same 132 human and 141 AI stories, with 546 expert and 1,365 non-expert ratings. The fresh all-rated sensitivity analysis additionally uses 206 expert-only stories and yields −1.282 instead of −1.230 for experts. The non-expert pool is unchanged for the sensitivity analysis.
- **Inputs and cleaning.** The five earlier input hashes match the verified source manifest. Both workflows have 1,078 → 1,030 expert rows after excluding test activity, 1,030 → 958 after excluding missing creativity, and 958 → 958 after mapping. Both retain 1,365 non-expert rows. The earlier workflow also describes attaching origin from the source story metadata. The fresh workflow uses canonical origin from the ID map and confirms agreement with the non-expert file’s embedded origin. An extra check for repeated valid rater-story rows in the fresh workflow changed no rows. Neither workflow needed a completed-status rule for the retained scores.
- **Expert aggregation.** Both average the two expert ratings for each story and weight stories equally. Human and AI means are 3.606 and 2.376 under either analysis. The expert descriptive statistics also reproduce.
- **Non-expert aggregation.** The fresh workflow averages the five ratings per story, yielding human and AI means of 2.559 and 3.623. The earlier workflow takes the median of those five ratings per story, then averages the resulting story medians within each origin, yielding 2.455 and 3.645. The fresh means are +0.105 higher for human stories and −0.023 lower for AI stories. All resulting changes in non-expert SD, median, quartiles, and extrema are tabulated in `comparison_descriptives.csv`. The two non-expert upper quartiles are unchanged.

## Model and uncertainty

An unadjusted regression with an intercept and an AI indicator gives the same AI-minus-human point estimate as subtracting the two origin means. The earlier workflow fits one such regression per rater group. The fresh workflow estimates the same simple contrasts on its chosen outcomes and adds the difference between them, using the pairing across rater groups on each story. Changing the non-expert outcome to the earlier median gives a paired interaction of −2.421 (95% bootstrap CI −2.654 to −2.187) versus the fresh −2.294 (−2.500 to −2.086). This alternate interaction was calculated for this comparison.

| Outcome and method | AI minus human | SE | 95% CI |
|---|---:|---:|---:|
| Expert mean, earlier HC3 | −1.2302 | 0.0827 | [−1.3922, −1.0681] |
| Expert mean, fresh story bootstrap | −1.2302 | 0.0822 | [−1.3868, −1.0679] |
| Non-expert median, earlier HC3 | +1.1908 | 0.0937 | [+1.0073, +1.3744] |
| Non-expert median, story bootstrap | +1.1908 | 0.0925 | [+1.0087, +1.3727] |
| Non-expert mean, HC3 | +1.0636 | 0.0771 | [+0.9125, +1.2147] |
| Non-expert mean, fresh story bootstrap | +1.0636 | 0.0762 | [+0.9163, +1.2131] |

Holding the outcome fixed isolates the uncertainty method. The earlier intervals use HC3 standard errors and normal critical values. The fresh intervals are bootstrap percentiles. Holding HC3 fixed isolates the change in outcome for the non-expert estimate and its uncertainty. The earlier expert and non-expert R² values were 0.4570 and 0.3752. Applying the same regression to the fresh non-expert mean outcome gives 0.4134. The expert model R² is unchanged.

## Additional results and checks

- The fresh analysis also reports the share of ratings at 4 or 5 and the all-rated sensitivity. The earlier folder contains agreement statistics, quartile and contrast plots, a report-number trace, and a broader set of source checks. The two plots depict the earlier aggregation and uncertainty choices described above.
- The comparison reproduced the earlier agreement counts and statistics. Across 273 expert rating pairs, exact agreement was 37.36% and the mean absolute difference was 0.821 scale points. Across 2,730 non-expert rating pairs, the corresponding values were 28.72% and 1.075 points.
- The earlier workflow includes checks on the story-text table structure and a record-level spot check. The fresh workflow verified that file by hash and checked aggregate mapping, rating counts, and the paired contrast. The comparison reproduced the aggregate outputs described here without redoing the record-level check or opening the earlier report or code.
- The differences in the compared analytical results follow from the documented choices. The first comparison run stopped on an integer-versus-float CSV type mismatch in a numeric assertion. The corrected assertion compared the numeric values and passed for all three earlier tables. No independent estimates changed.

Computed by `src/workflow_fresh/compare.py`. See `comparison_hc3.csv`, `comparison_descriptives.csv`, `comparison_bootstrap.csv`, and `comparison_row_audit.csv` for full values and row counts.
