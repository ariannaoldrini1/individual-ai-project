# Ratings tool build log

Model used: GPT - 6.2 Sol medium

This session identifies the model as **OpenAI Codex (GPT-6 family)**.
The exact model variant displayed in the desktop app was unavailable to
the assistant. All commands used the project's `.venv-my-analysis`. The
analysis ran locally with installed packages and made no model calls.

## Decisions and ownership

| Decision | Owner |
| --- | --- |
| Research question, pinned creative-story sources, 273-story pool, source exclusions, actual origins, canonical expert means and non-expert medians, and human baseline | Arianna and the approved project plan |
| Config-driven CLI, scope of new files and outputs, no installation or external data access, and review after each stage | Arianna |
| Restrict the interaction to shared items, keep all valid items in the panel analyses, report exclusions by group, and skip contrasts with insufficient matched coverage | Arianna |
| Record actual mistakes in both logs and preserve earlier `mistakes.md` entries | Arianna |
| Use a fixed seed and base Test C's pass condition on the three-SE check. Report 95% coverage and retain the original design even if an interval misses | Arianna decided both amendments after Claude flagged the risks |
| Use seed `20261203`, the specified population means, continuous bounded variation, and the draw order documented below | Codex proposed the design and Arianna approved it |
| Default to the alphabetically first panel as the interaction reference, estimate each comparison on its matched items, and use a finite-sample cluster covariance correction with normal intervals. Set non-expert as the creative-story means reference to match the fresh-session contrast direction | Codex implementation choices in the approved plan |
| Treat an unmapped rater group as one panel. If rater IDs are absent, skip agreement. For a singleton item group, keep point estimates and mark its affected HC3 intervals unavailable. Record configured rater exclusions by count and exact config hash | Codex implementation choices in the approved plan |

## 3 December 2026 — Stage 1 adapter and canonical verification

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/02_prepare_creative_story.py
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/03_run_ratings_tool.py --config configs/creative_story_canonical.json
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py A
```

The adapter checked five source hashes before parsing, then saved 1,911
ratings for 273 stories. Expert pool selection and cleaning took
1,078 rows to 615, then to 591 after the test-account exclusion, then to
546 after removing missing creativity. Non-expert pool selection kept
all 1,365 rows. Test A opened the historical results after the new
artifacts were saved. All canonical descriptives, regressions, and
agreement metrics matched the historical tables to absolute tolerance
`1e-9`.

### Stage 1 mistake and verification

**Literal labels were treated as missing keys.** Codex found that
`load_ratings` in `src/ratings_tool/inputs.py` applied the rating column's
missing-value tokens to every required key. An in-memory two-row CSV with
`NA` as a configured baseline triggered a missing-label error before model
fitting. Key validation now checks for an empty string after trimming
whitespace. Rating validation still recognizes missing-value tokens.

Codex reran the two-row check and verified that both rows were retained. A
second check confirmed that a blank label still fails with an aggregate
count. Test A passed again after regenerating the canonical run. All seven
canonical artifact hashes were identical before and after the fix. The
run manifest was refreshed to record the corrected script hash. Neither
the in-memory check nor the fix changed any saved analytical result.

## 3 December 2026 — Stage 2 means and shared-item interaction

**Decision by Arianna.** Compare panel gaps on the same items so that
differences in item composition cannot contribute to the gap comparison.
The per-panel analyses still use all valid items. The interaction fits
each reference-panel comparison on its matched items. A contrast requires
at least two matched items in both the group and the baseline.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/03_run_ratings_tool.py --config configs/creative_story_means.json
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py B
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py A
```

Test B passed. The non-expert AI-minus-human gap was +1.063604. The stacked
model used 273 shared stories (141 AI and 132 human) and 546 item-summary
rows. Zero stories in either origin group were rated by just one panel.

| Expert minus non-expert gap | Point estimate | 95% CI |
| --- | ---: | --- |
| Item-clustered OLS | −2.293778 | [−2.498556, −2.089000] |
| Fresh-session story bootstrap | −2.293778 | [−2.500, −2.086] |

The bootstrap benchmark is recorded in `results/workflow_fresh/estimates.csv`.
Test A passed against the saved Stage 1 artifacts. A separate in-memory
check verified that partial coverage excludes unmatched items, a sparse
comparison group skips its contrast, and a sparse baseline skips every
contrast in that panel comparison.

## 3 December 2026 — Stage 3 design recorded before generation

Test C uses fixed seed `20261203` and NumPy's PCG64 generator. There are
100 items per group and three ratings per item in each of two panels.
The item groups are visited in order `base`, `target_a`, `target_b`,
then items in numeric order within each group. For each item, first draw
a shared item term from uniform [−0.20, +0.20]. Visit panels in order
`reference`, `focal`, drawing one item-by-panel term from uniform
[−0.10, +0.10] for each. Draw an independent rating term from uniform
[−0.10, +0.10] for each of the three raters in numeric order. A rating
is the panel-by-group population mean plus those three terms. The draws
are independent except where the item and item-by-panel terms are shared
as specified. The continuous ratings stay between 2.0 and 4.6 by design
and are written without rounding or clipping on the 1–5 scale.

| Panel or contrast | Base mean | Target A mean | Target B mean | Target A gap | Target B gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference | 3.00 | 3.60 | 2.50 | +0.60 | −0.50 |
| Focal | 3.20 | 4.20 | 2.40 | +1.00 | −0.80 |
| Focal gap minus reference gap | | | | +0.40 | −0.30 |

Both panels use item means. Test C reports coverage for all four gaps
and both interactions, using the tool's 95% intervals. The pass criterion
is that every estimate is within three standard errors of its true value.
Any 95% interval miss is reported without changing the seed, design, or test.

