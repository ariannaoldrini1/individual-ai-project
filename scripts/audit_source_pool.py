"""Read-only source-pool audit; expectations are from data/README.md (2026-11-24).

Run from the project root:
    .venv/Scripts/python.exe -B scripts/audit_source_pool.py

No network calls, data changes, or record-level output. All five checksums are
verified before CSV parsing. Only selected ID/origin/creativity fields are kept.
Creativity is inspected for completeness, never printed. Other dimensions, the
raw Parquet, raw non-expert data, and model-label exclusions are not audited.
"""

import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/source/creative-story-gen"
REPOSITORY = "https://github.com/mismayil/creative-story-gen"
COMMIT = "e0a187cd9a54c7a7772ace4c655526efd23bacea"
COLUMNS = {
    "filtered_non_expert_data.csv": (
        "story_ext_id", "story_id", "story_author", "user_id", "eval_id", "creativity"
    ),
    "autometric_data.csv": ("story_ext_id",),
    "story_data.csv": ("story_ext_id", "story_author"),
    "story_id_data.csv": ("story_id", "story_ext_id"),
    "raw_expert_data.csv": ("story_id", "user_id", "eval_id", "creativity"),
}


class AuditFailure(Exception):
    """A safely reported discrepancy; never include source records."""


def check(label, observed, expected):
    passed = observed == expected
    print(f"{'PASS' if passed else 'FAIL'} {label}: observed={observed}; expected={expected}")
    if not passed:
        raise AuditFailure


def stage(label, before, after, reason):
    print(f"PASS {label}: rows {before} -> {after}; reason={reason}")


