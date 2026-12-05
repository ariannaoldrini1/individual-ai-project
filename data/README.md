# Current data use: existing human-ratings analysis - 1 December 2026

Question: “Do expert and non-expert creativity ratings differ between human-written and AI-written stories?”

The active scope is Arianna's student-chosen analysis of existing human creativity ratings. Do not claim that the revised question was the initial question or approved by the professor. The prior professor-approved synthetic-judge question and requirements remain historical; their removal from this student's active scope is not a professor waiver. No new AI judgments, judge stability or score-before-guess study is being conducted.

Use all 273 eligible stories in the documented shared pool (132 human-origin and 141 AI-origin), distinct from the 479-row raw release. Use actual source origins. The expert outcome is the repository-cleaned mean after excluding user 106 and missing/NULL creativity; the non-expert outcome is the repository-method median of five filtered ratings. Story 11's cleaned expert mean remains 2.5, distinct from raw completed-status mean 2.666667. Retain the completed checks and their original performer attribution.

Compare story-level outcomes by actual origin with clear descriptive summaries and one unadjusted regression per reference: outcome = intercept + beta * AI_origin. Human origin is baseline; beta is AI minus human and must equal the group-mean difference. Use installed statsmodels HC3 standard errors and normal-approximation 95% intervals; no package installation or resampling. Treat intervals cautiously because shared writers/raters may induce dependence that HC3 does not resolve; make no causal claims. Report n, mean, SD, median, quartiles and observed range per origin/reference. Secondary agreement uses exact-match percentage and average absolute difference within each group; for non-experts, summarize the ten actual within-story pairs before averaging stories equally. Preserve source rater IDs locally; never treat pseudo-rater slots as individual people.

Keep Arianna's 15 completed personal ratings separate and unchanged. Preserve source/raw data, source checks, original audit output and historical verification entries. The human questionnaire remains unavailable and identical human verbal anchors remain unconfirmed. Keep limitations about source filtering, different reference aggregation, ordinal/bounded ratings, source provenance and unavailable pinned raw non-expert data documented. No story text, individual ratings or source/rater IDs will be printed or published in aggregate outputs.

The analysis script verifies source hashes before outcome calculations. Aggregate outputs have no story text, record identifiers or individual ratings. The new implementation uses the documented expert cleaning and non-expert median; source-file status=completed is not a substitute for expert cleaning. No existing audit is overwritten or silently rerun through its report-writing command. New numerical claims belong to the new output tables and their producing script. Refer to the current plan and results manifest for exact reproducibility details.


---

# Historical project documentation - prior file preserved unchanged

The full prior file follows byte-for-byte. Its earlier active/current labels and professor-approved synthetic-judge question describe historical scope and are superseded for the student-chosen analysis above.

# Current data-use and simpler analysis notes - 1 December 2026

Arianna approved this simpler documentation revision in the project chat. The earlier data descriptions, audits and design addenda are preserved below; conflicting earlier methods/model choices are historical, not instructions for current analysis. No source data or personal-rating content was altered or read for this documentation change.

## Approved simpler methods and proposed hosted routes

The active methods are descriptive: signed difference and MAE for three-run judge means and the equal-weight panel against cleaned expert means; exact-match percentage and average absolute difference within each human group, summarizing non-expert pairs within story first; and three-run exact-match percentage plus mean/median score ranges for judge stability. Keep actual rater IDs, common complete-story denominators and separate missing-run coverage. Two available scores cannot substitute for three-run stability.

For each judge, compare scores by the subsequent guess separately within actual-human and actual-AI stories: average matching runs within each story/guess category, then average stories equally within each of the four origin/guess groups. Report distinct story counts; a story may appear in both guess groups. Empty groups have n=0 and "not estimable" means; any contrast requiring an empty group is also "not estimable". Report association only. The detailed common complete-pair rule and retry policy are in the current plan.

