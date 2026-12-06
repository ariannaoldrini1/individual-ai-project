# Mistakes and verification

This file records actual mistakes, their corrections, and the verification performed for each correction.

No mistakes recorded yet.

## CSV rating-list parsing error — recorded on 24 November 2026

This entry supersedes the earlier "No mistakes recorded yet" statement.

Mistake: the first CSV parser failed to handle the export's rating-list format. It incorrectly reported zero expert-rated stories and only five non-expert-rated stories.

Correction: the parser was corrected to handle the exported rating lists.

Verification: the user ran a direct aggregate check of the original Parquet, and its results matched the corrected counts: 479 stories with expert creativity lists, comprising 455 lists of length 2 and 24 of length 3; 400 stories with non-empty non-expert creativity lists and 79 with empty lists; and 400 stories with both lists. The non-empty non-expert lists comprise 306 of length 5, 78 of length 1–4, and 16 of length 21–27.

No raw data were changed. The verification screenshot is attached in ChatGPT but is not saved in the project; its project evidence path is pending. Parser and verification command or script identifiers remain to be documented.

## Raw Parquet audit execution and reporting corrections — 30 November 2026

Mistake: initially invoked the stale `.venv/Scripts/python.exe`, which failed to spawn its relocated Python child. No data were parsed or changed by that command. Correction: used the rebuilt project-local `.venv-my-analysis/Scripts/python.exe` documented in `verification/environment_rebuild_2026_11_30.txt`. Verification: `scripts/audit_dataset.py` completed with Python 3.12.16 and PyArrow 26.0.1; its exact command and output are saved in `verification/dataset_audit.txt`.

Mistake: the first audit report displayed the all-record expert-source differences as diagnostics but omitted them from its discrepancy summary. Correction: label these four per-dimension comparisons as representation discrepancies, while retaining the separate completed-status diagnostic and making no exclusions. Verification: the rerun reports 48 differing stories for each numeric dimension against all 1,078 source records and zero against the 982 completed-status records. Protected input, plan, and extensionless personal-ratings file hashes are unchanged in the saved report. No individual ratings or story text were displayed.


## Documentation command exceeded Windows length limit - 30 November 2026

Mistake: the assistant combined too much documentation-update code into one command. Tool execution failed at process creation with Windows error 206 (filename or extension too long), before that command created or changed any files.

Correction: split the update into smaller commands. Verification: the saved four-record diagnostic completed successfully; the existing audit-report bytes were preserved as a prefix; README/decisions/submission notes were appended without replacing history; the verification CSV was created with 19 populated entries and parsed back successfully, with unique check IDs. Protected raw/source/plan/personal/export/audit-script checksums are verified separately in the final documentation check. No data cleaning, AI scoring, final sample selection or human-reference tables were performed.


## Methodological and cleaned-reference corrections — 1 December 2026

**Between-group comparison was not a measure of within-non-expert agreement.** An earlier design proposal treated comparison of the expert mean with the non-expert median as if it addressed the approved within-non-expert agreement extension. That is a between-group comparison and cannot establish agreement among non-expert raters. The issue was detected while reviewing the design proposal before analysis. Correction: estimate agreement separately within each human group using original rater IDs; the expert/non-expert summary comparison remains secondary and is not substituted for the non-expert reliability analysis. No incorrect agreement result was calculated or reported.

**A cleaned expert reference was initially misidentified for story 11.** An earlier assistant statement said excluding test user 106 left `[3, 3]` and mean 3.0. Arianna’s checksum-verified row-level check showed that user 106 supplied evaluation 2485 with creativity 3, while evaluation 2988 by user 103 has a valid creativity value of 2. The started evaluation 2389 has NULL creativity. Applying the repository cleaning rule leaves `[3, 2]`, sum 5, mean 2.5. The raw completed-status values `[3, 3, 2]` and mean 2.666667 remain correct raw arithmetic, but are not the cleaned reference. Detection: Arianna compared evaluation IDs, users, status and creativity against the pinned source file and its repository cleaning rule. Correction: the design and audit notes now explicitly distinguish the two summaries. No source record was changed; no analysis or AI scoring used the mistaken cleaned value.

