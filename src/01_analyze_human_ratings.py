"""Local, aggregate-only human-creativity analysis. No network or AI calls.

Run from the project root:
  .venv-my-analysis/Scripts/python.exe -B -I -X utf8 src/01_analyze_human_ratings.py
Only this script's results and Markdown report are written. Inputs are read-only.
"""
import argparse
import csv
import hashlib
import importlib.metadata
import io
import itertools
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "results/human_ratings/.matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

SOURCE = ROOT / "data/source/creative-story-gen"
COMMIT = "e0a187cd9a54c7a7772ace4c655526efd23bacea"
QUESTION = "Do expert and non-expert creativity ratings differ between human-written and AI-written stories?"
PINS = {
    "filtered_non_expert_data.csv": "540fe26d4aeec8ad8f51570b29a174c01a63356f3aa9e769f523439215c23e82",
    "autometric_data.csv": "8abd33d946f94995ec0fc48700ecb053db234b2caed52e8f643d02fd75b24443",
    "story_data.csv": "2e411f18590e6b32088e65d032b136b0cb52d95eb4a3b4753f65cac87dfc377c",
    "story_id_data.csv": "ae00d8bbb1f699dd4cef2b9fdc07b33afa43669ededccb6b710f6471832123ce",
    "raw_expert_data.csv": "8de3f86d72808fce9f1f719800189ef6899c54782181d408b5c0386653c3fb6c",
}
FIELDS = {
    "filtered_non_expert_data.csv": ["eval_id", "user_id", "story_id", "story_ext_id", "story_author", "story_item_id", "creativity"],
    "autometric_data.csv": ["story_ext_id", "dsi"],
    "story_data.csv": ["story_ext_id", "story_item_id", "story_author"],
    "story_id_data.csv": ["story_id", "story_ext_id", "story_item_id", "story_author"],
    "raw_expert_data.csv": ["eval_id", "user_id", "story_id", "status", "creativity"],
}
LABELS = {"expert_mean": "Cleaned expert mean", "nonexpert_median": "Non-expert median"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Discrepancy(Exception):
    pass


class Audit:
    def __init__(self):
        self.checks = []
        self.flow = []

    def check(self, label, observed, expected):
        passed = observed == expected
        self.checks.append(dict(check=label, observed=str(observed), expected=str(expected), passed=passed))
        if not passed:
            raise Discrepancy(label)  # Labels are fixed; never include cell contents.

    def stage(self, name, before, after, unit, reason):
        self.flow.append(dict(step=name, before=before, after=after, unit=unit, reason=reason))
        print(f"FLOW {name}: {before} -> {after} {unit}; reason={reason}")


def missing(value):
    return value.strip() in {"", "NULL", "NA", "NaN"}


def finite(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def pair_summary(values):
    pairs = list(itertools.combinations(values, 2))
    if not pairs:
        raise Discrepancy("Insufficient within-story pairs")
    return float(np.mean([a == b for a, b in pairs])), float(np.mean([abs(a - b) for a, b in pairs])), len(pairs)


def regression(y, ai):
    x = sm.add_constant(np.asarray(ai, dtype=float), has_constant="add")
    model = sm.OLS(np.asarray(y, dtype=float), x).fit(cov_type="HC3", use_t=False)
    ci = model.conf_int(alpha=0.05)[1]
    difference = float(np.mean(np.asarray(y)[np.asarray(ai) == 1]) - np.mean(np.asarray(y)[np.asarray(ai) == 0]))
    if not math.isclose(float(model.params[1]), difference, abs_tol=1e-12):
        raise Discrepancy("Regression coefficient differs from group-mean difference")
    return dict(n_stories=len(y), human_intercept=float(model.params[0]), ai_minus_human=float(model.params[1]),
                hc3_se=float(model.bse[1]), ci95_low=float(ci[0]), ci95_high=float(ci[1]), r_squared=float(model.rsquared))


def prepare(audit):
    manifest_path = SOURCE / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    audit.check("pinned commit", manifest.get("commit"), COMMIT)
    audit.check("source repository", manifest.get("repository_url"), "https://github.com/mismayil/creative-story-gen")
    audit.check("manifest paths", sorted(e["path"] for e in manifest["files"]), sorted("human_eval/" + n for n in PINS))
    blobs, checksums = {}, []
    for name, expected in PINS.items():
        path = SOURCE / "human_eval" / name
        content = path.read_bytes()
        observed = hashlib.sha256(content).hexdigest()
        audit.check("input hash " + name, observed, expected)
        audit.check("manifest hash " + name, [e["sha256"] for e in manifest["files"] if e["path"] == "human_eval/" + name], [expected])
        blobs[name] = content
        checksums.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=observed))
    print("PASS all five source checksums verified before outcome calculations")
    tables = {}
    for name, content in blobs.items():
        reader = csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader)
        audit.check("duplicate columns " + name, len(header) - len(set(header)), 0)
        audit.check("required columns " + name, set(FIELDS[name]).issubset(header), True)
        indices = [header.index(k) for k in FIELDS[name]]
        kept = []
        for row in reader:
            audit.check("CSV width " + name, len(row), len(header))
            kept.append({k: row[i] for k, i in zip(FIELDS[name], indices)})
        tables[name] = pd.DataFrame(kept)
    # Do not keep one redundant width check per record in the final checks table.
    audit.checks = [r for i, r in enumerate(audit.checks) if not r["check"].startswith("CSV width ") or i == next(j for j, v in enumerate(audit.checks) if v["check"] == r["check"])]
    maps = tables["story_id_data.csv"]
    stories = tables["story_data.csv"]
    ne = tables["filtered_non_expert_data.csv"]
    raw_ex = tables["raw_expert_data.csv"]
    auto = tables["autometric_data.csv"]
    for name, frame, key in [("mapping", maps, "story_id"), ("mapping external", maps, "story_ext_id"), ("story table", stories, "story_ext_id"), ("autometric", auto, "story_ext_id")]:
        audit.check("duplicate IDs " + name, int(frame[key].duplicated().sum()), 0)
        audit.check("blank IDs " + name, int(frame[key].str.strip().eq("").sum()), 0)
    audit.check("mapping records", len(maps), 479)
    audit.check("source story records", len(stories), 479)
    audit.check("raw expert records", len(raw_ex), 1078)
    audit.check("filtered nonexpert records", len(ne), 1365)
    audit.check("autometric stories", len(auto), 431)
    pool = set(ne.story_ext_id) & set(auto.story_ext_id)
    audit.stage("documented overlap", ne.story_ext_id.nunique(), len(pool), "stories", "filtered nonexpert IDs shared with autometric IDs")
    audit.check("target pool", len(pool), 273)
    audit.check("filtered-only IDs", len(set(ne.story_ext_id) - pool), 0)
    audit.check("pool IDs missing source stories", len(pool - set(stories.story_ext_id)), 0)
    audit.check("pool IDs missing mapping", len(pool - set(maps.story_ext_id)), 0)
    auto_pool = auto.loc[auto.story_ext_id.isin(pool)]
    audit.stage("autometric overlap diagnostic", len(auto), len(auto_pool), "records", "check DSI on target IDs; no DSI-based new exclusions")
    audit.check("nonfinite target DSI", int((~auto_pool.dsi.map(finite)).sum()), 0)
    ex = raw_ex.loc[raw_ex.user_id.str.strip().ne("106")].copy()
    audit.stage("expert test-account exclusion", len(raw_ex), len(ex), "records", "documented source test-account rule")
    audit.check("experts after test exclusion", len(ex), 1030)
    clean = ex.loc[~ex.creativity.map(missing)].copy()
    audit.stage("expert missing-creativity exclusion", len(ex), len(clean), "records", "repository rule excludes missing/NULL creativity; not a completed-status rule")
    audit.check("cleaned expert records before pool", len(clean), 958)
    audit.check("cleaned expert IDs without mapping", len(set(clean.story_id) - set(maps.story_id)), 0)
    mapped = clean.merge(maps[["story_id", "story_ext_id"]], on="story_id", how="left", validate="many_to_one")
    audit.stage("expert ID mapping", len(clean), len(mapped), "records", "one-to-one source story mapping; retain all cleaned records")
    ex_pool = mapped.loc[mapped.story_ext_id.isin(pool)].copy()
    audit.stage("expert target-pool selection", len(mapped), len(ex_pool), "records", "retain the approved shared IDs")
    audit.check("pool expert ratings", len(ex_pool), 546)
    ne_pool = ne.loc[ne.story_ext_id.isin(pool)].copy()
    audit.stage("nonexpert target-pool selection", len(ne), len(ne_pool), "records", "retain the approved shared IDs")
    audit.check("pool nonexpert ratings", len(ne_pool), 1365)
    expected_mapping = dict(zip(maps.story_id, maps.story_ext_id))
    audit.check("nonexpert mapping disagreements", sum(expected_mapping.get(r.story_id) != r.story_ext_id for r in ne_pool.itertuples()), 0)
    for label, frame, per_story, raters in [("expert", ex_pool, 2, 2), ("nonexpert", ne_pool, 5, 90)]:
        audit.check(label + " blank rater IDs", int(frame.user_id.str.strip().eq("").sum()), 0)
        audit.check(label + " duplicate evaluation IDs", int(frame.eval_id.duplicated().sum()), 0)
        audit.check(label + " blank evaluation IDs", int(frame.eval_id.str.strip().eq("").sum()), 0)
        audit.check(label + " duplicate story/rater rows", int(frame.duplicated(["story_ext_id", "user_id"]).sum()), 0)
        audit.check(label + " nonfinite creativity", int((~frame.creativity.map(finite)).sum()), 0)
        frame["score"] = frame.creativity.astype(float)
        audit.check(label + " observed release categories", set(frame.score).issubset({1., 2., 3., 4., 5.}), True)
        audit.check(label + " complete story count", len(frame.groupby("story_ext_id")), 273)
        audit.check(label + " records per story", bool(frame.groupby("story_ext_id").size().eq(per_story).all()), True)
        audit.check(label + " distinct raters per story", bool(frame.groupby("story_ext_id").user_id.nunique().eq(per_story).all()), True)
        audit.check(label + " actual source raters", frame.user_id.nunique(), raters)
    source_info = stories.set_index("story_ext_id")
    audit.check("mapping/source origins", sum(source_info.loc[r.story_ext_id, "story_author"].casefold() != r.story_author.casefold() for r in maps.itertuples()), 0)
    audit.check("nonexpert/source origins", sum(source_info.loc[r.story_ext_id, "story_author"].casefold() != r.story_author.casefold() for r in ne_pool.itertuples()), 0)
    expert = ex_pool.groupby("story_ext_id").score.mean().rename("expert_mean")
    nonexpert = ne_pool.groupby("story_ext_id").score.median().rename("nonexpert_median")
    combined = expert.to_frame().join(nonexpert, how="inner", validate="one_to_one")
    audit.stage("join story rating summaries", len(expert), len(combined), "stories", "one expert mean and one nonexpert median for each shared story")
    combined = combined.join(source_info[["story_author"]], validate="one_to_one")
    audit.stage("attach actual origins", len(expert), len(combined), "stories", "source human/AI origin; never use authorship guesses")
    combined["origin"] = combined.story_author.str.casefold()
    audit.check("other/missing origins", int((~combined.origin.isin(["human", "ai"])).sum()), 0)
    audit.check("eligible human stories", int(combined.origin.eq("human").sum()), 132)
    audit.check("eligible AI stories", int(combined.origin.eq("ai").sum()), 141)
    audit.check("eligible stories", len(combined), 273)
    sid11 = maps.set_index("story_id").loc["11", "story_ext_id"]
    audit.check("story-11 mapping", sid11 == "b65a1a3c906d", True)
    audit.check("story-11 cleaned mean", float(combined.loc[sid11, "expert_mean"]), 2.5)
    return combined.sort_index(), ex_pool, ne_pool, checksums


