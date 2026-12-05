"""Check the redesigned app, its new engine artifacts and the exported PDF."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import NormalDist
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO

from streamlit.testing.v1 import AppTest
from smoke_ratings_app import html_text

ROOT = Path(__file__).resolve().parents[1]
for directory in ("app", "src"):
    sys.path.insert(0, str(ROOT / directory))

from app import AUTO_NOTICE, aggregate_zip, report_run
from pdf_report import table_cell, width
from ratings_tool.inputs import DOT_MINIMUM_KEY, RESULTS
from ratings_tool.plot_data import ELIGIBILITY, GAPS, REVERSAL
from results_view import (ASSOCIATION, SINGLE_PANEL_NOTE, Names, build_report, compare_runs, coverage_cautions, display_table,
                          audit_table, compact_headlines, few_raters, gap_notes, headline_sentences, make_pdf,
                          regression_notes, reversal_captions)

CAUSAL = re.compile(r"\b(?:causes|leads\s+to|because\s+of|effect\s+of|"
                    r"makes\b[^.!?]*?\b(?:more|less))\b", re.IGNORECASE)
ID_PREFIXES = ("PRIVATE_ITEM_TOKEN_", "PRIVATE_RATER_TOKEN_")
FINAL_SNAPSHOT = ROOT / "verification/ratings_final/before.json"
CAPITALISED_CONFIGS = {"configs/creative_story_canonical.json", "configs/creative_story_means.json"}


def assert_private(text):
    assert all(prefix not in text for prefix in ID_PREFIXES), "Source identifier in a public rendering."


def assert_descriptive(text):
    assert not CAUSAL.search(text), "Causal wording in the generated report."


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def button(app, label):
    return next(widget for widget in app.button if widget.label == label)


def app_text(app):
    plain = [str(element.value) for element in (*app.text, *app.caption, *app.warning)]
    return "\n".join([*plain, *(html_text(element.proto.body) for element in app.get("html"))])


def write_fixture(path):
    columns = ["Story ID", "Origin", "Creativity Score", "Reviewer ID", "Panel"]
    profiles = [
        ("ea", "expert", 5, 5, 2, 1),
        ("eb", "expert", 5, 5, 3, 5),
        ("ex", "expert", 5, 5, 1, 5),
        ("na", "nonexpert", 5, 5, 3, 4),
        ("nb", "nonexpert", 2, 2, 4, 3),
    ]
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        for rater, panel, n_base, n_ai, baseline, ai in profiles:
            for group, n, score in (("human", n_base, baseline), ("ai", n_ai, ai)):
                for index in range(n):
                    value = "" if rater == "eb" and group == "ai" and index == 4 else score
                    writer.writerow([f"{ID_PREFIXES[0]}{group}_{index}", group, value,
                                     f"{ID_PREFIXES[1]}{rater}", panel])
    return dict(zip(("item_id", "group", "rating", "rater_id", "rater_group"), columns))


def cli_plot_run(root, source, mapping, minimum=None):
    name = "default" if minimum is None else f"minimum_{minimum}"
    out = root / name
    config_path = root / f"{name}.json"
    config = dict(input_csv=source.relative_to(ROOT).as_posix(), columns=mapping,
                  output_folder=out.relative_to(ROOT).as_posix(), baseline_group="human",
                  aggregation={"expert": "mean", "nonexpert": "mean"}, rating_scale={"min": 1, "max": 5},
                  interaction_reference_rater_group="nonexpert",
                  exclude_rater_ids=[f"{ID_PREFIXES[1]}ex"])
    if minimum is not None:
        config[DOT_MINIMUM_KEY] = minimum
    config_path.write_text(json.dumps(config), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(ROOT / "src/03_run_ratings_tool.py"),
         "--config", str(config_path), "--results-artifacts"],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
    )
    if minimum == 1:
        assert result.returncode == 1 and "at least two" in result.stderr and not out.exists()
        return None
    assert result.returncode == 0, result.stderr
    assert "Rater exclusions: 44 -> 34" in result.stdout and "Missing ratings: 34 -> 33" in result.stdout
    assert "Rater dot eligibility: 2 ->" in result.stdout
    result_manifest = json.loads((out / "run_manifest.json").read_bytes())
    for name in (REVERSAL, GAPS, ELIGIBILITY):
        assert result_manifest["artifacts"][name] == hashlib.sha256((out / name).read_bytes()).hexdigest()
        assert_private((out / name).read_text(encoding="utf-8"))
    return out


def check_engine(root, source, mapping):
    default = cli_plot_run(root, source, mapping)
    minimum_two = cli_plot_run(root, source, mapping, 2)
    cli_plot_run(root, source, mapping, 1)
    for folder, threshold, expected in ((default, "5", {"expert": [-1], "nonexpert": [1]}),
                                        (minimum_two, "2", {"expert": [-1, 2], "nonexpert": [-1, 1]})):
        gap_rows = rows(folder / GAPS)
        assert all(re.fullmatch(r"dot-\d{4}", row["anonymous_code"]) for row in gap_rows)
        coverage = rows(folder / ELIGIBILITY)
        for panel, expected_gaps in expected.items():
            assert [float(row["gap"]) for row in gap_rows if row["rater_group"] == panel] == expected_gaps
            row = next(row for row in coverage if row["rater_group"] == panel)
            assert (row["minimum"], int(row["candidate_raters"]), int(row["qualified_raters"]),
                    int(row["excluded_raters"])) == (threshold, 2, len(expected_gaps), 2-len(expected_gaps))
    expert_ai = next(r for r in rows(default / REVERSAL) if (r["rater_group"], r["group"]) == ("expert", "ai"))
    assert math.isclose(float(expert_ai["mean"]), 2.6)
    independent_margin = NormalDist().inv_cdf(.975) * math.sqrt(.8 / 4)
    assert math.isclose(float(expert_ai["ci95_high"]), 2.6 + independent_margin)
    with ZipFile(BytesIO(aggregate_zip(default))) as archive:
        assert {REVERSAL, GAPS, ELIGIBILITY} <= set(archive.namelist())
        assert_private(archive.read("run_manifest.json").decode("utf-8"))
    print("PASS. New engine CSVs, hashes, anonymous codes, exclusions, counts, rating minimums and plot values.")
    return default


def check_language():
    def contrast(group, estimate, low, high):
        return dict(rater_group="expert", group=group, baseline_group="control", estimate=estimate,
                    ci95_low=low, ci95_high=high)

    import pandas as pd
    fixtures = [contrast("lower", -.25, -.40, -.10), contrast("higher", .25, .10, .40),
                contrast("tiny", .00004, -.1, .1), contrast("equal", 0.0, -.1, .1),
                contrast("unavailable", "", "", "")]
    text = "\n".join(headline_sentences({"regressions.csv": pd.DataFrame(fixtures)}))
    for fragment in ("0.250 points lower", "0.250 points higher", "less than 0.001 points",
                     "the same on average", "no available estimate", "95% CI unavailable"):
        assert fragment in text, fragment
    assert_descriptive(text)
    for phrase in ("It CAUSES this.", "It leads to a change.", "It changed because of that.",
                   "The effect of this.", "This makes scores more variable.", "This makes scores less variable."):
        assert CAUSAL.search(phrase), phrase

    def coverage(group, shared, candidates):
        return dict(rater_group="expert", reference_rater_group="nonexpert", group=group,
                    matched_items=shared, candidate_items=candidates)

    notes = coverage_cautions([coverage("both", 9, 20), coverage("boundary", 10, 20),
                               coverage("ratio-only", 15, 200), coverage("count-only", 9, 18)])
    assert len(notes) == 4
    assert any("only 15 of 200" in note and "shared subset only" in note for note in notes)
    assert sum("item group both" in note for note in notes) == 2
    assert all("boundary" not in note for note in notes)
    names = Names({"control": "Human-written", "lower": "AI-written"},
                  {"expert": "Experts", "nonexpert": "Non-experts"})
    assert_names = headline_sentences({"regressions.csv": pd.DataFrame(fixtures[:1])}, names)
    compact = compact_headlines({"regressions.csv": pd.DataFrame(fixtures[:1])}, names)
    assert compact == ["Experts: AI-written items rated 0.25 points lower than Human-written items "
                       "(95% interval 0.10–0.40 lower)."]
    assert "Experts rated AI-written items" in assert_names[0] and "Human-written items" in assert_names[0]
    assert "Raters in expert" in text
    scale = {"min": 1, "max": 5}
    warning = ("For Experts, there were 3 comparisons against Human-written. "
               "The 95% confidence intervals are not adjusted for multiple comparisons, and with several "
               "comparisons some intervals may exclude zero by chance.")
    for contrasts, expected in (
        (fixtures[:1], []),
        (fixtures[:3], [warning]),
        ([*fixtures[:3], {**fixtures[0], "rater_group": "nonexpert"}], [warning]),
    ):
        interpretations = regression_notes({"regressions.csv": pd.DataFrame(contrasts)}, scale, names)
        assert [note for note in interpretations if "multiple comparisons" in note] == expected
    contrasts = pd.DataFrame([{**contrast("lower", -2.420942, -2.653796, -2.188089),
                               "reference_rater_group": "nonexpert"}])
    summary = compact_headlines({"interactions.csv": contrasts}, names)
    assert summary == ["Difference between gaps: the gap for Experts was 2.42 points lower than "
                       "the gap for Non-experts (95% interval 2.19–2.65 lower)."]
    assert not compact_headlines({"interactions.csv": contrasts.assign(estimate="")}, names)
    caution = few_raters("expert", 2, names)
    assert caution == "Expert results are based on only 2 raters."
    assert not few_raters("expert", 4, names)
    captions = reversal_captions(fixtures[:1], names)
    assert captions == ["Experts scored AI-written items lower than Human-written items."]
    table = pd.DataFrame([{**fixtures[0], "status": "ok"}])
    assert display_table(table, names)["Rater group"].tolist() == ["Experts"]
    assert "Status" not in display_table(table, names)
    assert "Status" in display_table(table.assign(status="Skipped"), names)
    coverage_row = {**fixtures[0], "minimum": 5, "qualified_raters": 3,
                    "candidate_raters": 4, "excluded_raters": 1}
    gaps = pd.DataFrame([{"group": "lower", "rater_group": "expert", "gap": gap} for gap in (0, 0, 1)])
    dot_text = gap_notes(gaps, [coverage_row], fixtures[:1], names)[0]
    assert "0 were below zero, 2 at zero, and 1 above zero" in dot_text
    assert "most common direction was at zero" in dot_text and "estimate was below zero" in dot_text
    audit = pd.DataFrame({"step": ["Panel 1", "Panel 2", "Item aggregation"]})
    panels = pd.DataFrame({"rater_group": ["expert", "expert", "nonexpert"]})
    assert audit_table({"row_counts.csv": audit, "descriptives.csv": panels}, names)["Step"].tolist() == [
        "Experts", "Non-experts", "Item aggregation",
    ]
    assert audit["step"].tolist() == ["Panel 1", "Panel 2", "Item aggregation"]
    lines, size = table_cell("Human-written", 28, 8, preserve_words=True)
    assert lines == ["Human-written"] and size < 8 and width(lines[0], size) <= 28
    assert_descriptive(" ".join([*assert_names, *compact, *summary, caution, *captions, dot_text]))
    print("PASS. Directional, near-zero, missing, coverage and per-rater-group multiple-comparisons wording.")


def check_group_layouts():
    import pandas as pd

    scores = {"down": 1.0, "human": 3.0, "middle": 2.5, "up": 4.0}
    labels = {"down": "Lower", "human": "Human-written", "middle": "Middle", "up": "Higher"}
    config = {"baseline_group": "human", "aggregation": {"crowd": "mean"}, "input_csv": "fixture.csv",
              "rating_scale": {"min": 1, "max": 5},
              "display_names": {"groups": labels, "rater_groups": {"crowd": "Crowd"}}}
    manifest = {key: {} for key in ("inputs", "versions", "scripts", "artifacts")}
    manifest["config"] = config
    for selected in (["down", "human"], ["down", "human", "middle"], list(scores)):
        descriptions = pd.DataFrame([
            dict(rater_group="crowd", group=group, mean=scores[group], n_items=96) for group in selected
        ])
        contrasts = pd.DataFrame([
            dict(rater_group="crowd", group=group, baseline_group="human", estimate=scores[group]-3,
                 ci95_low=scores[group]-3.2, ci95_high=scores[group]-2.8, r_squared=.4)
            for group in selected if group != "human"
        ])
        counts = pd.DataFrame({"step": ["Panel 1", *[f"Descriptive group {i + 1}"
                                for i in range(len(selected))], "Interaction global coverage, group 1"]})
        tables = {"descriptives.csv": descriptions, "regressions.csv": contrasts, "row_counts.csv": counts,
                  REVERSAL: descriptions.assign(ci95_low=descriptions["mean"]-.1,
                                                ci95_high=descriptions["mean"]+.1),
                  ELIGIBILITY: contrasts.assign(candidate_raters=1, qualified_raters=1, excluded_raters=0,
                                                minimum=5),
                  GAPS: contrasts.assign(gap=contrasts["estimate"])}
        report = build_report(("fixture", manifest, tables), "fixture.json")
        sections = {section.title: section for section in report.sections}
        assert sections[""].description == SINGLE_PANEL_NOTE
        assert not {"Difference between gaps", "Shared-item coverage", "Items rated by only one rater group"}.intersection(sections)
        assert report.audit.table["Step"].tolist() == ["Crowd", *[labels[group] for group in selected]]
        assert len(tables["row_counts.csv"]) == len(selected) + 2
        means = sections["Mean scores by group"]
        assert "higher or lower" in means.description and "cross" not in means.description
        scores_section, gaps = sections["Item scores"], sections["Differences vs baseline"]
        assert len(scores_section.interpretation) == (1 if len(selected) > 2 else 2)
        wording = " ".join([*report.headlines, *scores_section.interpretation, *gaps.interpretation])
        assert_descriptive(wording)
        headline_lines = report.headlines[0].splitlines()
        if len(selected) < 4:
            assert len(headline_lines) == 1
            assert "rated 2.00 points lower than Human-written items" in headline_lines[0]
            continue
        assert [line.split(":")[0] for line in headline_lines] == ["Crowd", "Lower", "Higher", "Middle"]
        assert len(gaps.interpretation) == 3 and wording.count("R²") == 1
        assert "3 comparisons" in wording and "may exclude zero by chance" in wording
        assert "R²" not in gaps.table
        assert gaps.table["Item group"].tolist() == ["Higher", "Middle", "Lower"]
        expected = ["Human-written", "Higher", "Middle", "Lower"]
        assert scores_section.table["Item group"].tolist() == expected
        assert [tick.get_text() for tick in means.figure.axes[0].get_xticklabels()] == expected
        dots = sections["Rater-by-rater gaps"]
        assert [tick.get_text() for tick in dots.figure.axes[0].get_yticklabels()] == [
            f"Crowd · {group} vs Human-written" for group in expected[1:]
        ]
    print("PASS. Single-panel sections and appendix, compact headlines, model-level R² and display order.")


def check_app(source, mapping):
    app = AppTest.from_file(str(ROOT / "app/app.py"), default_timeout=120).run()
    assert not app.exception and not app.error
    app.selectbox(key="config_to_load").select("").run()
    next(widget for widget in app.selectbox if widget.label == "Derived CSV").select(
        source.relative_to(ROOT).as_posix()).run()
    assert not app.exception and not app.error
    assert AUTO_NOTICE in app_text(app) and "Choose an interaction reference" in app_text(app)
    assert button(app, "Run").disabled
    assert {widget.label: widget.value for widget in app.selectbox}.items() >= mapping.items()
    dots = next(n for n in app.number_input if n.label == "Minimum ratings per group for a rater dot")
    assert dots.value == 5 and dots.proto.min == 2 and "noisier" in dots.proto.help
    next(widget for widget in app.selectbox if widget.label == "Interaction reference panel").select(
        "nonexpert").run()
    assert not button(app, "Run").disabled
    rating = next(widget for widget in app.selectbox if widget.label == "rating")
    rating.select("").run()
    assert button(app, "Run").disabled and "Map the item, group, and rating fields" in app_text(app)
    rating.select(mapping["rating"]).run()
    assert not button(app, "Run").disabled
    next(n for n in app.number_input if n.label == "Minimum ratings per group for a rater dot").set_value(2).run()
    button(app, "Run").click().run()
    assert not app.exception and not app.error
    visible = app_text(app)
    assert visible.count(ASSOCIATION) == 1 and "2 qualified and 0 were left out" in visible
    assert_private(visible + "\n".join(table.value.to_csv(index=False) for table in app.dataframe))
    assert_descriptive(visible)
    legacy = RESULTS / "creative_story_means"
    app.selectbox(key="compare_saved_run").select(legacy).run()
    assert not app.exception and "Other saved run" in [item.value.strip("*") for item in app.markdown]
    assert_descriptive(app_text(app))
    app.radio(key="active_page").set_value("Setup").run()
    assert next(n for n in app.number_input if n.label == "Minimum ratings per group for a rater dot").value == 2
    button(app, "Try with example data").click().run()
    assert not app.exception and not button(app, "Run").disabled
    assert "Example data" in app_text(app)
    button(app, "Run").click().run()
    assert not app.exception and not app.error and app.radio(key="active_page").value == "Results"
    assert "Example data" in app_text(app)
    assert {item.proto.label for item in app.get("download_button")} >= {
        "Download PDF report", "Download aggregate ZIP",
    }
    print("PASS. Setup detection, blocked and enabled Run, adjusted threshold, comparison and example end-to-end.")


def check_pdf(folder, out, pdf_python):
    run = report_run(folder)
    report = build_report(run, "Synthetic test", example=True)
    canonical = report_run(RESULTS / "creative_story_canonical_nonexpert")
    means = report_run(RESULTS / "creative_story_means")
    canonical_comparison = compare_runs(canonical, means)
    assert any("uses the median" in line for line in canonical_comparison[2])
    assert any("the estimate was" in line for line in canonical_comparison[2])
    comparison = compare_runs(run, means)
    with out.open("xb") as file:
        file.write(make_pdf(report, comparison))
    reader = (
        "from pypdf import PdfReader; import sys; pdf = PdfReader(sys.argv[1]); "
        "assert all(abs(float(p.mediabox.width)-595.276)<.01 and "
        "abs(float(p.mediabox.height)-841.890)<.01 for p in pdf.pages); "
        "pages=[page.extract_text() for page in pdf.pages]; "
        "assert 'Config file:' in pages[-1] and all('Config file:' not in p for p in pages[:-1]); "
        "print('\\n'.join(pages))"
    )
    extraction = subprocess.run([pdf_python, "-B", "-X", "utf8", "-c", reader, str(out)],
                                check=True, capture_output=True, encoding="utf-8").stdout
    clean = re.sub(r"\s+", " ", extraction)
    assert clean.count(ASSOCIATION) == 1
    for term in ("What the ratings show", "Reversal plot", "Rater-by-rater gaps", "1 qualified and 1",
                 "Data file", "Run folder", "Compare two runs", "How the data were processed",
                 "95% interval", "Example data",
                 "only 5 shared items", "different input files or file contents"):
        assert term in clean, f"PDF is missing {term}."
    for term in ("What do these terms mean?", "Glossary", "Active settings", "Run manifest"):
        assert term not in clean, term
    assert_private(clean)
    assert_descriptive(clean)
    assert all(code not in clean for code in ("dot-0001", "dot-0002"))
    print(f"PASS. A4 portrait PDF contains results, plots, comparison and the requested final appendix: {out.name}.")


def check_hashes():
    snapshot = json.loads(FINAL_SNAPSHOT.read_bytes())
    changed = {path for path, digest in snapshot.items()
               if not (ROOT / path).is_file() or hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest}
    assert changed == CAPITALISED_CONFIGS, sorted(changed)
    for path in changed:
        contents = (ROOT / path).read_bytes()
        assert contents.count(b'"human": "Human-written"') == 1
        previous = contents.replace(b'"human": "Human-written"', b'"human": "human-written"')
        assert hashlib.sha256(previous).hexdigest() == snapshot[path], path
    print(f"PASS. {len(snapshot)-len(changed)} files unchanged by SHA-256. Only the exact display-name "
          "capitalisation in two configs differs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-python", required=True, help="Local Python interpreter containing pypdf.")
    parser.add_argument("--pdf", type=Path, required=True, help="Save a checked synthetic PDF under verification.")
    args = parser.parse_args()
    target = args.pdf.resolve()
    assert target.is_relative_to(ROOT / "verification")
    with (
        TemporaryDirectory(dir=ROOT / "data/derived", prefix=".ratings-redesign-") as data,
        TemporaryDirectory(dir=RESULTS, prefix=".ratings-redesign-") as output,
    ):
        source, root = Path(data) / "privacy_fixture.csv", Path(output)
        mapping = write_fixture(source)
        folder = check_engine(root, source, mapping)
        check_language()
        check_group_layouts()
        check_pdf(folder, target, args.pdf_python)
        check_app(source, mapping)
    check_hashes()


if __name__ == "__main__":
    main()
