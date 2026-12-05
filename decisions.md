# Current scope decision - Arianna, 1 December 2026

Active question: “Do expert and non-expert creativity ratings differ between human-written and AI-written stories?”

The active scope is Arianna's student-chosen analysis of existing human creativity ratings. Do not claim that the revised question was the initial question or approved by the professor. The prior professor-approved synthetic-judge question and requirements remain historical; their removal from this student's active scope is not a professor waiver. No new AI judgments, judge stability or score-before-guess study is being conducted.

Use all 273 eligible stories in the documented shared pool (132 human-origin and 141 AI-origin), distinct from the 479-row raw release. Use actual source origins. The expert outcome is the repository-cleaned mean after excluding user 106 and missing/NULL creativity; the non-expert outcome is the repository-method median of five filtered ratings. Story 11's cleaned expert mean remains 2.5, distinct from raw completed-status mean 2.666667. Retain the completed checks and their original performer attribution.

Compare story-level outcomes by actual origin with clear descriptive summaries and one unadjusted regression per reference: outcome = intercept + beta * AI_origin. Human origin is baseline; beta is AI minus human and must equal the group-mean difference. Use installed statsmodels HC3 standard errors and normal-approximation 95% intervals; no package installation or resampling. Treat intervals cautiously because shared writers/raters may induce dependence that HC3 does not resolve; make no causal claims. Report n, mean, SD, median, quartiles and observed range per origin/reference. Secondary agreement uses exact-match percentage and average absolute difference within each group; for non-experts, summarize the ten actual within-story pairs before averaging stories equally. Preserve source rater IDs locally; never treat pseudo-rater slots as individual people.

Keep Arianna's 15 completed personal ratings separate and unchanged. Preserve source/raw data, source checks, original audit output and historical verification entries. The human questionnaire remains unavailable and identical human verbal anchors remain unconfirmed. Keep limitations about source filtering, different reference aggregation, ordinal/bounded ratings, source provenance and unavailable pinned raw non-expert data documented. No story text, individual ratings or source/rater IDs will be printed or published in aggregate outputs.

## Internal reason and authority

Arianna chose this scope change after identifying that the six-day submission window ending December 6 could not accommodate the proposed repeated hosted-model scoring: the reported Gemini Flash quota implied 82 daily allocations under the old one-story/two-response protocol. This is Arianna's decision, not a professor-approved change. Preserve the earlier approved question and quota evidence as history; do not invent approval, a reply date or additional motivations. Do not put this operational rationale in the final scientific report.

Arianna requested a local, simple, reproducible analysis with no more design questions, subscriptions, billing changes, keys, downloads or hosted story requests. The guided/autonomous/fresh-session/independent-check and actual-error reflection requirements remain unfinished until individually evidenced. The student-selected new scope does not itself establish professor acceptance or a waiver of previously discussed extensions.


---

# Historical project documentation - prior file preserved unchanged

The full prior file follows byte-for-byte. Its earlier active/current labels and professor-approved synthetic-judge question describe historical scope and are superseded for the student-chosen analysis above.

# Current simpler design decisions - approved 1 December 2026

Authority: Arianna explicitly approved this revision in the project chat. This is documentation authorization only. The statistical coefficients and model choices in earlier design sections are historical and superseded where they conflict. The research question is unchanged.

## Approved simpler methods and proposed hosted routes

The active methods are descriptive: signed difference and MAE for three-run judge means and the equal-weight panel against cleaned expert means; exact-match percentage and average absolute difference within each human group, summarizing non-expert pairs within story first; and three-run exact-match percentage plus mean/median score ranges for judge stability. Keep actual rater IDs, common complete-story denominators and separate missing-run coverage. Two available scores cannot substitute for three-run stability.

For each judge, compare scores by the subsequent guess separately within actual-human and actual-AI stories: average matching runs within each story/guess category, then average stories equally within each of the four origin/guess groups. Report distinct story counts; a story may appear in both guess groups. Empty groups have n=0 and "not estimable" means; any contrast requiring an empty group is also "not estimable". Report association only. The detailed common complete-pair rule and retry policy are in the current plan.