Proposed hosted judges are gemini-3.5-flash-lite and gemini-3.6-flash. Account availability, exact account model access, region/data-use conditions, quotas, free allowance and actual cost are unverified. Prior sign-in-origin access was blocked; no account inspection is repeated here. Arianna should inspect the exact models, RPM/TPM/daily limits, free/billing tier and applicable regional terms in her own signed-in AI Studio project. Do not share keys in chat. If paid access is required or quota appears insufficient, stop and report before suggesting replacements. Local GPT-OSS is no longer an active proposal or prerequisite.

Preserve the professor-approved question, 273 eligible target stories distinct from the 479 raw rows, two judges/three runs, both human-group agreement checks, stability and score-before-guess extension. Preserve Arianna's story-11 verification: cleaned [3, 2], mean 2.5; raw completed [3, 3, 2], mean 2.666667. Keep personal ratings separate, the 200-item question resolved and the missing human questionnaire/uncertain verbal anchors documented. Prior account/source/runtime observations are not new checks performed by this update.

These are documentation of approved methods, not new analytical results. The source-pool cleaning/rater counts and Arianna's checks are carried forward from existing verification. The human references have not been materialized as tables. Full raw non-expert reconciliation and exact remote release revision remain unresolved. See the current plan for formulas/protocol and the current submission checklist for unfinished work.


---

# Historical documentation - preserved unchanged, superseded where stated

The complete prior file follows byte-for-byte. Its earlier "current" headings describe earlier approvals; use the simpler plan above for current methods and model proposals.

# Data directory

This file describes data locations and handling rules.

- `raw/`: original source data; never modify its contents.
- `derived/`: processed datasets produced by documented scripts.

## Intended source and provenance status

- Intended dataset identifier: `mismayil/creative_story_generation_dataset`.
- The user reported copying the original dataset files into `data/raw/`.
- Download date: unknown; not supplied by the user.
- Dataset revision or commit: unknown; not supplied by the user.
- Provenance status: unverified. The local files have not yet been confirmed to match the intended dataset. The filename and local checksum alone do not establish their source, revision, or authenticity.

## Raw file inventory

Inventory recorded on 2026-11-12. Paths below are relative to `data/raw/`; sizes are in bytes. SHA-256 checksums were computed by reading file bytes with PowerShell `Get-FileHash -Algorithm SHA256`. Dataset contents were not displayed, parsed, or analysed, and raw files were not modified.

| Filename | Size (bytes) | SHA-256 |
| --- | ---: | --- |
| `train-00000-of-00001.parquet` | 169734 | `364aed74294510697084bda4e171773d1e42f3e9402f01e051832236c102e65a` |

No data cleaning, rating calculations, or AI scoring has been performed.

## Audit and provenance note — recorded on 24 November 2026

### Direct Parquet aggregate verification by the user

The user ran a direct aggregate check of the original Parquet. Its results matched the corrected CSV aggregate counts:

- Total rows: 479.
- Expert creativity lists: 455 of length 2 and 24 of length 3.
- Non-expert creativity lists: 79 empty and 400 non-empty.
- Non-empty non-expert lists: 306 of length 5, 78 of length 1–4, and 16 of length 21–27.
- Stories with both creativity lists non-empty: 400.

The screenshot of this check is attached in ChatGPT but is not saved in the project. Its project evidence path is pending. The producing command or script identifier remains to be documented.

### Source reconciliation from Codex's repository inspection

The following source-reconciliation findings are recorded separately from the user's direct Parquet check. The user performed a source-file audit on 24 November 2026 using the public repository files, as recorded below. The original PowerShell command and saved output remain unavailable; the checked source-pool findings have now been reproduced by the Codex-run Python audit documented below.

- The released Parquet's author labels match the repository's human/AI source labels. These describe actual origin, not raters' authorship guesses.
- Raw non-expert data contain 2,160 ratings across 400 stories.
- `human_eval/filtered_non_expert_data.csv` contains 1,365 ratings across 273 stories: five ratings per story.
- All 273 stories are in the 431-story valid set and are shared with `human_eval/autometric_data.csv`.
- Repository expert cleaning removes test-rater records and records with missing expert creativity values. This leaves two cleaned expert creativity ratings per story in the comparison pool, as verified in the user's source-file audit below; completeness across other rating dimensions was not established.
- The approved pool contains 132 human-written and 141 AI-written stories. `yi-large` is not represented in this pool.
- The paper reports 480 collected stories and 60 models, while the release contains 479 rows and 61 distinct non-human author labels. These differences remain unresolved.