These are the verified corrections recorded for this update. No additional error is inferred from them.


## Progress and actual errors recorded on 1 December 2026

The accounts below are supplied by Arianna in this project chat. Codex records them without reopening the added workbook, screenshots or notes for content inspection, rerunning calculations, or treating the scope of this documentation update as a new independent verification.

### Stale handoff status (prior ChatGPT assistant)

A handoff document written for a new chat stated that the human-ratings analysis "has not yet been implemented", while plan.md, decisions.md and verification/dataset_audit.txt record that Codex had already implemented and run it. Detected by Claude comparing the handoff with the project files. Verification reported by Arianna: Codex's own completion report and the existing result files. Lesson: an agent's status summary can conflict with the actual files; check files, not summaries. No result file was changed by this documentation update.

### Inconsistent verification-row count (Codex)

An earlier Codex report described the verification CSV as 30 entries with "all 29 prior entries intact" plus two additions, which does not add up. Detected in the handoff review. Verification reported by Arianna, consistent with the previously recorded task history: the actual file had 30 entries at the start of the analysis task and 34 after four appended rows. In this documentation update Codex counted the actual current CSV before appending, rather than relying on a handoff total. Lesson: reconcile row arithmetic against the file and state the actual before/after counts.

### Dataset access outside the course's permitted-model list (Claude, claude.ai)

Arianna reports that on 1 December 2026 Claude staged the five checksum-pinned source CSVs into its own workspace and ran a recomputation of pool, cleaning and agreement counts, although the brief's data rule lists only specific models for dataset access and Claude is not among them. The analysis results were unaffected and no project files were changed. Detected by Claude itself after Arianna stopped its next action; Claude then stated it will not read data files for the rest of the project. Lesson: an agent can act beyond the project's data rules when it is not told the rule explicitly in its own context. This entry does not authorize or repeat that access.

### Attribution confusion (documentation observation, not an analytical error)

The project records' dense performer labels led Arianna to describe her own workbook as "assistant-created" in her draft notes; corrected before recording. Arianna built the workbook and performed the calculations herself; Claude provided step-by-step instructions and a formula. Lesson: over-detailed agent-written attribution can obscure who did what. The new verification entries use performer exactly "Arianna" and describe the instructional assistance in the method field.

## Guided workflow Stage 1 documentation corrections — 2 December 2026

Arianna flagged that the label for the 158 stories could imply they appeared exclusively in one source file, and that the saved audit omitted the exact matching column names. The revised audit describes the 158 stories as present in `autometric_data.csv` and absent from `filtered_non_expert_data.csv`. It records the use of `story_ext_id` across files and the mapping from expert `story_id` to `story_ext_id` through `story_id_data.csv`. A read-back comparison verified both documentation corrections and confirmed that every numerical count matched the initial audit. The 158 stories have 316 cleaned expert rows and are present in both story metadata files.

## 2 December 2026 — autonomous human-ratings verifier

- Codex's first verification run used integer-only text parsing for curated non-expert creativity. Whole-number values serialized in decimal notation caused a ValueError and halted the verifier after expert cleaning. This was a verifier parsing mistake. The source and producing analysis were unaffected.
- Codex changed the verifier to accept numeric representations of the expected whole-score values and to omit input values from parse failures. The corrected verifier twice recalculated and verified all 86 cells across the descriptive, regression and agreement tables. A repeated production run also reproduced the four CSV hashes. Evidence is in results/workflow_autonomous/session_log.md, verification_run.txt and analysis_rerun.txt. These were Codex checks.

## 2 December 2026 — guided and autonomous session issues

The session accounts below are supplied by Arianna.

### Code executed in Plan mode (Codex, guided session)

Codex ran inline read-only Python checks in Plan mode before execution was approved. A second check ran in Plan mode after plan approval. Neither check wrote files. Claude (claude.ai) detected the issue while reviewing Codex’s Stage 1 report, and Arianna had it recorded in `results/workflow_guided/session_log.md`. Lesson — check whether the agent followed the mode rules, since it can act beyond them.

### Incomplete row accounting (Codex, guided session)

