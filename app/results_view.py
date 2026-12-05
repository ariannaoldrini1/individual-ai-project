"""Shared aggregate presentation for Streamlit and the local PDF export."""

from collections import Counter
from dataclasses import dataclass, field
from html import escape
import math
import os
from numbers import Real

import pandas as pd
import streamlit as st

from ratings_tool.inputs import DISPLAY_NAMES, DOT_MINIMUM_KEY, RESULTS
from ratings_tool.plot_data import ELIGIBILITY, GAPS, REVERSAL
from presentation_style import ASSOCIATION, callout, emphasize, table

os.environ.setdefault("MPLCONFIGDIR", str(RESULTS / ".matplotlib"))
from matplotlib.figure import Figure
from pdf_report import make_pdf
GLOSSARY = {
    "Baseline": "The item group that other item groups are compared with.",
    "Mean vs median": "The mean averages the scores. The median is the middle score after ordering them.",
    "Difference vs baseline": "The comparison group’s mean item score minus the baseline’s mean item score.",
    "Confidence interval": "A range showing how precisely a difference was estimated under the model. "
                           "When it includes zero, the data and model are compatible with no difference.",
    "HC3 standard error": "A way to estimate uncertainty that allows the spread of scores to vary across item groups.",
    "Item-clustered standard error": "A way to estimate uncertainty that accounts for two groups rating the same item.",
    "R²": "The share of variation in item scores accounted for by the item groups in the model.",
    "Exact agreement": "How often pairs of raters gave an item the same score, averaged equally across eligible items.",
    "Average gap": "The absolute distance between two ratings of the same item, averaged equally across eligible items.",
    "Interaction": "The difference between two rater groups’ gaps, calculated using items both groups rated.",
    "Shared items": "Items rated by both rater groups in a given comparison.",
}
MANIFEST_FIELDS = ("inputs", "versions", "scripts", "artifacts")
LABELS = {
    "rater_group": "Rater group", "group": "Item group", "baseline_group": "Baseline",
    "n_items": "Items", "mean": "Mean item score", "sd": "Standard deviation", "q1": "Lower quartile",
    "q3": "Upper quartile", "minimum": "Minimum", "maximum": "Maximum",
    "baseline_intercept": "Baseline mean", "estimate": "Difference vs baseline",
    "hc3_se": "HC3 standard error", "clustered_se": "Item-clustered standard error",
    "r_squared": "R²", "actual_raters": "Raters", "pair_comparisons": "Rater pairs",
    "exact_match_percent": "Exact agreement (%)", "mean_absolute_difference": "Average gap (points)",
    "reference_rater_group": "Reference rater group", "matched_group_items": "Shared comparison items",
    "matched_baseline_items": "Shared baseline items", "model_items": "Items in model",
    "stacked_rows": "Model rows", "candidate_items": "Candidate items", "matched_items": "Shared items",
    "excluded_items": "Items left out", "all_items": "All items",
    "shared_items": "Shared items", "only_one_panel_items": "Items rated by one rater group",
}
COUNTS = {
    "n_items", "actual_raters", "pair_comparisons", "matched_group_items", "matched_baseline_items",
    "model_items", "stacked_rows", "candidate_items", "matched_items", "excluded_items", "before", "after",
    "candidate_raters", "qualified_raters", "excluded_raters", "minimum_ratings",
    "all_items", "shared_items", "only_one_panel_items",
}
MEASURES = {
    "mean", "sd", "median", "q1", "q3", "minimum", "maximum", "baseline_intercept", "estimate",
    "hc3_se", "clustered_se", "r_squared", "exact_match_percent", "mean_absolute_difference",
}
COLORS = ("#1F3A5F", "#A34A0B", "#246B59", "#754983")
STYLES = (("-", "o"), ("--", "s"), ("-.", "^"), (":", "D"))
SINGLE_PANEL_NOTE = ("These comparisons need at least two rater groups; "
                     "this dataset has one, so they are not shown.")


@dataclass
class Section:
    title: str
    description: str = ""
    table: pd.DataFrame | None = None
    figure: Figure | None = None
    interpretation: list[str] = field(default_factory=list)


@dataclass
class Report:
    headlines: list[str]
    cautions: list[str]
    sections: list[Section]
    source: tuple[str, str, str]
    audit: Section
    manifest: dict
    example: bool


def number(value):
    try:
        answer = float(value)
    except (TypeError, ValueError):
        return None
    return answer if math.isfinite(answer) else None


def decimal(value):
    if value is None:
        return "—"
    if 0 < abs(value) < 0.0005:
        return "<0.001" if value > 0 else ">−0.001"
    return f"{value:.3f}"


