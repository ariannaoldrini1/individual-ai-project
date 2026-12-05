# Human and AI story origins: human creativity ratings

## Research question

Do expert and non-expert creativity ratings differ between human-written and AI-written stories?

## Study design and data

This observational analysis compares existing human ratings across actual story origins. It uses 273 stories in the previously defined shared pool. The expert outcome is the mean of repository-cleaned expert creativity ratings; the non-expert outcome is the median of filtered non-expert creativity ratings within each story. Group means below average these story-level summaries, not pooled individual ratings. Source human/AI labels identify actual origin; raters' authorship guesses are not used to define groups.

Expert cleaning excludes the source test account and missing/NULL creativity; it is not merely a completed-status filter. Individual rater identities are retained locally to calculate agreement. No story text, source/rater identifiers or individual ratings are included in these outputs. Personal ratings are separate and do not enter either outcome.

A possible extension collecting new AI judgments was explored. The final analysis concentrates on human ratings already available in the dataset to keep the work focused and reproducible. The final question is a student-chosen scope; it is not represented as the initial question or as a professor-approved revision.

## Descriptive results

Outcome names: expert_mean = cleaned expert mean; nonexpert_median = filtered non-expert median. SD is across stories; quartiles use linear interpolation.

| outcome          | origin | n_stories | mean  | sd    | median | q1    | q3    | minimum | maximum |
|------------------|--------|-----------|-------|-------|--------|-------|-------|---------|---------|
| expert_mean      | human  | 132       | 3.606 | 0.782 | 3.500  | 3.000 | 4.000 | 1.500   | 5.000   |
| expert_mean      | ai     | 141       | 2.376 | 0.551 | 2.500  | 2.000 | 2.500 | 1.500   | 4.000   |
| nonexpert_median | human  | 132       | 2.455 | 0.765 | 2.000  | 2.000 | 3.000 | 1.000   | 4.000   |
| nonexpert_median | ai     | 141       | 3.645 | 0.776 | 4.000  | 3.000 | 4.000 | 2.000   | 5.000   |

![Distributions of story-level ratings by actual origin](../results/human_ratings/rating_distributions.png)

## Simple regressions

Each outcome is modeled separately as rating summary = intercept + coefficient × AI-origin indicator. Human origin is the baseline. The intercept is the human-origin group mean; the AI-origin coefficient is exactly the AI-minus-human difference in group means. The models are unadjusted, with HC3 heteroskedasticity-robust standard errors and normal-approximation confidence intervals. No resampling procedure or complex reliability coefficient is used.

| outcome | n_stories | human_intercept | ai_minus_human | hc3_se | ci95_low | ci95_high | r_squared |
|----|----|----|----|----|----|----|----|
| expert_mean | 273 | 3.606 | -1.230 | 0.083 | -1.392 | -1.068 | 0.457 |
| nonexpert_median | 273 | 2.455 | 1.191 | 0.094 | 1.007 | 1.374 | 0.375 |

Positive coefficients indicate higher ratings for AI-origin stories; negative coefficients indicate higher ratings for human-origin stories. Read each outcome separately: the reference groups and aggregation methods differ, so coefficients are not an experiment comparing raters.

In this pool, AI-origin stories have lower cleaned expert means and higher non-expert medians than human-origin stories. The human rater groups therefore show different descriptive origin patterns; the comparison does not establish which group is correct.

![AI-minus-human differences with HC3 confidence intervals](../results/human_ratings/origin_differences.png)

## Secondary analysis: agreement within human groups

Expert agreement compares the two actual expert records per story. Non-expert agreement first summarizes every actual within-story pair, then averages story summaries equally. Source identities are not replaced with repeating pseudo-rater slots. Exact agreement means equal numeric ratings; absolute disagreement is measured in rating points. Pair comparisons are dependent and are not additional independent stories. These summaries describe agreement, not accuracy.

| group | n_stories | actual_rater_ids | pairs_per_story | pair_comparisons | exact_match_percent | mean_absolute_difference |
|----|----|----|----|----|----|----|
| expert | 273 | 2 | 1 | 273 | 37.363 | 0.821 |
| nonexpert | 273 | 90 | 10 | 2730 | 28.718 | 1.075 |