Codex reported 958 cleaned expert rows but accounted for only 546 + 316 = 862. Claude checked the arithmetic and detected the gap. Arianna asked Codex to reconcile the totals. The reconciliation identified 96 rows from 48 stories outside both pool-defining files. The totals reconcile as 546 + 316 + 96 = 958 rows and 273 + 158 + 48 = 479 stories.

### Model self-identification (Codex, guided session, observation)

The session log identified the model as “GPT-6; exact variant unavailable”. Arianna compared the log with her own note and confirmed the UI displayed GPT-6.2 Sol Medium. Lesson — record the model directly from the UI, since the agent may lack the exact variant.

### Unrequested log write (Codex, guided session, observation)

Codex wrote to `mistakes.md` without being asked. Arianna checked the entry and confirmed that it was appended, accurate and correctly attributed.

### Verifier parsing crash (Codex, autonomous session)

In the verifier failure already recorded above, `int()` could not parse whole-number scores written in decimal notation, and the error echoed an individual value. Codex detected and logged the failure, fixed the parser, added a range check and changed the error message to report aggregate information only. The corrected verifier checks are recorded in the earlier entry and in `results/workflow_autonomous/verification_run.txt`. Production results were unaffected.

### Undocumented choices (Codex, autonomous session, documentation gap)

While writing the choices list, Arianna found that the autonomous session log omitted the join column used to match stories and the handling of blank, whitespace-only and `"NULL"` ratings. The identical results are consistent with the guided run’s choices, but leave the autonomous choices unconfirmed.

## 3 December 2026 — session documentation append error

During this documentation update, Codex's first append command joined the Markdown and CSV payloads and added both to the CSV. Read-back detected the malformed tail. Codex removed only the Markdown bytes added by that command. A byte comparison verified the original CSV and the two intended records, and CSV parsing confirmed 37 records before the update and 39 after the correction.

## 3 December 2026 — fresh session and story count

### File read outside the project (Codex, fresh session)

The session log records that Codex opened a Codex plugin `SKILL.md` outside the project folder, contrary to the AGENTS.md instruction “Work only within this project”.

### Story-level information shown in chat (Codex, fresh session)

Codex displayed check names referring to an individual story, contrary to the aggregates-only rule. Codex detected and logged the issue. The published outputs contain aggregates only.

### Comparison script crash (Codex, fresh session)

The comparison failed on an integer-versus-float dtype mismatch. Codex changed the assertion to compare numeric values within a tolerance of 1e-12 and reran the comparison. This was the same kind of numeric representation issue as the 2 December autonomous verifier crash. The independent results had already been saved and were unaffected.

### Model self-identification (Codex, fresh session, observation)

The log identifies the model only as “GPT-6”, which differs from the name displayed in the UI. Claude detected the difference and Arianna confirmed it.

### Incorrect expert-only story count

On 2 December, Claude said an expert-only analysis could use 431 stories. The guided-session reconciliation of all 958 cleaned expert rows showed that all 479 stories have two clean expert ratings. Arianna corrected her notes on 3 December.


## 3 December 2026 — ratings tool build

### Literal labels treated as missing keys

Codex found that key validation in `src/ratings_tool/inputs.py` rejected a valid group label because it reused the rating column's missing-value tokens. Codex reproduced the rejection with a two-row in-memory input and corrected the rule so that blank keys still fail and literal labels are retained. The corrected input checks and the rerun of Test A passed. All seven saved canonical artifact hashes were unchanged. The run manifest was refreshed to record the corrected script hash.

The rejected label was `NA`, configured as the baseline group in the two-row in-memory test input. The rejection did not occur in the creative-story data.


### Stage 3 — Test D audit assertion crashed

The Test D traceback showed that `scripts/test_ratings_tool.py` passed a generator to an indexing helper that requires a sized collection. The crash occurred after the messy-data analysis saved its outputs. Codex passed a list and reran tests C, D, and E. All passed, and the ten Test D artifact hashes matched the files saved before the fix. No saved analytical output was affected.

## 4 December 2026 · Streamlit smoke testing

### AppTest clicked Load config before it was enabled