def span(low, high):
    lo, hi = number(low), number(high)
    return (lo, hi) if lo is not None and hi is not None else None


def interval_text(interval):
    if interval is None:
        return "The 95% confidence interval is unavailable."
    lo, hi = interval
    result = ("includes zero, so the data and model are compatible with no difference"
              if lo <= 0 <= hi else "excludes zero under this model")
    return f"The 95% confidence interval is {decimal(lo)} to {decimal(hi)} points and {result}."


def difference_text(value, lower="lower", higher="higher"):
    if value is None:
        return "an unavailable difference"
    if abs(value) < 1e-12:
        return "the same on average"
    magnitude = "less than 0.001 points" if abs(value) < 0.0005 else f"{abs(value):.3f} points"
    return f"{magnitude} {lower if value < 0 else higher}"


def headline_interval(interval):
    if interval is None:
        return "95% CI unavailable"
    low, high = interval
    if high < 0:
        return f"95% CI {decimal(-high)} to {decimal(-low)} lower"
    if low > 0:
        return f"95% CI {decimal(low)} to {decimal(high)} higher"
    return f"95% CI {decimal(low)} to {decimal(high)} points"


@dataclass(frozen=True)
class Names:
    groups: dict = field(default_factory=dict)
    rater_groups: dict = field(default_factory=dict)

    @classmethod
    def from_manifest(cls, manifest):
        names = manifest["config"].get(DISPLAY_NAMES, manifest.get("legacy_display_names", {}))
        return cls(names.get("groups", {}), names.get("rater_groups", {}))

    def group(self, value):
        return self.groups.get(value, value)

    def item(self, value):
        return f"{self.group(value)} items"

    def panel(self, value):
        return self.rater_groups.get(value, value)

    def subject(self, value):
        return self.rater_groups.get(value, f"Raters in {value}")

    def contrast(self, row):
        return f"{self.group(row['group'])} vs {self.group(row['baseline_group'])}"


def records(tables, file):
    frame = tables.get(file)
    return [] if frame is None else frame.to_dict("records")


def row_interval(row):
    return span(row.get("ci95_low"), row.get("ci95_high"))


def few_raters(panel, n, names):
    if n is None or n > 3:
        return ""
    name = names.panel(panel)
    subject = {"Experts": "Expert results", "Non-experts": "Non-expert results"}.get(name, f"Results for {name}")
    return f"{subject} are based on only {int(n)} {'rater' if n == 1 else 'raters'}."


def coverage_cautions(coverage, names=Names()):
    notes = []
    for row in coverage:
        matched, candidate = int(row["matched_items"]), int(row["candidate_items"])
        group = names.group(row["group"])
        prefix = (f"{names.panel(row['rater_group'])} and {names.panel(row['reference_rater_group'])}, "
                  f"item group {group}")
        if matched < 10:
            notes.append(f"{prefix} had only {matched} shared items.")
        if 2 * matched < candidate:
            notes.append(f"For {prefix}, only {matched} of {candidate} items were rated by both panels. "
                         "The comparison describes the shared subset only.")
    return notes


def headline_sentences(tables, names=Names()):
    by_panel = {}
    agreement = records(tables, "agreement.csv")
    counts = {row["rater_group"]: number(row.get("actual_raters")) for row in agreement}
    for row in records(tables, "regressions.csv"):
        value = number(row["estimate"])
        group, baseline = names.item(row["group"]), names.item(row["baseline_group"])
        relation = difference_text(value)
        if value is None:
            phrase = f"had no available estimate for {group} versus {baseline}"
        else:
            phrase = f"rated {group} {relation} than {baseline}" if abs(value) >= 1e-12 else (
                f"rated {group} and {baseline} the same on average")
        by_panel.setdefault(row["rater_group"], []).append(
            f"{phrase} ({headline_interval(row_interval(row))})")
    sentences = []
    for panel, parts in by_panel.items():
        note = few_raters(panel, counts.get(panel), names)
        sentences.append(f"{names.subject(panel)} " + " and ".join(parts) + " in this dataset."
                         + (f" {note}" if note else ""))
    for row in records(tables, "interactions.csv"):
        value = number(row.get("estimate"))
        panel, reference = names.panel(row["rater_group"]), names.panel(row["reference_rater_group"])
        contrast = names.contrast(row)
        if value is None:
            sentences.append(f"The {contrast} gap difference for {panel} and {reference} "
                             "was unavailable on shared items.")
        elif abs(value) < 1e-12:
            sentences.append(f"On shared items, the {contrast} gaps for {panel} and {reference} "
                             f"were equal ({headline_interval(row_interval(row))}).")
        else:
            relation = difference_text(value)
            sentences.append(f"On shared items, the {contrast} gap for {panel} was {relation} "
                             f"than the gap for {reference} ({headline_interval(row_interval(row))}).")
    return sentences


