"""Local controls for the ratings tool's existing command-line entry point."""

from contextlib import contextmanager
import csv
from datetime import datetime, timezone
from html import escape
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from tempfile import NamedTemporaryFile
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

import pandas as pd
import streamlit as st

source_directory = str(Path(__file__).resolve().parents[1] / "src")
if source_directory not in sys.path:
    sys.path.insert(0, source_directory)
from ratings_tool.inputs import (
    AnalysisError, Audit, DISPLAY_NAMES, DOT_MINIMUM_DEFAULT, DOT_MINIMUM_KEY, MISSING, RESULTS, ROOT,
    assess_panels, assess_ratings, csv_frame, digest, project_path, read_config, retain_ratings,
)
from ratings_tool.outputs import PLOTS
from ratings_tool.plot_data import PLOT_TABLES

app_directory = str(Path(__file__).resolve().parent)
if app_directory not in sys.path:
    sys.path.insert(0, app_directory)
from presentation_style import callout, scroll_to_title, table, ui_style
from results_view import GLOSSARY, build_report, compare_runs, make_pdf, show_comparison, show_report


DERIVED = ROOT / "data" / "derived"
UPLOADS = DERIVED / "ui_uploads"
CONFIGS = ROOT / "configs"
CANONICAL = CONFIGS / "creative_story_canonical.json"
EXAMPLE = CONFIGS / "synthetic_known.json"
RUN_CONFIGS = CONFIGS / "ratings_tool_ui_runs"
RUNS = RESULTS / "ui_runs"
CLI = ROOT / "src" / "03_run_ratings_tool.py"
FIELDS = ("item_id", "group", "rating", "rater_id", "rater_group")
AUTO_NOTICE = "Columns were detected automatically — please check that each one is correct before running."
ALIASES = {
    "item_id": ("item", "story_id", "item_identifier", "response_id", "document_id", "essay_id", "sample_id"),
    "group": ("item_group", "origin", "author_type", "authorship", "condition", "category", "source"),
    "rating": ("score", "creativity_rating", "creativity_score", "creativity", "value"),
    "rater_id": ("rater", "reviewer_id", "judge_id", "evaluator_id", "annotator_id", "user_id", "worker_id"),
    "rater_group": ("panel", "rater_type", "reviewer_group", "judge_group", "evaluator_group", "annotator_group"),
}
TABLES = {
    "row_counts.csv": "Row-count log",
    "descriptives.csv": "Descriptives",
    "regressions.csv": "Baseline contrasts",
    "agreement.csv": "Within-panel agreement",
    "interactions.csv": "Shared-item interaction",
    "interaction_item_coverage.csv": "Items rated by only one panel",
    "interaction_comparison_coverage.csv": "Matched coverage by comparison",
}


def project_name(path):
    return path.relative_to(ROOT).as_posix()


class FileOperationError(AnalysisError):
    pass


def file_error(operation, path, error):
    detail = type(error).__name__
    winerror = getattr(error, "winerror", None)
    if winerror is not None:
        detail += f", Windows error {winerror}"
    elif error.errno is not None:
        detail += f", errno {error.errno}"
    name = project_name(path).replace("`", "'")
    return FileOperationError(f"Could not {operation} {name} ({detail}).")


@contextmanager
def project_io(operation, path):
    try:
        yield
    except OSError as error:
        raise file_error(operation, path, error) from None


def read_bytes(path):
    with project_io("read", path):
        return path.read_bytes()


def load_config(path):
    try:
        return read_config(path)
    except AnalysisError as error:
        # The engine hides the OS error behind a safe validation message.
        original = error.__context__
        if isinstance(original, OSError):
            raise file_error("read", path, original) from None
        raise FileOperationError(f"Could not validate {project_name(path)} (AnalysisError). {error}") from None


def unlinked(path):
    """Reject symlinks and Windows reparse points without following them."""
    relative = path.relative_to(ROOT)
    if ".." in relative.parts:
        return False
    current = ROOT
    for part in relative.parts:
        current /= part
        with project_io("read metadata for", current):
            try:
                info = current.lstat()
            except FileNotFoundError:
                return True
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            return False
    return True