def load_verified():
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8-sig"))
    check("manifest repository matches required public repository", manifest.get("repository_url") == REPOSITORY, True)
    check("manifest commit matches pinned commit", manifest.get("commit") == COMMIT, True)
    print(f"PASS source commit: {COMMIT}")
    entries = manifest.get("files", [])
    check("manifest file entries", len(entries), 5)
    required_paths = {f"human_eval/{name}" for name in COLUMNS}
    check("manifest paths match five required CSVs", {e.get("path") for e in entries} == required_paths, True)
    verified = {}
    # No CSV is parsed until every checksum has passed.
    for entry in entries:
        relative = entry["path"]
        expected_hash = entry.get("sha256", "")
        check(f"SHA-256 format for {relative}", bool(re.fullmatch(r"[0-9a-f]{64}", expected_hash)), True)
        content = (SOURCE / relative).read_bytes()
        check(f"SHA-256 for {relative}", hashlib.sha256(content).hexdigest() == expected_hash, True)
        verified[Path(relative).name] = content
    tables = {}
    for name, fields in COLUMNS.items():
        reader = csv.reader(io.StringIO(verified[name].decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader)
        check(f"unique column names in {name}", len(header), len(set(header)))
        for field in fields:
            check(f"required column {name}/{field}", field in header, True)
        indices = [header.index(field) for field in fields]
        rows = []
        for raw in reader:
            if len(raw) != len(header):
                print(f"FAIL malformed CSV record in {name}; no record contents displayed")
                raise AuditFailure
            rows.append({field: raw[index] for field, index in zip(fields, indices)})
        tables[name] = rows
        print(f"PASS CSV parsed {name}: rows={len(rows)}")
    return tables


def group(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[row[key]].append(row)
    return result


def creativity_missing(value):
    return value.strip() in {"", "NULL", "NA", "NaN"}


def numeric_creativity(value):
    try:
        return math.isfinite(float(value))
    except (ValueError, TypeError, OverflowError):
        return False


def rating_checks(label, rows, key, shared_count, per_story):
    groups = group(rows, key)
    check(f"{label} shared stories", len(groups), shared_count)
    check(f"{label} records-per-story histogram", dict(sorted(Counter(len(v) for v in groups.values()).items())), {per_story: shared_count})
    check(f"{label} stories with wrong distinct-rater count", sum(len({r['user_id'] for r in v}) != per_story for v in groups.values()), 0)
    check(f"{label} blank rater IDs", sum(not r["user_id"].strip() for r in rows), 0)
    check(f"{label} missing or nonnumeric creativity", sum(not numeric_creativity(r["creativity"]) for r in rows), 0)
    check(f"{label} blank evaluation IDs", sum(not r["eval_id"].strip() for r in rows), 0)
    check(f"{label} duplicate evaluation-ID groups", sum(n > 1 for n in Counter(r["eval_id"] for r in rows).values()), 0)


def main():
    tables = load_verified()
    nonexpert = tables["filtered_non_expert_data.csv"]
    autometrics = tables["autometric_data.csv"]
    stories = tables["story_data.csv"]
    mapping_rows = tables["story_id_data.csv"]
    experts = tables["raw_expert_data.csv"]
    check("filtered non-expert rating records", len(nonexpert), 1365)
    check("raw expert rating records", len(experts), 1078)
    for name, rows, fields in (
        ("non-expert", nonexpert, ("story_ext_id", "story_id")),
        ("autometric", autometrics, ("story_ext_id",)),
        ("source story", stories, ("story_ext_id",)),
        ("ID mapping", mapping_rows, ("story_id", "story_ext_id")),
        ("expert", experts, ("story_id",)),
    ):
        for field in fields:
            check(f"{name} blank {field}", sum(not r[field].strip() for r in rows), 0)
    ne_ids = {r["story_ext_id"] for r in nonexpert}
    auto_ids = {r["story_ext_id"] for r in autometrics}
    check("filtered non-expert unique stories", len(ne_ids), 273)
    check("autometric unique stories", len(auto_ids), 431)
    check("duplicate autometric story-ID groups", sum(n > 1 for n in Counter(r["story_ext_id"] for r in autometrics).values()), 0)
    shared = ne_ids & auto_ids
    check("shared story IDs", len(shared), 273)
    check("filtered-only story IDs", len(ne_ids - auto_ids), 0)
    check("autometric-only story IDs", len(auto_ids - ne_ids), 158)
    shared_ne = [r for r in nonexpert if r["story_ext_id"] in shared]
    stage("non-expert shared-ID selection", len(nonexpert), len(shared_ne), "retain shared story IDs")
    check("shared non-expert records", len(shared_ne), 1365)
    check("duplicate mapping internal-ID groups", sum(n > 1 for n in Counter(r["story_id"] for r in mapping_rows).values()), 0)
    check("duplicate mapping external-ID groups", sum(n > 1 for n in Counter(r["story_ext_id"] for r in mapping_rows).values()), 0)
    check("duplicate source-origin story-ID groups", sum(n > 1 for n in Counter(r["story_ext_id"] for r in stories).values()), 0)
    mapping = {r["story_id"]: r["story_ext_id"] for r in mapping_rows}
    origin = {r["story_ext_id"]: r["story_author"] for r in stories}
    selected_mapping = [r for r in mapping_rows if r["story_ext_id"] in shared]
    stage("mapping shared-ID selection", len(mapping_rows), len(selected_mapping), "retain shared story IDs")
    check("shared mapping records", len(selected_mapping), 273)
    selected_origins = [r for r in stories if r["story_ext_id"] in shared]
    stage("source-origin shared-ID selection", len(stories), len(selected_origins), "retain shared story IDs")
    check("shared source-origin records", len(selected_origins), 273)
    check("shared IDs missing source origins", len(shared - origin.keys()), 0)
    check("non-expert ID-mapping disagreements", sum(mapping.get(r["story_id"]) != r["story_ext_id"] for r in shared_ne), 0)
    check("non-expert/source-origin disagreements", sum(origin.get(r["story_ext_id"]) != r["story_author"] for r in shared_ne), 0)
    counts = Counter(origin[story_id].casefold() for story_id in shared)
    check("shared human origin", counts.get("human", 0), 132)
    check("shared AI origin", counts.get("ai", 0), 141)
    check("shared missing or other origins", sum(v for k, v in counts.items() if k not in {"human", "ai"}), 0)
    rating_checks("non-expert", shared_ne, "story_ext_id", 273, 5)
    after_test = [r for r in experts if r["user_id"].strip() != "106"]
    stage("expert test-account exclusion", len(experts), len(after_test), "exclude user_id 106")
    check("expert records after test exclusion", len(after_test), 1030)
    cleaned = [r for r in after_test if not creativity_missing(r["creativity"])]
    stage("expert missing-creativity exclusion", len(after_test), len(cleaned), "exclude missing or literal NULL creativity")
    check("expert records after missing-creativity exclusion", len(cleaned), 958)
    check("cleaned expert records without ID mapping", sum(r["story_id"] not in mapping for r in cleaned), 0)
    mapped = [{**r, "story_ext_id": mapping[r["story_id"]]} for r in cleaned]
    stage("expert ID mapping", len(cleaned), len(mapped), "attach one-to-one story_id to story_ext_id mapping; keep all records")
    shared_experts = [r for r in mapped if r["story_ext_id"] in shared]
    stage("expert shared-ID selection", len(mapped), len(shared_experts), "retain shared story IDs")
    check("shared cleaned expert records", len(shared_experts), 546)
    rating_checks("expert", shared_experts, "story_ext_id", 273, 2)
    check("stories with both rating groups", len({r["story_ext_id"] for r in shared_ne} & {r["story_ext_id"] for r in shared_experts}), 273)
    print("PASS all implemented source-file audit checks matched the documented results")
    print("PASS scope: creativity completeness checked; other rating dimensions not established")
    print("PASS read-only audit: no input files or notes modified")


if __name__ == "__main__":
    try:
        main()
    except AuditFailure:
        print("FAIL audit stopped at discrepancy; no data or notes changed")
        sys.exit(1)
    except Exception as error:
        # Never expose exception messages that could contain source cell values.
        print(f"FAIL audit stopped: {type(error).__name__}; details suppressed to protect source records")
        sys.exit(1)