def compact_interval(row):
    interval = row_interval(row)
    if interval is None:
        return "95% interval unavailable"
    low, high = interval
    if high < 0:
        return f"95% interval {abs(high):.2f}–{abs(low):.2f} lower"
    if low > 0:
        return f"95% interval {low:.2f}–{high:.2f} higher"
    return f"95% interval {low:.2f} to {high:.2f} points"


def panel_rows(rows):
    panels = {}
    for row in rows:
        panels.setdefault(row["rater_group"], []).append(row)
    return panels


def compact_comparison_list(rows, names):
    baseline = names.group(rows[0]["baseline_group"])
    entries = [(row, number(row["estimate"])) for row in rows]
    counts = Counter("unavailable" if value is None else "near zero" if abs(value) < .005
                     else "lower" if value < 0 else "higher" for _, value in entries)
    total = len(entries)
    if counts["lower"] == total or counts["higher"] == total:
        direction = "lower" if counts["lower"] else "higher"
        summary = f"All {total} comparison groups were rated {direction} than {baseline}."
    else:
        changes = [f"{counts[key]} {label}" for key, label in (
            ("lower", "lower"), ("higher", "higher"), ("near zero", "nearly equal"),
            ("unavailable", "with estimates unavailable"),
        ) if counts[key]]
        summary = f"Across {total} comparisons with {baseline}, the results were " + ", ".join(changes) + "."
    details = []
    for row, value in sorted(entries, key=lambda entry: -abs(entry[1]) if entry[1] is not None else math.inf):
        label = names.group(row["group"])
        if value is None:
            details.append(f"{label}: estimate unavailable")
            continue
        direction = "apart" if abs(value) < .005 else "lower" if value < 0 else "higher"
        interval = row_interval(row)
        if interval is None:
            limits = "interval unavailable"
        elif interval[1] < 0 and direction == "lower":
            limits = f"{abs(interval[1]):.2f}–{abs(interval[0]):.2f}"
        elif interval[0] > 0 and direction == "higher":
            limits = f"{interval[0]:.2f}–{interval[1]:.2f}"
        else:
            limits = f"{interval[0]:.2f} to {interval[1]:.2f}"
        details.append(f"{label}: {abs(value):.2f} {direction} ({limits})")
    return "\n".join([summary, *details])


def compact_headlines(tables, names):
    """Keep the per-panel summary short without changing estimate or interval inputs."""
    lines = []
    for panel, rows in panel_rows(records(tables, "regressions.csv")).items():
        if len(rows) > 2:
            lines.append(f"{names.panel(panel)}: {compact_comparison_list(rows, names)}")
            continue
        clauses = []
        for row in rows:
            value = number(row["estimate"])
            baseline = names.item(row["baseline_group"])
            comparison = names.item(row["group"])
            if value is None:
                clause = f"no estimate for {comparison} compared with {baseline}"
            elif abs(value) < .005:
                clause = f"{comparison} and {baseline} had nearly equal scores (0.00 points apart)"
            else:
                direction = "lower" if value < 0 else "higher"
                clause = f"{comparison} rated {abs(value):.2f} points {direction} than {baseline}"
            clauses.append(f"{clause} ({compact_interval(row)})")
        lines.append(f"{names.panel(panel)}: " + ". ".join(clauses) + ".")
    comparisons = [(row, estimate) for row in records(tables, "interactions.csv")
                   if (estimate := number(row.get("estimate"))) is not None]
    for row, estimate in comparisons:
        panel, reference = names.panel(row["rater_group"]), names.panel(row["reference_rater_group"])
        subject = f"the gap for {panel}"
        if abs(estimate) < .005:
            clause = f"{subject} was nearly equal to the gap for {reference} (0.00 points apart)"
        else:
            direction = "lower" if estimate < 0 else "higher"
            clause = f"{subject} was {abs(estimate):.2f} points {direction} than the gap for {reference}"
        label = "Difference between gaps"
        if len(comparisons) > 1:
            label += f" ({names.contrast(row)})"
        lines.append(f"{label}: {clause} ({compact_interval(row)}).")
    return lines


