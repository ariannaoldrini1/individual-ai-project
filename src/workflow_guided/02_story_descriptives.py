"""Build story-level creativity outcomes and summarize them by source origin."""

import csv
import json
from collections import defaultdict
from importlib import import_module
from statistics import mean, median, quantiles, stdev


stage_one = import_module("01_inputs_pool")
OUTPUT = stage_one.PROJECT / "results/workflow_guided/stage_2_descriptives.csv"
FIELDNAMES = ("rating_group", "origin", "n", "mean", "sd", "median", "q1", "q3", "min", "max")


def build_outcomes(origins, expert, non_expert):
    expert_by_story = defaultdict(list)
    non_expert_by_story = defaultdict(list)
    for story, _, _, creativity in expert:
        expert_by_story[story].append(float(creativity))
    for story, _, _, creativity in non_expert:
        non_expert_by_story[story].append(float(creativity))
    stage_one.require(expert_by_story.keys() == non_expert_by_story.keys(),
                      "Expert and non-expert story coverage differs.")
    return [
        ("human" if origins[story] == "human" else "AI",
         mean(ratings), median(non_expert_by_story[story]))
        for story, ratings in expert_by_story.items()
    ]


def describe(outcomes):
    grouped = defaultdict(list)
    for origin, expert_mean, non_expert_median in outcomes:
        grouped["expert", origin].append(expert_mean)
        grouped["non_expert", origin].append(non_expert_median)

    summaries = []
    for rating_group in ("expert", "non_expert"):
        for origin in ("human", "AI"):
            scores = grouped[rating_group, origin]
            q1, _, q3 = quantiles(scores, n=4, method="inclusive")
            summaries.append({
                "rating_group": rating_group, "origin": origin, "n": len(scores),
                "mean": mean(scores), "sd": stdev(scores), "median": median(scores),
                "q1": q1, "q3": q3, "min": min(scores), "max": max(scores),
            })
    return summaries


def main():
    audit, origins, expert, non_expert = stage_one.audit()
    approved = json.loads(stage_one.OUTPUT.read_text(encoding="utf-8"))
    stage_one.require(json.loads(json.dumps(audit)) == approved,
                      "The current input audit differs from the saved Stage 1 audit.")
    outcomes = build_outcomes(origins, expert, non_expert)
    summaries = describe(outcomes)
    stage_one.require(len(outcomes) == audit["pool_stories"] and all(
        row["n"] == audit["pool_origin_counts"][row["origin"]] for row in summaries
    ), "Unexpected story counts in the descriptive summaries.")

    with OUTPUT.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(summaries)
    print(f"Aggregated {len(expert)} expert ratings and {len(non_expert)} non-expert ratings "
          f"to {len(outcomes)} matched story-level outcomes.")
    print(f"Saved {len(summaries)} aggregate rows to {OUTPUT.relative_to(stage_one.PROJECT)}")


if __name__ == "__main__":
    main()