Test D uses remapped columns, integer scores, and three panels with
partially overlapping items. It includes blank, `NULL`, and `NaN` scores
and a singleton item group in one panel. Test E uses separate score-range,
duplicate-pair, and missing-baseline fixtures.

### Stage 3 verification

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/make_synthetic_data.py
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py C
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py D
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py E
```

- C retained 1,800 ratings and 300 matched items. All six true values
  were covered by their 95% intervals, and all six distance checks passed.
  The largest distance was 1.392 SE. The full comparison is saved in
  `stage_3_verification/known_answer_comparison.csv`.
- D retained 43 of 46 ratings after removing three missing scores. The
  resulting panel item counts were 8, 7, and 8. The singleton HC3 interval
  was unavailable, and both rare-group interactions were skipped because
  each comparison had only one matched item for that group.
- E exited with status 1 for each separate failure, with aggregate-only
  diagnostics and no run folder for any failed case. The results are
  saved in `stage_3_verification/broken_validation.csv`.

**Test D audit check received a generator instead of a list.**
The first Test D run saved all analysis files, then its audit assertion
raised a `TypeError`. The test passed a generator to `index` in
`scripts/test_ratings_tool.py`, whose duplicate-key guard calls `len`
on the records. The test traceback revealed the mistake. Codex changed
the call to pass a list and reran C, D, and E. All passed, and the ten
Test D analysis artifact hashes were identical before and after the
fix. No saved analytical result was affected.

## 3 December 2026 — Stage 4 handoff verification

The final verification reran the canonical CLI command above and tests
A through E with the saved inputs. All five tests passed. The canonical
report now includes the shared-item interaction and coverage tables.
The SHA-256 hashes of its three core analysis tables and both plots
match the Stage 1 versions. In the canonical config, the default
interaction reference is expert. The means config explicitly uses
non-expert as its reference.

A local SHA-256 check matched 40 artifacts across the four completed
run manifests. It also checked the current CLI and package source,
input CSVs and configs, and the adapter's five pinned CSVs, source
manifest, and derived output against their recorded hashes. The
file-scope check compared the deliverable paths with the approved
paths and found no unexpected files in the new code, config, or result
folders. Matplotlib's font cache is under `results/ratings_tool/`.
The only edit to an existing project file was the authorized append to
`mistakes.md`. This workspace has no Git metadata, so scope verification
used file inventories and recorded writes.

Run `src/03_run_ratings_tool.py --config <config>` with
`.venv-my-analysis/Scripts/python.exe` from the project root. The
configs in `configs/` show the canonical analysis, the means analysis,
and custom column mapping. Each completed run writes its own report,
tables, two figures, row-count audit, and manifest to the configured
folder under `results/ratings_tool/`.

## 4 December 2026

### Stage 1 · Streamlit dependency and local configuration

Arianna approved the Streamlit installation in `.venv-my-analysis`, the
localhost binding, the telemetry setting, and separate review of the
lockfile before installing. Codex used the existing uv dependency records
and verified the environment and effective Streamlit configuration.
Model recorded for this work: OpenAI Codex (GPT-6 family).

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$PWD\.venv-my-analysis"
$env:UV_CACHE_DIR = "$PWD\.uv-cache-my-analysis"
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.uv-python-my-analysis"
uv add streamlit --no-sync --no-python-downloads --python .\.venv-my-analysis\Scripts\python.exe
uv sync --locked --inexact --no-install-project --no-python-downloads --python .\.venv-my-analysis\Scripts\python.exe
```

The first in-sandbox attempt at each uv command encountered a network
socket restriction. Both commands succeeded with approved network access.
The lockfile comparison found 25 additions and confirmed that all 22
existing package versions were unchanged. Arianna approved that diff
before the sync. The sync installed the 25 additions:

- `streamlit==1.68.0`
- `altair==6.3.0`, `anyio==4.16.0`, `attrs==26.1.0`, `certifi==2026.11.20`,
  `charset-normalizer==3.5.3`, `click==8.5.1`, `h11==0.16.0`, `idna==3.21`
- `itsdangerous==2.2.0`, `jinja2==3.1.6`, `jsonschema==4.26.0`,
  `jsonschema-specifications==2025.9.1`, `markupsafe==3.0.4`, `protobuf==7.36.2`,
  `pydeck==0.9.3`, `python-multipart==0.0.34`
- `referencing==0.37.0`, `requests==2.34.2`, `rpds-py==2026.9.1`,
  `starlette==1.10.0`, `urllib3==2.8.0`, `uvicorn==0.55.0`,
  `watchdog==7.1.1`, `websockets==17.4`

Using `.venv-my-analysis/Scripts/python.exe -B -X utf8`, Codex verified
that Streamlit 1.68.0 imported from that environment, the bundled
`streamlit.testing.v1.AppTest` imported, and all 22 previously installed
package versions matched the baseline. Streamlit read
`browser.gatherUsageStats = false` and `server.address = "localhost"`
from `.streamlit/config.toml`. No ratings analysis ran during this stage.

At repository creation, ensure `.gitignore` includes
`.uv-cache-my-analysis/`, `.uv-python-my-analysis/`,
`data/derived/ui_uploads/`, and the Matplotlib font cache at
`results/ratings_tool/.matplotlib/`. The current ignore file already
includes both uv paths.

### Stage 2 · Canonical interaction reference

