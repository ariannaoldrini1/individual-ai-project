# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha | base | 3 | 3.6666667 | 1.2583057 | 3.5 | 3 | 4.25 | 2.5 | 5 |
| alpha | rare | 2 | 3 | 0.70710678 | 3 | 2.75 | 3.25 | 2.5 | 3.5 |
| alpha | target | 3 | 3.1666667 | 0.57735027 | 3.5 | 3 | 3.5 | 2.5 | 3.5 |
| beta | base | 3 | 3.5 | 1 | 3.5 | 3 | 4 | 2.5 | 4.5 |
| beta | rare | 1 | 4 | — | 4 | 4 | 4 | 4 | 4 |
| beta | target | 3 | 3.1666667 | 0.57735027 | 3.5 | 3 | 3.5 | 2.5 | 3.5 |
| gamma | base | 3 | 3.8333333 | 0.57735027 | 3.5 | 3.5 | 4 | 3.5 | 4.5 |
| gamma | rare | 2 | 3 | 0.70710678 | 3 | 2.75 | 3.25 | 2.5 | 3.5 |
| gamma | target | 3 | 3.6666667 | 0.76376262 | 3.5 | 3.25 | 4 | 3 | 4.5 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha | rare | base | 8 | 3.6666667 | -0.66666667 | 1.1365151 | -2.8941954 | 1.5608621 | 0.1278826 | ok |
| alpha | target | base | 8 | 3.6666667 | -0.5 | 0.97894501 | -2.418697 | 1.418697 | 0.1278826 | ok |
| beta | rare | base | 7 | 3.5 | 0.5 | — | — | — | 0.17037037 | HC3 unavailable for a singleton group in this contrast. |
| beta | target | base | 7 | 3.5 | -0.33333333 | 0.81649658 | -1.9336372 | 1.2669706 | 0.17037037 | ok |
| gamma | rare | base | 8 | 3.8333333 | -0.83333333 | 0.81649658 | -2.4336372 | 0.76697056 | 0.27508091 | ok |
| gamma | target | base | 8 | 3.8333333 | -0.16666667 | 0.6770032 | -1.4935686 | 1.1602352 | 0.27508091 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| alpha | 7 | 2 | 7 | 0 | 1.5714286 | ok |
| beta | 6 | 2 | 6 | 0 | 1.6666667 | ok |
| gamma | 7 | 2 | 7 | 0 | 1.8571429 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

| rater_group | reference_rater_group | group | baseline_group | matched_group_items | matched_baseline_items | model_items | stacked_rows | estimate | clustered_se | ci95_low | ci95_high | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| beta | alpha | rare | base | 1 | 2 | — | — | — | — | — | — | Skipped because the item group has fewer than two matched items. |
| beta | alpha | target | base | 2 | 2 | 4 | 8 | 1.25 | 1.1133658 | -0.93215681 | 3.4321568 | ok |
| gamma | alpha | rare | base | 1 | 2 | — | — | — | — | — | — | Skipped because the item group has fewer than two matched items. |
| gamma | alpha | target | base | 2 | 2 | 4 | 8 | 4.4408921e-16 | 1.5275252 | -2.9938944 | 2.9938944 | ok |

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| base | 4 | 4 | 0 |
| rare | 3 | 2 | 1 |
| target | 4 | 4 | 0 |

### Matched coverage by comparison

| rater_group | reference_rater_group | group | candidate_items | matched_items | excluded_items |
| --- | --- | --- | --- | --- | --- |
| beta | alpha | base | 4 | 2 | 2 |
| beta | alpha | rare | 2 | 1 | 1 |
| beta | alpha | target | 4 | 2 | 2 |
| gamma | alpha | base | 4 | 2 | 2 |
| gamma | alpha | rare | 3 | 1 | 2 |
| gamma | alpha | target | 4 | 2 | 2 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items | rater_group | reference_rater_group |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 46 | 46 | rating rows | Apply configured rater exclusions. | — | — | — | — |
| Missing ratings | 46 | 43 | rating rows | Keep rows with a recorded rating. | — | — | — | — |
| Panel 1 | 43 | 15 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 15 | 8 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 8 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 8 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 3 | 8 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 8 | 7 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 2 | 43 | 13 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 13 | 7 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 7 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 7 | 1 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 3 | 7 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 7 | 6 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 3 | 43 | 15 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 15 | 8 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 8 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 8 | 2 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 3 | 8 | 3 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 8 | 7 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Interaction global coverage, group 1 | 4 | 4 | items | Count items excluded because only one rater group rated them. | base | 0 | — | — |
| Interaction global coverage, group 2 | 3 | 2 | items | Count items excluded because only one rater group rated them. | rare | 1 | — | — |
| Interaction global coverage, group 3 | 4 | 4 | items | Count items excluded because only one rater group rated them. | target | 0 | — | — |
| Interaction comparison coverage, group 1 | 4 | 2 | items | Require the same items in both comparison panels. | base | 2 | beta | alpha |
| Interaction comparison coverage, group 2 | 2 | 1 | items | Require the same items in both comparison panels. | rare | 1 | beta | alpha |
| Interaction comparison coverage, group 3 | 4 | 2 | items | Require the same items in both comparison panels. | target | 2 | beta | alpha |
| Interaction matched summaries | 15 | 10 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 10 | 8 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
| Interaction comparison coverage, group 1 | 4 | 2 | items | Require the same items in both comparison panels. | base | 2 | gamma | alpha |
| Interaction comparison coverage, group 2 | 3 | 1 | items | Require the same items in both comparison panels. | rare | 2 | gamma | alpha |
| Interaction comparison coverage, group 3 | 4 | 2 | items | Require the same items in both comparison panels. | target | 2 | gamma | alpha |
| Interaction matched summaries | 16 | 10 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 10 | 8 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
