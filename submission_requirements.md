# Active hand-in checklist: human-ratings analysis - 1 December 2026

Current question: “Do expert and non-expert creativity ratings differ between human-written and AI-written stories?”

This scope was chosen by Arianna, not approved by the professor. The prior synthetic-judge question and approvals remain historical. Submission target reported by Arianna: December 6; no exact cutoff time is supplied. This deadline belongs in project planning, not the scientific report.

## Required component 1 - Analysis

- [x] Record Arianna's authorization of the new scope, keeping earlier history and attribution.
- [x] Produce the local checksum-verified analysis, tables, plots and scientific report; verify two outcomes and story-level group differences.
- [x] Complete assistant reproducibility, independent-implementation and report-trace checks; these are not Arianna's independent check.
- [ ] Arianna participates in the supervised guided analysis and records reviews/interventions.
- [ ] Arianna starts a separate autonomous session with clean frozen inputs, without the guided analytical code/results/conclusions.
- [ ] Arianna starts a fresh-session rerun and records numerical comparison.
- [ ] Arianna independently recalculates both AI-minus-human headline differences and records method/source/result.
- [ ] Arianna reviews interpretation, limits, numerical accuracy and final packaging.

## Required component 2 - Actual agent errors and reflection

- [x] Preserve mistakes.md and historical detection/correction evidence.
- [x] Create an assistant-attributed reflection draft based only on documented errors; Arianna reviews and personalizes it.
- [ ] Explain actual errors, how detected, what verified the corrections and implications for reliance; do not invent failures or claim completed workflows.

## Supporting files

- [x] Include producing scripts, pinned source provenance, aggregate output tables, figures, report-number trace, execution commands and verification evidence.
- [x] Verify raw/source inputs, pre-existing scripts and the extensionless personal-ratings file remain unchanged.
- [ ] Confirm submission platform, file formats/length and exact cutoff from existing course information without inventing requirements.

Personal ratings remain separate; the 200-item requirement is not reopened. The missing human questionnaire and uncertain human verbal anchors remain limitations. The old model feasibility, AI-scoring, stability and authorship-guess tasks are not current implementation tasks under Arianna's chosen scope, and are not represented as fulfilled or professor-waived. No account or model calls are authorized.


---

# Historical project documentation - prior file preserved unchanged

The full prior file follows byte-for-byte. Its earlier active/current labels and professor-approved synthetic-judge question describe historical scope and are superseded for the student-chosen analysis above.

# Current readiness under the simpler descriptive plan - 1 December 2026

Arianna approved the documentation revision; this section supersedes conflicting checklist methods/model requirements below while preserving their history. The course's analysis and actual-agent-error/reflection components remain required; specific descriptive methods below are project choices. Do not reopen the resolved 15-rather-than-200 personal-rating requirement.

## Approved simpler methods and proposed hosted routes

The active methods are descriptive: signed difference and MAE for three-run judge means and the equal-weight panel against cleaned expert means; exact-match percentage and average absolute difference within each human group, summarizing non-expert pairs within story first; and three-run exact-match percentage plus mean/median score ranges for judge stability. Keep actual rater IDs, common complete-story denominators and separate missing-run coverage. Two available scores cannot substitute for three-run stability.

For each judge, compare scores by the subsequent guess separately within actual-human and actual-AI stories: average matching runs within each story/guess category, then average stories equally within each of the four origin/guess groups. Report distinct story counts; a story may appear in both guess groups. Empty groups have n=0 and "not estimable" means; any contrast requiring an empty group is also "not estimable". Report association only. The detailed common complete-pair rule and retry policy are in the current plan.

Proposed hosted judges are gemini-3.5-flash-lite and gemini-3.6-flash. Account availability, exact account model access, region/data-use conditions, quotas, free allowance and actual cost are unverified. Prior sign-in-origin access was blocked; no account inspection is repeated here. Arianna should inspect the exact models, RPM/TPM/daily limits, free/billing tier and applicable regional terms in her own signed-in AI Studio project. Do not share keys in chat. If paid access is required or quota appears insufficient, stop and report before suggesting replacements. Local GPT-OSS is no longer an active proposal or prerequisite.

