# Active student-chosen human-ratings analysis - 1 December 2026

## Research question

> “Do expert and non-expert creativity ratings differ between human-written and AI-written stories?”

Arianna explicitly authorized this scope change and local implementation in the project conversation.

The active scope is Arianna's student-chosen analysis of existing human creativity ratings. Do not claim that the revised question was the initial question or approved by the professor. The prior professor-approved synthetic-judge question and requirements remain historical; their removal from this student's active scope is not a professor waiver. No new AI judgments, judge stability or score-before-guess study is being conducted.

Use all 273 eligible stories in the documented shared pool (132 human-origin and 141 AI-origin), distinct from the 479-row raw release. Use actual source origins. The expert outcome is the repository-cleaned mean after excluding user 106 and missing/NULL creativity; the non-expert outcome is the repository-method median of five filtered ratings. Story 11's cleaned expert mean remains 2.5, distinct from raw completed-status mean 2.666667. Retain the completed checks and their original performer attribution.

Compare story-level outcomes by actual origin with clear descriptive summaries and one unadjusted regression per reference: outcome = intercept + beta * AI_origin. Human origin is baseline; beta is AI minus human and must equal the group-mean difference. Use installed statsmodels HC3 standard errors and normal-approximation 95% intervals; no package installation or resampling. Treat intervals cautiously because shared writers/raters may induce dependence that HC3 does not resolve; make no causal claims. Report n, mean, SD, median, quartiles and observed range per origin/reference. Secondary agreement uses exact-match percentage and average absolute difference within each group; for non-experts, summarize the ten actual within-story pairs before averaging stories equally. Preserve source rater IDs locally; never treat pseudo-rater slots as individual people.

Keep Arianna's 15 completed personal ratings separate and unchanged. Preserve source/raw data, source checks, original audit output and historical verification entries. The human questionnaire remains unavailable and identical human verbal anchors remain unconfirmed. Keep limitations about source filtering, different reference aggregation, ordinal/bounded ratings, source provenance and unavailable pinned raw non-expert data documented. No story text, individual ratings or source/rater IDs will be printed or published in aggregate outputs.

## Implementation and verification

Use src/01_analyze_human_ratings.py with the existing .venv-my-analysis interpreter. It reads only checksum-pinned source inputs and selected metadata/rating columns; it does not read story text into outputs or use personal ratings. Verify all five hashes before calculations; verify overlap, mapping cardinality, actual origins, complete distinct raters and finite creativity. Report row counts and reasons after every filter or merge and stop on unexpected input/rating/pool discrepancies rather than choosing new exclusions. No new sample is selected.

Save aggregate tables and plots in results/human_ratings and a generated scientific Markdown report in report. Use scripts/verify_human_ratings.py for synthetic tests, explicit matrix HC3 and group-statistic recalculation, comparison of two script runs and report-number traceability. These are assistant checks, not Arianna's personal independent check or the required UI workflows. Record producing scripts, commands, source/software/artifact hashes and actual results. Preserve historical verification rows by appending new entries.

The scientific report must present the final question/method directly, omit deadline or personal time-pressure explanations, and not misrepresent professor approval or the initial scope. If explaining project development, say a possible extension with new AI judgments was explored, while the final analysis focuses on existing human ratings to keep it focused and reproducible. Dates and operational constraints belong in internal decision/readiness notes, not the scientific report.

## Authority and remaining course work

The official project brief remains authoritative for analysis, reflection and verification. The guided analysis, separate autonomous analysis with clean inputs, fresh-session rerun and Arianna's independent headline calculation still require real execution and evidence. The initial local scripted run is not automatically any of those workflows. Describe actual completion only after it happens. No paid services, billing changes, API keys, model installations or new hosted requests are needed or authorized.


---

# Historical project documentation - prior file preserved unchanged

The full prior file follows byte-for-byte. Its earlier active/current labels and professor-approved synthetic-judge question describe historical scope and are superseded for the student-chosen analysis above.

# Current approved simpler statistical plan - 1 December 2026

Arianna approved this documentation revision in the project conversation. This section is the current design and supersedes conflicting methods, model choices and pending statuses in the historical record below. Approval covers documentation only: it does not authorize scoring, account changes, a new sample or reference-table creation.

