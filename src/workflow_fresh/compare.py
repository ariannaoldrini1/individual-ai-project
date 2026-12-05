"""Reconcile earlier aggregate results after the independent analysis is saved."""

import itertools
import json

import numpy as np
import pandas as pd
from scipy.stats import norm

from analyze import GROUPS, KEYS, ORIGINS, OUT, SEED, audit, estimate, prepare
from inspect_sources import ROOT, SOURCE, load


OLD = ROOT / "results/human_ratings"


def describe(frame, column, origin, outcome):
    scores = frame.loc[frame.story_author == origin, column]
    return dict(outcome=outcome, origin=origin.lower(), n_stories=len(scores),
                mean=scores.mean(), sd=scores.std(), median=scores.median(),
                q1=scores.quantile(.25), q3=scores.quantile(.75),
                minimum=scores.min(), maximum=scores.max())


def regression(frame, column, outcome):
    y = frame[column].to_numpy()
    x = np.column_stack((np.ones(len(y)), frame.story_author.eq("AI")))
    inverse = np.linalg.inv(x.T @ x)
    beta = inverse @ x.T @ y
    residuals = y - x @ beta
    leverage = np.einsum("ij,jk,ik->i", x, inverse, x)
    adjusted = x * (residuals / (1 - leverage))[:, None]
    se = np.sqrt((inverse @ adjusted.T @ adjusted @ inverse)[1, 1])
    half_width = norm.ppf(.975) * se
    return dict(outcome=outcome, n_stories=len(y), human_intercept=beta[0],
                ai_minus_human=beta[1], hc3_se=se, ci95_low=beta[1] - half_width,
                ci95_high=beta[1] + half_width, r_squared=1 - (residuals @ residuals) /
                ((y - y.mean()) @ (y - y.mean())))


def agreement(ratings, group):
    gaps = [
        abs(left - right)
        for _, scores in ratings.groupby(KEYS).score
        for left, right in itertools.combinations(scores, 2)
    ]
    n_stories = ratings.groupby(KEYS).ngroups
    return dict(group=group.lower().replace("-", ""), n_stories=n_stories,
                pairs_per_story=len(gaps) // n_stories, pair_comparisons=len(gaps),
                exact_match_percent=100 * np.mean(np.equal(gaps, 0)),
                mean_absolute_difference=np.mean(gaps))


def reconcile(name, records, keys):
    current = pd.DataFrame(records).set_index(keys).sort_index()
    earlier = pd.read_csv(OLD / f"{name}.csv", usecols=keys + list(current.columns))
    earlier = earlier.set_index(keys).sort_index()
    pd.testing.assert_frame_equal(current, earlier, check_dtype=False, check_exact=False,
                                  rtol=1e-12, atol=1e-12)
    print(f"{name}: reproduced {earlier.shape[0]} rows and {earlier.size} numeric cells")


def main():
    if not (OUT / "conclusions.md").is_file() or not (OUT / "session_log.md").is_file():
        raise RuntimeError("Independent conclusions and log must already be saved")
    audit_rows, diagnostics = [], {}
    mapping = load("story_id_data.csv", ["story_id"] + KEYS)
    ratings = {group: prepare(group, mapping, audit_rows, diagnostics) for group in GROUPS}
    metrics = load("autometric_data.csv", ["story_ext_id", "dsi"])
    nonexpert_keys = ratings["Non-expert"].groupby(KEYS, as_index=False).size()[KEYS]
    audit(audit_rows, "Non-expert unique story grouping", ratings["Non-expert"], nonexpert_keys,
          "Identify the distinct stories with non-expert creativity ratings")
    target = nonexpert_keys.merge(metrics, on="story_ext_id", how="inner", validate="one_to_one")
    audit(audit_rows, "Metric overlap join from non-expert stories", nonexpert_keys, target,
          "Recreate the earlier study's story eligibility")
    audit(audit_rows, "Metric overlap join from metrics", metrics, target,
          "Measure metric coverage on non-expert rated stories")
    assert np.isfinite(pd.to_numeric(target.dsi)).all()
    in_pool = {}
    for group in GROUPS:
        in_pool[group] = ratings[group].merge(target[KEYS], on=KEYS, how="inner", validate="many_to_one")
        audit(audit_rows, f"{group} target join", ratings[group], in_pool[group],
              "Use the earlier metric-overlap story pool")
    panels = {}
    for group in GROUPS:
        panels[group] = in_pool[group].groupby(KEYS, as_index=False).agg(
            mean_score=("score", "mean"), median_score=("score", "median"))
        audit(audit_rows, f"{group} mean and median aggregation", in_pool[group], panels[group],
              "Compute earlier and fresh story-level outcomes on the same stories")
    both = panels["Expert"].merge(panels["Non-expert"], on=KEYS, how="inner",
                                  suffixes=("_expert", "_nonexpert"), validate="one_to_one")
    for group in GROUPS:
        audit(audit_rows, f"Comparison summary join from {group}", panels[group], both,
              "Align outcomes from both groups for the same story")
    columns = [
        ("mean_score_expert", "expert_mean"),
        ("median_score_nonexpert", "nonexpert_median"),
        ("mean_score_nonexpert", "nonexpert_mean"),
    ]
    descriptive = [describe(both, column, origin, label)
                   for column, label in columns for origin in ORIGINS]
    model = [regression(both, column, label) for column, label in columns]
    pairs = [agreement(in_pool[group], group) for group in GROUPS]
    reconcile("descriptive_by_origin", descriptive[:4], ["outcome", "origin"])
    reconcile("regression_by_reference", model[:2], ["outcome"])
    reconcile("within_group_agreement", pairs, ["group"])
    prior_hashes = pd.read_csv(OLD / "input_checksums.csv").sha256
    source_hashes = [item["sha256"]
                     for item in json.loads((SOURCE / "manifest.json").read_text())["files"]]
    assert sorted(prior_hashes) == sorted(source_hashes)
    print("All five earlier input checksums match the verified source manifest")
    wide = {origin: both.loc[both.story_author == origin,
                             ["mean_score_expert", "median_score_nonexpert"]].to_numpy()
            for origin in ORIGINS}
    alternate = estimate(wide, "non-expert median and expert mean", "Earlier overlap",
                         np.random.default_rng(SEED))
    for origin in ORIGINS:
        audit(audit_rows, f"Comparison split by {origin}", both, wide[origin],
              "Use origin-specific stories for paired bootstrap and group summaries")
    pd.DataFrame(model).to_csv(OUT / "comparison_hc3.csv", index=False)
    pd.DataFrame(descriptive).to_csv(OUT / "comparison_descriptives.csv", index=False)
    pd.DataFrame(alternate).to_csv(OUT / "comparison_bootstrap.csv", index=False)
    pd.DataFrame(audit_rows).to_csv(OUT / "comparison_row_audit.csv", index=False)
    print(f"Compared {len(both)} shared stories. All target DSI values were finite.")


if __name__ == "__main__":
    main()
