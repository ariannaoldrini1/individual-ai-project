"""Aggregate tables, plots, and reproducibility manifest."""

from contextlib import contextmanager
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import sys
from uuid import uuid4

import numpy as np
import pandas as pd

from .inputs import AnalysisError, RESULTS, ROOT, digest
from .inputs import DOT_MINIMUM_DEFAULT, DOT_MINIMUM_KEY

PLOTS = ("distributions.png", "baseline_differences.png")
PACKAGE_VERSIONS = ("matplotlib", "numpy", "pandas", "scipy", "statsmodels")


@contextmanager
def staging_directory(parent):
    """Keep the destination's inherited Windows ACL on published files."""
    folder = parent / f".staging-{uuid4().hex}"
    folder.mkdir()
    try:
        yield folder
    finally:
        shutil.rmtree(folder)


def table(frame):
    def cell(value):
        if pd.isna(value):
            return "—"
        if isinstance(value, float):
            return f"{value:.8g}"
        return str(value).replace("|", "&#124;").replace("\n", " ").replace("\r", " ")

    def row(values):
        return "| " + " | ".join(cell(value) for value in values) + " |"

    return "\n".join([row(frame.columns), row(["---"] * len(frame.columns)),
                      *(row(record) for record in frame.itertuples(index=False, name=None))])


def figures(folder, summaries, regressions, config):
    # Keep Matplotlib's font cache within the permitted output tree.
    os.environ["MPLCONFIGDIR"] = str(RESULTS / ".matplotlib")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    panels = list(summaries.groupby("rater_group", sort=True))
    fig, axes = plt.subplots(len(panels), 1, squeeze=False, figsize=(8, 3 * len(panels)),
                             layout="constrained")
    for (panel, items), ax in zip(panels, axes[:, 0]):
        groups = list(items.groupby("group", sort=True))
        ax.boxplot([part.item_summary for _, part in groups],
                   tick_labels=[group for group, _ in groups], whis=(0, 100), showfliers=False)
        ax.set(title=panel, ylabel="Item rating summary",
               ylim=(config["rating_scale"]["min"], config["rating_scale"]["max"]))
        ax.tick_params(axis="x", labelrotation=15)
    fig.savefig(folder / PLOTS[0], dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, max(3, .46 * len(regressions) + 1.5)),
                           layout="constrained")
    for position, row in enumerate(regressions.itertuples(index=False)):
        if np.isfinite(row.ci95_low) and np.isfinite(row.ci95_high):
            ax.hlines(position, row.ci95_low, row.ci95_high, color="tab:blue")
            ax.plot(row.estimate, position, "o", color="tab:blue")
        else:
            ax.plot(row.estimate, position, "x", color="tab:orange")
    ax.set_yticks(range(len(regressions)), [f"{r.rater_group} · {r.group}"
                                          for r in regressions.itertuples(index=False)])
    ax.invert_yaxis()
    ax.axvline(0, color="0.5", linestyle="--")
    ax.set_xlabel(f"Difference vs {config['baseline_group']} (normal 95% HC3 CI)")
    fig.savefig(folder / PLOTS[1], dpi=160)
    plt.close(fig)


def write_outputs(out, summaries, frames, audit, config, config_hash, input_hash,
                  config_path, source, runner, *, extra=None):
    frames["row_counts.csv"] = pd.DataFrame(audit.rows)
    all_frames = {**frames, **(extra or {})}
    names = {*all_frames, *PLOTS, "report.md", "run_manifest.json"}
    if any(path.parent == out and path.name in names for path in (source, config_path)):
        raise AnalysisError("A run artifact would overwrite an input file.")
    out.mkdir(parents=True, exist_ok=extra is None)
    with staging_directory(out) as folder:
        for name, frame in all_frames.items():
            frame.to_csv(folder / name, index=False, float_format="%.17g", lineterminator="\n")
        figures(folder, summaries, frames["regressions.csv"], config)
        report = [
            "# Ratings analysis",
            "Each item receives equal weight within its panel. Group contrasts use OLS "
            "with HC3 standard errors and normal 95% intervals. Pairwise agreement averages "
            "actual rater pairs within each item before averaging across eligible items.",
            "The distribution plot shows quartiles and observed ranges. Crosses in the "
            "contrast plot mark estimates whose intervals are unavailable.",
            "![Item rating distributions](distributions.png)",
            "![Differences from baseline](baseline_differences.png)",
        ]
        for heading, name in (("Descriptives", "descriptives.csv"),
                              ("Baseline contrasts", "regressions.csv"),
                              ("Within-panel agreement", "agreement.csv")):
            report.extend((f"## {heading}", table(frames[name])))
        report.extend(("## Shared-item interaction",
                       "Each interaction is the comparison panel’s gap minus the reference "
                       "panel’s gap, using the same items in both panels. Intervals use "
                       "item-clustered standard errors with a finite-sample correction and "
                       "normal 95% critical values. The panel analyses above use all valid items."))
        if frames["interactions.csv"].empty:
            report.append("Skipped because the data contain fewer than two rater groups.")
        else:
            report.append(table(frames["interactions.csv"]))
        report.extend(("### Items rated by only one panel",
                       table(frames["interaction_item_coverage.csv"])))
        if not frames["interaction_comparison_coverage.csv"].empty:
            report.extend(("### Matched coverage by comparison",
                           table(frames["interaction_comparison_coverage.csv"])))
        report.extend(("## Row counts", table(frames["row_counts.csv"])))
        (folder / "report.md").write_text("\n\n".join(report) + "\n", encoding="utf-8")
        safe_config = {key: value for key, value in config.items() if key != "exclude_rater_ids"}
        safe_config["configured_exclusion_count"] = len(config.get("exclude_rater_ids", []))
        scripts = [runner, *sorted(Path(__file__).parent.glob("*.py"))]
        manifest = {
            "inputs": {path.relative_to(ROOT).as_posix(): checksum
                       for path, checksum in ((config_path, config_hash), (source, input_hash))},
            "config": safe_config,
            "command": [".venv-my-analysis/Scripts/python.exe", "-B", "-X", "utf8",
                        runner.relative_to(ROOT).as_posix(), "--config",
                        config_path.relative_to(ROOT).as_posix()],
            "python": sys.version.split()[0],
            "versions": {package: version(package) for package in PACKAGE_VERSIONS},
            "row_counts": audit.rows,
            "scripts": {path.relative_to(ROOT).as_posix(): digest(path.read_bytes())
                        for path in scripts},
            "artifacts": {name: digest((folder / name).read_bytes())
                          for name in sorted(names - {"run_manifest.json"})},
        }
        if extra is not None:
            manifest["command"].append("--results-artifacts")
            manifest["display_settings"] = {DOT_MINIMUM_KEY: config.get(DOT_MINIMUM_KEY, DOT_MINIMUM_DEFAULT)}
        (folder / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                                  encoding="utf-8")
        # Publish the manifest last. It certifies the artifact set only after every write.
        (out / "run_manifest.json").unlink(missing_ok=True)
        for name in sorted(names - {"run_manifest.json"}):
            (folder / name).replace(out / name)
        (folder / "run_manifest.json").replace(out / "run_manifest.json")
