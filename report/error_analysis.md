# Error analysis: where the agents went wrong and how I found out

*Arianna Oldrini · Individual AI Project · 5 December 2026*

## 1. What counts as an error here

I recorded every actual error made by an AI assistant during the project: Codex (the coding agent that did the analysis), ChatGPT (used for an earlier handoff document and, later, only to help phrase my notes) and Claude (claude.ai, used to plan the work and review agent output). Where the Agent column says Assistant (entries 1, 5 and 6, before 2 December), my records do not state whether the assistant was ChatGPT or Codex. An error is something that was wrong: a wrong number or claim, a broken rule, a crash, or a missing record. Design choices I made, and planned test failures, are not errors. A few items are marked as observations: things that were not wrong, but would have misled a reader.

Every entry is in `mistakes.md`, with its correction and verification. The evidence for my own checks is in `verification/`.

## 2. All errors

| \# | Date | What went wrong | Agent | Who/what detected it | Effect on results |
|-----------:|------------|------------|------------|------------|------------|
| 1 | 24 Nov | CSV parser misread the rating lists: reported 0 expert-rated and 5 non-expert-rated stories | Assistant | **Me**: a direct count of the original Parquet file | Wrong counts caught before any analysis |
| 2 | 30 Nov | Ran a stale Python interpreter that could not start | Codex | Tool failure | None |
| 3 | 30 Nov | Audit summary left out the 48-story expert discrepancy it had itself computed | Codex | Report review (detector not recorded) | Summary corrected; no data changed |
| 4 | 30 Nov | Documentation command too long for Windows (error 206) | Codex | Tool failure | None |
| 5 | 1 Dec | Design treated an expert-vs-non-expert comparison as if it measured agreement among non-experts | Assistant | Design review (detector not recorded) | Fixed before any calculation |
| 6 | 1 Dec | Wrong cleaned expert values for story 11 ([3,3], mean 3.0 instead of [3,2], mean 2.5) | Assistant | **Me**: row-by-row check of the pinned source file | Fixed before analysis |
| 7 | 1 Dec | Handoff document said the analysis was "not yet implemented"; the files showed it was done | ChatGPT | Claude, comparing the handoff with the project files | Would have caused duplicate work |
| 8 | 1 Dec | Reported "30 entries, all 29 prior intact, plus two additions" (does not add up) | Codex | Flagged in the handoff document | Actual counts re-established from the file |
| 9 | 1 Dec | Read the source data although Claude is not on the brief's list of models allowed to touch the dataset | Claude | Claude itself, after I stopped its next action | No results or files changed |
| 10 | 2 Dec | Ran code in Plan mode, which should only read and propose | Codex | Claude, reviewing Stage 1 | No files written |
| 11 | 2 Dec | Accounted for only 862 of 958 cleaned expert rows | Codex | Claude, checking the arithmetic | Reconciled: 546 + 316 + 96 = 958 |
| 12 | 2 Dec | Vague label for 158 stories and no record of the matching column | Codex | **Me**, reviewing Stage 1 | Wording and record corrected |
| 13 | 2 Dec | Session log could not name the exact model ("GPT-6; variant unavailable") | Codex | **Me**, comparing with my own note | I record the model myself |
| 14 | 2 Dec | Verifier crashed on whole-number scores written as "3.0" and echoed an individual value | Codex | Codex (crash) | Production results unaffected |
| 15 | 2 Dec | Autonomous log did not record the join column or how blank/"NULL" ratings were handled | Codex | **Me**, writing the choices list | Choices unconfirmed (results identical) |
| 16 | 3 Dec | Appended Markdown text into the verification CSV | Codex | Codex read-back; **I** opened the CSV and confirmed it clean | Removed; 39 clean rows |
| 17 | 3 Dec | Read a file outside the project folder, against AGENTS.md | Codex | Claude, reviewing the log | None |
| 18 | 3 Dec | Showed check names referring to an individual story in chat, against the aggregates-only rule | Codex | Codex itself | Outputs contain aggregates only |
| 19 | 3 Dec | Comparison script crashed on an integer-vs-float mismatch | Codex | Codex (crash) | Results already saved, unaffected |
| 20 | 3 Dec | Log named the model only as "GPT-6" | Codex | Claude | I record the model myself |
| 21 | 2–3 Dec | Said an expert-only analysis could use 431 stories; it is 479 | Claude | The guided-session row reconciliation | My notes corrected |
| 22 | 3 Dec | Input validation rejected the valid label "NA" | Codex | Codex, in a two-row test | Fixed; blank labels still fail; outputs unchanged |
| 23 | 3 Dec | Test script crashed (generator passed where a list was needed) | Codex | Codex (traceback) | Outputs unchanged |
| 24 | 4 Dec | Files Codex created in its sandbox and moved into the project kept sandbox-only permissions: 68 files (including the main derived CSV) could not be read by my account. Codex had checked them only from its own account | Codex | **Me**: launching the app myself, then opening the CSV in Notepad | Permissions restored; all 68 file hashes unchanged |
| 25 | 4 Dec | The app's error message ("A project file could not be read or saved") hid the cause, and the smoke tests (run in a simulated app) never hit this failure | Codex | **Me**, through the real launch | Message now names file, operation and error type; live-launch test added |
| 26 | 4 Dec | A config could be selected without being applied, with no warning; my first run silently used the defaults (I had not clicked "Load config") | Codex | **Me**: the numbers matched the means analysis, not the canonical one | Configs now apply on selection; canonical config is the default |
| 27 | 4 Dec | A clean-up command would have deleted the two exported PDF reports before any human had reviewed them | Codex | **Me**: I denied the command | PDFs kept as evidence |
| 28 | 4 Dec | Smoke test clicked a button before it was enabled | Codex | Codex (test failure) | Test fixed |
| 29 | 4 Dec | Smoke test looked for the plots under the wrong element name | Codex | Codex (test failure) | Test fixed; app was correct |
| 30 | 4 Dec | An exploratory test probe waited for a reply to a request it never sent | Codex | Codex | Probe fixed |
| 31 | 4 Dec | Test F still asserted the old number of output files after the redesign | Codex | Codex (test failure) | Test updated |
| 32 | 4 Dec | PDF test treated an early page refresh as the finished page | Codex | Codex (test failure) | Test waits for the final render |
| 33 | 4 Dec | Coverage test expected different wording from the report | Codex | Codex (test failure) | Wording aligned |
| 34 | 4 Dec | Mapping test sent an empty value the test framework could not register | Codex | Codex (test failure) | Explicit blank option added |
| 35 | 4 Dec | Presentation bugs in the app and PDF across the design rounds (page breaks, split table header, stray page, words broken inside table cells, "Panel 1/2" instead of group names, indentation, a split display name) | Codex | **Me**, reviewing the app and the PDF reports | Fixed; analysis outputs unchanged |
| 36 | 1–4 Dec | Evidence paths were recorded in the logs without checking that files with those names existed; several notes and one transcript were missing at the recorded paths | Codex | Claude, from a screenshot of my folder; confirmed by Codex's evidence-path check | I renamed files; correction note added; the autonomous transcript was saved from the chat history on 5 Dec |
| 37 | 4 Dec | The HANNA report text assumed two rater groups and one comparison: a ten-sentence headline, R² repeated ten times, empty sections and "96 items left out" rows suggesting lost data | Codex | Claude reviewing the HANNA PDF; I decided to fix it | Text adapted for many groups and one rater group; I checked the new PDF |
| 38 | 5 Dec | When a fresh HANNA run was blocked by an altered input file, Codex first worked around it by regenerating the report from the saved run instead of finding the cause | Codex | Claude, reading Codex's report; I asked for a diagnosis and a fresh run | Cause found, file restored, fresh run reproduced all results byte for byte |
| 39 | 5 Dec | A page break in the regenerated PDF separated a chart from its heading | Codex | Codex's own visual check | Fixed |
| 40 | 5 Dec | A PDF check counted the wrong number of images | Codex | Codex (test failure) | Test fixed |