## Professor-approved question and requirements

> “Do AI judges systematically overrate or underrate short-story creativity relative to human expert ratings, and does averaging their scores improve agreement?”

Retain the approved 273-story pool, distinct from the 479-row raw release; two distinct judges; three creativity runs per judge per story; judge stability; within-expert and within-non-expert agreement; and creativity scoring before the subsequent authorship guess. The professor-confirmed 15 personal ratings suffice; the 200-item requirement is resolved. Specific descriptive measures below are Arianna's approved project choices, not statistical coefficients mandated by the professor. The supervised guided analysis, separate autonomous analysis with clean inputs, fresh-session rerun and independent headline verification remain unfinished.

## Human references and evidence

The primary reference remains each story's mean of the two expert creativity ratings after excluding test account user_id 106 and missing/NULL creativity. The previously verified pool cleaning counts are 615 -> 591 -> 546 expert records: test-account exclusion, then missing-creativity removal. All 273 target stories passed the checked eligibility rules, retaining two distinct expert IDs and five distinct non-expert IDs per story; no eligibility diagnostic is rerun here. Actual origins are 132 human and 141 AI. The filtered non-expert median remains a secondary summary and is not substituted for the expert reference.

Arianna's checksum-verified story-11 check is retained: b65a1a3c906d / story_id 11 has cleaned expert values [3, 2], n=2, sum=5, mean=2.5. Evaluation 2485 (test user 106) and evaluation 2389 (started/NULL) are excluded. The raw completed-status values [3, 3, 2], n=3, sum=8, mean=2.666667 are correct raw arithmetic, not validation of the cleaned reference. Retain the earlier check and its performer attribution; do not reinstate the mistaken cleaned mean of 3.0.

Arianna's 15 completed personal ratings remain separate in data/derived/Personal_ratings_15, unchanged and extensionless. Her confirmation establishes the stated random-selection/viewing procedure; no original selection seed is invented and no reproducibility claim is made. The human questionnaire remains unavailable. Observed human creativity values of 1-5 do not establish that dataset human raters saw the same verbal anchors as the personal/LLM prompt. Keep remote provenance and absent pinned raw non-expert-file limitations documented.

## Simple descriptive measures

### AI versus cleaned experts and equal-weight panel

Average each judge's three valid creativity scores within each story. The panel is the equal-weight average of those two judge means. Compare each judge mean and the panel with the cleaned expert mean using only mean signed difference (AI minus expert) and mean absolute error (MAE). Keep unrounded scores in calculations. Use exactly the same common complete-story set across the two judges and panel; report its size and any missing coverage. Describe panel improvement only if panel MAE is lower than both judge MAEs, otherwise report the narrower outcome. These are descriptive findings for the observed stories, not population significance claims.

### Agreement within each human group

Using actual source user_id assignments, calculate the experts' exact-match percentage and average absolute difference across eligible stories. For non-experts, calculate exact-match percentage and average absolute difference across the ten actual rater pairs within each story, then average the story summaries equally. The verified pool contains two expert IDs and 90 non-expert IDs; five distinct non-experts rate each story. Do not treat the repository's repeating pseudo-rater slots as stable people. State the story denominator and do not count pairs as independent stories. Comparing expert means with non-expert medians is between-group comparison, not a substitute for either within-group check.

### Three-run stability

For each judge, report the percentage of stories where all three creativity scores match, plus mean and median within-story range. Range is maximum minus minimum across three scores, from 0 to 4. Use the same common complete-story set across judges for primary comparisons; state the denominator and separately report each judge's counts of stories with 0, 1, 2 and 3 valid runs. A stability observation requires all three scores. Do not impute missing scores, count two matching scores as three-run agreement, calculate a two-run range under this heading, or retry/exclude a valid score because it differs. A missing guess does not affect valid creativity scores. Stability describes repeatability, not accuracy.

### Creativity score versus subsequent authorship guess

Use a grouped descriptive comparison separately for each judge and separately within actual-human and actual-AI stories. Use the common set of stories with complete score-guess pairs for all three runs of both judges and report extension coverage separately from creativity coverage. For each story and guess category (human or AI), first average that story's scores over runs making that guess. Then average those story summaries within each actual-origin/guess group. Each contributing story receives equal weight within a group.

