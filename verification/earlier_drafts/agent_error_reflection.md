# Actual agent errors and verification: reflection draft

This is an assistant-prepared draft based on existing project records. Arianna must review it and add her own account before submission. It is not presented as a completed personal reflection or proof that the required UI workflows occurred.

## CSV rating-list parsing

The existing mistakes log records an early parser that mishandled the exported list format and reported zero expert-rated stories and only five non-expert-rated stories. The corrected parser was checked against Arianna's reported direct Parquet aggregates. The historical screenshot is not assigned an invented local evidence path. The current analysis avoids parsing the derived export lists: it reads the checksum-pinned source rating records and applies the documented source cleaning.

Lesson: a program that runs without an exception can still misread a storage format. Check list lengths, record counts and coverage through a separate method before interpreting results.

## Raw completed records versus cleaned expert reference

Arianna's verified story-11 source check established that the test account and a missing-creativity record must be removed. The cleaned mean is 2.5; the raw completed-status mean is 2.666667. Existing project history records correction of the mistaken cleaned mean of 3.0. The correct raw arithmetic did not establish the cleaned reference. Source files were not changed.

The current script rechecks the cleaned example and the complete pool counts before regression. A separately implemented local assistant calculation matches it. This assistant verification is distinct from Arianna's earlier source check and her still-pending independent final headline calculation.

Lesson: distinguish an accurate calculation on the wrong record set from an accurate calculation on the intended reference.

## Between-group comparison versus within-group agreement

The earlier proposal did not adequately distinguish comparison of expert/non-expert summaries from agreement among non-expert raters. Source records identify actual raters, while repeating pseudo-rater slots combine different people across stories. The final secondary analysis compares actual within-story pairs and gives stories equal weight. No mistaken agreement statistic had been calculated before this design correction.

Lesson: identify the unit, actual rater assignments and denominator before choosing a familiar statistical label.

## Execution and reporting errors

The preserved mistakes log also records a stale relocated Python interpreter, a first discrepancy summary that omitted expert representation differences, and an oversized Windows command that failed before execution. Their recorded corrections and verification remain in mistakes.md. These operational errors should not be turned into invented analytical failures or claims that raw data were damaged.

## Verification performed in the current analysis

Codex ran the local analysis twice and used a separate CSV/statistics implementation and explicit HC3 covariance calculation. The evidence is in verification/human_ratings_verification.json and verification/human_ratings_execution.txt. Numeric report cells are traced to generated CSVs. Source and protected-file hashes are checked. These checks reduce implementation uncertainty but do not establish causal identification, population representativeness, identical verbal rating anchors, or independence of repeated authors/raters.

## Arianna's remaining reflection work

Arianna must identify which errors she personally noticed, what evidence she used, what surprised her, and what controls she would retain next time. The guided, autonomous and fresh-session workflows and her independent headline calculation need their own actual records. Do not mark them complete merely because the script was executed repeatedly in this chat.
