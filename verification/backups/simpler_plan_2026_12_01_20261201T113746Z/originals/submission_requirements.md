# Current submission and readiness status — 1 December 2026

This update supersedes earlier pending statements where they concern facts confirmed below. The earlier checklist is preserved after this section.

## Required component 1: Analysis (50%)

- [x] Freeze the professor-approved research question and analysis design without changing its wording.
- [x] Keep the approved 273-story comparison pool distinct from the 479-row raw release; eligibility was checked for all 273. No further sample or exclusion decision has been made.
- [x] Record the expert mean as primary reference, non-expert median as secondary summary, within-group human agreement, three-run judge means, equal-weight panel, comparison measures, retries/missingness, score stability, and score-before-authorship-guess extension.
- [x] Record Arianna’s confirmation that Codex randomly selected 15 stories, she saw the stories before seeing ratings, and all 15 personal ratings are complete. No seed or reproducibility claim is made. The 200-label requirement remains resolved.
- [x] Document the unavailable human questionnaire and unconfirmed equivalence of human and AI verbal anchors as a limitation.
- [x] Complete and record Arianna’s source-CSV spot-checks for the three listed AI-origin stories and the human-origin story, and her comparison of source summaries with the previously produced Parquet aggregates. Arianna did not rerun the Parquet script; the direct Parquet calculation remains attributed to Codex. The story-11 source cleaning correction is recorded separately.
- [ ] Complete pre-scoring technical checks: verify local Ollama/GPT-OSS runtime and memory on the 16 GB computer; verify Gemini model availability, region/data-use terms, quota and cost. No scoring is authorized until these checks and implementation validation are complete.
- [ ] Validate implementation before production: cleaning rules/counts, rater identity preservation, agreement and stability calculations on synthetic examples, retry persistence, score-before-guess ordering, coverage accounting, and exact run/settings logging.
- [ ] Conduct the required supervised guided Codex UI analysis session with Arianna reviewing stages and outputs.
- [ ] Conduct a separate autonomous session with clean, frozen inputs and without the guided session’s analytical code, results, or conclusions.
- [ ] Rerun the same analysis in a fresh session from the frozen judge outputs; explain differences and independently recompute the headline result.
- [ ] Finish the analysis, figures/tables and interpretation. Do not draft final results before results exist.

## Required component 2: Record of actual agent errors and detection (reflection 30%; verification 20%)

- [x] Preserve actual prior errors and corrections in `mistakes.md`; the new dated entry records the verified between-group/within-group methodological distinction and the story-11 cleaning correction.
- [x] Preserve attributable verification evidence in the audit report and 21-entry first-report log; new rows append dated updates without replacing those entries.
- [ ] Write the final reflection explaining what actually went wrong, how each issue was detected and verified, and what it means for reliance on agent outputs. Do not invent errors or claim an unperformed verification.
- [ ] Independently verify the final headline number and explain any differences from agent output.

## Supporting files and open submission logistics

Supporting files document the two required components; they do not replace them.

- [x] Preserve project instructions, approved question, source manifests, raw data, analytical scripts, audit history, and Arianna’s extensionless personal-ratings file.
- [x] Keep personal ratings separate from expert/non-expert references. Record the personal procedure from Arianna’s confirmation, not from inference from rating contents.
- [x] Record model names/routes as chosen project design choices. They are not yet a statement that accounts, versions, runtime, region, quotas, or costs have passed technical checks.
- [ ] Confirm submission deadline/timezone, platform, required formats, length, whether analysis/reflection must be separate, and whether formal dataset approval is needed. No answers are inferred here.
- [ ] Before any hosted call, check the course’s data-use restrictions and keep personal/identifying data out of judge prompts.

## Current limitations and unfinished work

- The original human questionnaire/full human instructions are unavailable; numerical values in the human CSVs are observed from 1 to 5, but verbal-anchor equivalence is unconfirmed.
- Full raw non-expert reconciliation is incomplete because the exact pinned `raw_non_expert_data.csv` is absent.
- The user’s report of completed spot-checks is distinct from an independent Parquet rerun. Arianna confirmed source-CSV values against the existing Parquet summary output; Codex performed the direct Parquet calculation.
- AI scoring, final scoring sample selection, final human-reference tables, and final results have not been created.

## Historical checklist — prior text preserved verbatim

# Submission requirements

This file will record the university's required deliverables, formatting rules, deadlines, and submission checks.

## Authority

Use `references/Individual-AI-Project-Brief.pdf` as the official assignment brief and follow the professor's subsequent clarification to use Codex instead of OpenCode. The AI-generated `references/AI_Judges_Project_Guide.docx` is suggested workflow advice, not an additional source of course requirements. Flag any conflicts.

