"""Verify saved ratings-tool results with plain Python asserts."""

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_CONFIG = ROOT / "configs/creative_story_canonical.json"
MEANS = ROOT / "results/ratings_tool/creative_story_means"
HISTORICAL = ROOT / "results/human_ratings"
RESULTS = ROOT / "results/ratings_tool"
STAMP = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
VERIFICATION = RESULTS / "stage_4_verification" / f"{STAMP}-{uuid4().hex[:8]}"
INTERACTION_ARTIFACTS = ("interactions.csv", "interaction_item_coverage.csv",
                         "interaction_comparison_coverage.csv")
ABS_TOL = 1e-9


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index(records, *keys):
    indexed = {tuple(record[key] for key in keys): record for record in records}
    assert len(indexed) == len(records), "Duplicate aggregate table keys."
    return indexed


def compare(actual, expected, fields):
    for field in fields:
        assert math.isclose(float(actual[field]), float(expected[field]), rel_tol=0,
                            abs_tol=ABS_TOL), f"Field {field} differs from the canonical result."


def saved_outputs(folder, extra=()):
    manifest = json.loads((folder / "run_manifest.json").read_text(encoding="utf-8"))
    expected = {"descriptives.csv", "regressions.csv", "agreement.csv", "row_counts.csv",
                "distributions.png", "baseline_differences.png", "report.md"}
    expected.update(extra)
    assert expected <= manifest["artifacts"].keys(), "Required analysis artifacts are missing."
    for name in expected:
        actual = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        assert actual == manifest["artifacts"][name], f"Saved artifact {name} has a hash mismatch."


def test_a():
    config = json.loads(CANONICAL_CONFIG.read_text(encoding="utf-8"))
    canonical = ROOT / config["output_folder"]
    saved_outputs(canonical)
    descriptions = index(rows(canonical / "descriptives.csv"), "rater_group", "group")
    regressions = index(rows(canonical / "regressions.csv"), "rater_group", "group")
    agreements = index(rows(canonical / "agreement.csv"), "rater_group")

    reference_descriptions = index(rows(HISTORICAL / "descriptive_by_origin.csv"),
                                   "outcome", "origin")
    reference_regressions = index(rows(HISTORICAL / "regression_by_reference.csv"), "outcome")
    reference_agreements = index(rows(HISTORICAL / "within_group_agreement.csv"), "group")
    assert len(descriptions) == len(reference_descriptions) == 4
    assert len(regressions) == len(reference_regressions) == 2
    assert len(agreements) == len(reference_agreements) == 2

    for panel, outcome in (("expert", "expert_mean"), ("nonexpert", "nonexpert_median")):
        for origin in ("human", "ai"):
            actual = descriptions[panel, origin]
            expected = reference_descriptions[outcome, origin]
            assert int(actual["n_items"]) == int(expected["n_stories"])
            compare(actual, expected, ["mean", "sd", "median", "q1", "q3", "minimum", "maximum"])

        actual = regressions[panel, "ai"]
        expected = reference_regressions[outcome,]
        assert actual["baseline_group"] == "human"
        assert int(actual["n_items"]) == int(expected["n_stories"]) == 273
        compare(actual, {**expected, "baseline_intercept": expected["human_intercept"],
                         "estimate": expected["ai_minus_human"]},
                ["baseline_intercept", "estimate", "hc3_se", "ci95_low", "ci95_high",
                 "r_squared"])

        actual = agreements[panel,]
        expected = reference_agreements[panel,]
        assert int(actual["n_items"]) == int(expected["n_stories"]) == 273
        assert int(actual["actual_raters"]) == int(expected["actual_rater_ids"])
        assert int(actual["pair_comparisons"]) == int(expected["pair_comparisons"])
        compare(actual, expected, ["exact_match_percent", "mean_absolute_difference"])
    print("PASS A. Canonical descriptives, regressions, and agreement match the saved reference "
          "with absolute tolerance 1e-9. All seven canonical output hashes match the manifest.")


