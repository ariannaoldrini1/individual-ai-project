"""Local assistant verification, not Arianna's independent check or a UI workflow.

Runs the analysis twice, compares saved numerical results, and separately
recalculates the summaries and HC3 covariance from checksum-verified CSVs.
Run with the existing project Python, -B -I -X utf8, from the project root.
"""
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import runpy
import statistics
import subprocess
import sys

import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "src/01_analyze_human_ratings.py"
OUT = ROOT / "results/human_ratings"
REPORT = ROOT / "report/human_ratings_analysis.md"
checks = []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(label, passed):
    checks.append(dict(check=label, passed=bool(passed)))
    if not passed:
        raise RuntimeError(label)


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=1e-11, abs_tol=1e-12)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def stage(name, rows, predicate, reason):
    result = [r for r in rows if predicate(r)]
    print(f"VERIFY FLOW {name}: {len(rows)} -> {len(result)} records; reason={reason}")
    return result


def main():
    api = runpy.run_path(str(SCRIPT))
    pair = api["pair_summary"]
    check("synthetic expert disagreement", pair([2, 4]) == (0.0, 2.0, 1))
    check("synthetic exact agreement", pair([3, 3]) == (1.0, 0.0, 1))
    result = pair([1, 1, 2, 5, 5])
    check("synthetic nonexpert actual pairs", close(result[0], .2) and close(result[1], 2.4) and result[2] == 10)
    check("synthetic mean differs from median", statistics.mean([1, 1, 2, 5, 5]) == 2.8 and statistics.median([1, 1, 2, 5, 5]) == 2)
    toy = api["regression"]([1, 3, 3, 5], [0, 0, 1, 1])
    check("synthetic OLS group difference", close(toy["human_intercept"], 2) and close(toy["ai_minus_human"], 2))
    command = [sys.executable, "-B", "-I", "-X", "utf8", str(SCRIPT)]
    first = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    check("analysis first run completed", first.returncode == 0)
    numeric_before = {p.name: p.read_bytes() for p in OUT.glob("*.csv")}
    report_before = REPORT.read_bytes()
    second = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    check("analysis second run completed", second.returncode == 0)
    check("same numerical artifact set", set(numeric_before) == {p.name for p in OUT.glob("*.csv")})
    for name, content in numeric_before.items():
        check("repeated CSV bytes " + name, (OUT / name).read_bytes() == content)
    check("repeated scientific report bytes", REPORT.read_bytes() == report_before)
    (ROOT / "verification/human_ratings_execution.txt").write_text("Performer: Codex assistant. Two local script runs; not a guided/autonomous/fresh-chat or personal check.\n\nCOMMAND: " + " ".join(command) + "\n\nRUN 1\n" + first.stdout + "\nRUN 2\n" + second.stdout, encoding="utf-8")

    # Separate implementation: standard-library CSV/statistics plus explicit HC3 algebra.
    source = ROOT / "data/source/creative-story-gen"
    tables = {}
    for name, expected in api["PINS"].items():
        path = source / "human_eval" / name
        check("independent input checksum " + name, sha(path) == expected)
        tables[name] = read_csv(path)
    mapping = {r["story_id"]: r["story_ext_id"] for r in tables["story_id_data.csv"]}
    origin = {r["story_ext_id"]: r["story_author"].casefold() for r in tables["story_data.csv"]}
    nonexpert = tables["filtered_non_expert_data.csv"]
    pool = {r["story_ext_id"] for r in nonexpert} & {r["story_ext_id"] for r in tables["autometric_data.csv"]}
    check("independent pool and origin counts", len(pool) == 273 and sum(origin[s] == "human" for s in pool) == 132 and sum(origin[s] == "ai" for s in pool) == 141)
    expert = stage("test-account exclusion", tables["raw_expert_data.csv"], lambda r: r["user_id"].strip() != "106", "source test rule")
    expert = stage("missing-creativity exclusion", expert, lambda r: r["creativity"].strip() not in {"", "NULL", "NA", "NaN"}, "source missing/NULL rule")
    expert = stage("approved expert overlap", expert, lambda r: mapping[r["story_id"]] in pool, "approved shared story IDs")
    nonexpert = stage("approved nonexpert overlap", nonexpert, lambda r: r["story_ext_id"] in pool, "approved shared story IDs")
    ex_groups, ne_groups = {}, {}
    for r in expert:
        ex_groups.setdefault(mapping[r["story_id"]], []).append(float(r["creativity"]))
    for r in nonexpert:
        ne_groups.setdefault(r["story_ext_id"], []).append(float(r["creativity"]))
    check("independent expert completeness", len(expert) == 546 and all(len(v) == 2 for v in ex_groups.values()))
    check("independent nonexpert completeness", len(nonexpert) == 1365 and all(len(v) == 5 for v in ne_groups.values()))
    check("independent cleaned story-11 mean", statistics.mean(ex_groups[mapping["11"]]) == 2.5)
    ids = sorted(pool)
    series = {"expert_mean": [statistics.mean(ex_groups[s]) for s in ids], "nonexpert_median": [statistics.median(ne_groups[s]) for s in ids]}
    descriptions = read_csv(OUT / "descriptive_by_origin.csv")
    regressions = read_csv(OUT / "regression_by_reference.csv")
    for key, values in series.items():
        groups = {g: [v for s, v in zip(ids, values) if origin[s] == g] for g in ("human", "ai")}
        for g, vals in groups.items():
            print(f"VERIFY FLOW descriptive {key}/{g}: {len(ids)} -> {len(vals)} stories; reason=verify actual-origin group summaries")
            row = next(r for r in descriptions if r["outcome"] == key and r["origin"] == g)
            actual = dict(n_stories=len(vals), mean=statistics.mean(vals), sd=statistics.stdev(vals), median=statistics.median(vals), q1=np.quantile(vals, .25), q3=np.quantile(vals, .75), minimum=min(vals), maximum=max(vals))
            for col, value in actual.items():
                check("independent descriptive " + key + "/" + g + "/" + col, close(row[col], value))
        y = np.asarray(values)
        ai = np.asarray([origin[s] == "ai" for s in ids], dtype=float)
        x = np.column_stack([np.ones(len(ids)), ai])
        bread = np.linalg.inv(x.T @ x)
        beta = bread @ x.T @ y
        residuals = y - x @ beta
        h = np.sum((x @ bread) * x, axis=1)
        covariance = bread @ (x.T @ (x * (residuals / (1-h))[:, None] ** 2)) @ bread
        se = math.sqrt(covariance[1, 1])
        z = norm.ppf(.975)
        row = next(r for r in regressions if r["outcome"] == key)
        actual = dict(n_stories=len(ids), human_intercept=beta[0], ai_minus_human=statistics.mean(groups["ai"])-statistics.mean(groups["human"]), hc3_se=se, ci95_low=beta[1]-z*se, ci95_high=beta[1]+z*se, r_squared=1-np.sum(residuals**2)/np.sum((y-y.mean())**2))
        for col, value in actual.items():
            check("independent OLS/HC3 " + key + "/" + col, close(row[col], value))
    agreement = read_csv(OUT / "within_group_agreement.csv")
    for label, grouped in [("expert", ex_groups), ("nonexpert", ne_groups)]:
        exact, distance = [], []
        for sid in ids:
            pairs = list(itertools.combinations(grouped[sid], 2))
            exact.append(sum(a == b for a, b in pairs) / len(pairs))
            distance.append(sum(abs(a-b) for a, b in pairs) / len(pairs))
        row = next(r for r in agreement if r["group"] == label)
        check("independent agreement exact " + label, close(row["exact_match_percent"], 100 * statistics.mean(exact)))
        check("independent agreement distance " + label, close(row["mean_absolute_difference"], statistics.mean(distance)))
    report_text = REPORT.read_text(encoding="utf-8")
    for i, trace in enumerate(read_csv(OUT / "report_number_trace.csv")):
        rows = read_csv(OUT / trace["table"])
        if int(trace["row"]) == -1:
            value = sum(int(r["n_stories"]) for r in rows if r["outcome"] == "expert_mean")
        else:
            value = rows[int(trace["row"])][trace["column"]]
        check("report trace value " + str(i), close(trace["raw_value"], value))
        check("report trace displayed " + str(i), trace["rendered"] in report_text)
    check("report has no deadline/personal time rationale", all(word not in report_text.casefold() for word in ("deadline", "six-day", "six day", "quota", "82 days", "december 6")))
    for forbidden in ("story_ext_id", "eval_id", "user_id", "b65a1a3c906d", "R_8LtUJwc0nMwsLzG_Q1"):
        check("scientific report no source identifiers " + forbidden, forbidden not in report_text)
    manifest = json.loads((OUT / "analysis_manifest.json").read_text(encoding="utf-8"))
    for rel, expected in manifest["artifacts"].items():
        check("artifact hash " + rel, sha(ROOT / rel) == expected)
    baseline = json.loads((ROOT / "verification/human_ratings_baseline_2026_12_01.json").read_text(encoding="utf-8"))
    for rel, expected in baseline["protected_sha256"].items():
        check("protected file unchanged " + rel, sha(ROOT / rel) == expected)
    evidence = dict(performer="Codex assistant", not_a_personal_independent_check=True, no_ui_workflow_claim=True, first_run_returncode=first.returncode, second_run_returncode=second.returncode, repeated_numeric_artifacts=list(sorted(numeric_before)), separate_calculation="standard-library CSV/statistics and explicit HC3 matrix covariance, compared against pandas/statsmodels outputs", script_sha256=sha(SCRIPT), verifier_sha256=sha(Path(__file__)), checks=checks, all_passed=all(r["passed"] for r in checks))
    (ROOT / "verification/human_ratings_verification.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(first.stdout)
    print(f"PASS {len(checks)} assistant verification checks, including independent implementation, repeated runs and report traceability")
    print("PENDING Arianna's independent headline check and all three required UI workflows")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("STOP verification incomplete: " + type(error).__name__ + "; no raw cell details displayed")
        raise SystemExit(1)
