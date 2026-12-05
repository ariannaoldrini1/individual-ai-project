# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | ai | 5 | 3.5333333 | 0.2981424 | 3.6666667 | 3.6666667 | 3.6666667 | 3 | 3.6666667 |
| expert | human | 5 | 2 | 0 | 2 | 2 | 2 | 2 | 2 |
| nonexpert | ai | 5 | 3.8 | 0.27386128 | 4 | 3.5 | 4 | 3.5 | 4 |
| nonexpert | human | 5 | 3.2 | 0.27386128 | 3 | 3 | 3.5 | 3 | 3.5 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | ai | human | 10 | 2 | 1.5333333 | 0.1490712 | 1.2411592 | 1.8255075 | 0.942959 | ok |
| nonexpert | ai | human | 10 | 3.2 | 0.6 | 0.19364917 | 0.22045461 | 0.97954539 | 0.6 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| expert | 10 | 3 | 28 | 13.333333 | 2.1333333 | ok |
| nonexpert | 4 | 2 | 4 | 0 | 1 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

| rater_group | reference_rater_group | group | baseline_group | matched_group_items | matched_baseline_items | model_items | stacked_rows | estimate | clustered_se | ci95_low | ci95_high | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | nonexpert | ai | human | 5 | 5 | 10 | 20 | 0.93333333 | 0.25398065 | 0.4355404 | 1.4311263 | ok |

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| ai | 5 | 5 | 0 |
| human | 5 | 5 | 0 |

### Matched coverage by comparison

| rater_group | reference_rater_group | group | candidate_items | matched_items | excluded_items |
| --- | --- | --- | --- | --- | --- |
| expert | nonexpert | ai | 5 | 5 | 0 |
| expert | nonexpert | human | 5 | 5 | 0 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items | rater_group | reference_rater_group |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 44 | 44 | rating rows | Apply configured rater exclusions. | — | — | — | — |
| Missing ratings | 44 | 43 | rating rows | Keep rows with a recorded rating. | — | — | — | — |
| Panel 1 | 43 | 29 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 29 | 10 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 10 | 5 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 10 | 5 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 10 | 10 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 2 | 43 | 14 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 14 | 10 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 10 | 5 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 10 | 5 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 10 | 4 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Interaction global coverage, group 1 | 5 | 5 | items | Count items excluded because only one rater group rated them. | ai | 0 | — | — |
| Interaction global coverage, group 2 | 5 | 5 | items | Count items excluded because only one rater group rated them. | human | 0 | — | — |
| Interaction comparison coverage, group 1 | 5 | 5 | items | Require the same items in both comparison panels. | ai | 0 | expert | nonexpert |
| Interaction comparison coverage, group 2 | 5 | 5 | items | Require the same items in both comparison panels. | human | 0 | expert | nonexpert |
| Interaction matched summaries | 20 | 20 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 20 | 20 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