Source references:
- Dataset card: https://huggingface.co/datasets/mismayil/creative_story_generation_dataset
- Paper: https://arxiv.org/abs/2411.02316 — Methods, "Story Generation Data Collection" and "Story Evaluation by Judges".
- Repository: https://github.com/mismayil/creative-story-gen — README and the `human_eval` files named above.

The source revision, checksums, script, and command/output for the reproduced source-pool checks are recorded in `data/source/creative-story-gen/manifest.json`, `scripts/audit_source_pool.py`, and `verification/source_pool_audit.txt`. Provenance and evidence for other reconciliation findings remain separate from these reproduced checks. No new filtering, merging, dropping, or raw-data modification was performed for this documentation update.

## User review of the rating-cleaning script — recorded on 24 November 2026

The user reviewed `human_eval/analysis/csg-human-eval-datacleaning.R`. This note qualifies the earlier source-reconciliation statement about expert cleaning without changing the reported comparison-pool counts.

The script excludes test account 106 (lines 22–23) and filters missing expert creativity values (lines 24–25): it removes the literal string `"NULL"`, and actual `NA` creativity values also fail the filter. It converts the other expert scores to numeric values without subsequently filtering their missing values (lines 30–35).

These steps do not establish complete scores across all dimensions or two complete expert ratings per story. Assigning two expert labels and reshaping the data (lines 27 and 39–48) does not verify those properties.

The non-expert preparation creates five rater slots but does not establish the 273-story pool counts (lines 52–87). Counts and membership require evidence from the relevant data files, including `human_eval/filtered_non_expert_data.csv` and `human_eval/autometric_data.csv`, rather than this script alone.

The previously reported 273-story pool, 1,365 non-expert ratings, 132 human-written stories, and 141 AI-written stories remain recorded as data-file audit findings, separate from what this script itself verifies. The reported five non-expert ratings and two cleaned expert ratings per pool story likewise require data-file evidence. The script review alone did not establish these counts; the user performed the separate source-file audit recorded below on 24 November 2026.

## User review of the rating-analysis script — recorded on 24 November 2026

The user reviewed `human_eval/analysis/csg-human-eval-analysis.R`. The following findings describe the script's operations, separately from the data-file audit findings recorded above.

- The script loads `filtered_non_expert_data.csv` (line 14).
- It calculates non-expert creativity medians by story while ignoring missing values (`median(creativity, na.rm = TRUE)`, lines 61–73).
- It calculates expert means while ignoring missing values (`na.rm = TRUE`, lines 21–33). This does not require both expert scores to be present.
- It does not validate the reported 1,365-rating count or five-ratings-per-story count. The rating-count calculation is commented out (lines 78–81).
- It does not explicitly create or verify a shared 273-story analysis set. Expert summaries are joined to story information and autometrics and filtered for non-missing `dsi` (lines 34–37); non-expert summaries are left-joined to story information and autometrics without an equivalent filter or an explicit shared-set check (lines 74–76).
- The non-expert accuracy denominator at line 124 is hardcoded as `116+16+36+105`, totaling 273. It is not a computed validation of the number of stories in the input or analysis set.

The paper's non-expert creativity summary is a median. This project proposes human means as a design choice; that choice is not an exact replication of the paper's non-expert summary method. The script's use of expert means does not change this distinction.

The existing audit counts are preserved as reported data-file audit findings. The script findings above do not independently validate those counts or pool membership. The user performed the separate source-file audit recorded below on 24 November 2026; the checked source-pool findings were subsequently reproduced by Codex using the saved Python audit documented below.

## User source-file audit — performed on 24 November 2026