Report the number of distinct contributing stories for all four actual-origin/guess groups per judge. A story may contribute to both guess groups if its runs differ; these counts need not sum to the number of distinct stories. For an empty group, report n=0 and its mean as "not estimable", not zero. The human-guess minus AI-guess contrast within an actual-origin stratum is "not estimable" if either required group is empty. Do not substitute counts of runs for counts of stories. Interpret the comparison as association, not causation. No regression or inferential procedure is part of this simple grouped comparison.

## Proposed hosted judges and technical gates

Proposed judges are gemini-3.5-flash-lite and gemini-3.6-flash through the course-permitted Google AI Studio/Gemini API route. The previous local GPT-OSS proposal is superseded; no local-model download, installation or runtime check is a prerequisite of this hosted proposal. Both proposed judges are from one provider; this limits diversity and does not imply independent errors.

Public model documentation was checked previously; it does not verify Arianna's account. Account availability, exact model access, region/data-use conditions, free allowance, RPM/TPM/daily limits, quota sufficiency and actual cost remain unresolved. The earlier account inspection was blocked at Google sign-in after origin access was declined. No account check is repeated in this documentation update, and no sign-in workaround is authorized.

Arianna should inspect her own signed-in AI Studio project's availability of both exact model IDs, its rate-limit page, billing/free-tier status and applicable region/data-use settings. Do not ask for keys or account identifiers in chat. If either model requires paid access or quota appears insufficient, stop and report before suggesting a replacement. No paid upgrade, billing enablement or substitute model is authorized.

There is no native Gemini judge tool verified in this chat. Codex could later orchestrate authorized HTTPS API requests using local Python, without model-weight downloads; this has not been configured or tested. Access must be established before production. The baseline protocol implies 3,276 initial score/guess requests across both judges for 273 stories, before retries. It does not establish token cost or sufficient free quota.

## Protocol, retries and later work

Keep identical frozen 1-5 creativity instructions for both judges. Give each story/run a fresh conversation containing only the rubric, cue words and story, with no human scores, actual origin, author/model metadata or identifying personal data. Save and validate creativity first, then ask for human/AI authorship in the same conversation; never revise creativity afterward. Record model/version and effective settings. Proposed temperature 1.0 and low reasoning remain subject to later compatibility validation; retain a prospectively documented scheduling seed without inventing a personal-selection seed.

Allow one initial attempt plus two retries per requested response, only for transient failures or invalid formats. Keep the first valid answer; wait 30 and 120 seconds or longer if required. Pause on quota exhaustion or authentication/configuration failure. After the limit, mark missing, with no imputation, model substitution or extra successful run. Require three valid scores per judge for main averages; both complete judge averages and a valid reference define the common main set. Complete guesses are required only for the extension, not for creativity/stability. Unexpected reference defects require review, not silent exclusions.

Next work remains account/quota/cost resolution and implementation validation on synthetic examples, followed only under separate authorization by scoring and the course analysis workflows. The autonomous session must have clean frozen inputs without guided-session analytical code/results/conclusions; the fresh-session rerun uses frozen judge outputs. No such session, reference table, sample selection or scoring is completed by this documentation update.


---

# Historical documentation - preserved unchanged, superseded where stated

The complete prior file follows byte-for-byte. Its earlier "current" headings describe earlier approvals; use the simpler plan above for current methods and model proposals.

# Current approved design freeze — 1 December 2026

Arianna approved this design in the project conversation. This current section supersedes earlier draft or pending statements where they conflict. The verbatim research question is unchanged:

> “Do AI judges systematically overrate or underrate short-story creativity relative to human expert ratings, and does averaging their scores improve agreement?”

## Data and human references