Arianna approved using the non-expert panel as the canonical interaction
reference and preserving the original run in
`results/ratings_tool/creative_story_canonical/`. Codex updated the canonical
config to write to `results/ratings_tool/creative_story_canonical_nonexpert/`
and made Test A read its output folder from the config. The reference
direction now matches the means config. The canonical aggregation remains
expert means and non-expert medians. A `SUPERSEDED.md` in the old folder
points to the corrected run and records the reason for the change.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/03_run_ratings_tool.py --config configs/creative_story_canonical.json
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py A
```

Test A passed at absolute tolerance `1e-9`. The interaction is
−2.421018698 (95% CI [−2.654436607, −2.187600788]), equal within that
tolerance to the expert gap of −1.230174081 minus the non-expert median
gap of +1.190844616. The corrected manifest's input and artifact hashes
were verified.

The new run retained all 1,911 ratings after configured exclusions and
missing-rating checks. For the panel analyses, 546 expert ratings and
1,365 non-expert ratings each yielded 273 item summaries. Each panel
contributed 141 AI and 132 human items to its descriptives and all
273 items to agreement. Both coverage checks kept all 141 AI and 132
human items. Matching and fit eligibility each kept all 546 stacked
item-summary rows. The new `row_counts.csv` records each step and reason.

SHA-256 comparison of the 11 original run files:

- Byte-identical: `agreement.csv`, `baseline_differences.png`,
  `descriptives.csv`, `distributions.png`, `interaction_item_coverage.csv`,
  and `regressions.csv`.
- Changed with the interaction direction: `interactions.csv`,
  `interaction_comparison_coverage.csv`, `report.md`, and `row_counts.csv`.
  The audit reports the same counts with updated comparison and reference
  labels. `run_manifest.json` changed with the config and output hashes.
- Old folder only: the new `SUPERSEDED.md`. The corrected run produced the
  same set of analysis filenames. Every original file in the old folder
  retained its pre-run hash.

### Stage 3 · Local Streamlit interface

Arianna approved the local-only app, reuse of the CLI, and retention of
one uploaded copy per SHA-256. Codex implemented `app/app.py`, which
calls `src/03_run_ratings_tool.py` and displays its saved aggregates,
row counts, and plots. The CLI continues to produce the numerical
results and manifest. Effective run configs are stored separately from
the aggregate ZIP. The upload directory README records the publication
and repository restrictions.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 -m streamlit run app/app.py
```

Codex used inline verification with
`.venv-my-analysis/Scripts/python.exe -B -X utf8 -` and
`streamlit.testing.v1.AppTest`. Manual source selection and canonical
config prefilling passed. The smoke check verified the counts-only CSV
summary, config saving and filename collision handling, reuse of the same
synthetic upload under a second filename, both plots, and the ZIP's
manifest and aggregate artifact hashes. The temporary smoke-test saved
config was removed after verification. The UI run, its effective config
and its deduplicated synthetic input are retained for reproducibility.

The smoke run in
`results/ratings_tool/ui_runs/20261204T103416.788928Z-a67b3af4/`
retained 16 of 16 ratings after configured exclusions and missing-rating
checks. Each panel used 8 ratings to summarize 4 items and retained all
4 for agreement. Both descriptives and both coverage checks used 2 items
per group. Matching and fit eligibility retained all 8 stacked rows.
The run's `row_counts.csv` records each count and reason. The out-of-range
fixture retained both ratings at the two filtering steps, displayed the
scale validation error, and left no run folder or effective config.

**Smoke-test mistakes and verification.** The first AppTest harness
clicked Load config before rerendering after selection. Rerendering first
enabled the button and verified canonical prefilling. A later assertion
looked for the protobuf element name `imgs` instead of AppTest's
`image` type. The corrected assertion verified both plot captions against
the saved successful run. Both mistakes were in the inline harness and
are recorded in `mistakes.md`.

### Stage 3 follow-up · Live Windows file errors

Arianna detected the generic “A project file could not be read or saved”
message while running the app herself and selecting the canonical config
and derived CSV. A fresh Streamlit server loaded the same unlocked files
and displayed the 1,911-row summary. Holding an exclusive Windows read
handle on the canonical CSV reproduced the exact original message in a
live server session. It raised `PermissionError` on opening the CSV.
The original app discarded the operation, path, and exception type, so
the exact cause of Arianna's occurrence remains unconfirmed. Stage 3's
AppTest checks used accessible files and did not launch a server or
test a file-sharing failure.