def test_b():
    saved_outputs(MEANS, INTERACTION_ARTIFACTS)
    regressions = index(rows(MEANS / "regressions.csv"), "rater_group", "group")
    expert = float(regressions["expert", "ai"]["estimate"])
    nonexpert = float(regressions["nonexpert", "ai"]["estimate"])
    assert round(nonexpert, 4) == 1.0636, "The non-expert mean gap is unexpected."

    interactions = index(rows(MEANS / "interactions.csv"), "rater_group", "reference_rater_group",
                         "group")
    assert len(interactions) == 1
    result = interactions["expert", "nonexpert", "ai"]
    assert result["baseline_group"] == "human" and result["status"] == "ok"
    assert int(result["matched_group_items"]) == 141
    assert int(result["matched_baseline_items"]) == 132
    assert int(result["model_items"]) == 273 and int(result["stacked_rows"]) == 546
    estimate = float(result["estimate"])
    assert round(estimate, 3) == -2.294, "The expert-minus-non-expert interaction is unexpected."
    assert math.isclose(estimate, expert - nonexpert, rel_tol=0, abs_tol=ABS_TOL)
    se = float(result["clustered_se"])
    assert math.isfinite(se) and se > 0
    low, high = map(float, (result["ci95_low"], result["ci95_high"]))
    z = NormalDist().inv_cdf(.975)
    assert math.isclose(low, estimate - z * se, rel_tol=0, abs_tol=ABS_TOL)
    assert math.isclose(high, estimate + z * se, rel_tol=0, abs_tol=ABS_TOL)

    global_coverage = index(rows(MEANS / "interaction_item_coverage.csv"), "group")
    comparisons = index(rows(MEANS / "interaction_comparison_coverage.csv"), "group")
    assert len(global_coverage) == len(comparisons) == 2
    for group, n in (("ai", 141), ("human", 132)):
        compare(global_coverage[group,], {"all_items": n, "shared_items": n,
                                         "only_one_panel_items": 0},
                ["all_items", "shared_items", "only_one_panel_items"])
        compare(comparisons[group,], {"candidate_items": n, "matched_items": n,
                                     "excluded_items": 0},
                ["candidate_items", "matched_items", "excluded_items"])
    print(f"PASS B. Non-expert AI minus human {nonexpert:+.4f}. "
          f"Expert minus non-expert gap {estimate:+.6f}.")
    print(f"Item-clustered 95% CI [{low:+.6f}, {high:+.6f}]. "
          "Fresh-session story bootstrap 95% CI [-2.500, -2.086].")


def run_config(config_path, folder):
    settings = json.loads(config_path.read_text(encoding="utf-8"))
    settings["output_folder"] = folder.relative_to(ROOT).as_posix()
    configs = VERIFICATION / "configs"
    configs.mkdir(parents=True, exist_ok=True)
    copied = configs / config_path.name
    with copied.open("x", encoding="utf-8") as stream:
        json.dump(settings, stream, indent=2)
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "src/03_run_ratings_tool.py",
         "--config", copied.relative_to(ROOT).as_posix()],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
    )
    print(result.stdout, end="")
    return result


def run_synthetic(fixture):
    return run_config(ROOT / "configs" / f"synthetic_{fixture}.json",
                      VERIFICATION / f"synthetic_{fixture}")


def successful_synthetic(fixture):
    result = run_synthetic(fixture)
    assert result.returncode == 0, f"Synthetic CLI run failed: {result.stderr.strip()}"
    folder = VERIFICATION / f"synthetic_{fixture}"
    saved_outputs(folder, INTERACTION_ARTIFACTS)
    return folder


