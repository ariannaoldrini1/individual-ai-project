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