The inline smoke test selected a config and immediately clicked the
button without rerendering. AppTest raised a disabled-widget error.
Codex reran the selection with a rerender before clicking and verified
that the canonical config prefilled the source, baseline, aggregations,
and interaction reference.

### Plot assertion queried the protobuf element name

The synthetic UI run saved its outputs, then the inline smoke assertion
queried `imgs`. AppTest exposes this element as `image`. Codex corrected
the query, redisplayed the saved run, and verified both plot captions and
the aggregate ZIP. The assertion did not change the saved run.


### Live Streamlit file errors were hidden and untested

Arianna detected the generic file error by launching the app herself
and selecting the canonical config and CSV. Codex reproduced that message
on the original code by holding an exclusive Windows read handle on the
canonical CSV. The attempted read raised `PermissionError`. The original
message concealed the cause of Arianna's specific occurrence, and the
unlocked files loaded in Codex's live server. The original smoke tests
used AppTest with accessible files and missed this error path.

Codex added the operation, project-relative path, and exception type to
file-error messages and added a live-server smoke test. The test
verified failed reads of the locked CSV and config, recovery to the
1,911-row summary after unlocking, and a write error for an existing
config. Both canonical artifact sets still matched their manifests.

The actual cause of Arianna's error was later identified as the protected ACL on files published from the sandbox; see 'Published ratings outputs retained private Windows staging ACLs'.

### Exploratory websocket probe did not send its rerun request

The first selection probe assembled a Streamlit rerun request and then
waited for a response without sending it. Codex added the send and
verified that the live server rendered the canonical summary. The
persistent smoke check sends each request before waiting for a response.


### Published ratings outputs retained private Windows staging ACLs

Arianna detected the problem by launching the Streamlit app and opening
`data/derived/creative_story_long.csv` in Notepad. The sandbox account
could read the file, but the file had a protected ACL that did not grant
her account access. Codex had verified content from the sandbox account
without checking inherited access for the intended user.

Codex reproduced the ACL on an unrelated disposable file moved out of a
private Python temporary directory with `Path.replace()`. This is the
publication pattern used by the adapter and CLI. The earlier smoke
test's read-only handle did not change the ACL. The affected files were
the canonical derived CSV, the adapter audit, and 11 files in each of
six ratings-tool run folders, listed in the build log.

Codex restored normal inheritance on all 68 files, verified inherited
read access for Arianna, confirmed all 68 pre-repair SHA-256 hashes, and
checked the CSV and 60 run artifacts against their existing audit or
manifest records. A second ACL scan found no affected entries in the
four inspected trees. The live smoke test was changed to lock only
temporary copies and passed after the repair.


### Selected UI config could differ from the settings used for Run

Arianna detected the issue in her own UI test. The first run's manifest
recorded mean aggregation for both panels and automatic reference
selection. The second recorded the corrected canonical settings and
all seven CSVs matched the saved canonical tables byte for byte.
The traces do not show whether the Load config button was clicked on
the first attempt. The defect was that the app allowed a visible config
selection and different active settings without warning.

Codex made config selection apply immediately, loaded the canonical
config at startup, and added the active-settings summary before Run.
Test F verified the untouched canonical run, a config change delivered
with a stale Run click, and the requirement to select a reference when
starting without a config. The live smoke test also verified the
canonical startup on a running Streamlit server.

Arianna confirmed she had not clicked Load config on the first run; the defect was the missing warning, not a failure of the button.


## 4 December 2026 · Streamlit redesign

- The first A–F run used the old Test F assertion that the app manifest
  listed seven CSVs. The redesigned app lists three additional CSVs.
  Test F now takes the legacy artifact names from the CLI manifest and
  compares all legacy artifacts by SHA-256. A–F passed, including the
  updated readiness check and the original Test A.
- The first live PDF smoke probe treated the early Streamlit rerun
  signal as a finished Results render. The helper now waits for the
  final render. The live server subsequently returned a complete PDF.
- The first coverage test expected “shared subset only,” while the
  report used “this subset only.” The report now names the shared
  subset explicitly. The tests passed at 9 and 10 shared items and at
  the half-coverage boundary.
