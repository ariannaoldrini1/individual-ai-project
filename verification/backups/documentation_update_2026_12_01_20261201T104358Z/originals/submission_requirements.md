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