The user performed this source-file audit on 24 November 2026 using the public repository files at https://github.com/mismayil/creative-story-gen. These are the user's reported data-file audit findings, distinct from the script-review findings above; this documentation update does not represent an independent rerun by Codex.

### Story-ID overlap and actual origin

Using `story_ext_id`, the audit found:

- `human_eval/filtered_non_expert_data.csv`: 273 unique stories.
- `human_eval/autometric_data.csv`: 431 unique stories.
- Shared story IDs: 273.
- Story IDs only in the filtered non-expert file: 0.
- Story IDs only in the autometric file: 158.

For the shared IDs, actual origins from `story_author`, cross-checked against the source story table, were 132 human and 141 AI. There were no missing or other origins and no origin or ID-mapping disagreements. Authorship guesses were not used as origin labels.

### Creativity-rating completeness and expert cleaning

All 273 shared stories had five non-expert creativity records from five distinct raters and two cleaned expert creativity records from two distinct raters. Restricting the filtered non-expert file to shared IDs retained all 1,365 records. No missing or nonnumeric creativity scores were found in either group for the shared stories. Creativity completeness was checked; completeness across other rating dimensions was not established.

The expert cleaning counts reported in the user's audit were:

| Step | Records before | Records after | Reason |
| --- | ---: | ---: | --- |
| Exclude test account 106 | 1,078 | 1,030 | Repository expert-cleaning rule |
| Filter missing expert creativity | 1,030 | 958 | Repository expert-cleaning rule |
| Restrict cleaned expert records to the 273 shared stories | 958 | 546 | Retain only the shared story IDs |

### Repository files and columns used

| Repository filename | Columns used |
| --- | --- |
| `human_eval/filtered_non_expert_data.csv` | `story_ext_id`, `story_id`, `story_author`, `user_id`, `eval_id`, `creativity` |
| `human_eval/autometric_data.csv` | `story_ext_id` |
| `human_eval/story_data.csv` | `story_ext_id`, `story_author` |
| `human_eval/story_id_data.csv` | `story_id`, `story_ext_id` |
| `human_eval/raw_expert_data.csv` | `story_id`, `user_id`, `eval_id`, `creativity` |

Expert exclusions followed `human_eval/analysis/csg-human-eval-datacleaning.R`, lines 22–25. The ID-mapping file linked expert `story_id` values to `story_ext_id`; actual origin came from `story_author`, not the expert `author` or non-expert `pred_author` guess fields.

### Reproducibility status

The original calculation was done in memory with PowerShell. Its exact command and saved output remain unavailable. The saved Python audit below is the reproducible replacement for its checked source-pool findings; this replacement was run by Codex, not independently recomputed by the user.

## Codex-run reproducible source-pool audit — recorded on 24 November 2026

Codex reproduced the source-pool audit using `scripts/audit_source_pool.py` and the five pinned CSVs under `data/source/creative-story-gen/human_eval/`. The script verified all five CSV SHA-256 checksums against `data/source/creative-story-gen/manifest.json` before parsing the data and verified the manifest's repository and commit `e0a187cd9a54c7a7772ace4c655526efd23bacea`.

The exact command and aggregate output are saved in `verification/source_pool_audit.txt`. The run exited with code 0, and all implemented checks passed. This is a Codex-run reproducible audit, not an independent recomputation by the user. It replaces the unavailable in-memory PowerShell command for the source-pool checks listed here.

The saved output establishes:

- Story-ID overlap: 273 unique stories in `filtered_non_expert_data.csv`, 431 in `autometric_data.csv`, 273 shared, 0 filtered-only, and 158 autometric-only.
- Actual origins for shared IDs: 132 human and 141 AI, using `story_author`, with no missing or other origins.
- ID/origin mapping: no non-expert ID-mapping disagreements, no non-expert/source-origin disagreements, and no cleaned expert records without an ID mapping. Shared-ID selection retained 273 mapping rows and 273 source-origin rows from 479 rows in each table.
- Non-expert creativity: all 273 shared stories have five records from five distinct raters, totaling 1,365 records; shared-ID selection retained all 1,365 records.
- Expert creativity: excluding test account 106 reduced 1,078 records to 1,030; filtering missing or literal `NULL` creativity reduced 1,030 to 958; ID mapping retained all 958; selecting the shared IDs retained 546. All 273 shared stories have two cleaned records from two distinct raters.
- Creativity completeness: no missing or nonnumeric creativity scores in either shared rating group; no blank rater or evaluation IDs or duplicate evaluation-ID groups. All 273 shared stories have both rating groups.

