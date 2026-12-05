# Supervised guided analysis

Session date recorded in the project context is 2 December 2026. The assistant was Codex (GPT-6, as identified by the session configuration). The exact deployed model variant was unavailable in the session. The local runtime was Python 3.12.16 in `.venv-my-analysis`, with NumPy 2.5.4 and statsmodels 0.15.0. There were no installs, external services, or model calls in the analysis.

The research question was “Do expert and non-expert creativity ratings differ between human-written and AI-written stories?” The methods came from the active section of `plan.md`. The user supervised the workflow and approved each transition.

## Stage history and commands

| Stage | Work and outcome | User intervention |
|---|---|---|
| 1 · Inputs and pool | Verified the five SHA-256 hashes before parsing. The shared pool contained 273 stories, with 132 human and 141 AI. Every story had two cleaned expert ratings from two distinct raters and five non-expert ratings from five distinct raters. Reconciled all 958 cleaned expert rows. The saved JSON reproduced the read-only counts. | Approved the plan, requested an accounting of the remaining 96 expert rows and explicit recording of the Plan Mode Python checks, then enabled execution and reiterated the Stage 2 checkpoint. |
| 1 · Corrections before Stage 2 | Revised the description of the 158 stories present in `autometric_data.csv` and absent from `filtered_non_expert_data.csv`. Added the exact matching columns. Read-back confirmed identical counts. Recorded the documentation corrections in `mistakes.md`. | Flagged the ambiguous wording and the missing column names, and approved continuation to Stage 2 after re-verification. |
| 2 · Descriptives | Collapsed 546 expert rows to 273 means and 1,365 non-expert rows to 273 medians. Matching by story retained all 273 outcomes in each group. Each split contained 132 human and 141 AI stories. A separate NumPy calculation verified all 32 descriptive values. | Sent “continue” after reviewing the descriptives. |
| 3 · Models and agreement | Fit two unadjusted OLS regressions with HC3 standard errors and normal 95% intervals, each using 273 stories. Agreement used 273 expert pairs and 2,730 non-expert pairs. Separate matrix and agreement checks verified all 24 numerical values. | Sent “continue” after reviewing the models and agreement. |
| 4 · Checks and comparison | Verified both coefficient identities, all 14 Excel values at three decimals, all 56 shared canonical numerical cells within tolerance, 13 canonical row-count transitions, two aggregate rater counts, and five canonical hashes. Logged every shared cell with a different CSV representation. | Supplied independently calculated Excel values in the opening request. |

During Plan Mode, the initial Stage 1 checks were executed as inline Python before the user approved execution. A second inline Python run reconciled the remaining 96 rows after the user approved the plan, while Plan Mode was still active. Neither run wrote files. The saved Stage 1 run and its JSON read-back took place after Build mode started.

The following analytical commands ran from the project root. Each invocation of `-B -` received inline Python through a PowerShell here-string.

```powershell
# Plan Mode
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Verify source hashes, pool and coverage
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Repeat with all cleaned expert rows reconciled

# Stage 1
& '.\.venv-my-analysis\Scripts\python.exe' -B src/workflow_guided/01_inputs_pool.py
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Verify the saved JSON against the probe counts

# Stage 1 corrections and Stage 2
& '.\.venv-my-analysis\Scripts\python.exe' -B src/workflow_guided/01_inputs_pool.py --replace
& '.\.venv-my-analysis\Scripts\python.exe' -B src/workflow_guided/02_story_descriptives.py
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Recalculate descriptive statistics with NumPy

# Stage 3
& '.\.venv-my-analysis\Scripts\python.exe' -B src/workflow_guided/03_models_agreement.py
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Verify matrix HC3 and agreement

# Stage 4
& '.\.venv-my-analysis\Scripts\python.exe' -B -c 'import importlib.metadata as m,sys; print(sys.version.split()[0]); print({n:m.version(n) for n in ("numpy", "statsmodels")})'
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Inspect canonical metadata and count audit rows
& '.\.venv-my-analysis\Scripts\python.exe' -B src/workflow_guided/04_compare_results.py
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Verify the comparison JSON and hash guided artifacts
& '.\.venv-my-analysis\Scripts\python.exe' -B - # Verify the session log and its nine artifact hashes
```