def display_table(frame, names=Names(), *, interaction=False):
    if frame is None:
        return None
    shown = {}
    for key in frame:
        if key == "status" and not frame.empty and frame[key].eq("ok").all():
            continue
        if key == "ci95_high":
            continue
        if key == "ci95_low":
            pairs = zip(frame["ci95_low"], frame["ci95_high"])
            shown["95% CI"] = [
                " to ".join(decimal(v) for v in limits) if (limits := span(low, high)) else "—"
                for low, high in pairs
            ]
            continue
        title = "Difference between gaps" if interaction and key == "estimate" else LABELS.get(
            key, key.replace("_", " ").capitalize())
        if key == "minimum" and "candidate_raters" in frame:
            title = "Minimum ratings per item group"
        cells = []
        for value in frame[key]:
            numeric = number(value)
            if value == "" or pd.isna(value):
                cells.append("—")
            elif key in ("group", "baseline_group", "item_group"):
                cells.append(names.group(value))
            elif key in ("rater_group", "reference_rater_group"):
                cells.append(names.panel(value))
            elif (key in COUNTS or (key == "minimum" and "candidate_raters" in frame)) and numeric is not None:
                cells.append(str(int(numeric)))
            elif key in MEASURES or isinstance(value, Real):
                cells.append(decimal(numeric))
            else:
                cells.append(str(value))
        shown[title] = cells
    return pd.DataFrame(shown)


def audit_table(tables, names, *, single_panel=False):
    display = display_table(tables.get("row_counts.csv"), names)
    if display is not None:
        # Descriptives preserve the order in which the engine processed the panels.
        descriptions = records(tables, "descriptives.csv")
        panels = dict.fromkeys(row["rater_group"] for row in descriptions)
        steps = {f"Panel {index}": names.panel(panel) for index, panel in enumerate(panels, 1)}
        groups = iter(names.group(row["group"]) for row in descriptions if "group" in row)
        display["Step"] = [next(groups, step) if step.startswith("Descriptive group ")
                           else steps.get(step, step) for step in display["Step"]]
        if single_panel:
            display = display.loc[~display["Step"].str.startswith("Interaction global coverage, group ")]
    return display


def settings_lines(run, config_name=None):
    folder, manifest, _ = run
    config = manifest["config"]
    names = Names.from_manifest(manifest)
    reference = config.get("interaction_reference_rater_group")
    scale = config["rating_scale"]
    methods = ", ".join(f"{names.panel(panel)}: {method}" for panel, method in config["aggregation"].items())
    line = []
    if config_name:
        line.append(f"Active config: {config_name}")
    line.extend([
        f"Data file: {config['input_csv']}", f"Run folder: {folder}",
        f"Baseline: {names.group(config['baseline_group'])}", f"Aggregation: {methods}",
        f"Interaction reference: {names.panel(reference) if reference else 'Automatic'}",
        f"Rating scale: {scale['min']:g} to {scale['max']:g}",
        f"Rater exclusions: {config.get('configured_exclusion_count', 0)}",
    ])
    effective = manifest.get("display_settings", {}).get(DOT_MINIMUM_KEY)
    if effective is not None:
        line.append(f"Minimum ratings per group for a rater dot: {effective}")
    return line


def item_scores_intro(manifest, names, tables):
    observed = dict.fromkeys(row["rater_group"] for row in records(tables, "descriptives.csv"))
    counts = manifest.get("item_rating_counts", {})
    lines = []
    for panel in observed:
        method = manifest["config"]["aggregation"][panel]
        line = f"For {names.panel(panel)}, each item score is the {method} of its retained ratings"
        count = counts.get(panel)
        if count:
            median = count["median"]
            suffix = "rating" if median == 1 else "ratings"
            frequency = f"{median:g}" if count["min"] == count["max"] else f"a median of {median:g}"
            line += f", using {frequency} {suffix} per item"
        lines.append(line + ".")
    if any(panel not in counts for panel in observed):
        lines.append("Ratings per item are unavailable for some or all rater groups in this saved run.")
    return " ".join(lines)


def descriptives_notes(tables, names, baseline):
    notes = []
    for panel, rows in panel_rows(records(tables, "descriptives.csv")).items():
        if len(rows) > 2:
            means = {row["group"]: number(row["mean"]) for row in rows}
            ranked = sorted((group for group, value in means.items() if value is not None), key=means.get)
            if ranked:
                lowest, highest = ranked[0], ranked[-1]
                high = f"{decimal(means[highest])} for {names.item(highest)}"
                low = f"{decimal(means[lowest])} for {names.item(lowest)}"
                if highest == baseline:
                    summary = f"{high} (the baseline) and the lowest was {low}"
                elif lowest == baseline:
                    summary = f"{high} and the lowest was {low} (the baseline)"
                else:
                    summary = (f"{high}, the lowest was {low}, and the mean for "
                               f"{names.item(baseline)} was {decimal(means.get(baseline))}")
                notes.append(f"For {names.panel(panel)}, the highest mean item score was {summary}.")
            continue
        notes.extend(f"{names.subject(panel)} gave {names.item(r['group'])} a mean item score "
                     f"of {decimal(number(r['mean']))} across {int(r['n_items'])} items." for r in rows)
    return notes