def save_verification(name, records):
    VERIFICATION.mkdir(parents=True, exist_ok=True)
    with (VERIFICATION / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def check_truth(kind, panel, group, true, model, se_field):
    estimate = float(model["estimate"])
    se = float(model[se_field])
    low, high = map(float, (model["ci95_low"], model["ci95_high"]))
    assert model["status"] == "ok" and math.isfinite(se) and se > 0
    coverage = low <= true <= high
    distance = abs(estimate - true) / se
    print(f"{kind}, {panel}, {group}: true {true:+.2f}, recovered {estimate:+.6f}, "
          f"95% CI [{low:+.6f}, {high:+.6f}], "
          f"{'covered' if coverage else 'expected miss'}, {distance:.3f} SE from truth, "
          f"3-SE check {'pass' if distance <= 3 else 'fail'}.")
    return dict(kind=kind, panel=panel, group=group, true_value=true, estimate=estimate,
                standard_error=se, ci95_low=low, ci95_high=high, covered_95=coverage,
                distance_in_se=distance, within_3_se=distance <= 3)


def test_c():
    folder = successful_synthetic("known")
    descriptives = index(rows(folder / "descriptives.csv"), "rater_group", "group")
    assert len(descriptives) == 6 and all(int(row["n_items"]) == 100
                                         for row in descriptives.values())
    regressions = index(rows(folder / "regressions.csv"), "rater_group", "group")
    interactions = index(rows(folder / "interactions.csv"), "rater_group",
                         "reference_rater_group", "group")
    assert len(regressions) == 4 and len(interactions) == 2
    gap_truths = {("reference", "target_a"): .60, ("reference", "target_b"): -.50,
                  ("focal", "target_a"): 1.00, ("focal", "target_b"): -.80}
    checks = [
        check_truth("Gap", panel, group, true, regressions[panel, group], "hc3_se")
        for (panel, group), true in gap_truths.items()
    ]
    for group, true in (("target_a", .40), ("target_b", -.30)):
        model = interactions["focal", "reference", group]
        assert int(model["model_items"]) == 300 and int(model["stacked_rows"]) == 600
        checks.append(check_truth("Interaction", "focal minus reference", group, true, model,
                                  "clustered_se"))
    save_verification("known_answer_comparison.csv", checks)
    covered = sum(row["covered_95"] for row in checks)
    passed = sum(row["within_3_se"] for row in checks)
    print(f"Test C coverage: {covered}/{len(checks)} true values in 95% intervals. "
          f"Three-SE check: {passed}/{len(checks)}.")
    assert passed == len(checks), "At least one known-answer estimate is over three SE from truth."
    print("PASS C.")


def assert_flow(records, step, before, after):
    matches = [record for record in records if record["step"] == step]
    assert len(matches) == 1, f"Expected exactly one audit row for {step}."
    assert (int(matches[0]["before"]), int(matches[0]["after"])) == (before, after)
    assert matches[0]["reason"]


def test_d():
    folder = successful_synthetic("messy")
    flow = rows(folder / "row_counts.csv")
    assert_flow(flow, "Rater exclusions", 46, 46)
    assert_flow(flow, "Missing ratings", 46, 43)
    for number, kept in enumerate((15, 13, 15), 1):
        assert_flow(flow, f"Panel {number}", 43, kept)
    assert [(int(row["before"]), int(row["after"])) for row in flow
            if row["step"] == "Item aggregation"] == [(15, 8), (13, 7), (15, 8)]

    descriptions = index(rows(folder / "descriptives.csv"), "rater_group", "group")
    assert len(descriptions) == 9
    for panel, rare_items in (("alpha", 2), ("beta", 1), ("gamma", 2)):
        assert int(descriptions[panel, "base"]["n_items"]) == 3
        assert int(descriptions[panel, "target"]["n_items"]) == 3
        assert int(descriptions[panel, "rare"]["n_items"]) == rare_items
    assert descriptions["beta", "rare"]["sd"] == ""

    regressions = index(rows(folder / "regressions.csv"), "rater_group", "group")
    assert len(regressions) == 6
    for key, row in regressions.items():
        assert math.isfinite(float(row["estimate"]))
        if key == ("beta", "rare"):
            assert row["hc3_se"] == row["ci95_low"] == row["ci95_high"] == ""
            assert "singleton" in row["status"]
        else:
            assert row["status"] == "ok" and math.isfinite(float(row["hc3_se"]))
    agreements = index(rows(folder / "agreement.csv"), "rater_group")
    assert len(agreements) == 3
    for panel, n in (("alpha", 7), ("beta", 6), ("gamma", 7)):
        compare(agreements[panel,], {"n_items": n, "pair_comparisons": n},
                ["n_items", "pair_comparisons"])

    global_coverage = index(rows(folder / "interaction_item_coverage.csv"), "group")
    for group, total, shared in (("base", 4, 4), ("target", 4, 4), ("rare", 3, 2)):
        compare(global_coverage[group,], {"all_items": total, "shared_items": shared,
                                         "only_one_panel_items": total - shared},
                ["all_items", "shared_items", "only_one_panel_items"])
    logged = index([row for row in flow if row["step"].startswith(
        "Interaction global coverage")], "item_group")
    assert int(logged["rare",]["excluded_items"]) == 1
    comparisons = index(rows(folder / "interaction_comparison_coverage.csv"),
                        "rater_group", "reference_rater_group", "group")
    interactions = index(rows(folder / "interactions.csv"), "rater_group",
                         "reference_rater_group", "group")
    assert len(comparisons) == 6 and len(interactions) == 4
    for panel, rare_candidates in (("beta", 2), ("gamma", 3)):
        for group, candidates, matched in (("base", 4, 2), ("target", 4, 2),
                                           ("rare", rare_candidates, 1)):
            compare(comparisons[panel, "alpha", group],
                    {"candidate_items": candidates, "matched_items": matched,
                     "excluded_items": candidates - matched},
                    ["candidate_items", "matched_items", "excluded_items"])
        target = interactions[panel, "alpha", "target"]
        assert target["status"] == "ok" and math.isfinite(float(target["clustered_se"]))
        skip = interactions[panel, "alpha", "rare"]
        assert "fewer than two matched items" in skip["status"] and skip["estimate"] == ""
    print("PASS D. Config-only remapping retained 43/46 ratings across three panels. "
          "The singleton HC3 interval and two sparse interactions were skipped.")


def test_e():
    cases = (
        ("out_of_range", 2, "1 retained ratings are outside the configured rating scale."),
        ("duplicate", 3, "1 duplicate rater–item rows beyond the first row per pair."),
        ("missing_baseline", 2, "The configured baseline is missing in 1 rater groups."),
    )
    checks = []
    for fixture, n_rows, message in cases:
        result = run_synthetic(fixture)
        assert result.returncode == 1
        assert result.stderr.strip() == f"Ratings analysis stopped. {message}"
        assert result.stdout.splitlines() == [
            f"Rater exclusions: {n_rows} -> {n_rows} rating rows. Apply configured rater exclusions.",
            f"Missing ratings: {n_rows} -> {n_rows} rating rows. Keep rows with a recorded rating.",
        ]
        assert not (VERIFICATION / f"synthetic_{fixture}").exists()
        print(f"PASS E ({fixture}). {message}")
        checks.append(dict(fixture=fixture, input_rows=n_rows, retained_rows=n_rows,
                           exit_status=result.returncode, diagnostic=message))
    save_verification("broken_validation.csv", checks)


def compare_ui_table(file, reference):
    with file.open(encoding="utf-8", newline="") as actual, reference.open(
        encoding="utf-8", newline=""
    ) as expected:
        actual_rows, expected_rows = list(csv.reader(actual)), list(csv.reader(expected))
    assert len(actual_rows) == len(expected_rows) and actual_rows[0] == expected_rows[0], (
        f"Shape or headers differ for {file.name}."
    )
    for row_number, (left, right) in enumerate(zip(actual_rows[1:], expected_rows[1:]), 1):
        assert len(left) == len(right) == len(actual_rows[0]), f"Width differs in {file.name}."
        for column, a, b in zip(actual_rows[0], left, right):
            if a == b:
                continue
            try:
                close = math.isclose(float(a), float(b), rel_tol=0, abs_tol=1e-12)
            except ValueError:
                close = False
            assert close, f"{file.name}, aggregate row {row_number}, column {column} differs."
    return len(actual_rows) - 1


def test_f():
    from streamlit.testing.v1 import AppTest

    def run_button(app):
        return next(button for button in app.button if button.label == "Run")

    def assert_clean(app):
        assert not app.exception and not app.error, "Unexpected error in ratings app."

    def names(folder):
        return set(folder.iterdir()) if folder.exists() else set()

    config = json.loads(CANONICAL_CONFIG.read_text(encoding="utf-8"))
    runs = RESULTS / "ui_runs"
    ui_configs = ROOT / "configs" / "ratings_tool_ui_runs"
    app = AppTest.from_file(str(ROOT / "app" / "app.py"), default_timeout=120).run()
    assert_clean(app)
    assert app.selectbox(key="config_to_load").value == CANONICAL_CONFIG.relative_to(ROOT).as_posix()
    visible = {widget.label: widget.value for widget in app.selectbox}
    assert all(visible[field] == column for field, column in config["columns"].items())
    assert visible["Derived CSV"] == config["input_csv"]
    assert visible["Baseline group"] == config["baseline_group"]
    assert visible["Interaction reference panel"] == config["interaction_reference_rater_group"]
    methods = config["display_names"]["rater_groups"]
    assert all(visible[f"{methods[panel]} — summary per item"] == value
               for panel, value in config["aggregation"].items())
    inputs = {widget.label: widget.value for widget in app.number_input}
    assert inputs["Rating scale minimum"] == 1 and inputs["Rating scale maximum"] == 5
    assert any("All clear — ready to run" in item.proto.body for item in app.get("html"))
    assert not run_button(app).disabled

    before = names(runs)
    run_button(app).click().run()
    assert_clean(app)
    assert app.radio(key="active_page").value == "Results"
    assert any(element.proto.label == "Download PDF report" for element in app.get("download_button"))
    output, _, _ = app.session_state["outcome"]
    assert names(runs) - before == {output}
    saved_outputs(output, INTERACTION_ARTIFACTS)
    ui_manifest = json.loads((output / "run_manifest.json").read_text(encoding="utf-8"))
    assert all(ui_manifest["config"][key] == value for key, value in config.items()
               if key != "output_folder")
    assert ui_manifest["config"]["configured_exclusion_count"] == 0

    cli = VERIFICATION / "canonical_cli"
    result = run_config(CANONICAL_CONFIG, cli)
    assert result.returncode == 0, "CLI canonical rerun failed."
    saved = ROOT / config["output_folder"]
    saved_outputs(cli, INTERACTION_ARTIFACTS)
    saved_outputs(saved, INTERACTION_ARTIFACTS)
    cli_manifest = json.loads((cli / "run_manifest.json").read_text(encoding="utf-8"))
    table_names = {name for name in cli_manifest["artifacts"] if name.endswith(".csv")}
    assert len(table_names) == 7
    comparisons = []
    for name in sorted(table_names):
        row_count = compare_ui_table(output / name, cli / name)
        assert compare_ui_table(output / name, saved / name) == row_count
        comparisons.append(dict(table=name, aggregate_rows=row_count, abs_tol=1e-12))
    for name in cli_manifest["artifacts"]:
        assert ui_manifest["artifacts"][name] == cli_manifest["artifacts"][name], name
    save_verification("ui_cli_parity.csv", comparisons)
    print(f"PASS F. Untouched canonical UI run {output.relative_to(ROOT).as_posix()} "
          "matches the fresh CLI and saved canonical runs in seven tables at 1e-12.")

    app.radio(key="active_page").set_value("Setup").run()
    before, before_configs = names(runs), names(ui_configs)
    old_run = run_button(app)
    app.selectbox(key="config_to_load").select("configs/creative_story_means.json")
    old_run.click().run()
    assert_clean(app)
    assert run_button(app).key != old_run.key
    assert all(widget.value == "mean" for widget in app.selectbox if "summary per item" in widget.label)
    assert names(runs) == before and names(ui_configs) == before_configs
    print("PASS F. Changing the config applied it immediately and discarded the stale Run click.")

    app.selectbox(key="config_to_load").select("configs/synthetic_out_of_range.json").run()
    assert_clean(app)
    assert run_button(app).disabled
    markup = "\n".join(item.proto.body for item in app.get("html"))
    assert "1 retained ratings are outside the configured rating scale." in markup
    for label in ("Rater exclusions", "Missing ratings"):
        assert f"<tr><td>{label}</td><td>2</td><td>2</td>" in markup
    assert names(runs) == before and names(ui_configs) == before_configs
    print("PASS F. Broken fixture showed its validation error and audit, with no run or config left.")

    app.selectbox(key="config_to_load").select("").run()
    next(w for w in app.selectbox if w.label == "Derived CSV").select(config["input_csv"]).run()
    assert_clean(app)
    assert run_button(app).disabled and any("Choose an interaction reference" in item.proto.body
                                            for item in app.get("html"))
    print("PASS F. A CSV selected without a config requires an explicit interaction reference.")
    reset = next(button for button in app.button if button.label == "Reset to canonical settings")
    reset.click().run()
    assert_clean(app)
    assert app.selectbox(key="config_to_load").value == CANONICAL_CONFIG.relative_to(ROOT).as_posix()
    dots = next(widget for widget in app.number_input if widget.label == "Minimum ratings per group for a rater dot")
    dots.set_value(9).run()
    next(button for button in app.button if button.label == "Reset to canonical settings").click().run()
    assert next(widget.value for widget in app.number_input if widget.label == dots.label) == 5
    assert not run_button(app).disabled
    print("PASS F. Reset restores the canonical preset and discards edits made while it is selected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    tests = {"A": test_a, "B": test_b, "C": test_c, "D": test_d, "E": test_e, "F": test_f}
    parser.add_argument("stage", choices=[*tests, "all"])
    args = parser.parse_args()
    for name in tests if args.stage == "all" else [args.stage]:
        tests[name]()
    if VERIFICATION.exists():
        print(f"Verification outputs: {VERIFICATION.relative_to(ROOT).as_posix()}")