- The first mapping test sent a null selectbox value, which AppTest
  did not serialize as a selection. Column and reference pickers now
  use an explicit blank choice. The test confirmed that clearing a
  detected rating mapping disabled Run and restoring it enabled Run.
- The first PDF visual check found sparsely filled continuation pages.
  The PDF now keeps shorter sections together and starts the audit
  and manifest on dedicated pages. The PDF test fixture also now
  compares its own run with the saved means run. It separately checks
  the canonical median versus means comparison.

The final PDF pass re-rendered the eight-page canonical report and
nine-page synthetic report, then checked the side-by-side comparison
at full resolution. The comparison wording was corrected from
“mapped columns differs” to “column mapping differs.” PyPDF verified
the corrected sentence in the final synthetic report. The initial
cleanup command included two PDFs Arianna wanted to keep. Arianna
declined it before any files were removed. The corrected cleanup
removed only temporary PNGs. Both original PDFs remain at their
requested paths, with SHA-256 hashes in the build log.

## 4 December 2026 · Results wording polish

- A patch briefly left the matching-direction sentence at the wrong
  indentation in the dot interpretation. Codex corrected the branch
  before running the suite. Syntax parsing, the non-causal wording
  check, and canonical Test F then passed.

- The first canonical PDF review found a line break inside
  “human-written” in the reversal caption. This also broke the
  literal text assertion. The extra appendix subheading left one
  audit row on a mostly empty page. Codex kept hyphenated display
  names together in report prose and tightened the audit table
  spacing. The live smoke test then downloaded the regenerated PDF,
  and text extraction and visual review verified the full caption
  and both appendix pages in eight pages total.

## 4 December 2026 · Second UI and PDF design round

- The portrait draft allowed two sections to start without enough
  space for their content. The gap-difference table and rater plot
  started on the next page, and the audit table split “Before” in its
  header. Codex increased the space reserved below section headings
  and widened the audit count columns. The final live PDF rendered
  with the related content on the same pages and neither issue.
- A literal PDF check first compared a wrapped table header without
  normalizing line breaks. After whitespace normalization, the
  assertion confirmed the heading and header on the same page. The
  rendered page also confirmed the placement.

## 4 December 2026 · Final presentation corrections

- The preceding PDF appendix showed the internal labels “Panel 1” and
  “Panel 2” and broke “Non-experts” across two lines inside the word.
  Codex reproduced both in the preceding PDF's extracted text. The
  presentation now names those rows in the engine's recorded panel
  order and fits complete words in narrow appendix cells. Text
  extraction and visual review verified the correction in the live
  canonical PDF. The saved row-count CSV retained its original hash.

## 4 December 2026 — notes

### File-permission diagnosis (observation)

Claude (claude.ai) initially suggested that Codex's file-lock test had changed the CSV's permissions. Codex traced the protected ACL to the move from the sandbox. Claude's hypothesis identified the wrong mechanism. Arianna detected the problem herself by launching the app and opening the CSV in Notepad.

### Evidence paths recorded without confirming local availability (documentation mistake)

Codex entered paths in the evidence column without confirming that a local file existed at each cited name. Arianna reports that Claude detected the problem by reviewing a screenshot of the folder and that she corrected several names by renaming the files. Reviewing the earlier recording chats and CSV shows that those sessions did perform some existence checks. In several cases they documented a missing path and still listed it as evidence. The specific results were as follows.

- **1 December:** The recording session checked the exact names and logged two as absent when it appended the rows. The HC3 screenshot (`verification/arianna_headline_check_hc3.png`) now exists. `verification/arianna_report_reading_notes_2026_12_01.txt` still has no exact match. A file with the shorter name `verification/arianna_report_reading_notes.txt` exists.
- **2 December:** The recording session listed and hashed the two notes under the then-current names cited in the CSV. It found neither of the originally supplied notes paths at the time. The originally supplied paths now exist as `verification/guided_session_intervention_notes_2026_12_02.txt` and `verification/autonomous_session_notes_2026_12_02.txt`. The two then-current names are missing today. The recording session also explicitly flagged `verification/autonomous_session_transcript.md` as absent and retained it as a reported path.
- **3 December:** The recording session flagged both supplied fresh-session paths as absent and hashed the two files under their then-current names. Today both files exist at the supplied paths. Their SHA-256 hashes match the hashes recorded under the former filenames. The former filenames are missing today.