def project_files(folder, suffix, skip=()):
    if not unlinked(folder):
        return []

    def report_walk_error(error):
        path = Path(error.filename) if error.filename else folder
        raise file_error("read directory", path, error) from None

    files = []
    for directory, subfolders, names in os.walk(folder, onerror=report_walk_error):
        parent = Path(directory)
        subfolders[:] = [
            name for name in subfolders if name.casefold() not in skip and unlinked(parent / name)
        ]
        for name in names:
            path = parent / name
            if path.suffix.casefold() == suffix and unlinked(path):
                with project_io("read metadata for", path):
                    if path.is_file():
                        files.append(project_name(path))
    return sorted(files, key=str.casefold)


def inspect_csv(blob):
    try:
        reader = csv.reader(io.StringIO(blob.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
    except (UnicodeError, csv.Error):
        raise AnalysisError("The input CSV could not be parsed as UTF-8 CSV.") from None
    if not header:
        raise AnalysisError("The input CSV has no column names.")
    frame = csv_frame(blob, {name: name for name in header})
    return frame


def store_upload(blob):
    if not unlinked(UPLOADS):
        raise AnalysisError("The upload directory must be a regular project directory.")
    checksum = digest(blob)
    path = UPLOADS / f"{checksum}.csv"
    if not unlinked(path):
        raise AnalysisError("The stored upload path must be a regular project file.")
    with project_io("write", path):
        UPLOADS.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            with NamedTemporaryFile(dir=UPLOADS, suffix=".tmp", delete=False) as pending:
                temporary = Path(pending.name)
                try:
                    pending.write(blob)
                    pending.close()
                    try:
                        os.link(temporary, path)
                    except FileExistsError:
                        pass
                finally:
                    pending.close()
                    temporary.unlink(missing_ok=True)
    if not unlinked(path) or digest(read_bytes(path)) != checksum:
        raise AnalysisError("The stored upload does not match the CSV being uploaded.")
    return path


def new_run_path():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    return RUNS / f"{stamp}-{uuid4().hex[:8]}"


def write_config(path, settings):
    if not unlinked(path):
        raise AnalysisError("The config path must be a regular project file.")
    content = json.dumps(settings, ensure_ascii=False, indent=2) + "\n"
    with project_io("write", path):
        path.parent.mkdir(parents=True, exist_ok=True)
        stream = path.open("x", encoding="utf-8", newline="\n")
    try:
        with project_io("write", path):
            with stream:
                stream.write(content)
        load_config(path)
    except AnalysisError:
        with project_io("write", path):
            path.unlink(missing_ok=True)
        raise


def run_analysis(settings):
    """Run the same CLI used from PowerShell and return its outcome for display."""
    output = new_run_path()
    if not unlinked(output) or output.exists():
        raise AnalysisError("The run destination is unavailable.")
    config = RUN_CONFIGS / f"{output.name}.json"
    write_config(config, {**settings, "output_folder": project_name(output)})
    completed = False
    try:
        with project_io("launch", CLI):
            result = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(CLI), "--config", project_name(config),
                 "--results-artifacts"],
                cwd=ROOT, capture_output=True, encoding="utf-8", check=False,
            )
        completed = result.returncode == 0 and (output / "run_manifest.json").is_file()
        if completed:
            return output, "", ""
        diagnostic = next(
            (line.removeprefix("Ratings analysis stopped. ") for line in result.stderr.splitlines()
             if line.startswith("Ratings analysis stopped. ")),
            "The ratings tool could not complete the run.",
        )
        return None, diagnostic, result.stdout.strip()
    finally:
        if not completed:
            with project_io("write", config):
                config.unlink(missing_ok=True)
            if output.exists() and output.parent == RUNS and unlinked(output):
                with project_io("write", output):
                    shutil.rmtree(output)


def aggregate_zip(output):
    manifest_path = output / "run_manifest.json"
    manifest = json.loads(read_bytes(manifest_path))
    allowed = {*TABLES, *PLOTS, "report.md"}
    actual = set(manifest["artifacts"])
    if actual not in (allowed, allowed | PLOT_TABLES):
        raise AnalysisError("The run manifest does not list the expected aggregate artifacts.")
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name in sorted(actual | {manifest_path.name}):
            path = output / name
            if not unlinked(path):
                raise AnalysisError("A run artifact must be a regular project file.")
            blob = read_bytes(path)
            if name in actual and digest(blob) != manifest["artifacts"][name]:
                raise AnalysisError("A saved artifact differs from its manifest.")
            archive.writestr(name, blob)
    return buffer.getvalue()