Codex updated `app/app.py` to report project-relative paths, operations,
and OS exception types, with a Windows error code or errno when available.
The persistent live smoke check uses Streamlit's websocket to select the
canonical files, reproduce locked CSV and config reads, verify recovery
after releasing each handle, and verify a write error when a config name
already exists. The existing config and CSV were opened for the sharing
test without modifying them. The canonical artifact hashes in both
folders matched their saved manifests. AppTest also reconfirmed canonical
prefilling, aggregate rendering, both plots, and the ZIP.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/smoke_ratings_app.py
```

The live smoke check passed with the default file watcher and an isolated
localhost port. An early exploratory websocket probe stalled because it
prepared a rerun request without sending it. After adding the send,
the probe loaded the page and reproduced the original generic message.
Both the missed error path and the probe mistake are recorded in
`mistakes.md`.

### Stage 3 follow-up · Restore inherited NTFS permissions

Arianna detected the problem by launching the app under her account and
then trying to open `data/derived/creative_story_long.csv` in Notepad.
Notepad also reported a permission error. Codex previously verified the
file through the sandbox account that owned it and missed that published
outputs had lost normal inherited access for Arianna.

Before repair, `Get-Acl` showed that `creative_story_long.csv` was owned by
`Arislaptop\CodexSandboxOffline` with a protected ACL. `icacls` showed
explicit Full Control for `OWNER RIGHTS`, `NT AUTHORITY\SYSTEM`, and
`BUILTIN\Administrators`. By comparison, `data/derived/audit_export.csv`
was owned by `Arislaptop\arian` and inherited Modify for
`Arislaptop\CodexSandboxUsers` and four sandbox SIDs, plus Full Control
for `SYSTEM`, `Administrators`, and `Arislaptop\arian`.

The earlier sharing-error smoke test opened a read-only handle with
`CreateFileW` and closed it. It contained no ACL changes. The adapter and
CLI publish files using `Path.replace()` from private Python
`TemporaryDirectory` locations. With an unrelated disposable file,
Codex reproduced the protected ACL by staging and moving the file in
exactly that pattern, then recovered normal inheritance with
`icacls <file> /reset`. The user-visible ACL problem therefore came from
publishing generated files with private staging permissions.

The inventory checked 9 entries under `configs/`, 131 under `results/`,
74 under `verification/`, and 12 under `data/derived/`. There were 68
files with the affected ACL and no affected directories. The affected
files were:

- `data/derived/creative_story_long.csv` and
  `results/ratings_tool/creative_story_adapter_audit.json`.
- In each of `creative_story_canonical/`, `creative_story_canonical_nonexpert/`,
  `creative_story_means/`, `synthetic_known/`, `synthetic_messy/`, and
  `ui_runs/20261204T103416.788928Z-a67b3af4/` below `results/ratings_tool/`:
  `agreement.csv`, `baseline_differences.png`, `descriptives.csv`,
  `distributions.png`, `interaction_comparison_coverage.csv`,
  `interaction_item_coverage.csv`, `interactions.csv`, `regressions.csv`,
  `report.md`, `row_counts.csv`, and `run_manifest.json`.

Codex ran `icacls <file> /reset` separately for each inventoried file and
verified that all 68 inherited read access for Arianna and retained their
pre-repair SHA-256. The canonical CSV also matched the adapter audit and
three run manifests. All 60 assessed run artifacts matched their run
manifests. The adapter audit and six manifests had no separately
recorded checksum in those records, so their pre-repair hashes were
used to verify unchanged bytes. A repeated ACL scan found no explicit
or protected ACLs in the four checked trees.

The live smoke script now exercises accessibility on the real canonical
inputs using ordinary reads. It takes exclusive handles and tests config
write collisions only on disposable CSV and config copies. The command
`& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/smoke_ratings_app.py`
passed after the repair and cleaned up both copies. The original CLI and
adapter output publication code was outside this repair.

### Stage 4 · Canonical defaults, project permissions, and CLI parity

Arianna detected a config-selection defect in her live UI test. Her
first run (`20261204T105508.359295Z-2e2e0aab`) used expert and non-expert
means and the automatic reference even though she had selected the
canonical config. The UI let her run without confirming that the
selected config was applied. The available evidence does not establish
whether the Load config button was clicked on that attempt. Her second
run (`20261204T110137.298462Z-09e87c69`) applied the config and all seven
CSV tables were byte-identical to the corrected canonical run.

Arianna requested a canonical startup preset, immediate config changes,
a visible settings summary, and an explicit reference for an unconfigured
CSV. Codex removed the separate Load config action. The app now starts
with the canonical source, human baseline, expert mean, non-expert
median, non-expert reference, scale 1–5, and zero exclusions. The active
settings appear immediately above Run. Config switching rebuilds the
controls and discards a Run click tied to the previous selection.
An unconfigured CSV requires a reference and explains that its gap is
subtracted from the comparison panel's gap. The analysis and CLI
calculations were unchanged.

The prior ACL scan covered only four trees. The expanded scan checked
17,597 project entries initially and 17,658 in the final pass. It
included source, scripts, app, report, prompts, configs, Streamlit
settings, verification, and root files. It excluded `.venv-my-analysis/`,
both uv cache trees, and `data/external/` under the earlier access
restriction, and did not follow two uv interpreter junctions. The
first pass flagged the 22 files in Arianna's two UI runs because the
sandbox account could not read their owner-only ACLs. Under Arianna's
account all 22 files were readable and owned by her. Codex restored
their inherited ACLs and verified all pre-repair SHA-256 hashes and all
20 artifact hashes against the two manifests. The final scan found no
exceptions to inherited permissions among the checked entries and no
read ACL violations for Arianna.

Codex changed the adapter and CLI to stage new outputs in folders that
inherit permissions from their destinations. The files are still
published by replacement and the run manifest is still published last.
The adapter was not rerun because that would replace the existing
derived CSV and audit. All 54 files created by the Stage 4 verification
and untouched UI run were checked for inherited read access for Arianna.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py all
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/smoke_ratings_app.py
```

Tests A–F and the live smoke test passed. A reproduced the historical
canonical analysis at absolute tolerance `1e-9`. B retained its
expected means contrast. C retained all 1,800 ratings and all 300
matched items. All six recovery checks passed, and all six 95% intervals
covered their true values. D retained 43 of 46 ratings after the
missing-rating filter, with the expected sparse-case skips. E passed
all three aggregate validation checks and created no failed run folders.

F pressed Run from startup without changing any settings. The UI run in
`results/ratings_tool/ui_runs/20261204T110948.597947Z-09ea666b/`
matched the fresh CLI and saved corrected canonical runs in all seven
CSV tables at absolute tolerance `1e-12`. Its audit retained all 1,911
ratings and 273 shared items. F also confirmed that changing the
selected config applied it immediately and discarded the stale Run
click, that an unconfigured dataset requires an explicit reference,
and that the broken fixture showed the validation error and both
filter counts without creating a run folder or effective config.

The new smoke and test code is in `scripts/smoke_ratings_app.py` and
`scripts/test_ratings_tool.py`. The fresh CLI run, synthetic runs, their
full row counts and reasons, and the aggregate comparison tables are
in `results/ratings_tool/stage_4_verification/20261204T110902Z-3e59f2ec/`.
Model recorded for this work: OpenAI Codex (GPT-6 family).