## Interpretation and limitations

The estimated differences describe the selected source pool; they are associations, not causal effects of AI authorship. Pool inclusion is based on existing source filtering and does not establish representativeness of the raw release or broader populations. The original human questionnaire/full instructions are unavailable. Observed numeric creativity values and the personal/LLM verbal anchors do not establish that dataset human raters saw identical anchors.

Regression intervals treat stories as independent observations. HC3 addresses heteroskedasticity, not dependence from shared raters or authors. The same experts rate multiple stories and non-experts overlap across stories; repeated writers may also induce dependence. The intervals are therefore conditional model-based summaries and should not be overinterpreted as population certainty. The bounded ordinal scores and the different expert/non-expert aggregation methods are additional interpretation limits.

The exact remote dataset revision is not established by the local Parquet checksum. Local comparisons use the checksum-pinned repository CSVs. The exact pinned raw non-expert file is unavailable, so full raw-list reconciliation remains outside these checks. Existing personal-rating and source-check histories retain their original attribution.

## Reproducibility and verification

Producing script: src/01_analyze_human_ratings.py. Run from the project root:

``` powershell
& .\.venv-my-analysis\Scripts\python.exe -B -I -X utf8 .\src\01_analyze_human_ratings.py
```

Input file hashes, source commit, script hash, installed versions and artifact hashes are in analysis_manifest.json. All reported numerical result cells are generated from CSV tables and listed in report_number_trace.csv. Internal check results are in sanity_checks.csv. Separately implemented assistant checks and repeated-run comparisons are recorded in verification/human_ratings_verification.json after running scripts/verify_human_ratings.py; those assistant checks are not Arianna's independent check.

The supervised guided session, separate clean autonomous session, fresh-session rerun and Arianna's independent headline calculation are not claimed complete. They require separate evidence and Arianna's participation. No AI scoring or new external model calls were used.

## Selection and preparation record

| step | before | after | unit | reason |
|----|----|----|----|----|
| documented overlap | 273 | 273 | stories | filtered nonexpert IDs shared with autometric IDs |
| autometric overlap diagnostic | 431 | 273 | records | check DSI on target IDs; no DSI-based new exclusions |
| expert test-account exclusion | 1078 | 1030 | records | documented source test-account rule |
| expert missing-creativity exclusion | 1030 | 958 | records | repository rule excludes missing/NULL creativity; not a completed-status rule |
| expert ID mapping | 958 | 958 | records | one-to-one source story mapping; retain all cleaned records |
| expert target-pool selection | 958 | 546 | records | retain the approved shared IDs |
| nonexpert target-pool selection | 1365 | 1365 | records | retain the approved shared IDs |
| join story rating summaries | 273 | 273 | stories | one expert mean and one nonexpert median for each shared story |
| attach actual origins | 273 | 273 | stories | source human/AI origin; never use authorship guesses |
| descriptive group expert_mean/human | 273 | 132 | stories | report the two actual-origin groups without changing eligibility |
| descriptive group expert_mean/ai | 273 | 141 | stories | report the two actual-origin groups without changing eligibility |
| descriptive group nonexpert_median/human | 273 | 132 | stories | report the two actual-origin groups without changing eligibility |
| descriptive group nonexpert_median/ai | 273 | 141 | stories | report the two actual-origin groups without changing eligibility |

## Source documentation

The local source manifest fixes repository commit e0a187cd9a54c7a7772ace4c655526efd23bacea. The documented source cleaning excludes the test account and missing creativity; the source analysis summarizes experts by mean and non-experts by median. The detailed cleaning and verification history is preserved in data/README.md, verification/dataset_audit.txt and verification/first_report_checks.csv. No existing audit output is overwritten by this analysis.

Source links already recorded in the project: [repository snapshot](https://github.com/mismayil/creative-story-gen/tree/e0a187cd9a54c7a7772ace4c655526efd23bacea), [dataset card](https://huggingface.co/datasets/mismayil/creative_story_generation_dataset), and [source study](https://arxiv.org/abs/2411.02316). This local run did not retrieve these websites.