These checks do not establish completeness across other rating dimensions. They do not verify the released Parquet aggregates or its author-label match, the raw non-expert 2,160-rating/400-story totals, the `yi-large` exclusion, or the paper/release story and model-count discrepancies. Other README findings retain their separate evidence status. The script did not modify input data or notes.


## Current verification status - recorded 30 November 2026

This entry updates the evidence status of earlier dated notes while preserving history. Project folder: `my-analysis`. Earlier statements that no rating calculations had occurred describe that earlier stage; the new calculations are audit diagnostics only. No final analytical results or human-reference tables were created. `plan.md` and the research question are unchanged.

### Attributed checks and pool distinction

Arianna reports completing a PowerShell/PyArrow metadata check: file row count 479 and summed row-group counts 479. Both use PyArrow metadata, not independent parsers. The screenshot was supplied in ChatGPT; no local evidence-file path is established.

The existing assistant-run `scripts/audit_dataset.py` and `verification/dataset_audit.txt` establish 479 rows and 14 columns, exact agreement for all 479 IDs, story texts, item IDs and binary origins with pinned source files, and no duplicate records/texts, missing scalar fields or malformed rating lists. Expert ratings differ for 48 stories per numeric dimension against all 1,078 source records but match the 982 completed-status records exactly. Raw model names versus binary human/AI labels are different representations; authorship guesses are not origin labels.

The approved 273-story pool remains distinct from the 479-row raw release. The 206 raw IDs outside the pool are not newly excluded. No additional exclusions or final scoring sample were chosen, and no AI scoring was run.

### Arianna's completed source-CSV spot-check

Arianna personally checked these three AI-origin records in `story_id_data.csv`, `raw_expert_data.csv`, and `filtered_non_expert_data.csv`. This is her source-CSV check, not her direct Parquet inspection. She reports that all six lists matched the previously reported table.

| External ID | Internal story_id | Cue set | Origin | Completed expert n / sum / mean | Filtered non-expert n / sum / mean |
| --- | ---: | --- | --- | --- | --- |
| 73d9ee812266 | 136 | petrol-diesel-pump | AI | 2 / 5 / 2.5 | 5 / 21 / 4.2 |
| b65a1a3c906d | 11 | organ-empire-comply | AI | 3 / 8 / 2.666667 | 5 / 22 / 4.4 |
| 088ef61f5efa | 220 | petrol-diesel-pump | AI | 2 / 4 / 2.0 | 0 / 0 / undefined |

For `b65a1a3c906d`, Arianna found a fourth expert row with status `started` and literal `NULL` creativity. The completed-status diagnostic is 4 -> 3 records, correctly leaving that row outside the comparison; this does not set a new eligibility rule. An empty non-expert list has sum 0 and undefined mean, not a mean of zero.

### Assistant local Parquet follow-up; Arianna review pending

The assistant ran `scripts/check_four_records.py` read-only using `.venv-my-analysis/Scripts/python.exe -B -I -X utf8 scripts/check_four_records.py`. Selection was 479 -> 4 rows solely for the four requested audit IDs. Output contains IDs, binary origins, counts, sums and means plus audit metadata, without story text or individual ratings. All three AI-record aggregates above matched the supplied CSV summaries.

The human-origin record `R_8LtUJwc0nMwsLzG_Q1` has a proposed source mapping of `story_id 252`, cue set `petrol-diesel-pump`. The assistant's direct Parquet result is expert n=3, sum=12, mean=4.0; non-expert n=5, sum=17, mean=3.4, matching the supplied expected aggregates. Arianna has not yet confirmed this human-origin source check or her comparison of the Parquet output with the source CSVs. Both remain pending her review. Her proposed mapping and individual human-record values are not described as her completed verification. These audit examples are not a scoring sample.