### Streamlit redesign · 4 December 2026

Arianna chose the two-page, light, dark-blue local interface, the
Reversal and Rater-by-rater gaps plots, the narrative Results page,
saved-run comparison, and the PDF download. Arianna chose an adjustable
whole-number minimum for a rater dot. The default is five retained
ratings in each item group and the lower bound is two. Setup explains
the trade-off between eligibility and noisier gaps. Results records
the qualifying and excluded rater counts by rater group and contrast.

Arianna chose two independent shared-item cautions. Flag fewer than ten
matched items and flag fewer than half of the candidate items matched,
in either the baseline or comparison item group. The second caution
reports the matched and candidate counts and limits the interpretation
to the shared subset. Arianna required descriptive non-causal wording
and one association statement on the Results page. The verification
tests scan headlines, interpretations, comparison text and PDF text for
the requested causal phrases.

The app starts with the canonical config, displays the effective
settings before Run, and uses the CLI input checks for readiness.
Rater exclusions are accepted from a local UTF-8 list or a saved
config without displaying the individual identifiers in the settings.
The PDF is generated locally with the existing Matplotlib dependency.
No packages were installed. The original research question and design
in plan.md were followed.

The app runs src/03_run_ratings_tool.py with --results-artifacts for
a fresh output folder. src/ratings_tool/plot_data.py writes
reversal_means.csv, rater_gaps.csv and rater_gap_coverage.csv from the
validated analysis data. Legacy artifacts retain their filenames and
calculations. app/results_view.py renders the aggregate content in
Streamlit and the PDF. For the canonical default threshold the engine
reported 2 -> 2 qualifying experts and 90 -> 76 qualifying non-experts,
with 0 and 14 excluded respectively. The eligibility reason was the
minimum retained rating count in both item groups.

The pre-build SHA-256 inventory is verification/ratings_redesign_before.json.
It covers existing configs, results, original analysis source, reports and
derived inputs. The build log was omitted from the inventory for this
append. The redesigned verification found 237 files byte-identical and
only three changed implementation files among the inventoried paths
(src/03_run_ratings_tool.py, src/ratings_tool/inputs.py and
src/ratings_tool/outputs.py). The new plot-data module was added after the
inventory. Test F separately verified that fresh UI and CLI copies of
all ten legacy artifacts, including the plots and Markdown, have
identical SHA-256 checksums.

Tests A–F passed in scripts/test_ratings_tool.py, with Test A unchanged.
The final Test F rerun passed and saved its canonical CLI evidence
under results/ratings_tool/stage_4_verification/20261204T123516Z-6c597f8d.
scripts/smoke_ratings_app.py passed on a running localhost server,
including startup, Windows file errors and recovery, and a complete
PDF download. scripts/test_ratings_redesign.py passed the new engine,
UI, example, saved-run comparison, anonymity, causal-phrase, and PDF
checks. Console records and the visual verification record are in
verification/ratings_redesign/. The source and existing analytical
outputs were checked without modifying data/raw/.

PDFs retained for Arianna's review, with SHA-256 checksums
- verification/ratings_redesign_canonical.pdf — 7fe1a9dcb63f8e9ad979f939debb161192ab4d7ed1cda5117028b30b0a1885d1
- verification/ratings_redesign_synthetic.pdf — 0051ec0a3a48c49c0fdd392da4ea1449255e04cdc1414ca325eae583b87e1eda
- verification/ratings_redesign/canonical_report.pdf — f9aee8e1123fcb4f87a5d043f79c3df02a7d7ed83bdc12db1baf92af4dea2c48
- verification/ratings_redesign/synthetic_report.pdf — 6c3ca4d7b140ecfe639443f2749ac4fb0f445a92ade17908e6b345fa5cba5e33

### Results wording polish · 4 December 2026

Arianna chose optional display names for item groups and rater groups,
one decimal for percentages in interpretations, a named reversal
caption, and a per-rater-group account of dot direction relative to
the group estimate. She requested the distinction between the raw
rating means behind the dots and the configured item summary behind
the diamond. She also chose to show each rater group's aggregation
and typical retained ratings per item, hide status columns whose
values are all “ok,” and call the details and manifest pages
“Technical appendix.”

The creative-story configs add only display_names. Saved CSV headers
and analysis calculations retain their original labels. The Results
renderer also uses the exact input checksum and the existing retained
sample rules when describing ratings per item. The canonical run
retained 1,911 of 1,911 ratings after configured exclusions and again
after missing-rating removal. Experts used the mean of two retained
ratings per item. Non-experts used the median of five.

At the five-rating cutoff, the canonical AI-written minus human-written
contrast produced these counts. Signs were counted from the saved gaps
before display rounding. The most common sign matched the item-based
estimate for both rater groups.

| Rater group | Below zero | At zero | Above zero | Qualified | Excluded |
| --- | ---: | ---: | ---: | ---: | ---: |
| Experts | 2 | 0 | 0 | 2 | 0 |
| Non-experts | 3 | 0 | 73 | 76 | 14 |

Test F produced the new canonical artifacts through
scripts/test_ratings_tool.py and the usual app CLI. All 13 artifact
SHA-256 hashes, including the three plot-data CSVs, matched the
previous canonical UI run. The two run paths, each artifact hash,
and the exact dot counts are saved in
verification/ratings_wording/canonical_checks.json.

