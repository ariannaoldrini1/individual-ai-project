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