def analyze(data, expert, nonexpert, audit):
    descriptions, regressions, agreements = [], [], []
    for outcome in LABELS:
        for origin in ("human", "ai"):
            values = data.loc[data.origin.eq(origin), outcome]
            audit.stage("descriptive group " + outcome + "/" + origin, len(data), len(values), "stories", "report the two actual-origin groups without changing eligibility")
            descriptions.append(dict(outcome=outcome, origin=origin, n_stories=len(values), mean=values.mean(), sd=values.std(ddof=1), median=values.median(), q1=values.quantile(.25), q3=values.quantile(.75), minimum=values.min(), maximum=values.max()))
        result = regression(data[outcome], data.origin.eq("ai").astype(int))
        regressions.append(dict(outcome=outcome, **result))
        audit.check("OLS equals mean difference " + outcome, math.isclose(result["ai_minus_human"], descriptions[-1]["mean"] - descriptions[-2]["mean"], abs_tol=1e-12), True)
    for group, frame in [("expert", expert), ("nonexpert", nonexpert)]:
        summaries = [pair_summary(g.score.to_numpy()) for _, g in frame.groupby("story_ext_id", sort=True)]
        agreements.append(dict(group=group, n_stories=len(summaries), actual_rater_ids=frame.user_id.nunique(), pairs_per_story=summaries[0][2], pair_comparisons=sum(s[2] for s in summaries), exact_match_percent=100 * np.mean([s[0] for s in summaries]), mean_absolute_difference=np.mean([s[1] for s in summaries])))
    return pd.DataFrame(descriptions), pd.DataFrame(regressions), pd.DataFrame(agreements)