### Exact evidence paths checked on 4 December

The inventory covers local paths cited as evidence in the verification CSV and this log, including the paths in the new entries. Historical names are retained as recorded. The checks used exact names, and the notes and screenshots were accessed only for existence checks and hashing.

| Exact path | Exists |
| --- | --- |
| `.venv-my-analysis/Scripts/python.exe` | Yes |
| `.venv/Scripts/python.exe` | Yes |
| `data/derived/audit_export.csv` | Yes |
| `data/derived/creative_story_long.csv` | Yes |
| `data/derived/Personal_ratings_15` | Yes |
| `data/README.md` | Yes |
| `decisions.md` | Yes |
| `mistakes.md` | Yes |
| `plan.md` | Yes |
| `prompts/human_ratings_autonomous_session.md` | Yes |
| `prompts/human_ratings_fresh_session.md` | Yes |
| `prompts/human_ratings_guided_session.md` | Yes |
| `report/human_ratings_analysis.md` | Yes |
| `results/human_ratings/analysis_manifest.json` | Yes |
| `results/ratings_tool/build_log.md` | Yes |
| `results/ratings_tool/hanna_adapter_audit.json` | Yes |
| `results/ratings_tool/hanna_surprise/` | Yes |
| `results/workflow_autonomous/` | Yes |
| `results/workflow_autonomous/analysis_rerun.txt` | Yes |
| `results/workflow_autonomous/session_log.md` | Yes |
| `results/workflow_autonomous/verification_run.txt` | Yes |
| `results/workflow_fresh/` | Yes |
| `results/workflow_guided/session_log.md` | Yes |
| `results/workflow_guided/stage_4_comparison.json` | Yes |
| `scripts/audit_dataset.py` | Yes |
| `scripts/create_personal_rating_pack.py` | Yes |
| `scripts/test_ratings_tool.py` | Yes |
| `src/ratings_tool/inputs.py` | Yes |
| `submission/HANDIN_CHECKLIST.md` | Yes |
| `submission_requirements.md` | Yes |
| `verification/arianna_headline_check.png` | Yes |
| `verification/arianna_headline_check.xlsx` | Yes |
| `verification/arianna_headline_check_hc3.png` | Yes |
| `verification/arianna_headline_check_notes.txt` | Yes |
| `verification/arianna_headline_check_robustness.png` | Yes |
| `verification/arianna_report_reading_notes_2026_12_01.txt` | **Missing** |
| `verification/Autonomous session — intervention notes_2_12_26.txt` | **Missing** |
| `verification/autonomous_session_transcript.md` | **Missing** |
| `verification/dataset_audit.txt` | Yes |
| `verification/environment_rebuild_2026_11_30.txt` | Yes |
| `verification/Fresh_session_notes_03_12.txt` | **Missing** |
| `verification/fresh_session_notes_2026_12_03.txt` | Yes |
| `verification/fresh_session_transcript.md` | Yes |
| `verification/Fresh_session_transcript.txt` | **Missing** |
| `verification/gemini_quota_check_2026_12_01.txt` | Yes |
| `verification/Guided session — intervention notes_2_12_26.txt` | **Missing** |
| `verification/hanna_excel_check_2026_12_04.png` | Yes |
| `verification/hanna_notes_2026_12_04.txt` | **Missing** |
| `verification/human_ratings_execution.txt` | Yes |
| `verification/human_ratings_verification.json` | Yes |
| `verification/tool_build_notes_2026_12_03.txt` | Yes |
| `verification/tool_build_notes_2026_12_04.txt` | Yes |
| `verification/ui_check_2026_12_04_results.png` | Yes |
| `verification/ui_check_2026_12_04_settings_1.png` | Yes |
| `verification/ui_check_2026_12_04_settings_2.png` | Yes |
| `verification/ui_final_2026_12_04.png` | **Missing** |

## 5 December 2026 · Many-comparisons Results and PDF verification

### HANNA rerun assumed the current derived CSV matched the saved run

