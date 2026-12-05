"""Estimate story-weighted creativity contrasts and write aggregate outputs."""

import json

import numpy as np
import pandas as pd

from inspect_sources import ROOT, load, verify_sources


OUT = ROOT / "results/workflow_fresh"
GROUPS = ["Expert", "Non-expert"]
ORIGINS = ["human", "AI"]
KEYS = ["story_ext_id", "story_author"]
DRAWS = 20_000
SEED = 20261203


def audit(rows, step, before, after, reason):
    rows.append(dict(step=step, before=len(before), after=len(after), reason=reason))


def prepare(group, mapping, rows, diagnostics):
    cols = ["user_id", "story_id", "creativity"]
    if group == "Expert":
        data = load("raw_expert_data.csv", cols + ["status"])
        eligible = data[data.user_id != "106"]
        audit(rows, "Expert test-account filter", data, eligible, "Exclude test activity")
    else:
        eligible = load("filtered_non_expert_data.csv", cols + KEYS + ["control_story"])
        if not eligible.control_story.eq("False").all():
            raise ValueError("Unexpected control-story rating")
    score = pd.to_numeric(eligible.creativity.where(eligible.creativity != "NULL"), errors="raise")
    valid = eligible[score.notna()].copy()
    valid["score"] = score[score.notna()]
    audit(rows, f"{group} creativity filter", eligible, valid, "Require an observed creativity score")
    if not valid.score.isin(range(1, 6)).all():
        raise ValueError("Creativity score outside the integer scale")
    if group == "Expert":
        diagnostics["expert_valid_with_noncompleted_status"] = int((valid.status != "completed").sum())
    joined = valid.merge(mapping, on="story_id", how="left", validate="many_to_one",
                         indicator=True, suffixes=("_embedded", ""))
    audit(rows, f"{group} story-map join", valid, joined, "Attach canonical external key and origin")
    if not joined["_merge"].eq("both").all():
        raise ValueError(f"{group} has unmapped story IDs")
    if group == "Non-expert":
        for key in KEYS:
            mismatches = int((joined[key] != joined[f"{key}_embedded"]).sum())
            diagnostics[f"nonexpert_{key}_mismatches"] = mismatches
            if mismatches:
                raise ValueError("Embedded story metadata differs from canonical mapping")
    joined["high"] = joined.score.ge(4).astype(float)
    ratings = joined.groupby(KEYS + ["user_id"], as_index=False).agg(
        score=("score", "mean"), high=("high", "mean"), rating_rows=("score", "size"))
    audit(rows, f"{group} rater-story aggregation", joined, ratings,
          "Give each judge one weight per story by averaging any repeat ratings")
    return ratings


def summarize(ratings, group, audit_rows):
    stories = ratings.groupby(KEYS, as_index=False).agg(
        score=("score", "mean"), high=("high", "mean"),
        rating_rows=("rating_rows", "sum"), judges=("user_id", "size"))
    audit(audit_rows, f"{group} story aggregation", ratings, stories,
          "Average judges within each story and retain rating and judge counts")
    return stories


def draws(values, rng):
    indices = rng.integers(len(values), size=(DRAWS, len(values)))
    return values[indices].mean(axis=1)


def estimate(wide, outcome, pool, rng):
    estimates = {}
    bootstrap = {}
    for origin in ORIGINS:
        values = wide[origin]
        estimates[origin] = values.mean(axis=0)
        bootstrap[origin] = draws(values, rng)
    point = estimates["AI"] - estimates["human"]
    boot = bootstrap["AI"] - bootstrap["human"]
    result = []
    for index, contrast in enumerate(GROUPS[:len(point)]):
        result.append((contrast, point[index], boot[:, index], estimates["human"][index],
                       estimates["AI"][index]))
    if len(point) == 2:
        result.append(("Expert minus non-expert", point[0] - point[1],
                       boot[:, 0] - boot[:, 1], estimates["human"][0] - estimates["human"][1],
                       estimates["AI"][0] - estimates["AI"][1]))
    return [dict(pool=pool, outcome=outcome, contrast=contrast, human_mean=human, ai_mean=ai,
                 ai_minus_human=effect, ci_low=np.quantile(samples, .025),
                 ci_high=np.quantile(samples, .975), bootstrap_se=samples.std(ddof=1),
                 human_stories=len(wide["human"]), ai_stories=len(wide["AI"]))
            for contrast, effect, samples, human, ai in result]