def choose(label, choices, preferred, key, format_func=str, help=None, label_visibility="visible"):
    choices = list(choices)
    index = choices.index(preferred) if preferred in choices else (0 if choices else None)
    return st.selectbox(label, choices, index=index, key=key, format_func=format_func, help=help,
                        label_visibility=label_visibility)


def detect_columns(headers):
    normalized = {name: re.sub(r"[^a-z0-9]+", "_", name.casefold()).strip("_") for name in headers}
    found = {}
    for canonical_only in (True, False):
        for field in FIELDS:
            if field in found:
                continue
            aliases = (field,) if canonical_only else ALIASES[field]
            matches = [name for name, norm in normalized.items()
                       if norm in aliases and name not in found.values()]
            if len(matches) == 1:
                found[field] = matches[0]
    return found


def select_columns(frame, preset, key):
    st.subheader("Columns")
    headers = [name for name in frame.columns if name and name == name.strip()]
    defaults = preset.get("columns") if preset else detect_columns(headers)
    if not preset:
        st.warning(AUTO_NOTICE)
    mapped = {}
    columns = st.columns(2)
    for index, field in enumerate(FIELDS):
        empty_label = "Select a column" if field in FIELDS[:3] else "Unmapped"
        with columns[index % 2]:
            value = choose(field, ["", *headers], defaults.get(field, ""), f"{key}_{field}",
                           lambda name, placeholder=empty_label: name or placeholder)
        if value:
            mapped[field] = value
    return mapped


def draft_upload(label, key, file_type, *, help=None):
    """Keep the local upload in the draft when the Results page hides its widget."""
    data_key = f"draft_{key}"

    def remember():
        file = st.session_state.get(key)
        st.session_state[data_key] = file.getvalue() if file is not None else None

    file = st.file_uploader(label, type=[file_type], key=key, on_change=remember, help=help)
    if file is not None:
        return file.getvalue()
    content = st.session_state.get(data_key)
    if content is not None:
        st.caption("The last upload is still selected.")
        if st.button("Clear this upload", key=f"clear_{key}"):
            st.session_state.pop(data_key, None)
            st.rerun()
    return content


def select_settings(frame, mapped, preset, key):
    st.subheader("Settings")
    groups = sorted(set(frame[mapped["group"]]) - {""}) if "group" in mapped else []
    baseline_default = preset.get("baseline_group", "human")
    if "baseline_group" in preset and baseline_default not in groups:
        groups.append(baseline_default)
    baseline = choose("Baseline group", groups, baseline_default, f"{key}_baseline",
                      help="Each other item group is compared with this item group.")
    panels = sorted(set(frame[mapped["rater_group"]]) - {""}) if "rater_group" in mapped else ["all"]
    panel_defaults = preset.get("aggregation", {})
    reference_default = preset.get("interaction_reference_rater_group")
    references = panels.copy()
    if reference_default is not None and reference_default not in references:
        references.append(reference_default)
    reference = choose(
        "Interaction reference panel", ["", *references], reference_default, f"{key}_reference",
        lambda value: value or "Choose a reference panel",
        help="For a shared-item comparison, subtract this rater group's gap from the other group's gap.",
    )
    aggregation = dict(panel_defaults)
    panel_names = preset.get(DISPLAY_NAMES, {}).get("rater_groups", {})
    for index, panel in enumerate(panels):
        name = panel_names.get(panel, panel)
        panel_label, control, _ = st.columns([1.7, 1, 2], vertical_alignment="center")
        panel_label.text(f"{name} — summary per item")
        with control:
            aggregation[panel] = choose(
                f"{name} — summary per item", ("mean", "median"), panel_defaults.get(panel, "mean"),
                f"{key}_aggregation_{index}", format_func=str.capitalize, label_visibility="collapsed",
                help="Mean averages the ratings for an item. Median takes the middle of the ordered ratings.",
            )
    bounds = preset.get("rating_scale", {"min": 1, "max": 5})
    left, right = st.columns(2)
    scale_help = "The inclusive bounds of the rating scale used in the CSV."
    minimum = left.number_input("Rating scale minimum", value=float(bounds["min"]), key=f"{key}_min",
                                help=scale_help)
    maximum = right.number_input("Rating scale maximum", value=float(bounds["max"]), key=f"{key}_max",
                                 help=scale_help)
    dots = st.number_input(
        "Minimum ratings per group for a rater dot", min_value=2, step=1,
        value=preset.get(DOT_MINIMUM_KEY, DOT_MINIMUM_DEFAULT), key=f"{key}_dots",
        help="Each rater needs this many retained ratings in both groups. A lower minimum includes more "
             "raters and makes their mean differences noisier.",
    )
    exclusions = list(preset.get("exclude_rater_ids", [])) if "rater_id" in mapped else []
    if "rater_id" in mapped:
        with st.expander("Rater exclusions"):
            if exclusions and not st.checkbox("Use configured exclusions", value=True, key=f"{key}_configured"):
                exclusions = []
            upload = draft_upload(
                "Add exclusions from a UTF-8 text file", f"{key}_exclude", "txt",
                help="List one rater identifier per line. Matching ratings are removed before analysis.",
            )
            if upload is not None:
                try:
                    exclusions.extend(line.strip() for line in upload.decode("utf-8-sig").splitlines()
                                      if line.strip())
                except UnicodeError:
                    raise AnalysisError("Save the exclusions file as UTF-8 and upload it again.") from None
    settings = {
        "columns": mapped, "baseline_group": baseline, "aggregation": aggregation,
        "rating_scale": {"min": minimum, "max": maximum}, DOT_MINIMUM_KEY: int(dots),
    }
    if DISPLAY_NAMES in preset:
        settings[DISPLAY_NAMES] = preset[DISPLAY_NAMES]
    if exclusions:
        settings["exclude_rater_ids"] = list(dict.fromkeys(exclusions))
    if reference:
        settings["interaction_reference_rater_group"] = reference
    return settings