def render_report(out, report, descriptions, regressions, agreements, flow):
    trace = []
    def table(frame, source, columns):
        rows = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
        for index, row in frame.iterrows():
            cells = []
            for col in columns:
                value = row[col]
                if isinstance(value, (int, float, np.integer, np.floating)):
                    text = str(int(value)) if col in {"n_stories", "actual_rater_ids", "pairs_per_story", "pair_comparisons", "before", "after"} else f"{float(value):.3f}"
                    trace.append(dict(table=source, row=int(index), column=col, raw_value=float(value), rendered=text))
                else:
                    text = str(value)
                cells.append(text)
            rows.append("| " + " | ".join(cells) + " |")
        return "\n".join(rows)
    n_total = int(descriptions.loc[descriptions.outcome.eq("expert_mean"), "n_stories"].sum())
    trace.append(dict(table="descriptive_by_origin.csv", row=-1, column="expert_mean_n_sum", raw_value=n_total, rendered=str(n_total)))
    directions = {r.outcome: ("higher" if r.ai_minus_human > 0 else "lower" if r.ai_minus_human < 0 else "equal") for r in regressions.itertuples()}
    text = f"""# Human and AI story origins: human creativity ratings

## Research question

{QUESTION}

## Study design and data

This observational analysis compares existing human ratings across actual story origins. It uses {n_total} stories in the previously defined shared pool. The expert outcome is the mean of repository-cleaned expert creativity ratings; the non-expert outcome is the median of filtered non-expert creativity ratings within each story. Group means below average these story-level summaries, not pooled individual ratings. Source human/AI labels identify actual origin; raters' authorship guesses are not used to define groups.

Expert cleaning excludes the source test account and missing/NULL creativity; it is not merely a completed-status filter. Individual rater identities are retained locally to calculate agreement. No story text, source/rater identifiers or individual ratings are included in these outputs. Personal ratings are separate and do not enter either outcome.

A possible extension collecting new AI judgments was explored. The final analysis concentrates on human ratings already available in the dataset to keep the work focused and reproducible. The final question is a student-chosen scope; it is not represented as the initial question or as a professor-approved revision.

## Descriptive results

Outcome names: expert_mean = cleaned expert mean; nonexpert_median = filtered non-expert median. SD is across stories; quartiles use linear interpolation.

{table(descriptions, 'descriptive_by_origin.csv', ['outcome','origin','n_stories','mean','sd','median','q1','q3','minimum','maximum'])}

![Distributions of story-level ratings by actual origin]({Path(__import__('os').path.relpath(out / 'rating_distributions.png', report.parent)).as_posix()})

## Simple regressions

Each outcome is modeled separately as rating summary = intercept + coefficient × AI-origin indicator. Human origin is the baseline. The intercept is the human-origin group mean; the AI-origin coefficient is exactly the AI-minus-human difference in group means. The models are unadjusted, with HC3 heteroskedasticity-robust standard errors and normal-approximation confidence intervals. No resampling procedure or complex reliability coefficient is used.

{table(regressions, 'regression_by_reference.csv', ['outcome','n_stories','human_intercept','ai_minus_human','hc3_se','ci95_low','ci95_high','r_squared'])}

Positive coefficients indicate higher ratings for AI-origin stories; negative coefficients indicate higher ratings for human-origin stories. Read each outcome separately: the reference groups and aggregation methods differ, so coefficients are not an experiment comparing raters.

In this pool, AI-origin stories have {directions['expert_mean']} cleaned expert means and {directions['nonexpert_median']} non-expert medians than human-origin stories. The human rater groups therefore show different descriptive origin patterns; the comparison does not establish which group is correct.

![AI-minus-human differences with HC3 confidence intervals]({Path(__import__('os').path.relpath(out / 'origin_differences.png', report.parent)).as_posix()})

## Secondary analysis: agreement within human groups

Expert agreement compares the two actual expert records per story. Non-expert agreement first summarizes every actual within-story pair, then averages story summaries equally. Source identities are not replaced with repeating pseudo-rater slots. Exact agreement means equal numeric ratings; absolute disagreement is measured in rating points. Pair comparisons are dependent and are not additional independent stories. These summaries describe agreement, not accuracy.

{table(agreements, 'within_group_agreement.csv', ['group','n_stories','actual_rater_ids','pairs_per_story','pair_comparisons','exact_match_percent','mean_absolute_difference'])}

## Interpretation and limitations

The estimated differences describe the selected source pool; they are associations, not causal effects of AI authorship. Pool inclusion is based on existing source filtering and does not establish representativeness of the raw release or broader populations. The original human questionnaire/full instructions are unavailable. Observed numeric creativity values and the personal/LLM verbal anchors do not establish that dataset human raters saw identical anchors.

Regression intervals treat stories as independent observations. HC3 addresses heteroskedasticity, not dependence from shared raters or authors. The same experts rate multiple stories and non-experts overlap across stories; repeated writers may also induce dependence. The intervals are therefore conditional model-based summaries and should not be overinterpreted as population certainty. The bounded ordinal scores and the different expert/non-expert aggregation methods are additional interpretation limits.

The exact remote dataset revision is not established by the local Parquet checksum. Local comparisons use the checksum-pinned repository CSVs. The exact pinned raw non-expert file is unavailable, so full raw-list reconciliation remains outside these checks. Existing personal-rating and source-check histories retain their original attribution.

## Reproducibility and verification

Producing script: src/01_analyze_human_ratings.py. Run from the project root:

~~~powershell
& .\\.venv-my-analysis\\Scripts\\python.exe -B -I -X utf8 .\\src\\01_analyze_human_ratings.py
~~~

Input file hashes, source commit, script hash, installed versions and artifact hashes are in analysis_manifest.json. All reported numerical result cells are generated from CSV tables and listed in report_number_trace.csv. Internal check results are in sanity_checks.csv. Separately implemented assistant checks and repeated-run comparisons are recorded in verification/human_ratings_verification.json after running scripts/verify_human_ratings.py; those assistant checks are not Arianna's independent check.

The supervised guided session, separate clean autonomous session, fresh-session rerun and Arianna's independent headline calculation are not claimed complete. They require separate evidence and Arianna's participation. No AI scoring or new external model calls were used.

## Selection and preparation record

{table(flow, 'row_counts.csv', ['step','before','after','unit','reason'])}

## Source documentation

The local source manifest fixes repository commit {COMMIT}. The documented source cleaning excludes the test account and missing creativity; the source analysis summarizes experts by mean and non-experts by median. The detailed cleaning and verification history is preserved in data/README.md, verification/dataset_audit.txt and verification/first_report_checks.csv. No existing audit output is overwritten by this analysis.

Source links already recorded in the project: [repository snapshot](https://github.com/mismayil/creative-story-gen/tree/{COMMIT}), [dataset card](https://huggingface.co/datasets/mismayil/creative_story_generation_dataset), and [source study](https://arxiv.org/abs/2411.02316). This local run did not retrieve these websites.
"""
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(text, encoding="utf-8")
    pd.DataFrame(trace).to_csv(out / "report_number_trace.csv", index=False, float_format="%.17g", lineterminator="\n")