def main():
    verify_sources()
    rng = np.random.default_rng(SEED)
    audit_rows, diagnostics, results, composition = [], {}, [], []
    mapping = load("story_id_data.csv", ["story_id"] + KEYS)
    if (mapping == "").any().any() or mapping.story_id.duplicated().any() or (
        mapping.story_ext_id.duplicated().any()
    ) or set(mapping.story_author) != set(ORIGINS):
        raise ValueError("Mapping must be complete, one-to-one, and have two recognized origins")
    ratings = {group: prepare(group, mapping, audit_rows, diagnostics) for group in GROUPS}
    stories = {group: summarize(ratings[group], group, audit_rows) for group in GROUPS}
    shared = stories["Expert"].merge(stories["Non-expert"], on=KEYS, how="inner",
                                   suffixes=("_expert", "_nonexpert"), validate="one_to_one")
    for group in GROUPS:
        audit(audit_rows, f"Shared-story join from {group}", stories[group], shared,
              "Use stories with ratings from both groups for like-for-like contrasts")
    for outcome in ["score", "high"]:
        wide = {origin: shared.loc[shared.story_author == origin,
                                   [f"{outcome}_expert", f"{outcome}_nonexpert"]].to_numpy()
                for origin in ORIGINS}
        results.extend(estimate(wide, outcome, "Shared stories", rng))
    for group in GROUPS:
        wide = {origin: stories[group].loc[stories[group].story_author == origin, ["score"]].to_numpy()
                for origin in ORIGINS}
        effect, = estimate(wide, "score", "All stories rated by group", rng)
        effect["contrast"] = group
        results.append(effect)
    for group in GROUPS:
        suffix = "_expert" if group == "Expert" else "_nonexpert"
        for pool, frame, column_suffix in [
            ("Shared stories", shared, suffix), ("All stories rated by group", stories[group], "")
        ]:
            for origin in ORIGINS:
                cell = frame.loc[frame.story_author == origin]
                composition.append(dict(
                    pool=pool, group=group, origin=origin, stories=len(cell),
                    ratings=int(cell[f"rating_rows{column_suffix}"].sum()),
                    rater_story_pairs=int(cell[f"judges{column_suffix}"].sum()),
                    min_judges_per_story=int(cell[f"judges{column_suffix}"].min()),
                    max_judges_per_story=int(cell[f"judges{column_suffix}"].max())))
        diagnostics[f"{group} unique raters"] = ratings[group].user_id.nunique()
    # Verify the interactive contrast directly from the paired within-story differences.
    gap = shared.score_expert - shared.score_nonexpert
    direct = gap.groupby(shared.story_author).mean()
    np.testing.assert_allclose(results[2]["ai_minus_human"], direct["AI"] - direct["human"])
    for cell in composition:
        audit_rows.append(dict(step=f"{cell['pool']} / {cell['group']} / {cell['origin']}",
                               before=sum(item["stories"] for item in composition if
                                          item["pool"] == cell["pool"] and item["group"] == cell["group"]),
                               after=cell["stories"], reason="Stratify story summaries by origin"))
    for group in GROUPS:
        subset = ratings[group].merge(shared[KEYS], on=KEYS, how="inner", validate="many_to_one")
        audit(audit_rows, f"{group} shared rater-story join", ratings[group], subset,
              "Count distinct judges on the shared stories")
        diagnostics[f"{group} unique raters on shared stories"] = subset.user_id.nunique()
        for cell in composition:
            if cell["group"] == group and cell["pool"] == "Shared stories":
                actual = subset.loc[subset.story_author == cell["origin"], "rating_rows"].sum()
                assert actual == cell["ratings"], "Rating totals disagree after the shared-story join"
    diagnostics["verified"] = [
        "Direct difference of within-story group gaps agrees with interaction contrast",
        "Shared rating totals agree between the story-level and rater-story joins",
    ]
    for name, records in [("row_audit", audit_rows), ("estimates", results), ("composition", composition)]:
        pd.DataFrame(records).to_csv(OUT / f"{name}.csv", index=False)
    (OUT / "checks.json").write_text(json.dumps(diagnostics, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