def readiness(frame, settings):
    mapped = settings["columns"]
    audit = Audit(echo=False)
    mapping_ok = set(FIELDS[:3]) <= mapped.keys() and len(set(mapped.values())) == len(mapped)
    checks = [
        ("Required columns mapped to distinct fields", mapping_ok,
         "Map the item, group, and rating fields to different columns."),
    ]
    reviewed = [
        ("Recorded ratings remain", ("retained",), "Check missing ratings and exclusions."),
        ("Item and group fields are complete and consistent", ("keys", "groups"),
         "Fill missing fields and assign each item to one group."),
        ("Ratings are numeric and within the scale", ("numeric", "scale"),
         "Check the mapped rating column and rating scale."),
        ("At least two item groups per rater group", ("coverage",),
         "Include retained ratings from at least two item groups in every rater group."),
        ("Baseline present in every rater group", ("baseline",),
         "Choose a baseline represented in every rater group."),
        ("Interaction reference chosen when needed", ("reference",),
         "Choose an interaction reference from the retained rater groups."),
        ("No duplicate rater–item rows", ("duplicates",),
         "Keep one retained rating per rater and item."),
        ("Aggregation set for each rater group", ("aggregation",),
         "Choose mean or median for each retained rater group."),
    ]
    if not mapping_ok:
        checks.extend((label, False, "Complete the column mapping to check this requirement.")
                      for label, _, _ in reviewed)
        return checks, audit
    frame = frame[list(mapped.values())].rename(columns={source: field for field, source in mapped.items()})
    frame = retain_ratings(frame, settings, audit)
    problems, _ = assess_ratings(frame, settings)
    if "rater_group" not in frame:
        frame["rater_group"] = "all"
    problems.update(assess_panels(frame, settings))
    retained_panels = set(frame.rater_group)
    reference = settings.get("interaction_reference_rater_group")
    if (len(retained_panels) > 1 or reference is not None) and reference not in retained_panels:
        problems["reference"] = "Choose an interaction reference panel."
    if frame.empty:
        for field in ("coverage", "baseline"):
            problems.setdefault(field, "No retained ratings are available for this check.")
    for label, fields, fix in reviewed:
        diagnostics = [problems[field] for field in fields if field in problems]
        message = " ".join([*diagnostics, fix]) if diagnostics else ""
        if fields == ("duplicates",) and "rater_id" not in mapped:
            message = "This check needs a rater column. The rater column is optional."
        checks.append((label, not diagnostics, message))
    return checks, audit