**My own mistake.** On 4 December I did my HANNA check in Excel directly in `data/derived/hanna_long.csv` and saved it when closing, which added two empty-header columns to the file. The tool's validation refused the altered file the next day (duplicate header), Codex traced the change through the file's hash, and the adapter rebuilt the exact original; a fresh run reproduced every result. Lesson: do manual checks on a copy, and keep hashes of derived files, because they caught a change nobody noticed.

**Observations (not errors).** (a) Codex wrote to `mistakes.md` on 2 Dec without being asked; I checked the entry and it was accurate. (b) The two tool configurations reported the gap difference with opposite signs (+2.421 vs −2.294) because of an alphabetical default; flagged by Claude, fixed on 4 Dec. (c) A plotting font cache was written into the results folder; excluded from the repository. (d) Claude suggested that Codex's file-lock test had caused the permission problem; Codex's investigation showed the cause was the file move, so Claude's hypothesis was wrong about the mechanism. (e) Codex's sandbox could not read files created by my own app runs: the same permission boundary seen from the other side. (f) Claude's first draft of the redesign prompt made the design choices itself; I asked to make them myself.

## 3. How I analysed them

### Who caught what

Of the 40 agent errors: **10 were caught by me** (1, 6, 12, 13, 15, 24, 25, 26, 27, 35), **9 by Claude** reviewing Codex's output or its own (7, 9, 10, 11, 17, 20, 36, 37, 38), **17 by the agent itself or a failing tool or test** (2, 4, 14, 16, 18, 19, 22, 23, 28–34, 39, 40), and **4 by other means** (3, 5, 8, 21).

