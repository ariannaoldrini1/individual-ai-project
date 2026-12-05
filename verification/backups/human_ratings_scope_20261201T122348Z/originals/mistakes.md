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
