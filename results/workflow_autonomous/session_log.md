# Autonomous human-ratings analysis

Date 2026-12-02. Performer Codex.

## Input verification and scope

- Read the active project plan, project rules, clean-package README and rules, and local provenance documentation. The analytical reader used only the five curated CSVs. The original source CSVs were used solely for byte hashing. No story text was decoded and no personal ratings were opened.
- Before running the analysis, PowerShell `Get-FileHash` verified SHA-256 for all five curated CSVs and their pinned originals. Each original digest matched both manifests and the repository and commit matched the local provenance record. The analysis repeated these checks before parsing the curated data. [run_manifest.json](run_manifest.json) records the digests, pinned commit, package versions, producing script hash and output hashes. This was an offline check of local files and manifests.
- All four aggregate CSVs and the written conclusions were saved within this session before any comparison. The prohibited scripts, results and report were left unopened throughout. The session used the existing project environment and made no package installations or service calls.

## Implementation choices

- Used the existing Python environment and emitted plain CSV for machine comparison and Markdown for the written conclusions. Kept score and ID records in memory. Rater IDs served as within-story keys and only aggregate rater counts were saved.
- Used sample SD and linearly interpolated quartiles. The raw expert status field did not enter eligibility. Applied test-account exclusion before missing-creativity exclusion as specified, then mapped and restricted to the shared pool. The threshold for checking numerical agreement between methods was an absolute difference of 1e-12.
- Used statsmodels OLS with HC3 covariance and the standard-normal 97.5th percentile for both limits around each estimate. The separate verifier used the standard library and the binary-regressor identity that each origin mean's HC3 variance is its within-origin residual sum of squares divided by the square of its group size minus one. The coefficient variance is the sum of those two mean variances.
- [row_counts.csv](row_counts.csv) and [analysis_run.txt](analysis_run.txt) record counts and reasons for restrictions and mapping. No unexpected source or pool discrepancy occurred.

## Commands and outcomes

Commands ran from the project root.

1. Checked the local interpreter with `.\.venv-my-analysis\Scripts\python.exe -B --version` and created the output directory using `New-Item -ItemType Directory -Path results/workflow_autonomous`.
2. Used `Get-Content -Raw -LiteralPath` and `ConvertFrom-Json` to read both manifests, then `Get-FileHash -LiteralPath` for each of the five curated files and five original files. The repository, commit, file inventories, digests and provenance entries passed.
3. Ran `.\.venv-my-analysis\Scripts\python.exe -B -I -X utf8 results/workflow_autonomous/analyze.py` with console output captured via `Tee-Object -FilePath results/workflow_autonomous/analysis_run.txt`. Exit 0.
4. Ran `.\.venv-my-analysis\Scripts\python.exe -B -I -X utf8 results/workflow_autonomous/verify.py` with output captured via `Tee-Object -FilePath results/workflow_autonomous/verification_run.txt`. Exit 1 on the initial attempt. The verifier parsed numeric text with `int()` and failed on decimal-form whole-number values in the curated non-expert file. Python's exception echoed the offending value. This log omits that value, and the final verification log was regenerated after correction. The verifier now parses numeric text, validates membership in the expected whole-score range and emits an aggregate-safe failure message for invalid text. The production analysis already handled decimal notation and was unaffected.
5. Repeated the verification command from step 4. Exit 0. The independent computation verified 40 descriptive cells, 32 regression cells and 14 agreement cells.
6. Saved [conclusions.md](conclusions.md). Repeated the analysis command from step 3 with output captured in [analysis_rerun.txt](analysis_rerun.txt). Exit 0. The run manifest's SHA-256 matched before and after the rerun, including the recorded hashes of all four CSVs. Repeated the verifier from step 4, which checked the CSV hashes against that manifest and verified all 86 analytical cells again. Exit 0. See [verification_run.txt](verification_run.txt).

The verification was performed by Codex. Arianna's personal independent check and comparison with another workflow were outside this session. These saved results are ready for a separate comparison.