def run_controls(checks, key=None):
    ready = all(passed for _, passed, _ in checks)
    if ready:
        st.html('<p class="ratings-ready" role="status"><strong>All clear — ready to run</strong></p>')
    else:
        st.subheader("Ready to run")
        rows = []
        for label, passed, fix in checks:
            status, sign = ("pass", "✓") if passed else ("fail", "✗")
            instruction = f". {escape(fix)}" if fix and not passed else ""
            rows.append(f'<li><span class="ratings-{status}">{sign}</span> {escape(label)}{instruction}</li>')
        st.html(f'<ul class="ratings-checks">{"".join(rows)}</ul>')
    with st.container(key="run_action"):
        run = st.button("Run", type="primary", key=key, disabled=not ready)
        st.caption("Runs the analysis on the selected data with these settings and opens Results. "
                   "Nothing leaves your computer.")
    return run


def show_error(message, detail, audit=""):
    st.error(message)
    with st.expander("Show details"):
        st.text(detail)
        if audit:
            st.text(audit)


def setup_page():
    st.header("Setup")
    callout("Compare rating groups and see where raters agree. Use one CSV row per rating with an item, "
            "item group, and rating. A rater and rater group are optional.")
    st.subheader("Data")
    inputs = project_files(DERIVED, ".csv", {"personal_ratings_15"})
    config_paths = project_files(CONFIGS, ".json", {RUN_CONFIGS.name})
    canonical = project_name(CANONICAL)
    if canonical not in config_paths:
        raise AnalysisError("Restore the canonical ratings config in configs/.")

    def reset_to(path):
        st.session_state["config_to_load"] = path
        st.session_state.pop("preset", None)
        st.session_state.pop("config_filename", None)

    selected_config = st.selectbox(
        "Config", [*config_paths, ""], index=config_paths.index(canonical), key="config_to_load",
        format_func=lambda value: value or "Start without a config",
    )
    example_button, reset_button, _ = st.columns([1.3, 1.65, 3])
    example_button.button("Try with example data", on_click=reset_to, args=(project_name(EXAMPLE),))
    reset_button.button("Reset to canonical settings", type="tertiary", on_click=reset_to, args=(canonical,))
    if "preset" not in st.session_state or selected_config != st.session_state.get("selected_config"):
        for key in list(st.session_state):
            if key.startswith("draft_settings_"):
                st.session_state.pop(key)
        config = {}
        if selected_config:
            config, _, config_source, _ = load_config(ROOT / selected_config)
            config["input_csv"] = project_name(config_source)
        st.session_state.update(preset=config, selected_config=selected_config,
                                form_version=st.session_state.get("form_version", 0) + 1)
    preset = st.session_state["preset"]
    prefix = f"settings_{st.session_state['form_version']}"
    mode = st.radio("CSV source", ("Project file", "Upload CSV"), horizontal=True, key=f"{prefix}_mode")
    source = None
    blob = None
    input_label = "Choose a CSV"
    if mode == "Project file":
        selected = choose("Derived CSV", [None, *inputs], preset.get("input_csv"), f"{prefix}_source",
                          lambda value: value or "Choose a derived CSV")
        if selected is not None:
            source = ROOT / selected
            if not unlinked(source):
                raise AnalysisError("Choose a regular CSV file under data/derived.")
            blob = read_bytes(source)
            input_label = project_name(source)
    else:
        blob = draft_upload("Upload a UTF-8 CSV", f"{prefix}_upload", "csv")
        if blob is not None:
            input_label = "Uploaded CSV"
    if blob is None:
        pending, _ = readiness(pd.DataFrame(), {"columns": {}})
        run_controls([("CSV loaded", False, "Choose a project CSV or upload one."), *pending])
        return
    source_preset = preset if source and project_name(source) == preset.get("input_csv") else {}
    active_config = selected_config if source_preset else "Custom settings"
    example = project_name(EXAMPLE) == selected_config and bool(source_preset)
    if example:
        st.caption("Example data · synthetic ratings with known answers.")
    if preset and not source_preset:
        st.caption("This CSV differs from the config’s input. Review the settings for this file.")
    try:
        frame = inspect_csv(blob)
    except AnalysisError as error:
        raise FileOperationError(f"Could not parse {input_label} (AnalysisError). {error}") from None
    st.metric("CSV rows", len(frame))
    key = f"{prefix}_{digest(blob)}_{digest(input_label.encode('utf-8'))}"
    mapped = select_columns(frame, source_preset, key)
    settings = select_settings(frame, mapped, source_preset, key)
    checks, audit = readiness(frame, settings)
    ready = all(passed for _, passed, _ in checks)
    with st.expander("Show details"):
        missing = [int(frame[name].str.casefold().isin(MISSING).sum()) for name in frame.columns]
        table(pd.DataFrame({"Column": frame.columns, "Missing values": missing}))
        if audit.rows:
            table(pd.DataFrame(audit.rows))
    with st.expander("Save settings as a new config"):
        name = st.text_input("Config filename", placeholder="my_ratings.json", key="config_filename")
        save = st.button("Save config", key=f"{key}_save", disabled=not ready)
    run = run_controls(checks, key=f"{key}_run")
    if not ready or not (run or save):
        return
    if save and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.json", name):
        raise AnalysisError("Use letters, numbers, hyphens, or underscores and end the name in .json.")
    settings["input_csv"] = project_name(source if source is not None else store_upload(blob))
    if save:
        path = CONFIGS / name
        write_config(path, {**settings, "output_folder": project_name(new_run_path())})
        st.success(f"Config saved to {project_name(path)}")
    if run:
        with st.spinner("Running ratings analysis…"):
            outcome = run_analysis(settings)
        output, error, audit_log = outcome
        if output is None:
            show_error("The analysis stopped. Review the settings and file before running again.",
                       f"Run {project_name(CLI)} for {settings['input_csv']} (analysis failure). {error}",
                       audit_log)
            return
        st.session_state.update(outcome=outcome, results_config=active_config,
                                results_example=example, show_results_next=True)
        st.rerun()


