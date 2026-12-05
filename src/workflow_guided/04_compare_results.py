"""Verify the guided estimates against supplied Excel values and canonical tables."""

import csv
import json
from decimal import Decimal
from importlib import import_module


stage_one = import_module("01_inputs_pool")
GUIDED = stage_one.PROJECT / "results/workflow_guided"
CANONICAL = stage_one.PROJECT / "results/human_ratings"
OUTPUT = GUIDED / "stage_4_comparison.json"
TOLERANCE = Decimal("1e-12")
OUTCOME = {"expert": "expert_mean", "non_expert": "nonexpert_median"}
RATER_GROUP = {"expert": "expert", "non_expert": "nonexpert"}


def read_table(root, name):
    with (root / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def keyed(rows, *columns):
    indexed = {tuple(row[name] for name in columns): row for row in rows}
    stage_one.require(len(indexed) == len(rows), "A comparison table has duplicate keys.")
    return indexed


def compare_cells(guided, canonical, canonical_keys, columns):
    stage_one.require(set(canonical_keys) == guided.keys() and
                      set(canonical_keys.values()) == canonical.keys(),
                      "Guided and canonical comparison rows differ.")
    differences = []
    for key, canonical_key in canonical_keys.items():
        for field, canonical_field in columns.items():
            left = guided[key][field]
            right = canonical[canonical_key][canonical_field]
            delta = abs(Decimal(left) - Decimal(right))
            stage_one.require(delta <= TOLERANCE, f"Canonical numerical disagreement in {field}.")
            if left != right:
                differences.append({
                    "guided_row": list(key), "guided_column": field,
                    "canonical_row": list(canonical_key), "canonical_column": canonical_field,
                    "guided_value": left, "canonical_value": right,
                    "absolute_decimal_difference": str(delta),
                    "reason": (
                        "Equivalent values serialized with different trailing precision."
                        if float(left) == float(right) else
                        "Floating-point difference within the comparison tolerance."
                    ),
                })
    return {
        "row_key_mapping": [
            {"guided": list(left), "canonical": list(right)} for left, right in canonical_keys.items()
        ],
        "guided_to_canonical_columns": columns,
        "numeric_cells_compared": len(canonical_keys) * len(columns),
        "serialized_cell_differences": differences,
        "largest_absolute_decimal_difference": str(
            max((Decimal(row["absolute_decimal_difference"]) for row in differences),
                default=Decimal(0))
        ),
    }


def verify_excel(descriptives, models):
    fields = ("human_mean", "ai_mean", "ai_minus_human", "hc3_se", "ci_95_lower",
              "ci_95_upper", "r_squared")
    supplied = {
        "expert": ("3.606", "2.376", "-1.230", "0.083", "-1.392", "-1.068", "0.457"),
        "non_expert": ("2.455", "3.645", "1.191", "0.094", "1.007", "1.374", "0.375"),
    }
    results = {}
    for group, excel in supplied.items():
        human = Decimal(descriptives[group, "human"]["mean"])
        ai = Decimal(descriptives[group, "AI"]["mean"])
        model = models[group,]
        beta = Decimal(model["beta_ai_origin"])
        gap = ai - human
        error = abs(beta - gap)
        stage_one.require(error <= TOLERANCE, "A saved beta differs from its group-mean gap.")
        values = (human, ai, beta, *(Decimal(model[field]) for field in fields[3:]))
        guided_rounded = tuple(format(value, ".3f") for value in values)
        stage_one.require(guided_rounded == excel, "A guided value differs from the stated Excel value.")
        results[group] = {
            "human_mean": str(human), "ai_mean": str(ai), "ai_minus_human": str(gap),
            "regression_beta": str(beta), "absolute_difference": str(error),
            "excel_as_provided": dict(zip(fields, excel)),
            "guided_rounded_to_three_decimals": dict(zip(fields, guided_rounded)),
        }
    return results


def verify_count_audits(audit, canonical_counts, descriptives):
    guided_counts = {row["operation"]: row for row in audit["row_count_audit"]}
    equivalents = {
        "expert test-account exclusion": "Exclude the expert test account",
        "expert missing-creativity exclusion": "Drop blank or literal NULL expert creativity",
        "expert ID mapping": "Link expert rows through the story mapping",
        "expert target-pool selection": "Keep expert rows in the shared pool",
        "nonexpert target-pool selection": "Keep non-expert rows in the shared pool",
    }
    pool = audit["pool_stories"]
    expected = {
        name: (guided_counts[step]["before"], guided_counts[step]["after"])
        for name, step in equivalents.items()
    }
    expected.update({
        "documented overlap": (guided_counts["Collect distinct non-expert story keys"]["after"], pool),
        "autometric overlap diagnostic": (audit["input_rows"]["autometric_data.csv"], pool),
        "join story rating summaries": (pool, pool),
        "attach actual origins": (pool, sum(audit["pool_origin_counts"].values())),
    })
    for (group, origin), row in descriptives.items():
        expected[f"descriptive group {OUTCOME[group]}/{origin.lower()}"] = (pool, int(row["n"]))
    observed = {row["step"]: (int(row["before"]), int(row["after"])) for row in canonical_counts}
    stage_one.require(observed == expected, "The canonical row-count transitions differ.")
    return observed


def main():
    descriptives = keyed(read_table(GUIDED, "stage_2_descriptives.csv"), "rating_group", "origin")
    models = keyed(read_table(GUIDED, "stage_3_models.csv"), "rating_group")
    agreement = keyed(read_table(GUIDED, "stage_3_agreement.csv"), "rating_group")
    excel = verify_excel(descriptives, models)

    canonical_descriptives = keyed(read_table(CANONICAL, "descriptive_by_origin.csv"), "outcome", "origin")
    canonical_models = keyed(read_table(CANONICAL, "regression_by_reference.csv"), "outcome")
    canonical_agreement = keyed(read_table(CANONICAL, "within_group_agreement.csv"), "group")
    comparisons = {
        "descriptives": compare_cells(
            descriptives, canonical_descriptives,
            {(group, origin): (OUTCOME[group], origin.lower()) for group, origin in descriptives},
            {"n": "n_stories", "mean": "mean", "sd": "sd", "median": "median", "q1": "q1",
             "q3": "q3", "min": "minimum", "max": "maximum"},
        ),
        "models": compare_cells(
            models, canonical_models, {(group,): (name,) for group, name in OUTCOME.items()},
            {"n": "n_stories", "intercept": "human_intercept", "beta_ai_origin": "ai_minus_human",
             "hc3_se": "hc3_se", "ci_95_lower": "ci95_low", "ci_95_upper": "ci95_high",
             "r_squared": "r_squared"},
        ),
        "agreement": compare_cells(
            agreement, canonical_agreement, {(group,): (name,) for group, name in RATER_GROUP.items()},
            {"n_stories": "n_stories", "pairs_per_story": "pairs_per_story",
             "n_pairs": "pair_comparisons", "exact_match_pct": "exact_match_percent",
             "mean_absolute_difference": "mean_absolute_difference"},
        ),
    }

    audit, _, expert, non_expert = stage_one.audit()
    saved_audit = json.loads(stage_one.OUTPUT.read_text(encoding="utf-8"))
    stage_one.require(json.loads(json.dumps(audit)) == saved_audit,
                      "The current input audit differs from the saved Stage 1 audit.")
    counts = verify_count_audits(audit, read_table(CANONICAL, "row_counts.csv"), descriptives)
    distinct_raters = {}
    for group, ratings in (("expert", expert), ("non_expert", non_expert)):
        count = len({rater for _, rater, _, _ in ratings})
        stage_one.require(count == int(canonical_agreement[RATER_GROUP[group],]["actual_rater_ids"]),
                          "The canonical distinct-rater count differs.")
        distinct_raters[group] = count
    expected_hashes = {f"data/source/creative-story-gen/{path}": check["sha256"]
                       for path, check in audit["source_hashes"].items()}
    canonical_hashes = {row["path"]: row["sha256"]
                        for row in read_table(CANONICAL, "input_checksums.csv")}
    stage_one.require(expected_hashes == canonical_hashes, "The canonical input hashes differ.")

    result = {
        "producing_script": "src/workflow_guided/04_compare_results.py",
        "absolute_comparison_tolerance": str(TOLERANCE),
        "coefficient_identity_and_excel_comparison": excel,
        "canonical_shared_result_tables": comparisons,
        "canonical_row_count_transitions_matched": counts,
        "canonical_distinct_pool_rater_counts_matched": distinct_raters,
        "canonical_input_sha256_matches": len(expected_hashes),
    }
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(f"Saved Stage 4 comparisons to {OUTPUT.relative_to(stage_one.PROJECT)}")


if __name__ == "__main__":
    main()