I used `Get-Content`, `Get-ChildItem`, `Get-Item`, and `rg -n` to inspect the project rules, active plan, data documentation, runtime path, source manifest, CSV headers, and guided files. After the Stage 1 corrections, I read the JSON with `Get-Content -Raw` and compared its fields with the original audit. In Stage 3 I used `Get-Process` and `Get-ChildItem` to check the running process and output directory. In Stage 4 I used `Get-ChildItem` and `Get-Content` to inventory canonical outputs and read aggregate table headers and values. The optional Stage 1 `git status --short -- src/workflow_guided results/workflow_guided` preflight failed because the workspace had no Git repository. The direct path check and successful script run established the output state.

## Row counts and reconciliation

Stage 1 collected 273 distinct story keys from 1,365 filtered non-expert rows and 431 distinct keys from 431 autometric rows. Membership in both sets defined the 273-story pool. Subtracting the shared keys left 158 keys. All 158 appear in both story metadata files and have two cleaned expert ratings each. The pinned files do not establish why they are absent from the filtered non-expert file.

| Expert or non-expert operation | Before → after | Reason |
|---|---|---|
| Expert test-account exclusion | 1,078 → 1,030 rows | Apply the repository cleaning rule |
| Expert missing-creativity exclusion | 1,030 → 958 rows | Require a recorded creativity score |
| Expert story mapping | 958 → 958 rows | Translate `story_id` to `story_ext_id` |
| Expert pool restriction | 958 → 546 rows | Apply shared eligibility |
| Non-expert pool restriction | 1,365 → 1,365 rows | Confirm membership in the shared pool |
| Identify cleaned expert stories outside the autometric file | 479 → 48 keys | Reconcile the remaining rows |

The 958 expert rows comprise 546 in the shared pool, 316 for the 158 stories present in `autometric_data.csv` and absent from `filtered_non_expert_data.csv`, and 96 for 48 stories outside both pool-defining files. All 48 are in both story metadata files and have two cleaned expert rows each. Stages 2–4 repeated the audit with identical counts. The Stage 4 comparison matched table rows by aggregate outcome, origin or rater group and retained all four descriptive, two model, and two agreement rows on each side.

## Coefficients and comparison

| Outcome | Human mean | AI mean | AI minus human | Regression beta | Absolute gap from beta |
|---|---:|---:|---:|---:|---:|
| Expert mean | 3.606060606060606 | 2.375886524822695 | −1.230174081237911 | −1.2301740812379143 | 3.3 × 10⁻¹⁵ |
| Non-expert median | 2.4545454545454546 | 3.645390070921986 | +1.1908446163765314 | +1.1908446163765305 | 9 × 10⁻¹⁶ |

The two means, coefficient, HC3 SE, both confidence limits, and R² match the supplied Excel results for each outcome to three decimal places. The non-expert difference is 1.191 at that precision because it is calculated before rounding the two means.

The cell-by-cell list in [stage_4_comparison.json](stage_4_comparison.json) gives both CSV representations, the absolute decimal difference, and the column and row label mappings. Across 56 comparable numerical cells, 23 were written identically, 19 differed in formatting or precision while parsing to the same floating-point value, and 14 differed at floating-point precision.

- **Descriptives.** There were 19 CSV text differences. Fifteen add a trailing decimal to whole-number medians, quartiles or endpoints. The four SD cells differ in their final printed digits, with two parsing to the same floating-point value. The largest difference was 1.3 × 10⁻¹⁶. Guided labels use `rating_group`, `n`, `min`, `max`, and `AI` where the canonical table uses `outcome`, `n_stories`, `minimum`, `maximum`, and `ai`. Outcome labels also differ because the canonical names include the aggregation.
- **Models.** The intercept, beta, HC3 SE, both interval limits and R² differed in final printed digits for both outcomes. All story counts were identical. The largest difference was 4.9 × 10⁻¹⁵. Column names differ for the outcome label, story count, intercept, beta and interval limits.
- **Agreement.** The expert mean absolute difference was printed to different precision and parsed to the same floating-point value. Non-expert exact-match percentage differed by 8 × 10⁻¹⁵ percentage points. The guided table uses `rating_group`, `n_pairs`, `exact_match_pct`, and `non_expert` where the canonical table uses `group`, `pair_comparisons`, `exact_match_percent`, and `nonexpert`. The canonical table adds a distinct-rater column. The Stage 4 recomputation matched its counts of two expert and 90 non-expert raters.
- **Audit and other artifacts.** All 13 canonical row-count transitions and five source hashes matched. The canonical row log includes its DSI diagnostic and logs the story join, origin attachment, and four descriptive splits as separate rows. The guided audit adds distinct-key counts and a full expert-row reconciliation, with the story aggregation and splits recorded in the stage summaries. The canonical directory also contains an analysis manifest, two plots, an 82-row sanity table with all rows marked passing, and an 85-row report-number trace. The guided outputs use a stage-specific audit and comparison record. The canonical sanity flags were inspected as recorded metadata.