Tests A–F, the live smoke test, and the non-causal wording and display
checks passed. The pre-edit inventory verified 676 files byte for
byte, including all pre-existing analytical results and earlier PDFs.
The remaining inventoried paths were the schema implementation and
the two creative-story configs. Config hashes matched after excluding
only display_names, with normalized JSON SHA-256 values below.
- configs/creative_story_canonical.json — 5dffc4e8dce541445652e99bd4f8986b48d63924dded943d0168150789bd42a2
- configs/creative_story_means.json — c2a487aed845b054c6b79d4a61008e92ffe32f5dfdedd6fc2a1450fb590b5809

The live canonical PDF and its reviewed SHA-256

- verification/ratings_wording/canonical_report.pdf — 398c83244c49a65234721bc6d3710df6bd0e3995e056dfab35537076e7c3a3f8

Test output and the eight-page PDF layout review are in
verification/ratings_wording/.

### Second UI and PDF design round · 4 December 2026

Arianna chose the centred local serif title, dark-blue heading bars,
light-blue fields, bordered tables and callouts with bold numbers.
Arianna chose the compact summary controls, a canonical reset button,
the pass-only All clear message, a detailed failure checklist, and a
prominent Run button with a local-processing note. Successful runs
open Results at the top. The selected config stays visible in Setup.

Arianna chose the highlighted two-decimal headline, three-decimal
results tables, the expandable sidebar glossary on both pages, and
compact plots with an enlarge option and plain-language explanations.
Arianna removed the Active settings sections from both pages.

Arianna chose A4 portrait with normal margins and page numbers for
printing. The PDF uses local Georgia and Arial, the same blue heading
and table palette, and a final row-count appendix titled How the data
were processed. The PDF omits the glossary, active settings and run
manifest. Config file, data file and run folder appear on one footer
line on the last page. No fonts were downloaded.

Tests A–F, the live smoke test, the non-causal wording test, and the
A4 PDF content checks passed. The pre-edit inventory verified all 820
files byte for byte, including saved analysis outputs, analysis code,
configs and earlier PDFs. Test F separately reproduced all 13
canonical artifact hashes. Its run paths and artifact hashes are in
verification/ratings_design/canonical_checks.json. The suite also
tested reset after a config switch and after edits to the canonical
draft.

PDF verification records are under verification/ratings_design/.
The six-page canonical PDF was regenerated through the live app,
rendered and reviewed for clipping, and checked by text extraction.

- verification/ratings_design/canonical_report.pdf — SHA-256 9785212a320b4248ce4f653a66d0a813ec00cbcb8a2f4a9f2445af275caf5810

### Final presentation corrections and design freeze · 4 December 2026

Arianna chose to restore the gap difference to the app and PDF
headlines, use a full-sentence small-rater caution, and keep headline
numbers at sentence size in bold. She chose consistent item label
capitalisation, rater-group display names for the appendix panel rows,
and complete words in narrow appendix columns. Arianna froze the
design after these changes.

The canonical headline gives 2.42 points lower for the expert gap
relative to the non-expert gap, with the 95% interval 2.19–2.65 lower.
The caution reads “Expert results are based on only 2 raters.”

Tests A–F, the live smoke test, the non-causal wording checks, and
the application and PDF checks passed. The pre-edit inventory verified
944 files byte for byte. Reversing the single Human-written
capitalisation in each creative-story config reproduced its exact
pre-edit SHA-256. Test F separately reproduced all 13 canonical
analysis artifact hashes. Details and logs are in
verification/ratings_final/.

The canonical PDF was regenerated through the live app. All six A4
pages were rendered and reviewed.

- verification/ratings_final/canonical_report.pdf — SHA-256 387dcd536e95b689dfa562851cf40be595d850098831ebe1e076fff0ba42bdfb

## HANNA Surprise demonstration

Arianna chose HANNA Surprise, a Human baseline, per-story means, one crowd
rater group and a five-rating minimum in both groups for a rater dot.
Arianna required local processing and review of the adapter audit before the
ratings tool runs. For Stage 2, Arianna also requested a multiple-comparisons
caution in Results and the PDF whenever a rater group has multiple contrasts.

The project .gitignore must include `/data/external/` and
`/data/derived/hanna_long.csv`. Both entries were added before the adapter
ran. Keep the two CSVs out of repository staging and submission packages.

### Stage 1 · Privacy-safe adapter

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/04_prepare_hanna.py
```

The adapter retained 3,168 of 3,168 rating rows when selecting the four
source fields. Replacing Worker IDs with neutral codes and validating the
complete sample also retained all 3,168 rows. The derived file covers 1,056
stories, with 96 per group across 11 groups. Each story has ratings from
three distinct raters. There are 22 raters, ratings span 1–5, and there are
no missing required values or duplicate story–rater pairs.

`results/ratings_tool/hanna_adapter_audit.json` records the column exclusions,
counts and SHA-256 hashes. `SOURCE.txt` had no existing checksum. The SHA-256
added there is a local fingerprint, and an independent hash check matched
the raw file after adapter execution. A read-back check verified the exact
five-column output schema, the order of the neutral codes and compatibility
with the ratings tool input loader. An in-memory check verified that
out-of-range ratings and duplicate story–rater pairs stop validation with
aggregate diagnostics.

The pre/post SHA-256 inventory verified all 1,044 other existing files under
configs, results, verification, submission, derived data and raw data.
The only changed file in that inventory was this build log. Stage 1 stopped
at Arianna’s review gate before creating the HANNA analysis config or
running the ratings analysis.

### Stage 2 · HANNA analysis, UI parity and PDF

Arianna chose to show the number of contrasts and explain the risk of
unadjusted intervals whenever a rater group makes several comparisons.
`app/results_view.py` generates that note from the saved contrasts in each
rater group. The shared interpretation supplies the Results page and PDF.
The numerical analysis and its output schema did not change.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/03_run_ratings_tool.py --config configs/hanna_surprise.json --results-artifacts
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 scripts/test_ratings_tool.py A
```