Proposed hosted judges are gemini-3.5-flash-lite and gemini-3.6-flash. Account availability, exact account model access, region/data-use conditions, quotas, free allowance and actual cost are unverified. Prior sign-in-origin access was blocked; no account inspection is repeated here. Arianna should inspect the exact models, RPM/TPM/daily limits, free/billing tier and applicable regional terms in her own signed-in AI Studio project. Do not share keys in chat. If paid access is required or quota appears insufficient, stop and report before suggesting replacements. Local GPT-OSS is no longer an active proposal or prerequisite.

Preserve the professor-approved question, 273 eligible target stories distinct from the 479 raw rows, two judges/three runs, both human-group agreement checks, stability and score-before-guess extension. Preserve Arianna's story-11 verification: cleaned [3, 2], mean 2.5; raw completed [3, 3, 2], mean 2.666667. Keep personal ratings separate, the 200-item question resolved and the missing human questionnaire/uncertain verbal anchors documented. Prior account/source/runtime observations are not new checks performed by this update.

No scoring or account/model setup is authorized. The supervised guided, clean autonomous and fresh-session analysis workflows and independent headline verification remain unfinished. No new methodological mistake is inferred from Arianna choosing simpler methods.


---

# Historical documentation - preserved unchanged, superseded where stated

The complete prior file follows byte-for-byte. Its earlier "current" headings describe earlier approvals; use the simpler plan above for current methods and model proposals.

# Current design decisions — 1 December 2026

The initial “No research design decisions recorded yet” line and the 30 November OPEN entries below are historical. The following updates supersede them where stated; the original history is preserved below.

- **Approved question:** retain verbatim: “Do AI judges systematically overrate or underrate short-story creativity relative to human expert ratings, and does averaging their scores improve agreement?”
- **Human reference:** primary cleaned expert mean; secondary non-expert median. Source-paper code uses expert means and non-expert medians. Apply test-account 106 and missing/`NULL` cleaning to experts.
- **Pool and agreement:** retain the 273-story approved comparison pool; do not make a further sample or exclusion decision. Measure within-expert and within-non-expert agreement using actual source rater IDs; proposed measures are ordinal Krippendorff’s alpha, mean absolute pairwise disagreement, and exact agreement percentage. Do not treat repeating pseudo-rater slots as stable people.
- **AI protocol:** two chosen design routes (`gpt-oss:20b` via local Ollama; `gemini-3.5-flash-lite` via Google AI Studio/Gemini API), three valid runs per judge/story, judge-level run means, and an equal-weight panel mean. Availability, local runtime, region/terms, quotas, and costs are prerequisites before scoring; do not assume they have been tested.
- **Comparisons:** signed difference and MAE for each judge average and panel against the cleaned expert mean, supplementary Spearman correlation; panel improvement means lower MAE than both judges. Bootstrap 10,000 paired story samples with prospective seed `20261201`.
- **Stability:** per-judge exact three-run match rate, median/IQR and mean of run-score ranges, and percentages at ranges 0–4; require all three valid scores, use the common complete-story set for comparisons, and report missing-run coverage separately.
- **Extensions:** approved within-group human agreement and score-before-subsequent-authorship-guess association. Keep personal ratings separate from dataset references.
- **Story 11:** Arianna verified cleaned values `[3, 2]`, sum 5, mean 2.5. Raw completed-status values `[3, 3, 2]` have mean 2.666667 and do not validate the cleaned reference. The earlier cleaned `[3, 3]` / 3.0 claim was mistaken.
- **Limitations:** human questionnaire unavailable; same human verbal anchors unconfirmed. Exact pinned raw non-expert file remains unavailable for full raw-list reconciliation. Personal ratings are complete; no original random seed is recorded.

Design approval does not authorize scoring. No final scoring sample, human-reference table, or AI scores exist. The 200-label requirement remains resolved and is not reopened.

## Historical decision log — prior entries preserved verbatim

# Decision log

This file records project decisions, their reasons, and any required approval.

No research design decisions recorded yet.


## Existing decisions and open questions - recorded 30 November 2026

This entry updates the earlier empty-log statement; it does not approve a new design or change `plan.md`.