The command, checksums and output are appended to `verification/dataset_audit.txt`; statuses and attribution are in `verification/first_report_checks.csv`. The original audit report is preserved as a prefix. Its earlier no-means statement concerns the original audit run. Rerunning `audit_dataset.py` would overwrite the report, so preserve this addendum before a future rerun.

### Scale, personal ratings and aggregation

- Arianna reports that included human CSV creativity values range from 1 to 5. The new assistant check confirms observed min=1/max=5 in pinned `raw_expert_data.csv` (982 numeric, 96 missing, 0 invalid out of 1,078) and `filtered_non_expert_data.csv` (1,365 numeric, 0 missing/invalid). Diagnostic selections are 1,078 -> 982 and 1,365 -> 1,365, respectively, to summarize finite numeric values while reporting missing/invalid counts; no source records were changed. Observed ranges do not prove rubric endpoints or justify exclusions.
- Repository `src/prompts.py` supplies the personal/LLM creativity anchors: 1 Very Uncreative; 2 Uncreative; 3 Undecided; 4 Creative; 5 Very Creative. Source: https://github.com/mismayil/creative-story-gen/blob/main/src/prompts.py . The wording was previously inspected by the assistant and is confirmed in Arianna's supplied findings; this prompt file is not among the five pinned local files. Arianna reports that the supplied ZIP lacks the human questionnaire/full human-rater instructions. Whether dataset human raters saw the same anchors remains unconfirmed.
- Arianna reports 15 completed personal ratings using those anchors. `data/derived/Personal_ratings_15` remains extensionless and unchanged. Blinding/timing was not inferred from that file; confirmation requires Arianna's account or other evidence.
- The professor's existing clarification in `submission_requirements.md` resolves the 200-label issue: about 10-15 random, blinded personal ratings before seeing scores for this project. No new approval or professor-reply date is inferred.
- The source-paper method, from the existing repository analysis-code review, uses expert means and non-expert medians. The current plan specifies a mean of valid expert creativity ratings. The project's final aggregation details, especially any non-expert extension, remain unresolved pending review against the professor-approved plan; the audit means are not a design decision. See `decisions.md`; `plan.md` is unchanged.

### Evidence and provenance limitations

Arianna reports that earlier ChatGPT work compared `audit_export.csv` (a Parquet-derived export) and the supplied repository ZIP and found matching counts, sums, means and values for the three AI examples. This was separate assistant work, not rerun here and not Arianna's direct Parquet inspection. `data/derived/audit_export.csv` exists; its current checksum is in the audit addendum. No repository ZIP was found in the project. Neither the export nor an unavailable ZIP is established as the pinned snapshot. Only the five manifest-listed source CSVs have that local pinned status; checksums were verified before the new CSV summaries. Full raw non-expert reconciliation remains incomplete because exact pinned `raw_non_expert_data.csv` is absent. The remote HuggingFace release revision and previously recorded paper/release count discrepancies remain unresolved.

### Raw Parquet column meanings

| Columns | Meaning / units |
| --- | --- |
| `id` | External story identifier; source `story_ext_id`; not a rater ID. |
| `item_id` | Cue-set identifier; source `story_item_id`; four cue sets in the release. |
| `author` | Actual origin/model label; binary origin used only for the audit comparison. |
| `story` | Story text; not displayed by these checks. |
| `expert_creativity`, `non_expert_creativity` | Creativity rating lists; observed numeric range 1-5; human verbal anchors unconfirmed. |
| `expert_originality`, `non_expert_originality` | Originality rating lists; no new rubric bounds established here. |
| `expert_surprise`, `non_expert_surprise` | Surprise rating lists; no new rubric bounds established here. |
| `expert_value`, `non_expert_value` | Released value rating lists; precise correspondence to source effectiveness wording requires rubric confirmation. |
| `expert_author`, `non_expert_author` | Raters' authorship guesses; not actual origin labels. |


