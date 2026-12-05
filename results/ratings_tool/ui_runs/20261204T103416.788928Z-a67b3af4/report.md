# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha | ai | 2 | 4.2 | 0.21213203 | 4.2 | 4.125 | 4.275 | 4.05 | 4.35 |
| alpha | human | 2 | 3.15 | 0.14142136 | 3.15 | 3.1 | 3.2 | 3.05 | 3.25 |
| beta | ai | 2 | 3.95 | 0.14142136 | 3.95 | 3.9 | 4 | 3.85 | 4.05 |
| beta | human | 2 | 3.25 | 0.14142136 | 3.25 | 3.2 | 3.3 | 3.15 | 3.35 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha | ai | human | 4 | 3.15 | 1.05 | 0.25495098 | 0.55030527 | 1.5496947 | 0.94432548 | ok |
| beta | ai | human | 4 | 3.25 | 0.7 | 0.2 | 0.3080072 | 1.0919928 | 0.9245283 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| alpha | 4 | 2 | 4 | 0 | 0.1 | ok |
| beta | 4 | 2 | 4 | 0 | 0.1 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

| rater_group | reference_rater_group | group | baseline_group | matched_group_items | matched_baseline_items | model_items | stacked_rows | estimate | clustered_se | ci95_low | ci95_high | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| beta | alpha | ai | human | 2 | 2 | 4 | 8 | -0.35 | 0.054006172 | -0.45585015 | -0.24414985 | ok |

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| ai | 2 | 2 | 0 |
| human | 2 | 2 | 0 |

### Matched coverage by comparison

| rater_group | reference_rater_group | group | candidate_items | matched_items | excluded_items |
| --- | --- | --- | --- | --- | --- |
| beta | alpha | ai | 2 | 2 | 0 |
| beta | alpha | human | 2 | 2 | 0 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items | rater_group | reference_rater_group |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 16 | 16 | rating rows | Apply configured rater exclusions. | — | — | — | — |
| Missing ratings | 16 | 16 | rating rows | Keep rows with a recorded rating. | — | — | — | — |
| Panel 1 | 16 | 8 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 8 | 4 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 4 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 4 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 4 | 4 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 2 | 16 | 8 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 8 | 4 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 4 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 4 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 4 | 4 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Interaction global coverage, group 1 | 2 | 2 | items | Count items excluded because only one rater group rated them. | ai | 0 | — | — |
| Interaction global coverage, group 2 | 2 | 2 | items | Count items excluded because only one rater group rated them. | human | 0 | — | — |
| Interaction comparison coverage, group 1 | 2 | 2 | items | Require the same items in both comparison panels. | ai | 0 | beta | alpha |
| Interaction comparison coverage, group 2 | 2 | 2 | items | Require the same items in both comparison panels. | human | 0 | beta | alpha |
| Interaction matched summaries | 8 | 8 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 8 | 8 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
