"""Prepare and audit the local HANNA Surprise input without exposing source rows."""

import csv
from datetime import datetime, timezone
import hashlib
import json
import re
import sys
import warnings

import pandas as pd

from ratings_tool.inputs import AnalysisError, Audit, MISSING, RESULTS, ROOT
from ratings_tool.outputs import staging_directory


SOURCE_DIR = ROOT / "data/external/hanna"
SOURCE = SOURCE_DIR / "hanna_stories_annotations.csv"
SOURCE_RECORD = SOURCE_DIR / "SOURCE.txt"
DERIVED = ROOT / "data/derived"
OUT = DERIVED / "hanna_long.csv"
AUDIT_FILE = RESULTS / "hanna_adapter_audit.json"
FIELDS = {"Story ID": "item_id", "Model": "group", "Surprise": "rating", "Worker ID": "rater_id"}
EXCLUDED = {"Story", "Prompt", "Human", "Name", "Assignment ID"}
EXPECTED_GROUPS = 11
STORIES_PER_GROUP = 96
RATINGS_PER_STORY = 3
HASH_LABEL = re.compile(r"\bsha[\s_-]*256\b", re.IGNORECASE)
HASH_VALUE = re.compile(r"\b[0-9a-f]{64}\b", re.IGNORECASE)


def require(condition, message):
    if not condition:
        raise AnalysisError(message)


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify_source_record(observed, record):
    original = SOURCE_RECORD.read_bytes()
    hash_lines = [line for line in original.decode("utf-8-sig").splitlines() if HASH_LABEL.search(line)]
    pins = [HASH_VALUE.findall(line) for line in hash_lines]
    require(all(len(values) == 1 for values in pins), "A SHA-256 entry in SOURCE.txt is malformed.")
    declared = sorted({values[0].lower() for values in pins})
    record["source_hashes_declared_before_run"] = declared
    require(not declared or declared == [observed], "The HANNA source does not match the recorded SHA-256.")
    if not declared:
        newline = b"\r\n" if b"\r\n" in original else b"\n"
        separator = b"" if not original or original.endswith(b"\n") else newline
        with SOURCE_RECORD.open("ab") as manifest:
            manifest.write(separator + f"SHA-256: {observed}".encode("ascii") + newline)
    record["source_hash_status"] = "matched" if declared else "recorded local fingerprint"
    record["source_record_sha256"] = sha256(SOURCE_RECORD)


def read_projected(record, audit):
    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        headers = next(csv.reader(source, strict=True))
        require(len(headers) == len(set(headers)), "The HANNA header contains duplicate fields.")
        require(FIELDS.keys() <= set(headers), "The HANNA header is missing required fields.")
        require(EXCLUDED <= set(headers) and any(
            "work" in field.casefold() and "time" in field.casefold() for field in headers
        ), "The HANNA header differs from the expected privacy-sensitive schema.")
        record["columns_omitted_at_import"] = [field for field in headers if field not in FIELDS]
        source.seek(0)
        with warnings.catch_warnings():
            warnings.simplefilter("error", pd.errors.ParserWarning)
            frame = pd.read_csv(source, usecols=list(FIELDS), dtype=str, keep_default_na=False)
    frame = frame.rename(columns=FIELDS)
    missing = {}
    for column in FIELDS.values():
        frame[column] = frame[column].str.strip()
        missing[column] = int(frame[column].str.casefold().isin(MISSING).sum())
    worker = frame.pop("rater_id")
    codes, workers = pd.factorize(worker.mask(worker.str.casefold().isin(MISSING)), sort=False)
    record["distinct_raters"] = len(workers)
    del worker, workers
    frame["rater_id"] = [f"R{code + 1:03d}" for code in codes]
    frame["group"] = frame["group"].mask(frame["group"].str.casefold().eq("human"), "Human")
    frame["rater_group"] = "crowd"
    record["missing_values"] = missing
    audit.step("Project required columns", len(frame), len(frame), "rating rows",
               "Exclude all unused fields at import, including identifiers and free text.")
    audit.step("Replace worker IDs", len(frame), len(frame), "rating rows",
               "Assign neutral codes in first-appearance order and discard the source identifiers.")
    return frame[list(FIELDS.values()) + ["rater_group"]]