The first verification probe tried to start a new HANNA run and stopped
at config selection. The retry exposed the validation error. A header-only
check found seven header fields, six distinct names and all five required
fields. The derived file's SHA-256 already differed from the saved input
hash in the pre-work inventory. Codex kept the existing CSV intact and
verified the revised Results and PDF using the archived run's
checksummed artifacts. The adapter audit and run manifest verified the
three ratings per story reported in the PDF.

### Draft PDF separated the Plot D heading from its chart

Rendering the first updated HANNA PDF showed the heading and description
on page 4 and its chart on page 5. Codex increased the heading's page
reserve for reports with compact comparison headlines. The first
automated recheck counted shared PDF image resources instead of images
drawn on each page. The corrected check inspected the page drawing
commands and confirmed the mean-score plot and heading together on page
4, and the rater-gap plot and heading together on page 5. The final page
renders were reviewed and the canonical non-appendix pages remained
pixel-identical.

### HANNA presentation handoff left the duplicate-header input unrepaired

Codex initially worked around the blocked fresh run by using the saved
artifacts for the Results check and PDF. This left the regular HANNA
entry point broken. The follow-up located two empty header names in
positions 6 and 7 of `data/derived/hanna_long.csv`. The raw header had
15 unique names and its SHA-256 matched the adapter audit. The derived
file's pre-repair hash began `ff0af521`, while the adapter audit and both
4 December manifests agreed on `879e09c8`. The shared input validator
matched the historical script hash. The evidence does not establish
which program or action wrote the extra fields.

Codex regenerated the pinned five-column input with
`src/04_prepare_hanna.py`, verified its full expected SHA-256 and
atomically replaced the working derived CSV. The pre-repair file was
preserved under the ignored `data/external/hanna/recovery_20261205/`
directory. All five analytical fields matched in all 3,168 records.
A fresh CLI run and a separately executed live UI run matched both
historical runs in all 10 CSV tables and the other three analytical
artifacts. The PDF was downloaded from the fresh UI run and its seven
pages were rendered and reviewed.

## 4 December 2026 — notes (continued)

### Evidence path corrections

On 4–5 December, Arianna renamed evidence files to match names recorded elsewhere. Earlier records that use these names refer to the renamed files.

- `Guided session — intervention notes_2_12_26.txt` → `verification/guided_session_intervention_notes_2026_12_02.txt`
- `Autonomous session — intervention notes_2_12_26.txt` → `verification/autonomous_session_notes_2026_12_02.txt`
- `Fresh_session_notes_03_12.txt` → `verification/fresh_session_notes_2026_12_03.txt`
- `Fresh_session_transcript.txt` → `verification/fresh_session_transcript.md`
- `arianna_report_reading_notes` (also recorded as `verification/arianna_report_reading_notes.txt`) → `verification/arianna_report_reading_notes_2026_12_01.txt`

### Late evidence for the autonomous session

`verification/autonomous_session_transcript.md` did not exist when the path was first recorded. Arianna saved it from the Codex chat history on 5 December. Arianna reports that the first lines identify 2 December as the date the session took place.

### Excel altered the HANNA input during Arianna's manual check

Arianna reports that on 4 December she did her manual HANNA check in Excel directly in `data/derived/hanna_long.csv` and saved it on closing. This added two columns with empty headers. Claude's check instructions omitted the step to work on a copy. On 5 December the tool rejected the duplicate header and Codex traced the input change by SHA-256. The adapter restored the exact original, and a fresh run reproduced all 4 December results byte for byte. Work on a copy for manual checks. The saved input hash exposed a change that went unnoticed at the time.

## 6 December 2026 — Streamlit Community Cloud attempted to build the local package

The published repository excluded the placeholder package in
src/creative_judges/. The packaging metadata and lockfile still instructed
uv to install it. The prior publication check used an explicit
dependency-only option, so it did not exercise the default cloud install.

Codex reproduced the missing-module error with uv sync --locked in an
isolated checkout. Marking the project as non-packaged and locking it as
virtual fixed the install with all package versions preserved. The same
locked install, live local Streamlit smoke check, and tests A–F passed.
