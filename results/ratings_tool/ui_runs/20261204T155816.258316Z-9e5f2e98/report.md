# Ratings analysis

Each item receives equal weight within its panel. Group contrasts use OLS with HC3 standard errors and normal 95% intervals. Pairwise agreement averages actual rater pairs within each item before averaging across eligible items.

The distribution plot shows quartiles and observed ranges. Crosses in the contrast plot mark estimates whose intervals are unavailable.

![Item rating distributions](distributions.png)

![Differences from baseline](baseline_differences.png)

## Descriptives

| rater_group | group | n_items | mean | sd | median | q1 | q3 | minimum | maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| crowd | BertGeneration | 96 | 2.0902778 | 0.56708791 | 2 | 1.6666667 | 2.3333333 | 1 | 4.3333333 |
| crowd | CTRL | 96 | 1.9340278 | 0.59749926 | 2 | 1.6666667 | 2.3333333 | 1 | 4 |
| crowd | Fusion | 96 | 1.71875 | 0.5305368 | 1.6666667 | 1.3333333 | 2 | 1 | 3.3333333 |
| crowd | GPT | 96 | 2.1284722 | 0.57301866 | 2 | 1.6666667 | 2.4166667 | 1 | 3.6666667 |
| crowd | GPT-2 | 96 | 2.2083333 | 0.53911342 | 2 | 1.9166667 | 2.6666667 | 1 | 3.6666667 |
| crowd | GPT-2 (tag) | 96 | 2.2152778 | 0.63977183 | 2 | 1.6666667 | 2.6666667 | 1 | 4.3333333 |
| crowd | HINT | 96 | 1.5555556 | 0.5378464 | 1.5 | 1 | 2 | 1 | 3 |
| crowd | Human | 96 | 3.1527778 | 0.7767328 | 3 | 2.6666667 | 3.6666667 | 1.6666667 | 4.6666667 |
| crowd | RoBERTa | 96 | 2.125 | 0.66005493 | 2 | 1.6666667 | 2.3333333 | 1 | 4.3333333 |
| crowd | TD-VAE | 96 | 2.0972222 | 0.53402733 | 2 | 1.6666667 | 2.3333333 | 1 | 4 |
| crowd | XLNet | 96 | 1.9548611 | 0.51326222 | 2 | 1.6666667 | 2.3333333 | 1 | 3.3333333 |

## Baseline contrasts

| rater_group | group | baseline_group | n_items | baseline_intercept | estimate | hc3_se | ci95_low | ci95_high | r_squared | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| crowd | BertGeneration | Human | 1056 | 3.1527778 | -1.0625 | 0.098670239 | -1.2558901 | -0.86910988 | 0.29812671 | ok |
| crowd | CTRL | Human | 1056 | 3.1527778 | -1.21875 | 0.10054165 | -1.415808 | -1.021692 | 0.29812671 | ok |
| crowd | Fusion | Human | 1056 | 3.1527778 | -1.4340278 | 0.096506511 | -1.6231771 | -1.2448785 | 0.29812671 | ok |
| crowd | GPT | Human | 1056 | 3.1527778 | -1.0243056 | 0.099030257 | -1.2184013 | -0.83020982 | 0.29812671 | ok |
| crowd | GPT-2 | Human | 1056 | 3.1527778 | -0.94444444 | 0.097005541 | -1.1345718 | -0.75431708 | 0.29812671 | ok |
| crowd | GPT-2 (tag) | Human | 1056 | 3.1527778 | -0.9375 | 0.10324329 | -1.1398531 | -0.73514687 | 0.29812671 | ok |
| crowd | HINT | Human | 1056 | 3.1527778 | -1.5972222 | 0.096931478 | -1.7872044 | -1.40724 | 0.29812671 | ok |
| crowd | RoBERTa | Human | 1056 | 3.1527778 | -1.0277778 | 0.10457867 | -1.2327482 | -0.82280735 | 0.29812671 | ok |
| crowd | TD-VAE | Human | 1056 | 3.1527778 | -1.0555556 | 0.096708952 | -1.2451016 | -0.86600949 | 0.29812671 | ok |
| crowd | XLNet | Human | 1056 | 3.1527778 | -1.1979167 | 0.095518086 | -1.3851287 | -1.0107047 | 0.29812671 | ok |