## Arianna's personal-rating procedure confirmation - recorded 30 November 2026

Source: Arianna's explicit confirmation in this project chat. Arianna confirms that Codex randomly selected the 15 stories and that she saw the stories before seeing any ratings. Her 15 personal ratings are complete and stored in `data/derived/Personal_ratings_15`. This records her account; it is not an inference from the ratings file. The extensionless file was neither renamed nor overwritten, and no personal rating values were read or displayed for this update.

The saved `scripts/create_personal_rating_pack.py` documents sampling without replacement using `random.SystemRandom().sample(eligible, 15)`. The inspected script and project procedure notes do not supply a saved random seed for the original draw. The method is documented, but this update does not claim that the original selection can be reproduced or establish any unrecorded invocation arguments. The selection script was not rerun and no new stories were selected.

These personal ratings remain separate from the dataset's expert and non-expert references. No personal ratings were substituted for those references or merged into a reference table. The human questionnaire remains unavailable; the dataset human raters' verbal anchors are still unconfirmed. Arianna's use of the previously documented personal/LLM scale does not establish that dataset human raters saw the same anchors.

This confirmation supersedes the earlier statement that Arianna's account of random selection and viewing order was still needed. It also updates the historical not-yet-selected personal-pack status in `plan.md` without editing that file or changing the research question/design. The recorded professor clarification replacing the 200-item requirement remains unchanged. The exact confirmation is that story viewing preceded any rating viewing; no additional timing or concealment details are inferred.


## Approved design freeze and current evidence — 1 December 2026

Arianna approved the design summarized below. This dated addendum supersedes older pending-status statements in this file where specified; those earlier records remain as history.

### Human-reference cleaning and story 11

The primary creativity reference is the mean of two cleaned expert ratings per eligible story. The repository cleaning rule excludes test account `user_id 106` and missing/`NULL` creativity. The previously checksum-verified target-pool diagnostic is: restrict raw expert records to the 273 target IDs, 1,078 → 615; exclude user 106, 615 → 591; remove missing/`NULL` creativity, 591 → 546. All 273 target stories retain two cleaned creativity ratings from two distinct expert IDs. Three excluded test-account records contain numeric creativity; missing-value cleaning then removes 45 records over the same 24 stories. No extra exclusions are introduced.

Arianna verified checksum-pinned `raw_expert_data.csv` for `b65a1a3c906d` / story_id 11. Evaluations 2389 (user 103, started, NULL), 2418 (user 104, completed, 3), 2485 (user 106, completed, 3), and 2988 (user 103, completed, 2) yield cleaned ratings `[3, 2]`, sum 5, mean 2.5 after excluding test account 106 and missing creativity. The completed-status raw values `[3, 3, 2]` have sum 8 and mean 2.666667; this is correct raw arithmetic, not the cleaned reference. An earlier claim of cleaned `[3, 3]` and mean 3.0 was mistaken. The checksum Arianna reported for `raw_expert_data.csv` is `8de3f86d72808fce9f1f719800189ef6899c54782181d408b5c0386653c3fb6c`, pinned to commit `e0a187cd9a54c7a7772ace4c655526efd23bacea`.

The secondary non-expert summary is the median of the five filtered non-expert creativity ratings per story, following the source-paper analysis code. This is separate from the within-non-expert agreement analysis.

### Rater structure and agreement

The previously checksum-verified source check found two distinct expert IDs covering all 273 eligible stories, and 90 distinct non-expert IDs with five distinct raters per story. Preserve `user_id` identities. The repository's five repeating row-order pseudo-rater slots do not represent five stable people. The approved extension will estimate ordinal Krippendorff’s alpha separately for experts and non-experts using actual source IDs and missing cells for unassigned ratings; supplement with average within-story mean absolute pairwise disagreement and exact agreement percentage. For non-experts, the ten actual pairs within a story are summarized per story and stories receive equal weight. Story-resampled intervals retain full story-rating bundles; pair rows are not treated as independent observations.

