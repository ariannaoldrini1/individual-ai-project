"""Recalculate the aggregate tables using only the Python standard library."""

import csv
import hashlib
import json
import math
import statistics as stats
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


OUT = Path(__file__).resolve().parent
PACKAGE = OUT.parents[1] / "verification/workflow_inputs/human_ratings"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, label):
    if not condition:
        raise SystemExit(f"Verification stopped: {label}")


def parse_score(value):
    try:
        numeric = float(value)
    except ValueError:
        raise SystemExit("Verification stopped: nonnumeric creativity") from None
    require(numeric in (1, 2, 3, 4, 5), "creativity outside the expected score values")
    return int(numeric)


def compare_table(name, expected):
    actual = read(OUT / f"{name}.csv")
    require(len(actual) == len(expected), f"{name} row count")
    for row_number, (row, target) in enumerate(zip(actual, expected), start=1):
        require(row.keys() == target.keys(), f"{name} columns")
        for field, value in target.items():
            if isinstance(value, str):
                matches = row[field] == value
            elif isinstance(value, int):
                matches = int(row[field]) == value
            else:
                matches = math.isclose(float(row[field]), value, rel_tol=0, abs_tol=1e-12)
            require(matches, f"{name} row {row_number} field {field}")
    return sum(map(len, expected))


def main():
    manifest = json.loads((OUT / "run_manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["provenance"]["files"]:
        content = (PACKAGE / entry["path"]).read_bytes()
        require(hashlib.sha256(content).hexdigest() == entry["curated_sha256"],
                "curated hash mismatch")
    for name, digest in manifest["output_sha256"].items():
        require(hashlib.sha256((OUT / name).read_bytes()).hexdigest() == digest,
                f"output hash mismatch for {name}")
    require(hashlib.sha256((OUT / "analyze.py").read_bytes()).hexdigest()
            == manifest["script_sha256"], "producing script hash mismatch")

    def input_rows(name):
        return read(PACKAGE / f"inputs/{name}.csv")

    non_rows = input_rows("filtered_non_expert_data")
    autometric_ids = {row["story_ext_id"] for row in input_rows("autometric_data")}
    filtered_ids = {row["story_ext_id"] for row in non_rows}
    pool = autometric_ids & filtered_ids
    require((len(autometric_ids), len(filtered_ids), len(pool)) == (431, 273, 273),
            "shared pool size")
    origins = {row["story_ext_id"]: "human" if row["story_author"] == "human" else "AI"
               for row in input_rows("story_data") if row["story_ext_id"] in pool}
    print(f"Source origin selection  479 -> {len(origins)}. Retain the shared pool.")
    require(Counter(origins.values()) == {"human": 132, "AI": 141}, "actual origin totals")
    mapping = {row["story_id"]: row["story_ext_id"] for row in input_rows("story_id_data")}
    require(len(mapping) == len(set(mapping.values())) == 479, "story ID mapping")
    expert = defaultdict(dict)
    non = defaultdict(dict)
    stages = Counter()
    for row in input_rows("raw_expert_data"):
        stages["raw"] += 1
        if row["user_id"] == "106":
            continue
        stages["without_test"] += 1
        if row["creativity"].strip().upper() in ("", "NULL"):
            continue
        stages["present"] += 1
        story = mapping[row["story_id"]]
        if story in pool:
            require(row["user_id"] not in expert[story], "duplicate expert rater")
            expert[story][row["user_id"]] = parse_score(row["creativity"])
            stages["pool"] += 1
    print(f"Expert cleaning  {stages['raw']} -> {stages['without_test']} -> "
          f"{stages['present']} -> {stages['pool']}. Remove the test account, "
          "remove missing creativity, then retain the shared pool.")
    require(tuple(stages[key] for key in ("raw", "without_test", "present", "pool"))
            == (1078, 1030, 958, 546), "expert cleaning counts")
    for row in non_rows:
        story = row["story_ext_id"]
        require(story in pool and mapping[row["story_id"]] == story, "non-expert story mapping")
        require(row["user_id"] not in non[story], "duplicate non-expert rater")
        non[story][row["user_id"]] = parse_score(row["creativity"])
    print(f"Non-expert coverage  {len(non_rows)} -> {sum(map(len, non.values()))}. "
          "Require every filtered record to belong to the shared pool.")

    descriptive, regressions, agreement = [], [], []
    for label, grouped, size, aggregator in [
        ("expert", expert, 2, stats.mean), ("non_expert", non, 5, stats.median)
    ]:
        require(set(grouped) == pool and all(len(r) == size for r in grouped.values()),
                f"{label} per-story coverage")
        by_origin = defaultdict(list)
        story_matches = []
        story_distances = []
        for story, ratings in grouped.items():
            by_origin[origins[story]].append(aggregator(ratings.values()))
            distances = [abs(left - right) for left, right in combinations(ratings.values(), 2)]
            story_matches.append(distances.count(0) / len(distances))
            story_distances.append(stats.mean(distances))
        mean, residual_ss, mean_hc3_var = {}, {}, {}
        for origin in ("human", "AI"):
            scores = by_origin[origin]
            n = len(scores)
            print(f"{label} {origin} descriptive partition  {len(grouped)} -> {n}. "
                  "Group story outcomes by actual origin.")
            mean[origin] = stats.mean(scores)
            first, median, third = stats.quantiles(scores, n=4, method="inclusive")
            descriptive.append(dict(reference=label, origin=origin, n=n, mean=mean[origin],
                                    sd=stats.stdev(scores), median=median, q1=first, q3=third,
                                    minimum=float(min(scores)), maximum=float(max(scores))))
            residual_ss[origin] = math.fsum((score - mean[origin]) ** 2 for score in scores)
            # Each group's leverage is 1/n. Its mean has HC3 variance RSS/(n-1)^2.
            mean_hc3_var[origin] = residual_ss[origin] / (n - 1) ** 2
        combined = by_origin["human"] + by_origin["AI"]
        grand_mean = stats.mean(combined)
        total_ss = math.fsum((score - grand_mean) ** 2 for score in combined)
        r_squared = 1 - math.fsum(residual_ss.values()) / total_ss
        terms = [
            ("intercept", mean["human"], math.sqrt(mean_hc3_var["human"])),
            ("AI_minus_human", mean["AI"] - mean["human"],
             math.sqrt(math.fsum(mean_hc3_var.values()))),
        ]
        critical = stats.NormalDist().inv_cdf(0.975)
        for term, estimate, se in terms:
            regressions.append(dict(reference=label, term=term, n=len(combined),
                                    estimate=estimate, hc3_se=se,
                                    ci95_lower=estimate - critical * se,
                                    ci95_upper=estimate + critical * se, r_squared=r_squared))
        pairs = math.comb(size, 2)
        agreement.append(dict(reference=label, stories=len(grouped),
                              distinct_raters=len(set().union(*grouped.values())),
                              pairs_per_story=pairs, total_pairs=pairs * len(grouped),
                              exact_match_pct=100 * stats.mean(story_matches),
                              mean_absolute_difference=stats.mean(story_distances)))

    for name, rows in [("descriptive", descriptive), ("regressions", regressions),
                       ("agreement", agreement)]:
        cells = compare_table(name, rows)
        print(f"{name}: all {cells} saved cells agree with independent code.")


if __name__ == "__main__":
    main()
