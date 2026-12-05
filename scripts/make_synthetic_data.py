"""Generate the Stage 3 ratings fixtures using the recorded design."""

import csv
from pathlib import Path

import numpy as np

DERIVED = Path(__file__).resolve().parents[1] / "data" / "derived"
SEED = 20261203
LONG_HEADER = ("item_id", "group", "rating", "rater_id", "rater_group")
MEANS = {
    "reference": {"base": 3.00, "target_a": 3.60, "target_b": 2.50},
    "focal": {"base": 3.20, "target_a": 4.20, "target_b": 2.40},
}


def write_fixture(name, header, records):
    with (DERIVED / f"ratings_synthetic_{name}.csv").open("w", encoding="utf-8",
                                                        newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(records)
    print(f"Synthetic fixture {name}: wrote {len(records)} rating rows.")


def known_answer():
    rng = np.random.Generator(np.random.PCG64(SEED))
    records = []
    for group in ("base", "target_a", "target_b"):
        for item in range(1, 101):
            item_term = rng.uniform(-0.20, 0.20)
            for panel, means in MEANS.items():
                panel_term = rng.uniform(-0.10, 0.10)
                for rater in range(1, 4):
                    rating = means[group] + item_term + panel_term + rng.uniform(-0.10, 0.10)
                    assert 1 <= rating <= 5, "Generated rating violates the planned scale."
                    records.append((f"{group}_{item}", group, rating, f"{panel}_{rater}", panel))
    return records


def messy():
    assignments = {
        "alpha": {"base": (1, 2, 3), "target": (1, 2, 3), "rare": (1, 2)},
        "beta": {"base": (1, 2, 4), "target": (1, 2, 4), "rare": (1,)},
        "gamma": {"base": (2, 3, 4), "target": (2, 3, 4), "rare": (2, 3)},
    }
    missing = {("alpha", "base", 1, 1): "", ("beta", "rare", 1, 1): "NULL",
               ("gamma", "target", 4, 1): "NaN"}
    records = []
    for panel_index, (panel, groups) in enumerate(assignments.items()):
        for group_index, (group, items) in enumerate(groups.items()):
            for item in items:
                for rater in (1, 2):
                    number = 2 + (group_index + item + panel_index + rater) % 4
                    score = missing.get((panel, group, item, rater), number)
                    records.append((f"{group}_{item}", group, score, f"{panel}_{rater}", panel))
    return records


def main():
    write_fixture("known", LONG_HEADER, known_answer())
    write_fixture("messy", ("asset", "category", "score", "reviewer", "panel"), messy())
    valid = [("base_1", "base", 2, "rater_1"), ("target_1", "target", 3, "rater_1")]
    write_fixture("out_of_range", LONG_HEADER[:-1],
                  [valid[0], ("target_1", "target", 6, "rater_1")])
    write_fixture("duplicate", LONG_HEADER[:-1], [*valid, valid[0]])
    write_fixture("missing_baseline", LONG_HEADER[:-1],
                  [("left_1", "left", 2, "rater_1"), ("right_1", "right", 3, "rater_1")])


if __name__ == "__main__":
    main()