def regression_notes(tables, scale, names):
    contrasts = records(tables, "regressions.csv")
    counts = Counter((row["rater_group"], row["baseline_group"]) for row in contrasts)
    notes = [
        f"For {names.panel(panel)}, there were {count} comparisons against {names.group(baseline)}. "
        "The 95% confidence intervals are not adjusted for multiple comparisons, and with several "
        "comparisons some intervals may exclude zero by chance."
        for (panel, baseline), count in counts.items() if count > 1
    ]
    for panel, rows in panel_rows(contrasts).items():
        r2 = number(rows[0].get("r_squared"))
        if len(rows) > 1:
            estimates = [value for row in rows if (value := number(row["estimate"])) is not None]
            baseline = names.group(rows[0]["baseline_group"])
            if estimates:
                notes.append(f"For {names.panel(panel)}, the estimated differences from {baseline} ranged "
                             f"from {decimal(min(estimates))} to {decimal(max(estimates))} points.")
            if r2 is not None:
                notes.append(f"For {names.panel(panel)}, R² was {decimal(r2)}, meaning that item group accounted "
                             f"for {100 * r2:.1f}% of the variation in item scores across the full model.")
            else:
                notes.append(f"R², the share of variation in item scores accounted for by item group "
                             f"across the full model, was unavailable for {names.panel(panel)}.")
            continue
        r = rows[0]
        message = (f"For {names.panel(panel)}, {names.group(r['group'])} minus "
                   f"{names.group(r['baseline_group'])} was {decimal(number(r['estimate']))} points on "
                   f"the {scale['min']:g} to {scale['max']:g} scale. " + interval_text(row_interval(r)))
        if r2 is not None:
            message += f" Item group accounted for {100 * r2:.1f}% of variation in item scores."
        else:
            message += " The share of variation accounted for by item group is unavailable for this model."
        notes.append(message)
    return notes


def agreement_notes(tables, names):
    notes = []
    for r in records(tables, "agreement.csv"):
        match, gap = number(r.get("exact_match_percent")), number(r.get("mean_absolute_difference"))
        if match is None or gap is None:
            notes.append(f"{names.panel(r['rater_group'])}: {r['status']}")
        else:
            notes.append(f"For {names.panel(r['rater_group'])}, ratings matched exactly in {match:.1f}% of "
                         f"within-item comparisons on average. Pairs were {decimal(gap)} points apart "
                         "on average across eligible items.")
    return notes


def interaction_notes(tables, names):
    interactions = records(tables, "interactions.csv")
    if not interactions:
        return ["A gap difference needs at least two rater groups."]
    notes = []
    for r in interactions:
        result = number(r.get("estimate"))
        description = (f"For {names.contrast(r)}, the shared-item gap for {names.panel(r['rater_group'])} "
                       f"minus the gap for {names.panel(r['reference_rater_group'])}")
        if result is None:
            notes.append(f"{description} is unavailable. {r['status']}")
        else:
            notes.append(f"{description} was {decimal(result)} points. " + interval_text(row_interval(r)))
    return notes


def plot_figure(width, height):
    figure = Figure(figsize=(width, height), layout="constrained")
    return figure, figure.subplots()


def reversal_figure(frame, baseline, names, order=None):
    panels = frame.rater_group.unique()
    groups = list(order) if order else [baseline, *sorted(set(frame.group) - {baseline})]
    positions = {group: index for index, group in enumerate(groups)}
    figure, ax = plot_figure(9, max(4.5, 3.8 + .19 * len(panels)))
    for index, panel in enumerate(panels):
        part = frame.loc[frame.rater_group.eq(panel)].set_index("group").reindex(groups)
        color = COLORS[index % len(COLORS)]
        style, marker = STYLES[index % len(STYLES)]
        ax.plot(range(len(groups)), part["mean"], marker=marker, linestyle=style, color=color,
                label=names.panel(panel))
        for group, row in part.iterrows():
            interval = row_interval(row)
            if interval:
                x = positions[group]
                ax.vlines(x, *interval, color=color, alpha=.9)
                ax.hlines(interval, x - .035, x + .035, color=color)
    ax.set_xticks(range(len(groups)), [names.group(group) for group in groups],
                  rotation=20 if len(groups) > 4 else 0)
    ax.set_ylabel("Mean item score")
    ax.grid(axis="y", alpha=.25)
    ax.legend(loc="best")
    for item in [*ax.get_xticklabels(), *ax.get_legend().get_texts()]:
        item.set_parse_math(False)
    return figure


