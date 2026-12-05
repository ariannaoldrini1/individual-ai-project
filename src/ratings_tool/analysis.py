"""Equal-item-weight summaries, regressions, and agreement."""

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import norm
import statsmodels.api as sm

Z95 = norm.ppf(0.975)


def describe(items, panel, groups, audit):
    rows = []
    for number, (group, values) in enumerate(groups.items(), 1):
        audit.step(f"Descriptive group {number}", len(items), len(values), "item rows",
                   "Summarize this item group within the panel.")
        rows.append(dict(rater_group=panel, group=group, n_items=len(values),
                         mean=values.mean(), sd=values.std(ddof=1), median=values.median(),
                         q1=values.quantile(.25), q3=values.quantile(.75),
                         minimum=values.min(), maximum=values.max()))
    return rows


def regress(items, panel, groups, baseline):
    contrasts = [group for group in groups if group != baseline]
    outcome = items.item_summary.to_numpy(dtype=float)
    design = sm.add_constant(np.column_stack([items.group.eq(group).to_numpy(dtype=float)
                                              for group in contrasts]), has_constant="add")
    fit = sm.OLS(outcome, design).fit()
    has_singleton = any(len(values) == 1 for values in groups.values())
    if not has_singleton:
        hc3 = fit.get_robustcov_results(cov_type="HC3", use_t=False)
    r_squared = fit.rsquared if np.ptp(outcome) else np.nan
    rows = []
    for index, group in enumerate(contrasts, 1):
        status = "ok"
        estimate = fit.params[index]
        if not has_singleton:
            se = hc3.bse[index]
            low, high = hc3.conf_int()[index]
        elif len(groups[baseline]) == 1 or len(groups[group]) == 1:
            se = low = high = np.nan
            status = "HC3 unavailable for a singleton group in this contrast."
        else:
            # For a saturated group model, each cell mean has its own HC3 variance.
            # A singleton in a different cell has no weight in this contrast.
            se = np.sqrt(sum(values.var(ddof=1) / (len(values) - 1)
                             for values in (groups[baseline], groups[group])))
            low, high = estimate - Z95 * se, estimate + Z95 * se
        rows.append(dict(rater_group=panel, group=group, baseline_group=baseline,
                         n_items=len(items), baseline_intercept=fit.params[0],
                         estimate=estimate, hc3_se=se, ci95_low=low, ci95_high=high,
                         r_squared=r_squared, status=status))
    return rows


def agreement(ratings, panel, audit):
    if "rater_id" not in ratings:
        return dict(rater_group=panel, status="Skipped because no rater ID is mapped.")
    pairs_per_item = []
    for _, item in ratings.groupby("item_id", sort=True):
        pairs = [(abs(left - right)) for left, right in combinations(item.rating, 2)]
        if pairs:
            pairs_per_item.append((len(pairs), np.mean(np.equal(pairs, 0)), np.mean(pairs)))
    audit.step("Agreement eligibility", ratings.item_id.nunique(), len(pairs_per_item),
               "items", "Use items with at least two actual raters for pairwise agreement.")
    if not pairs_per_item:
        return dict(rater_group=panel, n_items=0, actual_raters=ratings.rater_id.nunique(),
                    pair_comparisons=0, status="Skipped because no within-item pairs exist.")
    counts, matches, differences = zip(*pairs_per_item)
    return dict(rater_group=panel, n_items=len(counts), actual_raters=ratings.rater_id.nunique(),
                pair_comparisons=sum(counts), exact_match_percent=100 * np.mean(matches),
                mean_absolute_difference=np.mean(differences), status="ok")


def analyze(frame, config, audit):
    summaries, descriptions, regressions, agreements = [], [], [], []
    baseline = config["baseline_group"]
    for number, (panel, ratings) in enumerate(frame.groupby("rater_group", sort=True), 1):
        audit.step(f"Panel {number}", len(frame), len(ratings), "rating rows",
                   "Use the retained ratings for this rater group.")
        items = ratings.groupby(["item_id", "group"], sort=True, as_index=False).rating.agg(
            config["aggregation"][panel]
        ).rename(columns={"rating": "item_summary"})
        audit.step("Item aggregation", len(ratings), len(items), "rows",
                   "Summarize ratings within items for equal item weights.")
        groups = {group: group_items.item_summary
                  for group, group_items in items.groupby("group", sort=True)}
        summaries.append(items.assign(rater_group=panel))
        descriptions.extend(describe(items, panel, groups, audit))
        regressions.extend(regress(items, panel, groups, baseline))
        agreements.append(agreement(ratings, panel, audit))
    return pd.concat(summaries, ignore_index=True), {
        "descriptives.csv": pd.DataFrame(descriptions),
        "regressions.csv": pd.DataFrame(regressions),
        "agreement.csv": pd.DataFrame(agreements, columns=[
            "rater_group", "n_items", "actual_raters", "pair_comparisons",
            "exact_match_percent", "mean_absolute_difference", "status",
        ]),
    }