The CLI and a live Streamlit run using the helpers in
`scripts/smoke_ratings_app.py` used identical effective settings and input
hashes. All 10 CSV tables and the other three analytical artifacts matched
byte for byte. `verification/hanna_surprise/checks.json` records both run
folders, the hashes, and the checks on the live PDF download. All ten A4 PDF
pages were rendered and visually reviewed. The Results and PDF each show
the caution for ten comparisons and explain the interaction skip.

The wording tests in `scripts/test_ratings_redesign.py` passed for single,
multiple and mixed contrast counts across rater groups. Creative-story
Test A passed against the historical reference. A fresh pre-change
creative-story CLI run and the post-change UI run had identical SHA-256
hashes across all 13 analytical artifacts. With one contrast per rater
group, the live creative-story Results and downloaded PDF showed no caution.
All 1,046 pre-existing inventory files other than this authorized build-log
append retained their hashes.

The CLI retained 3,168 of 3,168 ratings after rater exclusions and again
after checking for missing ratings. Item aggregation reduced 3,168 ratings
to 1,056 equally weighted stories. Each descriptive group selected 96 of
the 1,056 stories. Agreement used all 1,056 stories because each had three
distinct raters. Interaction coverage found zero of 96 shared stories in
each group because the dataset has one rater group, so the interaction was
skipped. The CLI's `row_counts.csv` records each count and reason.

Independent checks reproduced the ten HC3 contrasts and Plot D counts.
The crowd gave identical ratings in 26.894% of within-story pairs on
average, with a mean absolute difference of 1.247 points. Of 22 raters,
five to seven qualified per model contrast by giving at least five ratings
in both groups, and seven distinct raters qualified for at least one.

## 5 December 2026 · Many comparisons and single-rater-group presentation

Arianna lifted the design freeze for compact headlines, shorter
interpretations, model-level R², single-group interaction and plot wording,
named appendix rows and ordered comparisons. For reports with more than
two comparisons in a rater group, the headline ranks by absolute
difference. Comparison tables and plots rank by signed difference,
largest first, with the baseline first when shown. For a common order
across panels, the display averages the available signed differences.

The canonical report retains its previous wording and layout outside the
appendix. In both rater groups, “Descriptive group 1” became “AI-written”
and “Descriptive group 2” became “Human-written.” The first five PDF pages
rendered byte-identically at 120 dpi. The canonical smoke run matched all
13 analytical artifacts of the prior verified run by SHA-256.

The HANNA appendix shows 16 of 27 audit rows. The display omits the 11
interaction-coverage rows because the dataset has one rater group and no
between-group matching was performed. The saved row-count CSV retains all
27 rows. The existing derived CSV had a duplicate header and a different
hash before this task began. The HANNA Results page and PDF were verified
from the saved run with Streamlit AppTest and the standard renderer.
The adapter audit and saved manifest verify the three ratings per story
used for display. See `mistakes.md` for the verification and pagination fixes.

`scripts/test_ratings_tool.py all` and the live
`scripts/smoke_ratings_app.py` test passed. The wording and layout checks
in `scripts/test_ratings_redesign.py` passed, including the non-causal and
multiple-comparisons wording checks. All 1,110 pre-existing inventoried
files other than this authorized build-log append retained their SHA-256
hashes. The new six-page canonical and seven-page HANNA PDFs were
rendered and reviewed. Their hashes, canonical wording diff and checks
are in `verification/ratings_group_layout/checks.json`.

### 5 December 2026 · Restore the HANNA input and rerun

Arianna requested repair of the fresh-run input and exact comparison
with the 4 December CLI and UI runs. Codex's first response to the
blocked run had been to render the saved results instead of repairing
the derived CSV. The follow-up confirmed empty header fields at
positions 6 and 7 of `data/derived/hanna_long.csv`. The raw file and
shared input validator matched their historical hashes. The altered
derived file had SHA-256
`ff0af5213aeefd2f9aa586703682c37ed6f2938d9e428e8613538ae80e26b30e`.
The original adapter audit and both 4 December run manifests recorded
`879e09c83cd0b9d5fe9a95e3cc9a6a7364b3e049b9c1486c91eb6b69d184f220`.

Codex reran `src/04_prepare_hanna.py` with a staged output under the
ignored external directory. The regenerated five-column file matched
the complete expected hash before replacing the working file. All
3,168 ratings were retained when projecting the source fields and
replacing worker identifiers. The first five fields of all 3,168
pre-repair records matched the restored file in order. The pre-repair
file was retained under the ignored local recovery directory. The
separate adapter audit records the original and restored checksums.

```powershell
& ./.venv-my-analysis/Scripts/python.exe -B -X utf8 src/03_run_ratings_tool.py --config configs/hanna_surprise_recovery_20261205.json --results-artifacts
```

The CLI ran into `results/ratings_tool/hanna_surprise_recovery_20261205/`.
The live Streamlit app selected the same config and ran into
`results/ratings_tool/ui_runs/20261205T141127.034285Z-0233807c/`.
Rater exclusions and the missing-rating check each kept 3,168 of
3,168 rating rows, which aggregated to 1,056 equally weighted stories.
The full row-count audit matched the historical run. The two fresh runs
and the two historical runs matched all 13 analytical artifact hashes,
including all 10 CSV tables. `verification.json` in the fresh CLI
folder records the hashes. The fresh UI served the PDF download, and
all seven pages were rendered and visually reviewed.

## 2026-12-05 GitHub repository preparation