These cleaning and rater-structure counts were previously verified against the checksum-pinned source files and are recorded here from the reviewed proposal; they were not recomputed during this documentation update. Full raw non-expert reconciliation remains incomplete because the exact pinned `raw_non_expert_data.csv` is absent.

### Personal ratings and first-report spot-checks

Arianna confirms that Codex randomly selected the 15 stories, she saw the stories before seeing any ratings, and her 15 personal ratings are complete in `data/derived/Personal_ratings_15`. No random seed for the original draw was found; do not claim the original selection is reproducible. These ratings remain separate from dataset references. The 200-item requirement remains resolved.

Arianna completed source-CSV spot-checks for `73d9ee812266`, `b65a1a3c906d`, `088ef61f5efa`, and the human-origin `R_8LtUJwc0nMwsLzG_Q1`. She confirmed their expected source counts, sums and means match the previously produced Parquet aggregate table. For the human-origin story, she confirmed mapping to story_id 252, human origin, expert completed n=3/sum=12/mean=4, and non-expert n=5/sum=17/mean=3.4. She did not rerun the Parquet script. The direct Parquet calculations remain attributed to Codex; this review does not claim an independent parser. These selected checks supersede the corresponding pending entries, not unrelated source/provenance limitations.

### Scale, model choices and analysis status

Included human CSV creativity values are observed from 1 to 5. The personal/LLM prompt anchors are 1 Very Uncreative, 2 Uncreative, 3 Undecided, 4 Creative, 5 Very Creative. The human questionnaire/full human-rater instructions remain unavailable, so identical verbal anchors for dataset human raters are unconfirmed.

The frozen design uses the cleaned expert mean as primary, non-expert median as secondary, two selected judges (`gpt-oss:20b` locally via Ollama and `gemini-3.5-flash-lite` via Google AI Studio/Gemini API), three valid runs per judge/story, equal weighting of judge-level means, and the agreed within-group human agreement and score-before-subsequent-authorship-guess extensions. Stability summaries per judge are exact three-run match percentage, median range and IQR, mean range, and percentages at ranges 0–4. A stability observation requires all three valid scores; the common complete-story set and missing-run coverage are reported separately.

The selected model routes are design choices, not verified account/access status. Before scoring, check 16 GB local runtime/memory, installed versions, Gemini model availability and region/data-use terms, quota, and cost. The 273-story pool is not a selected sample, and no new exclusion is approved. No AI scoring, final sample, or human-reference table has been created. The guided Codex UI session, separate clean autonomous session, fresh-session rerun, and independent headline verification remain future work.


## Local implementation status - 1 December 2026

Codex completed src/01_analyze_human_ratings.py and scripts/verify_human_ratings.py locally using existing dependencies. Aggregate results and plots are in results/human_ratings; the generated scientific report is report/human_ratings_analysis.md. The revised question remains student-chosen, not professor-approved. No new model judgments were collected.

Two consecutive runs of the final script reproduced numerical CSVs and the scientific report. A separate local CSV/statistics calculation and explicit HC3 covariance calculation matched the producing script. Coefficients equal the differences in group means. Numeric result cells have table/row/column provenance in report_number_trace.csv. Evidence: verification/human_ratings_verification.json and verification/human_ratings_execution.txt. Performer: Codex assistant, not Arianna. These checks are not the required independent personal headline check or guided/autonomous/fresh-chat workflows.

Arianna must perform the three actual UI workflows using the prepared prompts and clean inputs, independently recalculate both headline differences and review the report/reflection. The draft reflection is assistant-prepared from preserved actual error history. Source/raw data, personal ratings and all pre-existing analytical scripts remain unchanged. No new verified error is invented merely because the scope changed.

## External demonstration data

`data/external/hanna/` is the location for the planned HANNA demonstration. See `data/external/hanna/SOURCE.txt` for source details. Before any analysis, drop story text, prompts and the `Name` field, and replace Worker and Assignment IDs with neutral codes. Keep the raw file out of any public repository and report the demonstration separately from the main analysis.