def read_manifest(output):
    path = output / "run_manifest.json"
    if not unlinked(path):
        raise AnalysisError("Choose a regular saved run.")
    try:
        manifest = json.loads(read_bytes(path))
    except (UnicodeError, ValueError):
        raise FileOperationError(f"Could not parse {project_name(path)} (JSON error).") from None
    expected = ("config", "inputs", "versions", "scripts", "artifacts")
    if not isinstance(manifest, dict) or any(not isinstance(manifest.get(key), dict) for key in expected):
        raise FileOperationError(f"Could not validate {project_name(path)} (manifest structure).")
    return manifest


def saved_runs(current):
    candidates = []
    for folder in (RESULTS, RUNS):
        if not unlinked(folder) or not folder.is_dir():
            continue
        with project_io("list", folder):
            children = list(folder.iterdir())
        for path in children:
            if (path != current and unlinked(path) and path.is_dir()
                    and unlinked(path / "run_manifest.json") and (path / "run_manifest.json").is_file()):
                candidates.append(path)
    return sorted(candidates, key=project_name)


def report_run(output):
    manifest = read_manifest(output)
    tables = {}
    for name in (*TABLES, *sorted(PLOT_TABLES)):
        if name not in manifest["artifacts"]:
            continue
        path = output / name
        if not unlinked(path):
            raise AnalysisError("A run artifact must be a regular project file.")
        blob = read_bytes(path)
        if digest(blob) != manifest["artifacts"][name]:
            raise FileOperationError(f"Could not verify {project_name(path)} (checksum mismatch).")
        try:
            label_columns = ("rater_group", "group", "baseline_group", "reference_rater_group", "item_group")
            tables[name] = pd.read_csv(io.BytesIO(blob), keep_default_na=False,
                                       dtype=dict.fromkeys(label_columns, str))
        except (ValueError, UnicodeError) as error:
            raise FileOperationError(f"Could not parse {project_name(path)} ({type(error).__name__}).") from None
    add_presentation_context(manifest)
    return project_name(output), manifest, tables


