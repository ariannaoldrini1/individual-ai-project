"""Verify pinned sources and prepare the local creative-story ratings table."""

import json
import sys

import numpy as np
import pandas as pd

from ratings_tool.inputs import AnalysisError, Audit, MISSING, ROOT, RESULTS, csv_frame, digest
from ratings_tool.outputs import staging_directory

SOURCE = ROOT / "data/source/creative-story-gen"
DERIVED = ROOT / "data/derived"
OUT = DERIVED / "creative_story_long.csv"
AUDIT_FILE = RESULTS / "creative_story_adapter_audit.json"
COMMIT = "e0a187cd9a54c7a7772ace4c655526efd23bacea"
PINS = {
    "filtered_non_expert_data.csv": "540fe26d4aeec8ad8f51570b29a174c01a63356f3aa9e769f523439215c23e82",
    "autometric_data.csv": "8abd33d946f94995ec0fc48700ecb053db234b2caed52e8f643d02fd75b24443",
    "story_data.csv": "2e411f18590e6b32088e65d032b136b0cb52d95eb4a3b4753f65cac87dfc377c",
    "story_id_data.csv": "ae00d8bbb1f699dd4cef2b9fdc07b33afa43669ededccb6b710f6471832123ce",
    "raw_expert_data.csv": "8de3f86d72808fce9f1f719800189ef6899c54782181d408b5c0386653c3fb6c",
}
FIELDS = {
    "filtered_non_expert_data.csv": ("user_id", "story_id", "story_ext_id", "story_author",
                                     "creativity"),
    "autometric_data.csv": ("story_ext_id", "dsi"),
    "story_data.csv": ("story_ext_id", "story_author"),
    "story_id_data.csv": ("story_id", "story_ext_id", "story_author"),
    "raw_expert_data.csv": ("user_id", "story_id", "creativity"),
}
LONG_COLUMNS = ["item_id", "group", "rating", "rater_id", "rater_group"]


def require(condition, message):
    if not condition:
        raise AnalysisError(message)


def pinned_inputs():
    manifest_path = SOURCE / "manifest.json"
    manifest_blob = manifest_path.read_bytes()
    manifest = json.loads(manifest_blob)
    declared = [(record["path"], record["sha256"]) for record in manifest["files"]]
    require(manifest["commit"] == COMMIT
            and manifest["repository_url"] == "https://github.com/mismayil/creative-story-gen"
            and sorted(declared) == sorted((f"human_eval/{name}", sha) for name, sha in PINS.items()),
            "The source manifest differs from the five approved pins.")
    hashes = {manifest_path.relative_to(ROOT).as_posix(): digest(manifest_blob)}
    blobs = {}
    for name, expected in PINS.items():
        path = SOURCE / "human_eval" / name
        blob = path.read_bytes()
        observed = digest(blob)
        require(observed == expected, f"Source checksum mismatch for {name}.")
        blobs[name] = blob
        hashes[path.relative_to(ROOT).as_posix()] = observed
    print("Verified SHA-256 for all five pinned source files before parsing.", flush=True)
    tables = {name: csv_frame(blob, dict(zip(FIELDS[name], FIELDS[name])))
              for name, blob in blobs.items()}
    return tables, hashes


def unique_nonblank(frame, key):
    return frame[key].is_unique and not frame[key].eq("").any()


def rated_panel(ratings, panel, origins, per_item, n_raters, audit):
    before = len(ratings)
    ratings = ratings.merge(origins, on="story_ext_id", how="left", validate="many_to_one")
    audit.step(f"Attach actual origins for {panel}", before, len(ratings), "rating rows",
               "Use source origin labels for the retained pool.")
    require(len(ratings) == before and not ratings.group.isna().any(),
            "A retained rating has no actual source origin.")
    numeric = pd.to_numeric(ratings.creativity, errors="coerce")
    require(numeric.isin([1, 2, 3, 4, 5]).all(), "A retained creativity score is invalid.")
    require(not ratings.user_id.eq("").any()
            and not ratings.duplicated(["story_ext_id", "user_id"]).any()
            and ratings.user_id.nunique() == n_raters
            and ratings.story_ext_id.nunique() == 273
            and ratings.groupby("story_ext_id").size().eq(per_item).all(),
            f"The {panel} panel does not match the approved rating and rater counts.")
    return ratings.rename(columns={"story_ext_id": "item_id", "user_id": "rater_id"}).assign(
        rating=numeric, rater_group=panel
    )[LONG_COLUMNS]