Preserve the professor-approved question, 273 eligible target stories distinct from the 479 raw rows, two judges/three runs, both human-group agreement checks, stability and score-before-guess extension. Preserve Arianna's story-11 verification: cleaned [3, 2], mean 2.5; raw completed [3, 3, 2], mean 2.666667. Keep personal ratings separate, the 200-item question resolved and the missing human questionnaire/uncertain verbal anchors documented. Prior account/source/runtime observations are not new checks performed by this update.

## Remaining checklist

- [x] Record Arianna's simpler descriptive methods, unchanged question/pool, both human-group checks, stability and story-11 distinction.
- [x] Preserve completed first-report/personal-rating confirmations and original verification entries with accurate attribution.
- [ ] Resolve availability of both hosted models in Arianna's account, region/data-use conditions, quota sufficiency and actual cost without changing billing; stop if paid access is required or quota is insufficient.
- [ ] Validate implementation using synthetic examples: expert cleaning, actual rater pairs, equal weighting, stability/missingness, grouped means/story counts/empty groups, retry persistence and score-before-guess ordering.
- [ ] Complete supervised guided analysis, separate autonomous analysis with clean inputs, fresh-session rerun from frozen judge outputs and independent headline verification.
- [ ] Complete actual results, interpretation and reflection, retaining producing scripts and actual errors/detection evidence. No results or workflows are completed by this update.
- [ ] Resolve submission deadline/timezone, platform, formats, length, separation of components and whether dataset approval is required; do not infer new answers.

No keys, sign-in, billing changes, installations, downloads, sample selection, reference tables, story prompts or scoring are authorized by this update.


---

# Historical documentation - preserved unchanged, superseded where stated

The complete prior file follows byte-for-byte. Its earlier "current" headings describe earlier approvals; use the simpler plan above for current methods and model proposals.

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


# Latest quota evidence from Arianna - 1 December 2026

This update supersedes earlier statements that the two dashboard quota limits were entirely unverified. It does not resolve billing, actual cost, successful API access or readiness to score.

Arianna checked the signed-in AI Studio usage-limit dashboards: gemini-3.5-flash-lite shows 20 RPM, 200,000 TPM and 500 RPD; gemini-3.6-flash shows 5 RPM, 200,000 TPM and 20 RPD. Each needs 1,638 initial requests under the unchanged protocol, before retries. Codex checked the arithmetic: ceil(1638/500)=4 daily allocations and ceil(1638/20)=82 daily allocations, assuming full allowances are available and used. Retries, shared project usage, other constraints and processing time can extend the schedule. The daily reset is midnight Pacific, not midnight Rome; limits vary by model/project.

Performer: Arianna (signed-in dashboard check); Codex (records her report and checks arithmetic, without account/model requests). Screenshots were described in her chat update; no local screenshot path is established. Evidence: verification/gemini_quota_check_2026_12_01.txt.

Billing tier, whether these allowances are free for her account, and actual cost remain UNRESOLVED because the screenshots do not show them. Arianna needs to inspect the relevant project's billing/free-tier conditions and applicable charges; no billing change is authorized. The 82-day minimum has not been reconciled with a confirmed deadline. Do not clear the hosted setup for scoring. Retain the instruction to stop on paid-access requirements or insufficient quota/schedule before suggesting replacements. No replacement or story-pool reduction is proposed. No keys, account access, billing changes, downloads, model requests or scoring occurred in this update.


## Local implementation status - 1 December 2026

Codex completed src/01_analyze_human_ratings.py and scripts/verify_human_ratings.py locally using existing dependencies. Aggregate results and plots are in results/human_ratings; the generated scientific report is report/human_ratings_analysis.md. The revised question remains student-chosen, not professor-approved. No new model judgments were collected.

Two consecutive runs of the final script reproduced numerical CSVs and the scientific report. A separate local CSV/statistics calculation and explicit HC3 covariance calculation matched the producing script. Coefficients equal the differences in group means. Numeric result cells have table/row/column provenance in report_number_trace.csv. Evidence: verification/human_ratings_verification.json and verification/human_ratings_execution.txt. Performer: Codex assistant, not Arianna. These checks are not the required independent personal headline check or guided/autonomous/fresh-chat workflows.

Arianna must perform the three actual UI workflows using the prepared prompts and clean inputs, independently recalculate both headline differences and review the report/reflection. The draft reflection is assistant-prepared from preserved actual error history. Source/raw data, personal ratings and all pre-existing analytical scripts remain unchanged. No new verified error is invented merely because the scope changed.