def add_presentation_context(manifest):
    """Derive display-only counts from the exact retained sample when it is available."""
    config = manifest["config"]
    inputs = manifest["inputs"]
    excluded = config.get("configured_exclusion_count", 0)
    effective = dict(config)
    try:
        config_paths = [ROOT / path for path in inputs if path.endswith(".json")]
        if (len(config_paths) == 1 and config_paths[0].is_relative_to(ROOT)
                and unlinked(config_paths[0]) and config_paths[0].is_file()):
            old_path = config_paths[0]
            old, checksum, _, _ = read_config(old_path)
            # A historical canonical/means manifest may predate the optional display names.
            safe_old = {key: value for key, value in old.items()
                        if key not in (DISPLAY_NAMES, "exclude_rater_ids")}
            safe_saved = {key: value for key, value in config.items()
                          if key not in (DISPLAY_NAMES, "configured_exclusion_count")}
            if checksum == inputs[project_name(old_path)]:
                effective["exclude_rater_ids"] = old.get("exclude_rater_ids", [])
            if old_path.parent == CONFIGS and safe_old == safe_saved and not excluded:
                manifest["legacy_display_names"] = old.get(DISPLAY_NAMES, {})
        if excluded != len(effective.get("exclude_rater_ids", [])):
            return
        data_path = project_path(config["input_csv"])
        if not data_path.is_relative_to(DERIVED) or not unlinked(data_path):
            return
        blob = read_bytes(data_path)
        if inputs.get(project_name(data_path)) != digest(blob):
            return
        mapped = {key: value for key, value in config["columns"].items()
                  if key in {"item_id", "rating", "rater_group"} or key == "rater_id" and excluded}
        audit = Audit(echo=False)
        retained = retain_ratings(csv_frame(blob, mapped), effective, audit)
        if "rater_group" not in retained:
            retained["rater_group"] = "all"
        counts = retained.groupby(["rater_group", "item_id"]).size()
        manifest["item_rating_counts"] = counts.groupby(level="rater_group").agg(
            ["min", "median", "max"]).to_dict("index")
        # These filters duplicate the certified run's sample; report their counts with the existing audit.
    except AnalysisError:
        # Aggregate results remain readable when the original input or config is unavailable.
        return


def results_page():
    output = st.session_state["outcome"][0]
    if st.session_state["results_example"]:
        st.caption("Example data · synthetic ratings with known answers.")
    current = report_run(output)
    # Position the optional comparison after the headline and main results.
    with st.container():
        report = build_report(current, st.session_state["results_config"], st.session_state["results_example"])
        show_report(report)
    with st.container():
        st.subheader("Compare two runs")
        other = choose("Other saved run", [None, *saved_runs(output)], None, "compare_saved_run",
                       lambda path: project_name(path) if path else "Choose a saved run")
        comparison = None
        if other is not None:
            try:
                comparison = report_run(other)
            except AnalysisError as error:
                show_error("The saved run could not be opened. Choose another run.", str(error))
        if comparison is not None:
            comparison = compare_runs(current, comparison)
            show_comparison(comparison)
    try:
        zip_data = aggregate_zip(output)
    except AnalysisError as error:
        zip_data = None
        show_error("The ZIP could not be prepared. Check the saved run folder.", str(error))
    with st.expander("Technical appendix"):
        st.text(f"Run folder: {current[0]}")
        st.subheader("Row-count log")
        table(report.audit.table, keep_words=True)
        st.subheader("Run manifest")
        st.json(report.manifest, expanded=False)
        if zip_data is not None:
            st.download_button("Download aggregate ZIP", zip_data,
                               file_name=f"{output.name}.zip", mime="application/zip", on_click="ignore")
    try:
        pdf = make_pdf(report, comparison)
    except Exception as error:
        raise FileOperationError(
            f"Could not render the PDF for {project_name(output)} ({type(error).__name__})."
        ) from None
    st.download_button("Download PDF report", pdf, file_name=f"{output.name}.pdf",
                       mime="application/pdf", on_click="ignore")


def render():
    st.set_page_config(page_title="Ratings tool", layout="wide")
    ui_style()
    st.html('<h1 id="ratings-top" class="ratings-title">Ratings tool</h1>')
    with st.sidebar:
        st.subheader("Glossary")
        for term, definition in GLOSSARY.items():
            with st.expander(term):
                st.text(definition)
    if st.session_state.pop("show_results_next", False):
        st.session_state["active_page"] = "Results"
        scroll_to_title()
    if "outcome" not in st.session_state:
        setup_page()
    elif st.radio("Page", ("Setup", "Results"), horizontal=True, key="active_page") == "Setup":
        setup_page()
    else:
        # Keep draft widget values across navigation. Streamlit owns uploader state.
        for key in list(st.session_state):
            if (key in {"config_to_load", "config_filename"} or key.startswith("settings_")) and not (
                key.endswith("_upload") or key.endswith("_exclude")
            ):
                st.session_state[key] = st.session_state[key]
        results_page()


def main():
    try:
        render()
    except FileOperationError as error:
        show_error("The app could not complete the file operation. Check that the file is available "
                   "and try again.", str(error))
    except AnalysisError as error:
        show_error("The app could not continue. Review the selected file and settings.", str(error))


if __name__ == "__main__":
    main()
