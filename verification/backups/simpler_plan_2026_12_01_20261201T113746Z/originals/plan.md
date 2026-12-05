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
