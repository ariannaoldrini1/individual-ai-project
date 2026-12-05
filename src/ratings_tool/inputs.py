"""Configuration, validation, and aggregate audit logging."""

import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results" / "ratings_tool"
REQUIRED = {"item_id", "group", "rating"}
OPTIONAL = {"rater_id", "rater_group"}
MISSING = {"", "null", "na", "nan"}
DOT_MINIMUM_DEFAULT = 5
DOT_MINIMUM_KEY = "minimum_ratings_per_group_for_rater_dot"
DISPLAY_NAMES = "display_names"


class AnalysisError(Exception):
    """A validation error whose message is safe to show in aggregate logs."""


class Audit:
    def __init__(self, *, echo=True):
        self.rows = []
        self.echo = echo

    def step(self, step, before, after, unit, reason, **context):
        self.rows.append(dict(step=step, before=int(before), after=int(after), unit=unit,
                              reason=reason, **context))
        if self.echo:
            print(f"{step}: {before} -> {after} {unit}. {reason}", flush=True)

    def select(self, frame, mask, step, reason, unit="rating rows"):
        selected = frame.loc[mask].copy()
        self.step(step, len(frame), len(selected), unit, reason)
        return selected


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def project_path(value):
    if not isinstance(value, str) or not value.strip():
        raise AnalysisError("A project file path is missing or invalid.")
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or path.is_relative_to(ROOT / "data" / "external"):
        raise AnalysisError("A file path is outside the permitted project location.")
    return path


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def unique_keys(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise AnalysisError("The JSON config contains duplicate keys.")
    return record


def read_config(path):
    try:
        blob = path.read_bytes()
        config = json.loads(blob, object_pairs_hook=unique_keys)
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise AnalysisError("The JSON config could not be read.") from None
    expected = {"input_csv", "columns", "baseline_group", "aggregation",
                "rating_scale", "output_folder"}
    if not isinstance(config, dict) or not expected <= config.keys() or (
        config.keys() - expected - {
            "exclude_rater_ids", "interaction_reference_rater_group", DOT_MINIMUM_KEY, DISPLAY_NAMES,
        }
    ):
        raise AnalysisError("The config has missing or unknown settings.")
    columns = config["columns"]
    if (not isinstance(columns, dict) or not REQUIRED <= columns.keys()
            or columns.keys() - REQUIRED - OPTIONAL
            or not all(label(value) for value in columns.values())
            or len(set(columns.values())) != len(columns)):
        raise AnalysisError("Map each required field to a distinct CSV column.")
    if not label(config["baseline_group"]):
        raise AnalysisError("The configured baseline group must be a nonempty label.")
    if "interaction_reference_rater_group" in config and not label(
        config["interaction_reference_rater_group"]
    ):
        raise AnalysisError("The interaction reference rater group must be a nonempty label.")
    aggregation = config["aggregation"]
    if (not isinstance(aggregation, dict) or not aggregation
            or not all(label(key) and value in ("mean", "median")
                       for key, value in aggregation.items())):
        raise AnalysisError("Configure mean or median aggregation for each panel.")
    scale = config["rating_scale"]
    if (not isinstance(scale, dict) or set(scale) != {"min", "max"}
            or not all(type(value) in (int, float) and math.isfinite(value)
                       for value in scale.values()) or scale["min"] >= scale["max"]):
        raise AnalysisError("The rating scale must have finite bounds with min below max.")
    exclusions = config.get("exclude_rater_ids", [])
    if (not isinstance(exclusions, list) or not all(label(value) for value in exclusions)
            or (exclusions and "rater_id" not in columns)):
        raise AnalysisError("Rater exclusions require string IDs and a mapped rater ID column.")
    minimum = config.get(DOT_MINIMUM_KEY, DOT_MINIMUM_DEFAULT)
    if type(minimum) is not int or minimum < 2:
        raise AnalysisError("The rater dot minimum must be a whole number of at least two.")
    names = config.get(DISPLAY_NAMES, {})
    if (not isinstance(names, dict) or names.keys() - {"groups", "rater_groups"}
            or any(not isinstance(mapping, dict) or not all(label(key) and label(value)
                   for key, value in mapping.items()) for mapping in names.values())):
        raise AnalysisError("Display names must map item or rater group labels to nonempty names.")
    source = project_path(config["input_csv"])
    out = project_path(config["output_folder"])
    if out == RESULTS or not out.is_relative_to(RESULTS):
        raise AnalysisError("The output folder must be a run folder under results/ratings_tool.")
    return config, digest(blob), source, out


def csv_frame(blob, columns):
    """Read only mapped fields, and reject malformed rows without exposing cells."""
    try:
        reader = csv.reader(io.StringIO(blob.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        if len(set(header)) != len(header):
            raise AnalysisError("The input CSV has duplicate column names.")
        missing = len(set(columns.values()) - set(header))
        if missing:
            raise AnalysisError(f"The input CSV is missing {missing} mapped columns.")
        indices = [header.index(col) for col in columns.values()]
        records = []
        for row_number, row in enumerate(reader, 1):
            if len(row) != len(header):
                raise AnalysisError(f"CSV data record {row_number} has the wrong width.")
            records.append([row[index].strip() for index in indices])
        return pd.DataFrame(records, columns=list(columns), dtype="str")
    except (UnicodeError, csv.Error):
        raise AnalysisError("The input CSV could not be parsed as UTF-8 CSV.") from None


def retain_ratings(frame, config, audit):
    if "rater_id" in frame:
        frame = audit.select(frame, ~frame.rater_id.isin(config.get("exclude_rater_ids", [])),
                             "Rater exclusions", "Apply configured rater exclusions.")
    frame = audit.select(frame, ~frame.rating.str.casefold().isin(MISSING),
                         "Missing ratings", "Keep rows with a recorded rating.")
    return frame


def assess_ratings(frame, config):
    """Return CLI diagnostics in priority order, keyed for the readiness checklist."""
    problems = {}
    if frame.empty:
        problems["retained"] = "No ratings remain after exclusions and missing-rating removal."
    keys = [field for field in ("item_id", "group", "rater_id", "rater_group") if field in frame]
    missing_keys = int(frame[keys].eq("").any(axis=1).sum())
    if missing_keys:
        problems["keys"] = f"{missing_keys} retained rows have missing IDs or group labels."
    numeric = pd.to_numeric(frame.rating, errors="coerce")
    invalid = int((~np.isfinite(numeric)).sum())
    if invalid:
        problems["numeric"] = f"{invalid} retained ratings are nonnumeric or nonfinite."
    scale = config["rating_scale"]
    if not all(math.isfinite(value) for value in scale.values()) or scale["min"] >= scale["max"]:
        problems["scale"] = "The rating scale minimum must be below its maximum."
    else:
        outside = int((np.isfinite(numeric) & ~numeric.between(scale["min"], scale["max"])).sum())
        if outside:
            problems["scale"] = f"{outside} retained ratings are outside the configured rating scale."
    if "rater_id" in frame:
        duplicates = int(frame.duplicated(["rater_id", "item_id"]).sum())
        if duplicates:
            problems["duplicates"] = f"{duplicates} duplicate rater–item rows beyond the first row per pair."
    inconsistent = int((frame.groupby("item_id").group.nunique() > 1).sum())
    if inconsistent:
        problems["groups"] = f"{inconsistent} items have conflicting item group labels."
    return problems, numeric


def assess_panels(frame, config):
    problems = {}
    panels = frame.groupby("rater_group", sort=True)
    absent = len(set(panels.groups) - set(config["aggregation"]))
    if absent:
        problems["aggregation"] = f"{absent} observed rater groups have no configured aggregation."
    baseline = config["baseline_group"]
    no_baseline = sum(baseline not in set(panel.group) for _, panel in panels)
    if no_baseline:
        problems["baseline"] = f"The configured baseline is missing in {no_baseline} rater groups."
    too_few = sum(panel.group.nunique() < 2 for _, panel in panels)
    if too_few:
        problems["coverage"] = f"{too_few} rater groups have fewer than two item groups."
    return problems


def load_ratings(source, config, audit):
    try:
        blob = source.read_bytes()
    except OSError:
        raise AnalysisError("The input CSV could not be read.") from None
    frame = retain_ratings(csv_frame(blob, config["columns"]), config, audit)
    problems, numeric = assess_ratings(frame, config)
    if problems:
        raise AnalysisError(next(iter(problems.values())))
    frame["rating"] = numeric.astype(float)
    if "rater_group" not in frame:
        frame["rater_group"] = "all"
    problems = assess_panels(frame, config)
    if problems:
        raise AnalysisError(next(iter(problems.values())))
    return frame, digest(blob)