def validate(frame, record, audit):
    scores = pd.to_numeric(frame["rating"], errors="coerce")
    valid_scores = scores.between(1, 5)
    per_story = frame.groupby("item_id", sort=False).size()
    story_groups = frame.groupby("item_id", sort=False)["group"].nunique()
    stories_per_group = frame.groupby("group")["item_id"].nunique()
    record["counts"] = {
        "rows": len(frame),
        "stories": len(per_story),
        "groups": len(stories_per_group),
        "raters": record.pop("distinct_raters"),
        "story_counts_per_group_frequency": {
            int(stories): int(groups) for stories, groups in stories_per_group.value_counts().sort_index().items()
        },
        "ratings_per_story_frequency": {
            int(ratings): int(stories) for ratings, stories in per_story.value_counts().sort_index().items()
        },
        "valid_rating_range": ([float(scores[valid_scores].min()), float(scores[valid_scores].max())]
                               if valid_scores.any() else None),
        "invalid_rating_rows": int((~valid_scores).sum()),
        "duplicate_story_rater_rows": int(frame.duplicated(["item_id", "rater_id"]).sum()),
        "stories_with_inconsistent_groups": int(story_groups.ne(1).sum()),
    }
    counts = record["counts"]
    expected_stories = EXPECTED_GROUPS * STORIES_PER_GROUP
    checks = {
        "required field missing": any(record["missing_values"].values()),
        "invalid rating": counts["invalid_rating_rows"] != 0,
        "duplicate story–rater pair": counts["duplicate_story_rater_rows"] != 0,
        "inconsistent story group": counts["stories_with_inconsistent_groups"] != 0,
        "unexpected total ratings": len(frame) != expected_stories * RATINGS_PER_STORY,
        "unexpected unique story count": len(per_story) != expected_stories,
        "unexpected group count or group size": len(stories_per_group) != EXPECTED_GROUPS
        or stories_per_group.ne(STORIES_PER_GROUP).any(),
        "missing Human baseline": "Human" not in stories_per_group.index,
        "unexpected ratings per story": per_story.ne(RATINGS_PER_STORY).any(),
    }
    issues = [name for name, failed in checks.items() if failed]
    require(not issues, "Validation found discrepancies: " + ", ".join(issues) + ".")
    counts["stories_per_group"] = {group: int(n) for group, n in stories_per_group.items()}
    frame["rating"] = scores
    audit.step("Validate the complete sample", len(frame), len(frame), "rating rows",
               "Require the approved shape and valid ratings from distinct raters on each story.")


def write_audit(path, record):
    with path.open("x", encoding="utf-8", newline="\n") as destination:
        json.dump(record, destination, indent=2, ensure_ascii=False)
        destination.write("\n")


def main():
    record = {
        "script": "src/04_prepare_hanna.py",
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "expected": {"groups": EXPECTED_GROUPS, "stories_per_group": STORIES_PER_GROUP,
                     "ratings_per_story": RATINGS_PER_STORY, "rating_scale": [1, 5]},
    }
    audit = Audit()
    record["row_audit"] = audit.rows
    try:
        require(all(path.resolve() == path for path in (SOURCE, SOURCE_RECORD, DERIVED, RESULTS)),
                "A required path resolves outside its designated location.")
        require(not OUT.exists() and not AUDIT_FILE.exists(), "A stage output already exists.")
        observed = record["source_sha256"] = sha256(SOURCE)
        verify_source_record(observed, record)
        try:
            frame = read_projected(record, audit)
            validate(frame, record, audit)
        finally:
            record["source_sha256_after_read"] = sha256(SOURCE)
            require(record["source_sha256_after_read"] == observed, "The raw HANNA file changed during the run.")

        with staging_directory(RESULTS) as audit_staging:
            staged_audit = audit_staging / AUDIT_FILE.name
            destination = OUT.open("x", encoding="utf-8", newline="")
            try:
                with destination:
                    frame.to_csv(destination, index=False, lineterminator="\n")
                record["output"] = {"path": OUT.relative_to(ROOT).as_posix(), "sha256": sha256(OUT)}
                record["status"] = "passed"
                write_audit(staged_audit, record)
                staged_audit.rename(AUDIT_FILE)
            except Exception:
                OUT.unlink()
                raise
    except Exception as error:
        message = str(error) if isinstance(error, AnalysisError) else f"Operation failed ({type(error).__name__})."
        record.pop("output", None)
        record.update(status="stopped", reason=message)
        suffix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        try:
            require(RESULTS.resolve() == RESULTS, "The audit directory is unavailable.")
            failed = RESULTS / f"hanna_adapter_audit_failed_{suffix}.json"
            write_audit(failed, record)
            print(f"HANNA adapter stopped. {message} Aggregate audit saved to {failed.name}.", file=sys.stderr)
        except (OSError, AnalysisError):
            print(f"HANNA adapter stopped. {message} The aggregate audit could not be saved.", file=sys.stderr)
        return 1
    print("HANNA adapter passed. Derived ratings and aggregate audit saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
