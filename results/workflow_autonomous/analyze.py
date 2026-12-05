"""Reproduce the frozen human-ratings analysis from the local clean package."""

import hashlib
import json
import platform
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import scipy
import statsmodels
import statsmodels.api as sm


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PACKAGE = ROOT / "verification/workflow_inputs/human_ratings"
SOURCE = ROOT / "data/source/creative-story-gen"
COMMIT = "e0a187cd9a54c7a7772ace4c655526efd23bacea"
FILES = {
    "filtered_non_expert_data.csv",
    "autometric_data.csv",
    "story_data.csv",
    "story_id_data.csv",
    "raw_expert_data.csv",
}


def check(condition, message):
    if not condition:
        raise SystemExit(f"Stopped: {message}")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verified_inputs():
    curated_path = PACKAGE / "manifest.json"
    pinned_path = SOURCE / "manifest.json"
    curated = json.loads(curated_path.read_text(encoding="utf-8-sig"))
    pinned = json.loads(pinned_path.read_text(encoding="utf-8-sig"))
    check(curated["source_commit"] == pinned["commit"] == COMMIT
          and pinned["repository_url"] == "https://github.com/mismayil/creative-story-gen",
          "repository or commit discrepancy")
    pins = {entry["path"]: entry["sha256"] for entry in pinned["files"]}
    entries = {entry["path"]: entry for entry in curated["files"]}
    check(len(curated["files"]) == len(pinned["files"]) == 5
          and set(entries) == {f"inputs/{name}" for name in FILES}
          and set(pins) == {f"human_eval/{name}" for name in FILES},
          "manifest inventory discrepancy")
    evidence = []
    for relative, entry in sorted(entries.items()):
        source_relative = f"human_eval/{Path(relative).name}"
        check(ROOT / entry["source_path"] == SOURCE / source_relative,
              "source path discrepancy")
        original = sha256(SOURCE / source_relative)
        digest = sha256(PACKAGE / relative)
        check(original == pins[source_relative] == entry["original_source_sha256"]
              and digest == entry["sha256"], f"hash discrepancy for {relative}")
        evidence.append({"path": relative, "curated_sha256": digest,
                         "original_sha256": original, "records": entry["records"]})
    print("All five curated hashes and five original source hashes verified locally.")
    frames = {}
    for relative, entry in sorted(entries.items()):
        frame = pd.read_csv(PACKAGE / relative, dtype=str, keep_default_na=False)
        check(len(frame) == entry["records"] and list(frame.columns) == entry["columns"],
              f"schema or row count discrepancy for {relative}")
        frames[Path(relative).stem] = frame
    return frames, {
        "repository": pinned["repository_url"], "commit": COMMIT,
        "curated_manifest_sha256": sha256(curated_path),
        "source_manifest_sha256": sha256(pinned_path), "files": evidence,
    }


def prepare(frames):
    counts = []

    def tally(stage, before, after, expected, reason):
        counts.append(dict(stage=stage, before=before, after=after, reason=reason))
        print(f"{stage}  {before} -> {after}. {reason}", flush=True)
        check(after == expected, f"unexpected row count at {stage}")

    non = frames["filtered_non_expert_data"]
    auto = frames["autometric_data"]
    stories = frames["story_data"]
    ids = frames["story_id_data"]
    expert = frames["raw_expert_data"]
    for frame, key in [(auto, "story_ext_id"), (stories, "story_ext_id"),
                       (ids, "story_ext_id"), (ids, "story_id"),
                       (expert, "eval_id"), (non, "eval_id")]:
        check(frame[key].ne("").all() and frame[key].is_unique,
              f"blank or duplicate values in required unique key {key}")
    check(non["story_ext_id"].ne("").all(), "blank filtered non-expert story key")
    non_ids = set(non["story_ext_id"])
    auto_ids = set(auto["story_ext_id"])
    pool = non_ids & auto_ids
    tally("Autometrics ID intersection", len(auto_ids), len(pool), 273,
          "Keep shared story IDs")
    tally("Non-expert ID intersection", len(non_ids), len(pool), 273,
          "Keep shared story IDs")
    check(non_ids == pool and len(auto_ids - pool) == 158, "unexpected pool overlap")
    check(set(ids["story_ext_id"]) == set(stories["story_ext_id"])
          and auto_ids <= set(stories["story_ext_id"]), "source story coverage discrepancy")
    metadata = stories.set_index("story_ext_id")
    for frame in (ids, non):
        for column in ("story_author", "story_item_id"):
            check(frame[column].ne("").all()
                  and frame["story_ext_id"].map(metadata[column]).eq(frame[column]).all(),
                  f"source metadata disagreement for {column}")
    id_map = ids.set_index("story_id")["story_ext_id"]
    check(non["story_id"].map(id_map).eq(non["story_ext_id"]).all(),
          "non-expert internal/external mapping discrepancy")
    check(expert["story_id"].map(id_map).notna().all(), "unmapped expert story ID")
    check(expert["user_id"].ne("").all(), "blank expert user ID")

    non_pool = non.loc[non["story_ext_id"].isin(pool)].copy()
    tally("Filtered non-expert pool", len(non), len(non_pool), 1365,
          "Retain ratings for shared story IDs")
    no_test = expert.loc[expert["user_id"].ne("106")]
    tally("Expert test account removal", len(expert), len(no_test), 1030,
          "Apply the frozen repository test-account exclusion")
    present = ~no_test["creativity"].str.strip().str.upper().isin(["", "NULL"])
    cleaned = no_test.loc[present].copy()
    tally("Expert missing creativity removal", len(no_test), len(cleaned), 958,
          "Remove blank or literal NULL creativity")
    cleaned["story_ext_id"] = cleaned["story_id"].map(id_map)
    tally("Expert ID mapping", len(cleaned), len(cleaned), 958,
          "Attach one external ID per row using the validated mapping")
    expert_pool = cleaned.loc[cleaned["story_ext_id"].isin(pool)].copy()
    tally("Cleaned expert pool", len(cleaned), len(expert_pool), 546,
          "Retain ratings for shared story IDs")
    story_pool = metadata.loc[sorted(pool)]
    tally("Source story pool", len(metadata), len(story_pool), 273,
          "Attach actual origins for the shared story IDs")
    origins = story_pool["story_author"].map(lambda author: "human" if author == "human" else "AI")
    check(origins.value_counts().to_dict() == {"AI": 141, "human": 132},
          "actual origin totals differ from the frozen pool")

    groups = {}
    for label, frame, per_story, distinct in [
        ("expert", expert_pool, 2, 2), ("non_expert", non_pool, 5, 90)
    ]:
        scores = pd.to_numeric(frame["creativity"], errors="coerce")
        check(scores.isin([1, 2, 3, 4, 5]).all(), f"invalid {label} creativity")
        check(frame["user_id"].ne("").all() and frame["user_id"].nunique() == distinct,
              f"unexpected {label} rater coverage")
        frame["creativity"] = scores
        grouped = frame.groupby("story_ext_id", sort=True)
        check(set(grouped.groups) == pool and grouped.size().eq(per_story).all()
              and grouped["user_id"].nunique().eq(per_story).all(),
              f"unexpected story coverage or duplicate {label} raters")
        groups[label] = grouped
    return origins, groups, counts, tally


