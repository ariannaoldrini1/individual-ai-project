# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | ai | 141 | 2.3758865 | 0.55147862 | 2.5 | 2 | 2.5 | 1.5 | 4 |
| expert | human | 132 | 3.6060606 | 0.78153866 | 3.5 | 3 | 4 | 1.5 | 5 |
| nonexpert | ai | 141 | 3.6453901 | 0.77583827 | 4 | 3 | 4 | 2 | 5 |
| nonexpert | human | 132 | 2.4545455 | 0.76531325 | 2 | 2 | 3 | 1 | 4 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | ai | human | 273 | 3.6060606 | -1.2301741 | 0.082673838 | -1.3922118 | -1.0681363 | 0.45698909 | ok |
| nonexpert | ai | human | 273 | 2.4545455 | 1.1908446 | 0.093650895 | 1.0072922 | 1.374397 | 0.37520087 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| expert | 273 | 2 | 273 | 37.362637 | 0.82051282 | ok |
| nonexpert | 273 | 90 | 2730 | 28.717949 | 1.0747253 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

| rater_group | reference_rater_group | group | baseline_group | matched_group_items | matched_baseline_items | model_items | stacked_rows | estimate | clustered_se | ci95_low | ci95_high | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expert | nonexpert | ai | human | 141 | 132 | 273 | 546 | -2.4210187 | 0.11909296 | -2.6544366 | -2.1876008 | ok |

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| ai | 141 | 141 | 0 |
| human | 132 | 132 | 0 |

### Matched coverage by comparison

| rater_group | reference_rater_group | group | candidate_items | matched_items | excluded_items |
| --- | --- | --- | --- | --- | --- |
| expert | nonexpert | ai | 141 | 141 | 0 |
| expert | nonexpert | human | 132 | 132 | 0 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items | rater_group | reference_rater_group |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 1911 | 1911 | rating rows | Apply configured rater exclusions. | — | — | — | — |
| Missing ratings | 1911 | 1911 | rating rows | Keep rows with a recorded rating. | — | — | — | — |
| Panel 1 | 1911 | 546 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 546 | 273 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 273 | 141 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 273 | 132 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 273 | 273 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Panel 2 | 1911 | 1365 | rating rows | Use the retained ratings for this rater group. | — | — | — | — |
| Item aggregation | 1365 | 273 | rows | Summarize ratings within items for equal item weights. | — | — | — | — |
| Descriptive group 1 | 273 | 141 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Descriptive group 2 | 273 | 132 | item rows | Summarize this item group within the panel. | — | — | — | — |
| Agreement eligibility | 273 | 273 | items | Use items with at least two actual raters for pairwise agreement. | — | — | — | — |
| Interaction global coverage, group 1 | 141 | 141 | items | Count items excluded because only one rater group rated them. | ai | 0 | — | — |
| Interaction global coverage, group 2 | 132 | 132 | items | Count items excluded because only one rater group rated them. | human | 0 | — | — |
| Interaction comparison coverage, group 1 | 141 | 141 | items | Require the same items in both comparison panels. | ai | 0 | expert | nonexpert |
| Interaction comparison coverage, group 2 | 132 | 132 | items | Require the same items in both comparison panels. | human | 0 | expert | nonexpert |
| Interaction matched summaries | 546 | 546 | item-summary rows | Use the same items in both panels. | — | — | — | — |
| Interaction fit eligibility | 546 | 546 | item-summary rows | Fit the baseline and groups with at least two matched items. | — | — | — | — |