- Keep the 479-row raw release separate from the approved 273-story comparison pool. The pool is the shared set of `filtered_non_expert_data.csv` and `autometric_data.csv`; it contains 132 human-origin and 141 AI-origin stories. All 273 pass the checked human-rating eligibility rules. This is the target pool, not a selected scoring sample; no further exclusions or subset selection are approved.
- Primary human reference: the mean of the two expert creativity ratings after applying the repository cleaning rules: exclude test account `user_id 106` and missing/`NULL` creativity. The previously checked pool cleaning counts are 615 expert rows after restricting to pool IDs, 591 after the test-account exclusion, and 546 after missing/`NULL` removal; all 273 stories retain two ratings from two distinct expert IDs.
- Secondary human summary: the median of the five filtered non-expert creativity ratings per story, following the repository's analysis method.
- For the approved human–human agreement extension, calculate ordinal Krippendorff’s alpha separately for experts and non-experts using original `user_id` assignments and missing cells for unassigned rater–story pairs. Supplement with mean absolute pairwise disagreement and exact agreement percentage. For non-experts, summarize the ten actual within-story rater pairs and average story summaries equally. Bootstrap complete story-rating bundles; do not treat pairs as independent observations. The pool has two expert IDs and 90 non-expert IDs, with five distinct non-expert raters per story. Do not use the repository's repeating pseudo-rater slots as stable people.
- Keep Arianna’s 15 personal ratings separate from both dataset references. Arianna confirms that Codex randomly selected the stories, she saw the stories before seeing any ratings, and her ratings are complete in `data/derived/Personal_ratings_15`. The saved procedure has no recorded seed; do not claim the original draw is reproducible.
- Human creativity values in the included CSVs are observed from 1 to 5. The personal/LLM prompt provides the anchors 1 Very Uncreative, 2 Uncreative, 3 Undecided, 4 Creative, and 5 Very Creative. The human questionnaire/full human-rater instructions are unavailable, so whether dataset human raters saw the same verbal anchors remains unconfirmed. Describe the AI prompt as a documented adaptation, not a verified identical human rubric.

### Story 11 cleaning example — verified by Arianna

For external ID `b65a1a3c906d` / `story_id 11`, Arianna verified source evaluations 2389 (user 103, started, `NULL`), 2418 (user 104, completed, 3), 2485 (user 106, completed, 3), and 2988 (user 103, completed, 2). The repository cleaning rule removes evaluation 2485 as test-account data and removes evaluation 2389 for missing creativity. The cleaned ratings are `[3, 2]`, sum 5, mean 2.5. The three completed ratings `[3, 3, 2]` have raw completed-status mean 2.666667; that arithmetic is correct but is not the cleaned reference. The earlier claim that the cleaned values were `[3, 3]` and mean 3.0 was mistaken. Attribution: Arianna’s checksum-verified source check; raw source record itself is not erroneous.

## AI judges and analysis

- Design choices: `gpt-oss:20b` locally through Ollama and `gemini-3.5-flash-lite` through Google AI Studio/Gemini API. These are selected project choices; verify installed/model availability, region and data-use terms, local memory/runtime, quotas, and costs before scoring. No paid upgrade or substitute model is authorized by this freeze.
- Score all eligible pool stories if technical checks pass. Use two distinct judges and three valid creativity runs per judge per story. For each judge, average its three run scores; the panel score is the equal-weight average of the two judge averages. Stories, not runs, are the main analysis units.
- Use identical frozen 1–5 creativity instructions. Each run starts in a fresh conversation with only the rubric, cue words, and story. Exclude human ratings, actual origin, author/model metadata, and identifying information. Save and validate the creativity score before asking that judge for its subsequent `human`/`AI` authorship guess in the same conversation; never revise the score afterward.
- Freeze effective generation settings before production: proposed temperature 1.0 and low reasoning effort, subject to technical validation. Record model/version and settings. Schedule three independently shuffled passes with a prospective recorded seed; this is separate from the unrecorded personal-rating draw.
- Main measures for each judge average and the panel, on the same stories: mean signed difference (AI minus cleaned expert mean), mean absolute error, and supplementary Spearman correlation, clearly distinguished from absolute agreement. Compare panel MAE with each judge’s MAE using paired story differences; define improvement as panel MAE lower than both individual judges, otherwise report the narrower result.
- Use 10,000 paired story bootstrap resamples with proposed prospective seed `20261201`, using identical resampled stories across comparisons. Describe uncertainty with the dependence/coverage limitations.

### Pre-specified score stability