- Existing approved pool: 273 shared source stories as recorded in `plan.md`; the raw release remains 479 stories. No additional exclusions or final scoring sample chosen.
- OPEN - Aggregation: source-paper code uses expert means and non-expert medians; current plan specifies a mean of valid expert creativity ratings. Check final reference, non-expert extension and repeated-judge aggregation against the professor-approved plan before implementation. Do not silently substitute a non-expert mean for the source median. The four-record means are audit arithmetic, not a human-reference table or final aggregation decision.
- OPEN - Human scale: observed included human CSV creativity range is 1-5 and `src/prompts.py` gives the personal/LLM anchors. Per Arianna, human questionnaire/full instructions are unavailable in the supplied ZIP; equivalence of human verbal anchors remains unconfirmed. Observed values do not establish rubric endpoints.
- OPEN - Coverage: Arianna completed three AI-origin source-CSV checks. Her comparison with the new direct Parquet output and the human-origin source example remain pending her review and confirmation.
- OPEN - Personal-rating procedure: Arianna reports 15 completed ratings. Blinding/timing is not inferred from the extensionless file; confirmation remains needed. The professor's recorded 10-15 clarification resolves the 200-label question and is not reopened.
- Existing model/access and submission questions remain in `submission_requirements.md`. No new professor approvals are recorded here.


## Personal-rating confirmation update - recorded 30 November 2026

Arianna confirms that Codex randomly selected 15 stories, she saw the stories before seeing any ratings, and her 15 personal ratings are complete in `data/derived/Personal_ratings_15`. This supersedes the earlier OPEN entry insofar as it requested her account of random selection, viewing order and completion. Attribution: Arianna's statement in this chat, not an inference from the ratings file. No additional timing or concealment details are inferred.

The saved selection script uses `random.SystemRandom().sample` without replacement; no original seed is recorded in the inspected procedure files and no reproducibility claim is made. No selection was rerun. Personal ratings remain separate from dataset expert/non-expert references. The missing human questionnaire and uncertain human verbal anchors remain OPEN, as do the other unrelated design/model/access questions. `plan.md` is unchanged.


# Latest quota evidence from Arianna - 1 December 2026

This update supersedes earlier statements that the two dashboard quota limits were entirely unverified. It does not resolve billing, actual cost, successful API access or readiness to score.

Arianna checked the signed-in AI Studio usage-limit dashboards: gemini-3.5-flash-lite shows 20 RPM, 200,000 TPM and 500 RPD; gemini-3.6-flash shows 5 RPM, 200,000 TPM and 20 RPD. Each needs 1,638 initial requests under the unchanged protocol, before retries. Codex checked the arithmetic: ceil(1638/500)=4 daily allocations and ceil(1638/20)=82 daily allocations, assuming full allowances are available and used. Retries, shared project usage, other constraints and processing time can extend the schedule. The daily reset is midnight Pacific, not midnight Rome; limits vary by model/project.

Performer: Arianna (signed-in dashboard check); Codex (records her report and checks arithmetic, without account/model requests). Screenshots were described in her chat update; no local screenshot path is established. Evidence: verification/gemini_quota_check_2026_12_01.txt.

Billing tier, whether these allowances are free for her account, and actual cost remain UNRESOLVED because the screenshots do not show them. Arianna needs to inspect the relevant project's billing/free-tier conditions and applicable charges; no billing change is authorized. The 82-day minimum has not been reconciled with a confirmed deadline. Do not clear the hosted setup for scoring. Retain the instruction to stop on paid-access requirements or insufficient quota/schedule before suggesting replacements. No replacement or story-pool reduction is proposed. No keys, account access, billing changes, downloads, model requests or scoring occurred in this update.


## Local implementation status - 1 December 2026

Codex completed src/01_analyze_human_ratings.py and scripts/verify_human_ratings.py locally using existing dependencies. Aggregate results and plots are in results/human_ratings; the generated scientific report is report/human_ratings_analysis.md. The revised question remains student-chosen, not professor-approved. No new model judgments were collected.

Two consecutive runs of the final script reproduced numerical CSVs and the scientific report. A separate local CSV/statistics calculation and explicit HC3 covariance calculation matched the producing script. Coefficients equal the differences in group means. Numeric result cells have table/row/column provenance in report_number_trace.csv. Evidence: verification/human_ratings_verification.json and verification/human_ratings_execution.txt. Performer: Codex assistant, not Arianna. These checks are not the required independent personal headline check or guided/autonomous/fresh-chat workflows.

Arianna must perform the three actual UI workflows using the prepared prompts and clean inputs, independently recalculate both headline differences and review the report/reflection. The draft reflection is assistant-prepared from preserved actual error history. Source/raw data, personal ratings and all pre-existing analytical scripts remain unchanged. No new verified error is invented merely because the scope changed.