- Created verification/repository_tree_2026_12_05.txt from filesystem metadata. The inventory excludes development environments, caches named in the request, Git metadata, and the unopened data/external/ subtree. No inventoried file exceeded 10,000,000 bytes.
- Preserved the existing .gitignore rules and added exclusions for uploaded ratings, HANNA row-level artifacts, the ratings tool Matplotlib cache, Python caches, common credential files, and operating system and Office temporary files. Verified the data/external/ rule with Git and confirmed that no files under it were staged.
- Scanned 1,050 eligible text files before creating the inventory. No credential pattern or email address matched. No eligible environment credential filename matched. Kept 51 protected or potentially protected text files and 182 binary files outside the content scan. Staged data and verification artifacts still require privacy review before publication.
- Initialized Git on main. The sandbox denied Git index writes, and the escalated retry required a command-scoped safe.directory setting because Git initialization and staging ran under different accounts. Staging then succeeded. Verified 1,284 index entries, zero commits, and no eligible untracked files. No push was made.

## 2026-12-05 Publication exclusions and final inventory

- Added ignore rules for data/raw/train-00000-of-00001.parquet and data/derived/audit_export.csv. The Hugging Face release lacks a license for publication, and the audit export contains story text.
- SHA-256 for data/raw/train-00000-of-00001.parquet is 364aed74294510697084bda4e171773d1e42f3e9402f01e051832236c102e65a.
- Generalized the Matplotlib cache exclusion to .matplotlib/ and removed the screenshot-specific ignore rule. The existing verification/hanna_excel_check_2026_12_04.png remains unstaged pending the cropped replacement.
- Included the supplied MIT license at data/source/creative-story-gen/LICENSE.txt. Regenerated verification/repository_tree_2026_12_05.txt for the final index. Preserved unrelated index entries and working-tree files.

- Included the replacement verification/hanna_excel_check_2026_12_04.png after the user confirmed that the crop shows aggregate results. Updated the staged inventory.

## 2026-12-05 Final report files

- Included report/Final_analysis_report.md, report/Error_analysis.md, report/Reflection.md, and report/Figures/reversal_plot.png from their existing locations.
- Found 8 draft-named paths in the staged project tree. Preserved their existing index entries and working-tree files.
- Regenerated verification/repository_tree_2026_12_05.txt for the updated staged tree.

## 2026-12-05 Publication filename and draft cleanup

- Added the *_DRAFT.md ignore rule and removed the three report Markdown drafts from the Git index. Verified that all three remained on disk with their existing SHA-256 hashes. The five draft PDFs under verification/ remained staged.
- Used intermediate names with git mv to lowercase report/final_analysis_report.md, report/error_analysis.md, report/reflection.md, and report/figures/.
- Verified the exact case of the local Markdown link target and confirmed that both external destinations resolved. No document text needed a link correction.
- Regenerated verification/repository_tree_2026_12_05.txt from the updated staged tree.

## 2026-12-05 Publication README and reproduction check

- Replaced README.md with the supplied draft, completed its command and URL placeholders, and corrected the setup and test commands. Verified 13 local links with exact path casing and resolved the four external URLs.
- Tested the non-HANNA commands from an isolated staged-tree copy. Dependency setup, source checksum verification, the original analysis, Creative Story preparation, the ratings CLI, and test stages A through F passed. The Streamlit health and application routes returned HTTP 200. No HANNA commands were run.
- The initial Windows export translated source CSV line endings and failed a pinned SHA-256 check. Exporting with core.autocrlf=false restored the exact staged bytes, and the same analysis command then passed. The isolated copy was removed after testing and publication results were preserved.
- Removed .Rhistory, report/.Rhistory, and src/creative_judges/ from the Git index while retaining them on disk. Moved report/agent_error_reflection.md and report/human_ratings_analysis.md to verification/earlier_drafts/.
- Confirmed that the final report uses the canonical non-expert reference output and regenerated verification/repository_tree_2026_12_05.txt for the updated staged tree.

## 2026-12-05 Publication attributes and reference exclusion

- Added references/ to .gitignore and removed both reference files from the Git index. Verified that their on-disk hashes stayed the same and that README.md and the three final documents contained no links to references/.
- Added .gitattributes rules to preserve the exact bytes of all source files and other checksum-verified paths. In an isolated checkout with core.autocrlf=true, all seven source files retained their bytes, the original analysis input-only check passed all five pinned source checksums, and ten saved autonomous inputs, outputs, and script hashes matched. The test wrote no analysis results.
- Added the canonical output provenance sentence to README.md. The final report uses creative_story_canonical_nonexpert/, and creative_story_canonical/ preserves the superseded run. The dependency command was already uv sync --no-install-project.
- Regenerated verification/repository_tree_2026_12_05.txt for the updated staged tree.

## 2026-12-06 Streamlit Community Cloud dependency installation

- Reproduced the reported missing-package failure with uv sync --locked in an isolated checkout of the committed files. The excluded src/creative_judges/ stub had still been marked for editable installation.
- Marked the root project as non-packaged and verified the regenerated lock with uv lock. Compared all 47 package name and version entries before and after. The root source changed from editable to virtual.
- Plain and locked uv sync passed on Python 3.12 without the stub. The live Streamlit health and application routes returned HTTP 200, AppTest rendered the app, and stages A–F passed. The Linux-targeted uv dry run passed. Removed the isolated checkout after verification.
- Updated the README setup command and the Claude contribution disclosure.

## 2026-12-06 Final report text and submission exclusion

- Applied the requested four text corrections to the final analysis report and six to the error analysis. Verified the three final documents' local figure link and both external citations.
- Added submission/ to .gitignore and excluded its checklist from the index. The checklist remains on disk.
- Regenerated verification/repository_tree_2026_12_05.txt for the updated staged tree.
