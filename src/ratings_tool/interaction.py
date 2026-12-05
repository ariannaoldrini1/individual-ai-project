"""Differences between item-group gaps on matched panel data."""

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .inputs import AnalysisError

FIELDS = [
    "rater_group", "reference_rater_group", "group", "baseline_group",
    "matched_group_items", "matched_baseline_items", "model_items", "stacked_rows",
    "estimate", "clustered_se", "ci95_low", "ci95_high", "status",
]


def interaction_coverage(summaries, audit):
    counts = summaries.groupby(["group", "item_id"], sort=True).size()
    rows = []
    for number, (group, sizes) in enumerate(counts.groupby(level="group"), 1):
        shared = int(sizes.ge(2).sum())
        excluded = len(sizes) - shared
        audit.step(f"Interaction global coverage, group {number}", len(sizes), shared, "items",
                   "Count items excluded because only one rater group rated them.",
                   item_group=group, excluded_items=excluded)
        rows.append(dict(group=group, all_items=len(sizes), shared_items=shared,
                         only_one_panel_items=excluded))
    return pd.DataFrame(rows)


def compare_coverage(reference, focal, reference_name, focal_name, audit):
    rows = []
    for number, group in enumerate(sorted(set(reference.group) | set(focal.group)), 1):
        reference_ids = set(reference.loc[reference.group.eq(group), "item_id"])
        focal_ids = set(focal.loc[focal.group.eq(group), "item_id"])
        candidates = reference_ids | focal_ids
        matched = reference_ids & focal_ids
        excluded = len(candidates) - len(matched)
        audit.step(f"Interaction comparison coverage, group {number}", len(candidates),
                   len(matched), "items", "Require the same items in both comparison panels.",
                   item_group=group, rater_group=focal_name, reference_rater_group=reference_name,
                   excluded_items=excluded)
        rows.append(dict(rater_group=focal_name, reference_rater_group=reference_name, group=group,
                         candidate_items=len(candidates), matched_items=len(matched),
                         excluded_items=excluded))
    return rows


def fit_matched(reference, focal, reference_name, focal_name, baseline, coverage, audit):
    counts = {row["group"]: row["matched_items"] for row in coverage}
    groups = [group for group in counts if group != baseline]
    estimates = [dict(rater_group=focal_name, reference_rater_group=reference_name,
                      group=group, baseline_group=baseline, matched_group_items=counts[group],
                      matched_baseline_items=counts[baseline]) for group in groups]
    eligible = []
    for row in estimates:
        if counts[baseline] < 2:
            row["status"] = "Skipped because the baseline has fewer than two matched items."
        elif counts[row["group"]] < 2:
            row["status"] = "Skipped because the item group has fewer than two matched items."
        else:
            eligible.append(row)
    if not eligible:
        return estimates

    stacked = pd.concat([reference, focal], ignore_index=True)
    matched_ids = set(reference.item_id) & set(focal.item_id)
    matched = audit.select(stacked, stacked.item_id.isin(matched_ids),
                           "Interaction matched summaries", "Use the same items in both panels.",
                           "item-summary rows")
    fitted_groups = [row["group"] for row in eligible]
    sample = audit.select(matched, matched.group.isin([baseline, *fitted_groups]),
                          "Interaction fit eligibility",
                          "Fit the baseline and groups with at least two matched items.",
                          "item-summary rows")

    # Intercept, item-group dummies, focal-panel dummy, and their products.
    group_dummies = np.column_stack([sample.group.eq(group).to_numpy(dtype=float)
                                     for group in fitted_groups])
    panel_dummy = sample.rater_group.eq(focal_name).to_numpy(dtype=float)
    design = sm.add_constant(np.column_stack([group_dummies, panel_dummy,
                                               group_dummies * panel_dummy[:, None]]),
                             has_constant="add")
    fit = sm.OLS(sample.item_summary.to_numpy(dtype=float), design).fit(
        cov_type="cluster", cov_kwds={"groups": sample.item_id.to_numpy(),
                                     "use_correction": True}, use_t=False
    )
    intervals = fit.conf_int()
    offset = 2 + len(fitted_groups)
    for index, row in enumerate(eligible, offset):
        low, high = intervals[index]
        row.update(model_items=sample.item_id.nunique(), stacked_rows=len(sample),
                   estimate=fit.params[index], clustered_se=fit.bse[index],
                   ci95_low=low, ci95_high=high, status="ok")
    return estimates


def analyze_interactions(summaries, config, audit):
    panels = dict(iter(summaries.groupby("rater_group", sort=True)))
    reference_name = config.get("interaction_reference_rater_group", min(panels))
    if reference_name not in panels:
        raise AnalysisError("The configured interaction reference rater group is absent.")
    global_coverage = interaction_coverage(summaries, audit)
    estimates, coverage = [], []
    for focal_name, focal in panels.items():
        if focal_name == reference_name:
            continue
        reference = panels[reference_name]
        comparison = compare_coverage(reference, focal, reference_name, focal_name, audit)
        coverage.extend(comparison)
        estimates.extend(fit_matched(reference, focal, reference_name, focal_name,
                                     config["baseline_group"], comparison, audit))
    return {
        "interactions.csv": pd.DataFrame(estimates, columns=FIELDS),
        "interaction_item_coverage.csv": global_coverage,
        "interaction_comparison_coverage.csv": pd.DataFrame(coverage, columns=[
            "rater_group", "reference_rater_group", "group", "candidate_items",
            "matched_items", "excluded_items",
        ]),
    }