def gap_figure(data, coverage, regressions, names):
    figure, ax = plot_figure(9, max(3.2, .47 * len(coverage) + 1.8))
    groups = []
    estimates = {(r["rater_group"], r["group"]): number(r["estimate"]) for r in regressions}
    for index, r in enumerate(coverage):
        panel, group = r["rater_group"], r["group"]
        groups.append(f"{names.panel(panel)} · {names.contrast(r)}")
        dots = data.loc[data.rater_group.eq(panel) & data.group.eq(group), "gap"]
        jitter = ((pd.Series(range(len(dots))) % 5) - 2) * .049
        ax.scatter(dots, index + jitter, color=COLORS[0], s=22, alpha=.65)
        value = estimates.get((panel, group))
        if value is not None:
            ax.scatter(value, index, marker="D", s=65, facecolors="white", edgecolors=COLORS[1],
                       linewidths=1.6, zorder=5)
    ax.axvline(0, color="0.5", linestyle="--")
    ax.set_yticks(range(len(groups)), groups)
    for item in ax.get_yticklabels():
        item.set_parse_math(False)
    ax.invert_yaxis()
    ax.set_xlabel("Difference vs baseline (points)")
    return figure


def reversal_captions(regressions, names):
    contrasts = {}
    for row in regressions:
        value = number(row["estimate"])
        subject = names.subject(row["rater_group"])
        comparison, baseline = names.item(row["group"]), names.item(row["baseline_group"])
        if value is None:
            clause = f"{subject} had no estimate for {comparison} compared with {baseline}"
        elif abs(value) < 1e-12:
            clause = f"{subject} scored {comparison} and {baseline} at the same level"
        else:
            direction = "higher" if value > 0 else "lower"
            clause = f"{subject} scored {comparison} {direction} than {baseline}"
        contrasts.setdefault((row["group"], row["baseline_group"]), []).append(clause)
    return [", and ".join(clauses) + "." for clauses in contrasts.values()]


def gap_notes(data, coverage, regressions, names):
    estimates = {(r["rater_group"], r["group"]): number(r["estimate"]) for r in regressions}
    notes = []
    for row in coverage:
        panel, group = row["rater_group"], row["group"]
        context = f"{names.panel(panel)} ({names.contrast(row)})"
        if number(row["candidate_raters"]) is None:
            notes.append(f"{context}: anonymous dots are unavailable without a mapped rater column.")
            continue
        raw = data.loc[data.rater_group.eq(panel) & data.group.eq(group), "gap"]
        gaps = pd.to_numeric(raw)
        directions = {"below zero": int(gaps.lt(0).sum()), "at zero": int(gaps.eq(0).sum()),
                      "above zero": int(gaps.gt(0).sum())}
        below, zero, above = directions.values()
        line = (f"{context}: {row['qualified_raters']} qualified and {row['excluded_raters']} were left out. "
                f"Among the qualifying raters, {below} were below zero, {zero} at zero, and {above} above zero.")
        value = estimates.get((panel, group))
        if gaps.empty:
            note = f"A dot requires at least {row['minimum']} retained ratings in each item group."
        elif value is None:
            note = "The item-based estimate is unavailable for comparison."
        else:
            group_direction = ("at zero" if abs(value) < 1e-12 else "above zero" if value > 0 else "below zero")
            peak = max(directions.values())
            modes = [direction for direction, count in directions.items() if count == peak]
            if len(modes) > 1:
                note = f"No single direction was most common. The item-based estimate was {group_direction}."
            elif modes[0] == group_direction:
                note = f"The most common direction and the item-based estimate were both {group_direction}."
            else:
                note = (f"The most common direction was {modes[0]}. The item-based estimate was "
                        f"{group_direction}.")
        notes.append(f"{line} {note}")
    return notes


def presentation_order(tables, baseline, groups):
    estimates = {}
    for row in records(tables, "regressions.csv"):
        if (value := number(row["estimate"])) is not None:
            estimates.setdefault(row["group"], []).append(value)
    comparisons = sorted(groups - {baseline},
                         key=lambda group: (-sum(estimates[group]) / len(estimates[group])
                                            if group in estimates else math.inf, group))
    return [baseline, *comparisons]