def prepare(tables, audit):
    mapping = tables["story_id_data.csv"]
    stories = tables["story_data.csv"]
    auto = tables["autometric_data.csv"]
    expert = tables["raw_expert_data.csv"]
    nonexpert = tables["filtered_non_expert_data.csv"]
    require((len(mapping), len(stories), len(auto), len(expert), len(nonexpert))
            == (479, 479, 431, 1078, 1365), "Pinned source row counts differ from expectations.")
    require(unique_nonblank(mapping, "story_id")
            and all(unique_nonblank(table, "story_ext_id") for table in (mapping, stories, auto)),
            "A pinned source key is blank or duplicated.")
    pool = set(nonexpert.story_ext_id) & set(auto.story_ext_id)
    audit.step("Shared story pool", len(set(nonexpert.story_ext_id)), len(pool), "items",
               "Retain filtered non-expert story IDs also present in the autometric source.")
    require(len(pool) == 273 and pool == set(nonexpert.story_ext_id)
            and pool <= set(stories.story_ext_id) and pool <= set(mapping.story_ext_id),
            "The approved shared story pool could not be verified.")
    auto_pool = audit.select(auto, auto.story_ext_id.isin(pool), "Autometric pool check",
                             "Check target coverage without using DSI to exclude stories.", "items")
    require(np.isfinite(pd.to_numeric(auto_pool.dsi, errors="coerce")).all(),
            "The shared pool contains missing or invalid DSI values.")
    origins = audit.select(stories, stories.story_ext_id.isin(pool), "Story origin pool",
                           "Retain source origin labels for the approved pool.", "items")
    origins = origins.assign(group=origins.story_author.str.casefold())[["story_ext_id", "group"]]
    require(origins.group.value_counts().to_dict() == {"human": 132, "ai": 141},
            "The approved counts by actual origin could not be verified.")
    mapped_ids = mapping.set_index("story_id").story_ext_id
    require(nonexpert.story_id.map(mapped_ids).eq(nonexpert.story_ext_id).all(),
            "The non-expert story IDs disagree with the source mapping.")
    source_origins = stories.set_index("story_ext_id").story_author.str.casefold()
    require(all(table.story_ext_id.map(source_origins).eq(table.story_author.str.casefold()).all()
                for table in (mapping, nonexpert)),
            "Source origin labels disagree between pinned tables.")
    before = len(expert)
    expert = expert.merge(mapping[["story_id", "story_ext_id"]], on="story_id", how="left",
                          validate="many_to_one")
    audit.step("Expert story ID mapping", before, len(expert), "rating rows",
               "Attach external story IDs using the one-to-one story mapping.")
    require(not expert.story_ext_id.isna().any(), "An expert rating has no mapped story ID.")
    expert = audit.select(expert, expert.story_ext_id.isin(pool), "Expert pool restriction",
                          "Keep expert rows for the approved shared stories.")
    require(len(expert) == 615, "The starting expert pool does not contain 615 rows.")
    expert = audit.select(expert, expert.user_id.ne("106"), "Expert test-account exclusion",
                          "Apply the documented source test-account exclusion.")
    require(len(expert) == 591, "The expert test-account exclusion did not leave 591 rows.")
    expert = audit.select(expert, ~expert.creativity.str.casefold().isin(MISSING),
                          "Expert missing creativity", "Drop missing or NULL creativity scores.")
    require(len(expert) == 546, "The cleaned expert pool does not contain 546 rows.")
    nonexpert = audit.select(nonexpert, nonexpert.story_ext_id.isin(pool),
                             "Non-expert pool restriction",
                             "Keep the filtered ratings for the approved shared stories.")
    panels = [rated_panel(expert, "expert", origins, 2, 2, audit),
              rated_panel(nonexpert, "nonexpert", origins, 5, 90, audit)]
    long = pd.concat(panels, ignore_index=True).sort_values(["rater_group", "item_id", "rater_id"])
    require(not long.duplicated(["item_id", "rater_id"]).any(),
            "The combined panels contain duplicate rater–item rows.")
    audit.step("Combine panels", sum(map(len, panels)), len(long), "rating rows",
               "Stack the verified expert and non-expert ratings.")
    return long


def main():
    try:
        tables, hashes = pinned_inputs()
        audit = Audit()
        long = prepare(tables, audit)
        require(DERIVED.resolve() == DERIVED and RESULTS.resolve() == RESULTS,
                "A required output folder resolves outside its designated location.")
        RESULTS.mkdir(parents=True, exist_ok=True)
        with staging_directory(DERIVED) as staging, staging_directory(RESULTS) as audit_staging:
            staged = staging / OUT.name
            long.to_csv(staged, index=False, lineterminator="\n")
            record = {
                "command": [".venv-my-analysis/Scripts/python.exe", "-B", "-X", "utf8",
                            "src/02_prepare_creative_story.py"],
                "source_commit": COMMIT,
                "inputs": hashes,
                "output": {OUT.relative_to(ROOT).as_posix(): digest(staged.read_bytes())},
                "row_counts": audit.rows,
            }
            staged_audit = audit_staging / AUDIT_FILE.name
            staged_audit.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            staged.replace(OUT)
            staged_audit.replace(AUDIT_FILE)
    except AnalysisError as error:
        print(f"Creative-story preparation stopped. {error}", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Creative-story preparation stopped. Unexpected {type(error).__name__} "
              "while verifying, preparing, or saving data.", file=sys.stderr)
        return 1
    print("Creative-story preparation completed. Derived ratings and aggregate audit saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