def analyze(origins, groups, tally):
    descriptive, regressions, agreement = [], [], []
    ai_indicator = origins.eq("AI").astype(int).rename("AI_minus_human")
    design = sm.add_constant(ai_indicator).rename(columns={"const": "intercept"})
    critical = NormalDist().inv_cdf(0.975)
    for label, grouped in groups.items():
        outcome = (grouped["creativity"].mean() if label == "expert"
                   else grouped["creativity"].median())
        check(outcome.index.equals(origins.index), "story outcome alignment discrepancy")
        means = {}
        for origin, expected in [("human", 132), ("AI", 141)]:
            scores = outcome.loc[origins.eq(origin)]
            tally(f"{label} {origin} descriptive subset", len(outcome), len(scores), expected,
                  "Summarize one story-level outcome per story of the specified actual origin")
            means[origin] = scores.mean()
            descriptive.append(dict(reference=label, origin=origin, n=len(scores),
                                    mean=means[origin], sd=scores.std(ddof=1),
                                    median=scores.median(), q1=scores.quantile(0.25),
                                    q3=scores.quantile(0.75), minimum=scores.min(),
                                    maximum=scores.max()))
        fit = sm.OLS(outcome, design, missing="raise").fit(cov_type="HC3", use_t=False)
        check(np.isclose(fit.params["AI_minus_human"], means["AI"] - means["human"],
                         rtol=0, atol=1e-12), f"{label} coefficient identity failed")
        for term, estimate in fit.params.items():
            se = fit.bse[term]
            regressions.append(dict(reference=label, term=term, n=int(fit.nobs),
                                    estimate=estimate, hc3_se=se,
                                    ci95_lower=estimate - critical * se,
                                    ci95_upper=estimate + critical * se, r_squared=fit.rsquared))

        per_story = []
        pair_count = 0
        for _, ratings in grouped:
            scores = ratings.set_index("user_id")["creativity"].to_numpy()
            i, j = np.triu_indices(len(scores), k=1)
            differences = np.abs(scores[i] - scores[j])
            pair_count += len(differences)
            per_story.append((np.mean(differences == 0), differences.mean()))
        exact, distance = np.mean(per_story, axis=0)
        agreement.append(dict(reference=label, stories=len(per_story),
                              distinct_raters=grouped.obj["user_id"].nunique(),
                              pairs_per_story=pair_count // len(per_story), total_pairs=pair_count,
                              exact_match_pct=100 * exact, mean_absolute_difference=distance))
    return descriptive, regressions, agreement


def main():
    frames, provenance = verified_inputs()
    origins, groups, counts, tally = prepare(frames)
    descriptive, regressions, agreement = analyze(origins, groups, tally)
    for name, rows in [("descriptive", descriptive), ("regressions", regressions),
                       ("agreement", agreement), ("row_counts", counts)]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n",
                                  float_format="%.17g")
    evidence = {
        "provenance": provenance,
        "python": platform.python_version(),
        "packages": {"numpy": np.__version__, "pandas": pd.__version__,
                     "scipy": scipy.__version__, "statsmodels": statsmodels.__version__},
        "script_sha256": sha256(Path(__file__)),
        "output_sha256": {f"{name}.csv": sha256(OUT / f"{name}.csv")
                          for name in ("descriptive", "regressions", "agreement", "row_counts")},
    }
    (OUT / "run_manifest.json").write_text(json.dumps(evidence, indent=2) + "\n",
                                           encoding="utf-8")
    print("Saved aggregate tables and run manifest.")


if __name__ == "__main__":
    main()
