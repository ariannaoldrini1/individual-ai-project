"""Fit the planned HC3 regressions and summarize within-story agreement."""

import csv
import json
from collections import defaultdict
from importlib import import_module
from itertools import combinations
from statistics import mean

import numpy as np
import statsmodels.api as sm


stage_two = import_module("02_story_descriptives")
stage_one = stage_two.stage_one
RESULTS = stage_one.PROJECT / "results/workflow_guided"
MODEL_OUTPUT = RESULTS / "stage_3_models.csv"
AGREEMENT_OUTPUT = RESULTS / "stage_3_agreement.csv"


def fit_models(outcomes):
    origin = np.array([label == "AI" for label, _, _ in outcomes], dtype=float)
    design = sm.add_constant(origin, has_constant="add")
    models = []
    for group, outcome_column in (("expert", 1), ("non_expert", 2)):
        scores = np.array([row[outcome_column] for row in outcomes])
        fit = sm.OLS(scores, design, missing="raise").fit(cov_type="HC3", use_t=False)
        lower, upper = fit.conf_int(alpha=0.05)[1]
        models.append({
            "rating_group": group,
            "n": int(fit.nobs),
            "intercept": float(fit.params[0]),
            "beta_ai_origin": float(fit.params[1]),
            "hc3_se": float(fit.bse[1]),
            "ci_95_lower": float(lower),
            "ci_95_upper": float(upper),
            "r_squared": float(fit.rsquared),
        })
    return models


def summarize_agreement(group, ratings, expected_pairs):
    ratings_by_story = defaultdict(dict)
    for story, rater, _, score in ratings:
        stage_one.require(rater not in ratings_by_story[story],
                          "A rater has more than one rating for the same story.")
        ratings_by_story[story][rater] = float(score)

    match_rates = []
    mean_differences = []
    total_pairs = 0
    for story_ratings in ratings_by_story.values():
        differences = [
            abs(story_ratings[first] - story_ratings[second])
            for first, second in combinations(story_ratings, 2)
        ]
        stage_one.require(len(differences) == expected_pairs, "Unexpected within-story pair count.")
        total_pairs += len(differences)
        match_rates.append(mean(difference == 0 for difference in differences))
        mean_differences.append(mean(differences))

    return {
        "rating_group": group,
        "n_stories": len(ratings_by_story),
        "pairs_per_story": expected_pairs,
        "n_pairs": total_pairs,
        "exact_match_pct": 100 * mean(match_rates),
        "mean_absolute_difference": mean(mean_differences),
    }


def write_table(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    stage_one.require(not MODEL_OUTPUT.exists() and not AGREEMENT_OUTPUT.exists(),
                      "A guided Stage 3 output already exists.")
    audit, origins, expert, non_expert = stage_one.audit()
    saved_audit = json.loads(stage_one.OUTPUT.read_text(encoding="utf-8"))
    stage_one.require(json.loads(json.dumps(audit)) == saved_audit,
                      "The current input audit differs from the saved Stage 1 audit.")
    outcomes = stage_two.build_outcomes(origins, expert, non_expert)
    with stage_two.OUTPUT.open(encoding="utf-8", newline="") as stream:
        saved_descriptives = list(csv.DictReader(stream))
    stage_one.require(saved_descriptives == [
        {key: str(value) for key, value in row.items()} for row in stage_two.describe(outcomes)
    ], "The current outcomes differ from the saved Stage 2 descriptives.")

    models = fit_models(outcomes)
    agreement = [
        summarize_agreement("expert", expert, 1),
        summarize_agreement("non_expert", non_expert, 10),
    ]
    n = audit["pool_stories"]
    stage_one.require(all(row["n"] == n for row in models) and
                      all(row["n_stories"] == n for row in agreement),
                      "Unexpected story count in a model or agreement summary.")
    write_table(MODEL_OUTPUT, models)
    write_table(AGREEMENT_OUTPUT, agreement)
    print(f"Saved {len(models)} models with {n} stories each to {MODEL_OUTPUT.relative_to(stage_one.PROJECT)}")
    print(f"Saved agreement across {agreement[0]['n_pairs']} expert pairs and "
          f"{agreement[1]['n_pairs']} non-expert pairs to {AGREEMENT_OUTPUT.relative_to(stage_one.PROJECT)}")


if __name__ == "__main__":
    main()
