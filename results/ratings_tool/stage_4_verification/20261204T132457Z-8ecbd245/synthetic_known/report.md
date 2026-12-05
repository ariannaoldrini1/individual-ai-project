# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| focal | base | 100 | 3.2039772 | 0.14593316 | 3.2151388 | 3.0857745 | 3.3175818 | 2.8963573 | 3.4710048 |
| focal | target_a | 100 | 4.1914399 | 0.12318245 | 4.1954694 | 4.1111177 | 4.2873613 | 3.8905543 | 4.471374 |
| focal | target_b | 100 | 2.4020431 | 0.12841704 | 2.3997009 | 2.3047286 | 2.4943087 | 2.1265745 | 2.6573998 |
| reference | base | 100 | 3.0008703 | 0.13870351 | 3.0075719 | 2.8824878 | 3.1205631 | 2.7329612 | 3.3015791 |
| reference | target_a | 100 | 3.5762139 | 0.10874024 | 3.5719436 | 3.4919481 | 3.6696424 | 3.3701284 | 3.7897865 |
| reference | target_b | 100 | 2.48701 | 0.1306894 | 2.4798148 | 2.3876833 | 2.5830068 | 2.2510045 | 2.7518141 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| focal | target_a | base | 300 | 3.2039772 | 0.98746263 | 0.019193434 | 0.9498442 | 1.0250811 | 0.96839823 | ok |
| focal | target_b | base | 300 | 3.2039772 | -0.80193413 | 0.019536917 | -0.84022579 | -0.76364248 | 0.96839823 | ok |
| reference | target_a | base | 300 | 3.0008703 | 0.57534356 | 0.017713519 | 0.5406257 | 0.61006142 | 0.92570019 | ok |
| reference | target_b | base | 300 | 3.0008703 | -0.51386035 | 0.019153391 | -0.55140031 | -0.4763204 | 0.92570019 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| focal | 300 | 3 | 900 | 0 | 0.065636118 | ok |
| reference | 300 | 3 | 900 | 0 | 0.068623308 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

| rater_group | reference_rater_group | group | baseline_group | matched_group_items | matched_baseline_items | model_items | stacked_rows | estimate | clustered_se | ci95_low | ci95_high | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| focal | reference | target_a | base | 100 | 100 | 300 | 600 | 0.41211908 | 0.012579646 | 0.38746342 | 0.43677473 | ok |
| focal | reference | target_b | base | 100 | 100 | 300 | 600 | -0.28807378 | 0.013041886 | -0.31363541 | -0.26251215 | ok |

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| base | 100 | 100 | 0 |
| target_a | 100 | 100 | 0 |
| target_b | 100 | 100 | 0 |

### Matched coverage by comparison

| rater_group | reference_rater_group | group | candidate_items | matched_items | excluded_items |
| --- | --- | --- | --- | --- | --- |
| focal | reference | base | 100 | 100 | 0 |
| focal | reference | target_a | 100 | 100 | 0 |
| focal | reference | target_b | 100 | 100 | 0 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items | rater_group | reference_rater_group |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 1800 | 1800 | rating rows | Apply configured rater exclusions. | — | — | — | — |
| Missing ratings | 1800 | 1800 | rating rows | Keep rows with a recorded rating. | — | — | — | — |
| Panel 1 | 1800 | 900 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 900 | 300 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 3 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 300 | 300 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 2 | 1800 | 900 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 900 | 300 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 3 | 300 | 100 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 300 | 300 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Interaction global coverage, group 1 | 100 | 100 | items | Count items excluded because only one rater group rated them. | base | 0 | — | — |
| Interaction global coverage, group 2 | 100 | 100 | items | Count items excluded because only one rater group rated them. | target_a | 0 | — | — |
| Interaction global coverage, group 3 | 100 | 100 | items | Count items excluded because only one rater group rated them. | target_b | 0 | — | — |
| Interaction comparison coverage, group 1 | 100 | 100 | items | Require the same items in both comparison panels. | base | 0 | focal | reference |
| Interaction comparison coverage, group 2 | 100 | 100 | items | Require the same items in both comparison panels. | target_a | 0 | focal | reference |
| Interaction comparison coverage, group 3 | 100 | 100 | items | Require the same items in both comparison panels. | target_b | 0 | focal | reference |
| Interaction matched summaries | 600 | 600 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 600 | 600 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
