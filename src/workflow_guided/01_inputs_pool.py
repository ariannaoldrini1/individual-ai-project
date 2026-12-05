"""Verify the pinned inputs and audit the guided analysis pool."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile


PROJECT = Path(__file__).resolve().parents[2]
SOURCE = PROJECT / "data/source/creative-story-gen"
OUTPUT = PROJECT / "results/workflow_guided/stage_1_inputs_pool.json"
AUTOMETRIC_WITHOUT_FILTERED = "present_in_autometric_absent_from_filtered_non_expert"
COLUMNS = {
    "filtered_non_expert_data.csv": (
        "story_ext_id", "story_id", "story_author", "user_id", "eval_id", "creativity"
    ),
    "autometric_data.csv": ("story_ext_id",),
    "story_data.csv": ("story_ext_id", "story_author"),
    "story_id_data.csv": ("story_id", "story_ext_id", "story_author"),
    "raw_expert_data.csv": ("story_id", "user_id", "eval_id", "creativity"),
}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def read_inputs():
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    expected = {f"human_eval/{name}" for name in COLUMNS}
    entries = manifest["files"]
    require(len(entries) == len(expected) and {e["path"] for e in entries} == expected,
            "The pinned CSV manifest differs from the five expected inputs.")

    checks = {}
    for entry in entries:
        path = entry["path"]
        digest = hashlib.sha256((SOURCE / path).read_bytes()).hexdigest()
        require(digest == entry["sha256"], f"SHA-256 mismatch for {path}.")
        checks[path] = {"sha256": digest, "matches_manifest": True}

    tables = {}
    for name, columns in COLUMNS.items():
        with (SOURCE / "human_eval" / name).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            require(set(columns) <= set(reader.fieldnames or ()), f"Missing columns in {name}.")
            tables[name] = [tuple(row[column] for column in columns) for row in reader]
    return manifest["commit"], checks, tables


def check_ratings(rows, pool, expected_count, group):
    raters = defaultdict(set)
    ratings = Counter()
    evaluations = set()
    for story, rater, evaluation, creativity in rows:
        require(rater.strip() and evaluation.strip() and evaluation not in evaluations,
                f"Invalid rater or evaluation key in {group} pool rows.")
        try:
            valid_creativity = float(creativity) in (1, 2, 3, 4, 5)
        except (ValueError, TypeError):
            valid_creativity = False
        require(valid_creativity, f"Invalid creativity in {group} pool rows.")
        raters[story].add(rater)
        ratings[story] += 1
        evaluations.add(evaluation)
    require(ratings.keys() == pool and all(
        ratings[story] == len(raters[story]) == expected_count for story in pool
    ), f"Unexpected per-story rating coverage in {group} pool rows.")
    return {
        "stories_passing": len(ratings),
        "rating_rows": len(rows),
        "ratings_per_story": expected_count,
        "distinct_raters_per_story": expected_count,
    }


def expert_partition(stories, counts):
    distribution = Counter(counts[story] for story in stories)
    return {
        "stories": len(stories),
        "cleaned_expert_rows": sum(counts[story] for story in stories),
        "stories_by_cleaned_expert_row_count": dict(sorted(distribution.items())),
    }


def audit():
    commit, checks, tables = read_inputs()
    non = tables["filtered_non_expert_data.csv"]
    auto = tables["autometric_data.csv"]
    story_rows = tables["story_data.csv"]
    mapping = tables["story_id_data.csv"]
    raw_expert = tables["raw_expert_data.csv"]

    origins = dict(story_rows)
    by_internal_id = {internal: (external, author) for internal, external, author in mapping}
    mapped_origins = {external: author for _, external, author in mapping}
    require(len(origins) == len(story_rows) and
            len(by_internal_id) == len(mapped_origins) == len(mapping) and
            origins == mapped_origins and
            all(external.strip() and author.strip() for external, author in story_rows) and
            all(internal.strip() for internal in by_internal_id),
            "Story metadata are incomplete or the story mapping is inconsistent.")
    require(all(by_internal_id.get(internal) == (external, author)
                for external, internal, author, *_ in non),
            "Non-expert story keys or origins disagree with the source mapping.")

    auto_counts = Counter(external for (external,) in auto)
    auto_ids = set(auto_counts)
    non_ids = {external for external, *_ in non}
    pool = auto_ids & non_ids
    autometric_without_filtered = auto_ids - non_ids
    autometric_without_filtered_label = (
        f"{len(autometric_without_filtered)} stories present in autometric_data.csv "
        "and absent from filtered_non_expert_data.csv"
    )
    require(len(auto_ids) == len(auto) and auto_ids <= origins.keys(),
            "Autometric story keys are duplicated or missing from source metadata.")
    require(len(pool) == 273 and non_ids == pool, "Unexpected shared pool membership.")

    no_test = [(story, rater, evaluation, creativity)
               for story, rater, evaluation, creativity in raw_expert if rater != "106"]
    present = [(story, rater, evaluation, creativity)
               for story, rater, evaluation, creativity in no_test
               if creativity.strip().upper() not in ("", "NULL")]
    require(all(story in by_internal_id for story, *_ in present),
            "A cleaned expert row has no source story mapping.")
    linked = [(by_internal_id[story][0], *rating) for story, *rating in present]
    expert = [row for row in linked if row[0] in pool]
    scoped_non = [(external, *rating) for external, _, _, *rating in non if external in pool]

    coverage = {
        "expert": check_ratings(expert, pool, 2, "expert"),
        "non_expert": check_ratings(scoped_non, pool, 5, "non-expert"),
    }
    human = sum(origins[story] == "human" for story in pool)
    origin_counts = {"human": human, "AI": len(pool) - human}
    require(origin_counts == {"human": 132, "AI": 141}, "Unexpected origin counts.")

    cleaned_counts = Counter(story for story, *_ in linked)
    outside_auto = cleaned_counts.keys() - auto_ids
    reconciliation = {
        "pool": expert_partition(pool, cleaned_counts),
        AUTOMETRIC_WITHOUT_FILTERED: {
            "description": autometric_without_filtered_label,
            **expert_partition(autometric_without_filtered, cleaned_counts),
        },
        "outside_both_pool_files": {
            **expert_partition(outside_auto, cleaned_counts),
            "in_story_data": len(outside_auto & origins.keys()),
            "in_story_id_data": len(outside_auto & mapped_origins.keys()),
            "in_filtered_non_expert": len(outside_auto & non_ids),
        },
    }
    reconciled = sum(group["cleaned_expert_rows"] for group in reconciliation.values())
    require(reconciled == len(linked), "Cleaned expert row reconciliation does not balance.")
    reconciliation["total_cleaned_expert_rows"] = reconciled
    reconciliation["total_distinct_stories_with_cleaned_expert_rows"] = len(cleaned_counts)

    operations = [
        ("Collect distinct non-expert story keys", len(non), len(non_ids),
         "Count stories for pool membership."),
        ("Collect distinct autometric story keys", len(auto), len(auto_ids),
         "Check autometric coverage and uniqueness."),
        ("Intersect story keys", {"filtered_non_expert": len(non_ids), "autometric": len(auto_ids)},
         len(pool), "Apply the documented shared pool definition."),
        ("Take the autometric set difference", len(auto_ids), len(autometric_without_filtered),
         f"Characterize the {autometric_without_filtered_label}."),
        ("Identify cleaned expert stories outside the autometric file",
         len(cleaned_counts), len(outside_auto), "Reconcile the remaining cleaned expert rows."),
        ("Exclude the expert test account", len(raw_expert), len(no_test),
         "Apply the planned expert test-account exclusion."),
        ("Drop blank or literal NULL expert creativity", len(no_test), len(present),
         "Require a recorded expert creativity score."),
        ("Link expert rows through the story mapping", len(present), len(linked),
         "Translate expert story keys to the key used for pool membership."),
        ("Keep expert rows in the shared pool", len(linked), len(expert),
         "Restrict the expert analysis to the eligible pool."),
        ("Keep non-expert rows in the shared pool", len(non), len(scoped_non),
         "Confirm that all filtered non-expert ratings belong to the eligible pool."),
    ]

    result = {
        "producing_script": "src/workflow_guided/01_inputs_pool.py",
        "source_commit": commit,
        "source_hashes": checks,
        "input_rows": {name: len(rows) for name, rows in tables.items()},
        "story_matching_columns": {
            "external_key_by_file": {
                name: "story_ext_id" for name in (
                    "autometric_data.csv", "filtered_non_expert_data.csv",
                    "story_data.csv", "story_id_data.csv",
                )
            },
            "internal_key_by_file": {
                name: "story_id" for name in (
                    "raw_expert_data.csv", "story_id_data.csv", "filtered_non_expert_data.csv",
                )
            },
            "bridge": "Use story_id_data.csv to map story_id to story_ext_id.",
        },
        "row_count_audit": [
            {"operation": operation, "before": before, "after": after, "reason": reason}
            for operation, before, after, reason in operations
        ],
        "pool_stories": len(pool),
        "pool_origin_counts": origin_counts,
        "filtered_non_expert_only_stories": len(non_ids - auto_ids),
        AUTOMETRIC_WITHOUT_FILTERED: {
            "description": autometric_without_filtered_label,
            "stories": len(autometric_without_filtered),
            "in_story_data": len(autometric_without_filtered & origins.keys()),
            "in_story_id_data": len(autometric_without_filtered & mapped_origins.keys()),
            "in_filtered_non_expert": len(autometric_without_filtered & non_ids),
            "duplicate_story_key_groups": sum(auto_counts[s] > 1 for s in autometric_without_filtered),
            "duplicate_rows_beyond_first": sum(auto_counts[s] - 1 for s in autometric_without_filtered),
            "interpretation": "The pinned files do not establish why these stories are absent "
                              "from the filtered non-expert file.",
        },
        "cleaned_expert_reconciliation": reconciliation,
        "rating_coverage": coverage,
    }
    return result, origins, expert, scoped_non


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="store_true", help="Replace the existing guided Stage 1 JSON.")
    args = parser.parse_args()
    result, _, _, _ = audit()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    contents = json.dumps(result, indent=2) + "\n"
    if args.replace:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=OUTPUT.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(contents)
        try:
            temporary.replace(OUTPUT)
        finally:
            temporary.unlink(missing_ok=True)
    else:
        with OUTPUT.open("x", encoding="utf-8") as stream:
            stream.write(contents)
    print(f"Saved Stage 1 audit to {OUTPUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