## Within-panel agreement

| rater_group | n_items | actual_raters | pair_comparisons | exact_match_percent | mean_absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| crowd | 1056 | 22 | 3168 | 26.893939 | 1.2468434 | ok |

## Shared-item interaction

Each interaction is the comparison panel’s gap minus the reference panel’s gap, using the same items in both panels. Intervals use item-clustered standard errors with a finite-sample correction and normal 95% critical values. The panel analyses above use all valid items.

Skipped because the data contain fewer than two rater groups.

### Items rated by only one panel

| group | all_items | shared_items | only_one_panel_items |
| --- | --- | --- | --- |
| BertGeneration | 96 | 0 | 96 |
| CTRL | 96 | 0 | 96 |
| Fusion | 96 | 0 | 96 |
| GPT | 96 | 0 | 96 |
| GPT-2 | 96 | 0 | 96 |
| GPT-2 (tag) | 96 | 0 | 96 |
| HINT | 96 | 0 | 96 |
| Human | 96 | 0 | 96 |
| RoBERTa | 96 | 0 | 96 |
| TD-VAE | 96 | 0 | 96 |
| XLNet | 96 | 0 | 96 |

## Row counts

| step | before | after | unit | reason | item_group | excluded_items |
| --- | --- | --- | --- | --- | --- | --- |
| Rater exclusions | 3168 | 3168 | rating rows | Apply configured rater exclusions. | — | — |
| Missing ratings | 3168 | 3168 | rating rows | Keep rows with a recorded rating. | — | — |
| Panel 1 | 3168 | 3168 | rating rows | Use the retained ratings for this rater group. | — | — |
| Item aggregation | 3168 | 1056 | rows | Summarize ratings within items for equal item weights. | — | — |
| Descriptive group 1 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 2 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 3 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 4 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 5 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 6 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 7 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 8 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 9 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 10 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Descriptive group 11 | 1056 | 96 | item rows | Summarize this item group within the panel. | — | — |
| Agreement eligibility | 1056 | 1056 | items | Use items with at least two actual raters for pairwise agreement. | — | — |
| Interaction global coverage, group 1 | 96 | 0 | items | Count items excluded because only one rater group rated them. | BertGeneration | 96 |
| Interaction global coverage, group 2 | 96 | 0 | items | Count items excluded because only one rater group rated them. | CTRL | 96 |
| Interaction global coverage, group 3 | 96 | 0 | items | Count items excluded because only one rater group rated them. | Fusion | 96 |
| Interaction global coverage, group 4 | 96 | 0 | items | Count items excluded because only one rater group rated them. | GPT | 96 |
| Interaction global coverage, group 5 | 96 | 0 | items | Count items excluded because only one rater group rated them. | GPT-2 | 96 |
| Interaction global coverage, group 6 | 96 | 0 | items | Count items excluded because only one rater group rated them. | GPT-2 (tag) | 96 |
| Interaction global coverage, group 7 | 96 | 0 | items | Count items excluded because only one rater group rated them. | HINT | 96 |
| Interaction global coverage, group 8 | 96 | 0 | items | Count items excluded because only one rater group rated them. | Human | 96 |
| Interaction global coverage, group 9 | 96 | 0 | items | Count items excluded because only one rater group rated them. | RoBERTa | 96 |
| Interaction global coverage, group 10 | 96 | 0 | items | Count items excluded because only one rater group rated them. | TD-VAE | 96 |
| Interaction global coverage, group 11 | 96 | 0 | items | Count items excluded because only one rater group rated them. | XLNet | 96 |