def order_table(frame, order):
    if "group" not in frame or frame.empty:
        return frame
    columns = [column for column in ("rater_group", "reference_rater_group", "group") if column in frame]
    ranks = {group: index for index, group in enumerate(order)}
    return frame.sort_values(columns, kind="stable", key=lambda column: column.map(ranks)
                             if column.name == "group" else column)


def build_report(run, config_name, example=False):
    _, manifest, tables = run
    scale = manifest["config"]["rating_scale"]
    baseline = manifest["config"]["baseline_group"]
    names = Names.from_manifest(manifest)
    descriptions = records(tables, "descriptives.csv")
    groups = {row["group"] for row in descriptions}
    single_panel = len({row["rater_group"] for row in descriptions}) == 1
    order = presentation_order(tables, baseline, groups) if groups and (single_panel or len(groups) > 2) else None
    ordered = {file: order_table(frame, order) for file, frame in tables.items()} if order else tables
    regression_table = ordered.get("regressions.csv")
    if order and regression_table is not None:
        regression_table = regression_table.drop(columns="r_squared", errors="ignore")
    sections = [
        Section("Item scores", item_scores_intro(manifest, names, tables),
                display_table(ordered.get("descriptives.csv"), names),
                interpretation=descriptives_notes(ordered, names, baseline)),
        Section("Differences vs baseline", "Each estimate compares mean item scores with the baseline "
                "within one rater group. Intervals use HC3 standard errors.",
                display_table(regression_table, names),
                interpretation=regression_notes(ordered, scale, names)),
        Section("Agreement", "Compare pairs of raters who rated the same item, then give "
                "eligible items equal weight.",
                display_table(tables.get("agreement.csv"), names), interpretation=agreement_notes(tables, names)),
    ]
    if single_panel:
        sections.append(Section("", SINGLE_PANEL_NOTE))
    else:
        sections.extend([
            Section("Difference between gaps", "Compare two rater groups’ baseline gaps using the same items. "
                    "The intervals account for shared items.",
                    display_table(ordered.get("interactions.csv"), names, interaction=True),
                    interpretation=interaction_notes(ordered, names)),
            Section("Shared-item coverage", "Candidate items are counted across the two rater groups. "
                    "Shared items appear in both groups.",
                    display_table(ordered.get("interaction_comparison_coverage.csv"), names),
                    interpretation=coverage_cautions(records(ordered, "interaction_comparison_coverage.csv"), names)),
            Section("Items rated by only one rater group", "These totals show overlap across all rater groups.",
                    display_table(ordered.get("interaction_item_coverage.csv"), names)),
        ])
    regressions = records(ordered, "regressions.csv")
    if REVERSAL in tables:
        means = tables[REVERSAL]
        explanation = [] if single_panel and len(groups) > 2 else reversal_captions(regressions, names)
        if means["ci95_low"].eq("").any():
            explanation.append("A group with only one item has a point estimate and no interval.")
        title = "Mean scores by group" if single_panel else "Reversal plot"
        description = (
            f"Compare each group’s mean item score with the {names.group(baseline)} point to see whether "
            "it was rated higher or lower. Vertical bars show pointwise 95% confidence intervals."
            if single_panel else
            "The horizontal axis shows item groups and the vertical axis shows their mean "
            "item scores. Each line connects one rater group’s points. The vertical error "
            "bars show pointwise 95% confidence intervals. Follow a line from the baseline "
            "to see whether the score rises or falls. Lines that cross show a reversal "
            "in the ordering of the rater groups."
        )
        sections.append(Section(title, description,
                                figure=reversal_figure(means, baseline, names, order),
                                interpretation=explanation))
    if ELIGIBILITY in tables:
        eligibility = records(ordered, ELIGIBILITY)
        group_figure = (gap_figure(tables[GAPS], eligibility, regressions, names)
                        if any(number(r["candidate_raters"]) is not None for r in eligibility) else None)
        sections.append(Section(
            "Rater-by-rater gaps",
            "The rows identify the rater groups and comparisons. The horizontal axis shows differences from "
            "baseline in rating points. Dots left of zero indicate lower scores and dots right of zero "
            "indicate higher scores. Look for where the dots cluster and how spread out they are. "
            "Each dot is the difference between one rater’s mean raw ratings for the two groups, while the "
            "diamond compares item scores based on the configured mean or median, so they need not coincide.",
            figure=group_figure, interpretation=gap_notes(tables[GAPS], eligibility, regressions, names),
        ))
    config_path = (config_name if config_name and config_name.endswith(".json") else
                   next((path for path in manifest["inputs"] if path.endswith(".json")), config_name or "Custom settings"))
    source = (config_path, manifest["config"]["input_csv"], run[0])
    cautions = [note for row in records(tables, "agreement.csv")
                if (note := few_raters(row["rater_group"], number(row.get("actual_raters")), names))]
    return Report(compact_headlines(ordered, names), cautions, sections, source,
                  Section("Row-count log", table=audit_table(tables, names, single_panel=single_panel)),
                  {key: manifest[key] for key in MANIFEST_FIELDS}, example)


