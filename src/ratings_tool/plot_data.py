"""Analysis inputs for the redesigned app's two plots."""

import numpy as np
import pandas as pd

from .analysis import Z95
from .inputs import DOT_MINIMUM_DEFAULT, DOT_MINIMUM_KEY

REVERSAL = "reversal_means.csv"
GAPS = "rater_gaps.csv"
ELIGIBILITY = "rater_gap_coverage.csv"
PLOT_TABLES = frozenset((REVERSAL, GAPS, ELIGIBILITY))


def build_plot_data(ratings, descriptions, contrasts, config):
    means = descriptions[["rater_group", "group", "n_items", "mean"]].copy()
    enough_items = means.n_items.where(means.n_items > 1)
    margin = Z95 * descriptions.sd / np.sqrt(enough_items - 1)
    means["ci95_low"] = means["mean"] - margin
    means["ci95_high"] = means["mean"] + margin
    minimum = config.get(DOT_MINIMUM_KEY, DOT_MINIMUM_DEFAULT)
    gaps, coverage = [], []
    have_raters = "rater_id" in ratings
    panels = {}
    if have_raters:
        for panel, raw in ratings.groupby("rater_group", sort=True):
            profiles = raw.groupby(["rater_id", "group"], sort=True).rating.agg(["size", "mean"])
            panels[panel] = (profiles["size"].unstack(fill_value=0), profiles["mean"].unstack())
    for row in contrasts.itertuples(index=False):
        context = dict(rater_group=row.rater_group, group=row.group, baseline_group=row.baseline_group)
        if not have_raters:
            coverage.append(dict(**context, minimum=minimum, candidate_raters=None,
                                 qualified_raters=None, excluded_raters=None,
                                 reason="Rater IDs were not mapped."))
            continue
        counts, averages = panels[row.rater_group]
        eligible = counts[row.group].ge(minimum) & counts[row.baseline_group].ge(minimum)
        differences = (averages[row.group] - averages[row.baseline_group]).loc[eligible].sort_values()
        # Assign display codes per contrast in gap order. No persistent cross-contrast linkage.
        gaps.extend(dict(**context, anonymous_code=f"dot-{index:04d}", gap=gap)
                    for index, gap in enumerate(differences, 1))
        total, qualified = len(counts), len(differences)
        reason = "Require the minimum retained rating count in both item groups."
        print(f"Rater dot eligibility: {total} -> {qualified} raters. {reason}", flush=True)
        coverage.append(dict(**context, minimum=minimum, candidate_raters=total,
                             qualified_raters=qualified, excluded_raters=total - qualified, reason=reason))
    keys = ["rater_group", "group", "baseline_group"]
    return {
        REVERSAL: means,
        GAPS: pd.DataFrame(gaps, columns=[*keys, "anonymous_code", "gap"]),
        ELIGIBILITY: pd.DataFrame(coverage, columns=[
            *keys, "minimum", "candidate_raters", "qualified_raters", "excluded_raters", "reason",
        ]),
    }