## Discretionary choices, errors, and limitations

- I used the source external key for overlap, enforced a unique mapping in both directions, and cross-checked source origins and the two keys on non-expert rows. I treated blank, whitespace-only, and case-insensitive literal `NULL` expert creativity as missing. I checked for distinct rater and evaluation keys and for finite, allowed creativity values in the pool. I kept individual-level intermediates in memory and wrote aggregate JSON and CSV files.
- I used sample SD and inclusive linear-interpolation quartiles. I retained calculation precision in output tables and rounded the chat displays. Agreement covers all source origins within each rater group. I used the actual source assignments and computed one summary per story before taking the group mean. I used independent NumPy and matrix checks and an absolute tolerance of 10⁻¹² for full-precision comparisons. The Excel comparison used the displayed three-decimal precision.
- The Stage 1 wording initially implied an overly broad exclusivity and the audit omitted the matching column names. The user caught both. I corrected the saved JSON and confirmed that all prior numerical fields were identical. The first Stage 1 code-backed run and subsequent verification checks exited successfully. The optional Git preflight failure is documented above.
- The findings are descriptive associations in a source-filtered 273-story pool. The pinned files lack the raw non-expert data needed to reconstruct filtering or establish why particular stories were omitted. The pinned CSVs confirm the local source revision and file integrity. They cannot resolve broader paper and release provenance differences.
- Creativity ratings are bounded and ordinal. Human verbal anchors and the full questionnaire remain unverified. Expert means and non-expert medians summarize different rater assignments and use different aggregation, which limits comparisons between the reference groups.
- Each regression is unadjusted. Writers and raters can contribute to multiple stories, which can create dependence beyond what HC3 addresses. The opposite estimated directions concern the observed outcomes and do not provide a causal explanation or a formal test of the difference between the two origin gaps.

## Guided artifact SHA-256 hashes

| Artifact | SHA-256 |
|---|---|
| `src/workflow_guided/01_inputs_pool.py` | `21dbaee7b554d73b164e515f7e8ec71536b4fb31663667a30a5886bddb17c4ac` |
| `src/workflow_guided/02_story_descriptives.py` | `446bd02eac1e382934853fc1689eee9602d9acd66593a0880e9e411756a5913e` |
| `src/workflow_guided/03_models_agreement.py` | `3b9507042087bbeb8995fcfea8e6e7aee1816d7920f73ee6f7d5ea5b8757cca9` |
| `src/workflow_guided/04_compare_results.py` | `09bad22c3b54d2d3ce18fc7a52c3193fca6f5a7f62cc1a2efbb8bf952fe3b270` |
| `stage_1_inputs_pool.json` | `3d25195a52577cd962c4b9b01c5a124cc4c0b4378c340fc4e137a92172051913` |
| `stage_2_descriptives.csv` | `28a71565ed3bbfe14344ba329a9740cd3df25778cd248a9bccf8e2bfe5dee4c7` |
| `stage_3_agreement.csv` | `732e2f7d51a3da589de136f89f14917f61566bffbf02a160c46456827595ae9b` |
| `stage_3_models.csv` | `e00cd1c204096b3423b9fd299c4bfd36981015d45828e09a2626feb40459d55e` |
| `stage_4_comparison.json` | `6785a4e53c266851ed0d8976d08451318bbf1aafa4d9f1d6259aaf4ae3283ea6` |