For each judge separately, use stories with all three valid run scores and report: (1) percentage with three identical scores (range 0); (2) median within-story range and interquartile range; (3) mean within-story range; and (4) percentages at each integer range 0–4. A range is highest minus lowest run score. Use the same common complete-story set across judges for primary stability comparisons, state its denominator, and separately report each judge’s counts of stories with 0, 1, 2, or 3 valid runs. Do not impute missing runs, treat two available scores as three-run agreement, or retry/exclude a valid score because it differs. Missing guesses do not affect a valid creativity score or its stability summary. Stability measures repeatability, not accuracy.

### Retries, missingness, and extensions

- Allow one initial attempt plus two retries per requested response. Retry only transient failures or invalid formats; keep the first valid answer, waiting 30 seconds and 120 seconds or longer if the provider requires. Pause on quota exhaustion or authentication/configuration failure. After the limit, mark missing; no imputation, model substitution, or extra successful run.
- Require three valid scores per judge for that judge’s average. Primary panel comparisons require both judge averages and a valid cleaned expert reference. Report coverage loss and reasons; unexpected reference defects require review rather than silent exclusions.
- For the approved score–authorship extension, analyze each judge separately: compare creativity scores accompanying subsequent human versus AI guesses, then adjust descriptively for actual origin, cue set, and run number. Use a common complete-pair set for cross-judge comparisons and resample whole stories to retain repeated runs. Report association, not causation; if guesses lack variation, state that it is unestimable.
- Baseline usage for 273 stories, two judges, three runs, and separate score/guess requests is 3,276 requests before retries.

## Current work status

The 200-item requirement is resolved; 15 personal ratings are complete. No AI scoring, scoring sample, or human-reference table has been created. The approved target pool is not a decision to exclude the other 206 raw-release rows from the dataset. Remaining prerequisites are technical feasibility/access and implementation validation. The required supervised guided Codex UI session, a separate autonomous session with clean inputs, a fresh-session rerun, and Arianna’s independent headline verification remain future work.

---

## Historical plan record — prior text preserved verbatim

The text below is retained from the pre-freeze version. Its preliminary, pending, and not-yet-selected statements describe earlier status and are superseded by the current approved design above where they conflict.

# Research plan

This file records the preliminary research question and proposed design. The plan is preliminary: provenance, suitability, scale, eligibility, sample, and model access remain to be verified or decided. Ask before changing the research question or design.

## Preliminary research question

“Do AI judges systematically overrate or underrate short-story creativity relative to human expert ratings, and does averaging their scores improve agreement?”

## Dataset

- Intended dataset: `mismayil/creative_story_generation_dataset`.
- Local file: `data/raw/train-00000-of-00001.parquet`.
- Provenance and suitability still require verification; the local file is not yet confirmed to match the intended dataset.

## Unit of analysis

One short story.

## Primary outcome

Overall creativity on the documented scale. The scale still needs to be verified.

## Human reference

Mean of valid expert creativity ratings. The eligibility rule will be established during the dataset audit.

## AI panel

Use two distinct AI judges with at least three runs per story, as approved by the professor in the clarification documented on 24 November 2026. Specific AI models and access methods remain unanswered. For each story, first average the valid runs within each AI judge, then average the two judge-level means equally. Runs are repeated judgments, not additional stories. Handling a judge with no valid runs remains undecided. Keep human ratings and authorship metadata out of AI judge prompts.

## Main measures

- Mean signed difference: AI score minus human reference, averaged across stories.
- Mean absolute error: average absolute difference from that reference.

## Expectations and challenges

- AI judges may score more generously than human experts. Near-zero or negative average signed differences would challenge this expectation.
- Averaging judges may improve agreement. Panel error equal to or greater than a preselected individual benchmark would challenge this expectation. The benchmark selection procedure will be fixed before main scoring.

## Interpretation

Human scores are a reference, not objective truth. Negative or inconclusive findings are acceptable.

## Authority and pending choices

The official assignment brief in `references/Individual-AI-Project-Brief.pdf` is authoritative, with the professor's subsequent clarification to use Codex instead of OpenCode. `references/AI_Judges_Project_Guide.docx` is an AI-generated suggested workflow; its recommendations are not additional course requirements. Flag conflicts and follow the official requirements and clarification.

No final sample, rating scale, model identifiers, or results are specified. Unresolved course questions are recorded in `submission_requirements.md`. No dataset analysis or score generation has started.

## Approved comparison pool — recorded on 24 November 2026