def figures(out, descriptions, regressions):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, outcome in zip(axes, LABELS):
        stats = []
        for origin in ("human", "ai"):
            row = descriptions.loc[(descriptions.outcome == outcome) & (descriptions.origin == origin)].iloc[0]
            stats.append(dict(label=f"{origin.upper()} origin\n(n={int(row.n_stories)})", med=row['median'], q1=row.q1, q3=row.q3, whislo=row.minimum, whishi=row.maximum, fliers=[]))
        ax.bxp(stats, showfliers=False, patch_artist=True, boxprops={"facecolor": "#b9d6ec"})
        ax.set_title(LABELS[outcome]); ax.set_ylim(.75, 5.25)
    axes[0].set_ylabel("Story-level creativity summary")
    fig.suptitle("Boxes: quartiles and median; whiskers: observed minimum and maximum", fontsize=10)
    fig.tight_layout(); fig.savefig(out / "rating_distributions.png", dpi=170, metadata={"Software": "01_analyze_human_ratings.py"}); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    for i, row in regressions.iterrows():
        ax.errorbar(row.ai_minus_human, i, xerr=[[row.ai_minus_human-row.ci95_low], [row.ci95_high-row.ai_minus_human]], fmt="o", color="#1f5b87", capsize=5)
    ax.set_yticks(range(len(regressions)), [LABELS[x] for x in regressions.outcome])
    ax.axvline(0, color="gray", linestyle="--"); ax.set_xlabel("AI minus human rating points (95% HC3 intervals)")
    ax.set_title("Unadjusted differences by actual story origin")
    fig.tight_layout(); fig.savefig(out / "origin_differences.png", dpi=170, metadata={"Software": "01_analyze_human_ratings.py"}); plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="results/human_ratings")
    parser.add_argument("--report-path", default="report/human_ratings_analysis.md")
    parser.add_argument("--check-inputs-only", action="store_true")
    args = parser.parse_args()
    audit = Audit()
    data, expert, nonexpert, checksums = prepare(audit)
    if args.check_inputs_only:
        print("PASS input-only verification complete; no results written")
        return
    out, report = (ROOT / args.output_dir).resolve(), (ROOT / args.report_path).resolve()
    if not out.is_relative_to(ROOT / "results") or not report.is_relative_to(ROOT / "report"):
        raise Discrepancy("Output paths must stay inside project results/report")
    descriptions, regressions, agreements = analyze(data, expert, nonexpert, audit)
    out.mkdir(parents=True, exist_ok=True)
    frames = {"descriptive_by_origin.csv": descriptions, "regression_by_reference.csv": regressions, "within_group_agreement.csv": agreements, "row_counts.csv": pd.DataFrame(audit.flow), "sanity_checks.csv": pd.DataFrame(audit.checks), "input_checksums.csv": pd.DataFrame(checksums)}
    for name, frame in frames.items():
        frame.to_csv(out / name, index=False, float_format="%.17g", lineterminator="\n")
    figures(out, descriptions, regressions)
    render_report(out, report, descriptions, regressions, agreements, frames["row_counts.csv"])
    artifacts = sorted(p for p in out.iterdir() if p.name != "analysis_manifest.json" and p.is_file())
    manifest = dict(question=QUESTION, source_commit=COMMIT, inputs=checksums, producing_script="src/01_analyze_human_ratings.py", script_sha256=sha(Path(__file__)), command="& .\\.venv-my-analysis\\Scripts\\python.exe -B -I -X utf8 .\\src\\01_analyze_human_ratings.py", versions={n: importlib.metadata.version(n) for n in ("pandas", "numpy", "scipy", "statsmodels", "matplotlib", "pyarrow")}, python=sys.version.split()[0], artifacts={p.relative_to(ROOT).as_posix(): sha(p) for p in [*artifacts, report]}, private_record_level_data_exported=False, model_calls=0)
    (out / "analysis_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for row in regressions.itertuples():
        print(f"RESULT {row.outcome}: AI-minus-human={row.ai_minus_human:.6f}; HC3 95% CI [{row.ci95_low:.6f}, {row.ci95_high:.6f}]; n={row.n_stories}")
    print("PASS analysis completed locally; only aggregate artifacts and report written")


if __name__ == "__main__":
    try:
        main()
    except Discrepancy as error:
        print("STOP unexpected input/calculation discrepancy: " + str(error))
        raise SystemExit(1)
    except Exception as error:
        print("STOP analysis incomplete: " + type(error).__name__ + "; cell details suppressed")
        raise SystemExit(1)
