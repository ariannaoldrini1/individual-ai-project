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