The user approved the following pool decision on 24 November 2026. This decision supersedes the earlier statements that the comparison pool and human-reference eligibility remain undecided.

Use the 273 stories shared by the source repository's `human_eval/filtered_non_expert_data.csv` and `human_eval/autometric_data.csv` as the main comparison pool. Each story has five non-expert ratings and two cleaned expert ratings. The pool contains 132 human-written and 141 AI-written stories.

Use actual human/AI origin labels from the source data, not raters' authorship guesses. The 400 stories with raw non-expert ratings are not the primary pool because the paper's analysis uses the filtered 273-story file.

The 273 stories are the main comparison pool for AI-judge scoring, pending resolution of the model, access route, and rubric adaptation. A separate random set of about 10–15 stories for the user’s blinded personal ratings, to be completed before seeing any scores, has not yet been selected.

The professor approved two distinct AI judges with at least three runs per story, the human–human agreement extension, and the score-before-authorship-guess extension. This clarification from the email exchange provided by the user was documented in the project on 24 November 2026, as recorded in `submission_requirements.md`; this is not an established date of the professor’s reply. Specific AI models and access methods remain unanswered.

The professor clarified that the full 200 personal labels are not required for this project. The user should make about 10–15 random, blinded personal ratings before seeing any scores.

The user manually audited the source files, and the saved audit script `scripts/audit_source_pool.py` reproduced the checked source-pool results. See `data/README.md` for the audit scope and `verification/source_pool_audit.txt` for the exact command and output. This audit did not resolve the broader discrepancies between the paper and the released dataset; those remain unresolved.


## Local implementation status - 1 December 2026

Codex completed src/01_analyze_human_ratings.py and scripts/verify_human_ratings.py locally using existing dependencies. Aggregate results and plots are in results/human_ratings; the generated scientific report is report/human_ratings_analysis.md. The revised question remains student-chosen, not professor-approved. No new model judgments were collected.

Two consecutive runs of the final script reproduced numerical CSVs and the scientific report. A separate local CSV/statistics calculation and explicit HC3 covariance calculation matched the producing script. Coefficients equal the differences in group means. Numeric result cells have table/row/column provenance in report_number_trace.csv. Evidence: verification/human_ratings_verification.json and verification/human_ratings_execution.txt. Performer: Codex assistant, not Arianna. These checks are not the required independent personal headline check or guided/autonomous/fresh-chat workflows.

Arianna must perform the three actual UI workflows using the prepared prompts and clean inputs, independently recalculate both headline differences and review the report/reflection. The draft reflection is assistant-prepared from preserved actual error history. Source/raw data, personal ratings and all pre-existing analytical scripts remain unchanged. No new verified error is invented merely because the scope changed.


## Planned extension (not yet run) - 1 December 2026

Secondary to the main human-ratings analysis, and to be run only after the guided, autonomous and fresh-session workflows:

1. Fit one stacked model with a rater-group x AI-origin interaction to test whether the expert and non-expert origin gaps differ. Respect that both group summaries concern the same stories when the model is implemented.
2. Re-run the comparison using the same aggregation for both groups: per-story means.

These are planned extensions only. No model has been fitted, aggregation changed, result generated or main analysis rerun by this documentation update.

## Generalised ratings tool and external demonstration (student-chosen extension, not yet built)

- Build a config-driven tool that runs the same analysis on any long-format table with `item_id`, `group` and `rating`, plus optional `rater_id` and `rater_group`. Support any number of item groups compared with a chosen baseline, configurable mean or median aggregation per rater group, HC3 regressions and within-group agreement. When items are rated by more than one rater group, fit a rater-group × item-group interaction with item-clustered standard errors.
- Require the tool to reproduce the canonical creative-story results exactly and test it on synthetic data with known answers. Add a Streamlit UI. Arianna approved installing Streamlit.
- Demonstrate the tool on the HANNA dataset (Chhun et al., 2022). The [HANNA repository](https://github.com/lashoun/hanna-benchmark-asg) has no stated licence in the project’s source record for this extension. Before any analysis, drop story text, prompts and the `Name` field, and replace Worker and Assignment IDs with neutral codes. Keep the raw file out of any public repository. Report this demonstration separately from the main analysis.