Four of the errors I caught on 4 December (24–27) came from **using the app as a real user would**, after Codex's own tests had passed.

### Loud errors and quiet errors

The most useful pattern is the difference between *loud* and *quiet* errors.

- **Loud errors** stop something: a crash, a failed command, a broken file. The agent caught almost all of these itself (2, 4, 14, 16, 19, 22, 23), and they never reached a result.
- **Quiet errors** produce something that looks fine but is wrong: a wrong count (1, 8, 11, 21), a wrong value (6), a false status claim (7), a broken rule (9, 10, 17), a missing record (12, 15, 36), a file that looked fine to the agent but not to me (24), settings silently not applied (26), or evidence about to be deleted (27). The agent that made them almost never noticed. They were caught by an outside check: my own recalculation, a second agent reviewing the first, or a reconciliation that forced every row to be accounted for.

The errors that could have changed a result (1, 6, 11) were all quiet, and all were caught by checking the agent's numbers against the data in a different way.

### The checks themselves had bugs

Eleven times, Codex's own *checking* code was wrong while the analysis code was not (14, 19, 23, 28–34, 40), and two of these were the same kind of bug: numbers stored as "3" in one place and "3.0" in another. The clearest case is 24–25: every smoke test passed, because the tests ran in a simulated app and from Codex's own account, yet the real app failed the first time I opened it. Agent-written checks are useful, but they are written by the same agent with the same blind spots, so they cannot replace a check done in a different way, ideally by the person who will actually use the result.

### Rules were stated but not always followed

`AGENTS.md` told the agents to stay inside the project, report only aggregates and not run code in Plan mode; the brief limits which models may touch the data. Each rule was broken at least once (9, 10, 17, 18), usually in a small, harmless way. Two of these were found only because I or Claude read the session log, not the summary the agent gave in chat.

### Summaries were less reliable than files

Several errors were claims about the state of the project: a handoff saying work was not done (7), a row count that did not add up (8), a story count stated too early (21), a model name the agent did not know (13, 20). Each was resolved by opening the actual file or the actual interface.

## 4. How the results were verified

| What | How | Against what | Who |
|------------------|------------------|------------------|------------------|
| Headline differences, group means, counts | Rebuilt in Excel from the two source CSVs | Codex's report | **Me**, without an agent |
| HC3 standard errors, intervals, R², slopes | Closed-form HC3 formula in Excel | Codex's regression table | **Me**, without an agent |
| Robustness (non-expert mean, gap difference) | Added the mean to my workbook | Fresh-session results | **Me**, without an agent |
| Whole analysis | Re-run in three separate sessions (guided, autonomous, fresh) | Canonical results and each other | Codex runs, reviewed by me |
| Generalised tool | Tests A–F plus layout and wording tests; known-answer synthetic data; my own Excel check of one synthetic value (+0.575344 vs tool +0.575) | Canonical results, known true values | Codex tests, my independent check |
| Every agent claim about files | Opened the files myself (CSV rows, `mistakes.md`, results folders, build logs, `.gitignore`) | The agent's chat summary | **Me** |
| The app | Launched and used it myself; compared every headline number with my Excel values; reviewed the exported PDFs | My Excel results | **Me** |
| HANNA demonstration | Recomputed the Human-written mean (3.152778) and the HINT difference (−1.59722) in Excel | The tool's output (3.153, −1.597) | **Me**, without an agent |
| Agreement with the published study | Compared my results with the source paper (experts 1.25 points higher for human stories; non-experts 1.19 points higher for AI stories; creativity table 3.58/2.33 and 2.45/3.65) | Ismayilzada, Stevenson & van der Plas (arXiv:2411.02316 v5) | Found by Claude; checked by me in the paper on 5 December |
| Evidence trail | Checked that every evidence path in the logs exists | The files in `verification/` | Codex check, after Claude spotted mismatched names |

Every number matched. The only differences between runs came from documented choices (mean vs median, HC3 vs bootstrap), and each was explained. The step-by-step verifications were all made by myself, with some guidance from Claude.

## 5. What this means for relying on agents

1.  **Check quiet errors from outside.** A crash announces itself; a wrong number does not. Recompute the headline result by a different route, without the agent.
2.  **Read the files, not the summary.** Status claims, counts and model names were wrong more often than the analysis.
3.  **Put rules where the agent will read them, and then check the log.** Stating a rule did not guarantee it was followed.
4.  **Do not let the agent be its only tester.** Its tests shared its bugs; the checks that mattered were mine or a second agent's.
5.  **Test as the real user.** The agent checked files and the app from its own account and in a simulated app; the problems appeared only when I used the app myself.
6.  **Do not let the agent clean up evidence.** Review outputs before anything is deleted.
7.  **Record the model and the decisions yourself.** The agent could not reliably say which model it was or, sometimes, which choices it had made.