## Unresolved questions

- Models and providers: which AI judges and providers are permitted after the switch to Codex? No final model selection has been made.
- Dataset approval: is approval required for `mismayil/creative_story_generation_dataset`, and if so, has it been granted? Approval has not been confirmed.
- Final deadline: exact date, time, and timezone are unknown.
- Submission format: required file formats and whether analysis and reflection must be separate files are unknown.
- Length: any word or page limit is unknown.
- Submission platform: the required platform is unknown.

Record the source and date of any clarification when received. Do not infer answers from the guide's recommendations.

## Professor clarification — recorded on 24 November 2026

The professor's clarification from the email exchange provided by the user was documented in the project on 24 November 2026:

- The full 200 personal labels are not required for this project.
- The user should make about 10–15 random, blinded personal ratings before seeing any scores.
- Two distinct AI judges with at least three runs per story are approved.
- The human–human agreement and score-before-authorship-guess extensions are approved.
- Specific AI models and access methods remain unanswered.

This clarification resolves the earlier question about the official brief's 200-label requirement for this project.

Exact model choice and access route remain unresolved. Other unresolved submission questions above remain open unless separately answered.

Source: the professor's email exchange provided by the user. The clarification was documented in the project on 24 November 2026; the date of the professor's reply is not established here. A project evidence path for the professor's confirmation remains pending.


## Hand-in readiness - reviewed against the official brief on 30 November 2026

Source: `references/Individual-AI-Project-Brief.pdf`, pages 1 and 3-5, plus the professor clarification above. The analysis is incomplete, so the project is not ready for final hand-in. Session outputs are milestones and are not individually submitted or graded; only the final project is graded. The AI-generated guide is not an additional source of requirements.

### Required component 1: Analysis (50% of grading)

- [ ] Complete the approved question/design and appropriate analysis; interpret results correctly. Keep the 273-story pool distinct from the 479-row release.
- [ ] Resolve human-scale evidence, aggregation details and model/access questions before scoring; do not silently amend `plan.md`.
- [ ] Retain evidence for Arianna's reported 15 completed personal ratings and confirm blinding/timing, applying the recorded 10-15 clarification rather than 200 labels.
- [ ] Complete and document the workflow-versus-autonomous analysis comparison and choices made without asking, as described in the session milestones; not yet established complete.
- [ ] Recompute the headline number without the agent, rerun the same question in a fresh session or another permitted model, and explain differences; not yet complete.
- [ ] Save actual tables/figures with producing scripts, account for row changes, and interpret uncertainty/limitations without unsupported causal claims. No final results are drafted now.

### Required component 2: Record of actual agent errors and detection

Reflection is 30% and verification is 20% of the grading rubric.

- [x] Actual errors/corrections are recorded in `mistakes.md`, including CSV list parsing, stale interpreter invocation and the original discrepancy-summary omission.
- [ ] Complete the reflection: what went wrong, why, how it was detected and verified, and implications for relying on the agent. Do not invent errors.
- [x] Preserve an attributed verification trail in `verification/first_report_checks.csv` and the audit reports.
- [ ] Complete Arianna's pending Parquet comparison and human-origin check, recording evidence and confirmation accurately.
- [ ] Clearly separate human checks, assistant checks, reported prior work, proposed checks and unresolved discrepancies in the final account.

### Supporting files and packaging

- [x] Preserve raw data, pinned manifests/checksums, plan/research question, audit history and the extensionless personal-ratings file.
- [x] Document columns, current findings and evidence limits in `data/README.md`.
- [ ] Retain commands/scripts/environment details, seeds where relevant and exact models/versions, prompts and outputs for any future model calls. Protect credentials and identifying personal data.
- [ ] Confirm deadline/timezone, submission platform, formats, length, whether the two components need separate files, permitted models/access and dataset approval if required. These remain unresolved; no new approval is inferred.

Supporting files substantiate the two required components; they do not replace the analysis or reflection. No empty final-report placeholders have been created.


## Personal-rating evidence update - recorded 30 November 2026

- [x] Record Arianna's confirmation: Codex randomly selected the 15 stories; she saw the stories before seeing any ratings; her 15 personal ratings are complete in `data/derived/Personal_ratings_15`.

This supplies Arianna's account requested by the earlier personal-procedure checklist entry. It does not infer further timing or concealment details, supply a random seed, or establish repeatability of the original draw. The saved method is in `scripts/create_personal_rating_pack.py` (SystemRandom sampling without replacement); it was not rerun. Keep personal ratings separate from dataset expert/non-expert references. The dataset human questionnaire remains unavailable and equivalence of verbal anchors is unconfirmed. The existing professor clarification about 10-15 rather than 200 labels remains resolved and unchanged.