def input_hash(run):
    _, manifest, _ = run
    return manifest["inputs"].get(manifest["config"]["input_csv"])


def compare_runs(current, other):
    config_current, config_other = current[1]["config"], other[1]["config"]
    names = Names.from_manifest(current[1])
    first = ("Current run", settings_lines(current), headline_sentences(current[2], names))
    second = ("Other saved run", settings_lines(other), headline_sentences(other[2], Names.from_manifest(other[1])))
    changes = []
    if input_hash(current) != input_hash(other):
        changes.append("The two runs used different input files or file contents.")
    for key, name in (("columns", "column mapping"), ("baseline_group", "baseline"),
                      ("interaction_reference_rater_group", "interaction reference"), ("rating_scale", "rating scale"),
                      ("configured_exclusion_count", "exclusion count")):
        if config_current.get(key) != config_other.get(key):
            changes.append(f"The {name} differs between runs.")
    for group in sorted(config_current["aggregation"].keys() & config_other["aggregation"].keys()):
        c_method, o_method = config_current["aggregation"][group], config_other["aggregation"][group]
        if c_method != o_method:
            changes.append(f"For {names.panel(group)}, the current run uses the {c_method} and the saved "
                           f"run uses the {o_method}.")
    c_dots = current[1].get("display_settings", {}).get(DOT_MINIMUM_KEY)
    o_dots = other[1].get("display_settings", {}).get(DOT_MINIMUM_KEY)
    if o_dots is not None and c_dots != o_dots:
        changes.append(f"The rater-dot minimum changed from {o_dots} to {c_dots}.")
    if config_current["rating_scale"] == config_other["rating_scale"]:
        for file in ("regressions.csv", "interactions.csv"):
            keys = ["rater_group", "group", "baseline_group"]
            if file == "interactions.csv":
                keys.append("reference_rater_group")
            older = {tuple(r[k] for k in keys): number(r.get("estimate")) for r in records(other[2], file)}
            for row in records(current[2], file):
                estimate = number(row.get("estimate"))
                previous = older.get(tuple(row[k] for k in keys))
                if estimate is None or previous is None:
                    continue
                context = f"{names.panel(row['rater_group'])}, {names.contrast(row)}"
                if file == "interactions.csv":
                    context += f", gap difference relative to {names.panel(row['reference_rater_group'])}"
                change = estimate - previous
                changed = ("was the same in both runs" if abs(change) < 1e-12 else
                           f"was {difference_text(change)} in the current run")
                changes.append(f"For {context}, the estimate {changed} ({decimal(previous)} to "
                               f"{decimal(estimate)} points).")
    if not any("the estimate" in line for line in changes):
        changes.append("A numerical comparison needs a matching contrast, rating scale, and available estimates.")
    return first, second, changes


def show_report(report):
    st.subheader("What the ratings show")
    lines = []
    for headline in report.headlines:
        line, *details = headline.splitlines()
        panel, _, estimate = line.partition(": ")
        lines.append(f"<p><strong>{escape(panel)}:</strong> {emphasize(estimate, headline=True)}</p>")
        if details:
            items = "\n".join(f"<li>{emphasize(detail, headline=True)}</li>" for detail in details)
            lines.append(f"<ul>{items}</ul>")
    lines.extend(f'<p class="association">{escape(note)}</p>' for note in report.cautions)
    st.html(f'<div class="ratings-headlines">{"".join(lines)}'
            f'<p class="association">{escape(ASSOCIATION)}</p></div>')
    for section in report.sections:
        if section.title:
            st.subheader(section.title)
        callout(section.description)
        if section.table is not None:
            if section.table.empty:
                st.caption("No rows are available for this run.")
            else:
                table(section.table)
        if section.figure is not None:
            st.pyplot(section.figure, width=560, alt=section.title)
            larger = st.expander(f"Enlarge {section.title}", key=f"enlarge_{section.title}", on_change="rerun")
            if larger.open:
                with larger:
                    st.pyplot(section.figure, alt=f"{section.title}, enlarged")
        callout(section.interpretation)


def show_comparison(comparison):
    current, other, changes = comparison
    for column, run in zip(st.columns(2), (current, other)):
        with column:
            st.markdown(f"**{run[0]}**")
            for line in run[1]:
                st.text(line)
            callout(run[2])
    callout(changes)
