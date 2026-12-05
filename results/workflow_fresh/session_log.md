# Fresh analysis session

Date 2026-12-03. Model GPT-6 (Codex). PowerShell in the project root. This session’s explicit instruction to postpone earlier materials governed the new analysis. The research question was whether expert and non-expert creativity ratings differ by story origin.

## Choices and reasons

- Verify SHA-256 for all five inputs against the local manifest before analysis. The hash of the story-text file was computed on bytes. No story text was decoded, selected or output. The story-ID file supplies both the external story key and canonical human/AI origin. The redundant metadata in the non-expert file was checked against that map. The automatic metric file was used for a coverage count only. Requiring its availability would condition an unadjusted rating comparison on metric coverage.
- Exclude the supplied expert test account first and then exclude missing creativity. Parse scores strictly and require 1–5 integers. The eligible observed expert scores all had completed status, so no additional status filter was needed. The supplied non-expert file had no missing creativity and contained no control-story rows. Repeated raw expert rater/story keys motivated a check after filtering. The rater/story step averages repeat eligible scores to give each judge a single weight within a story, and changed zero rows in both groups. The canonical join required complete matches and a unique key on the mapping side.
- Use stories rated by both groups for the primary analysis so the comparison of origin contrasts does not mix different story pools. Include every such story with valid ratings. Average ratings within each story and group, and weight each story equally. Use all rated stories within each group as a coverage sensitivity check.
- Fit the saturated two-by-two mean model on story summaries. Each cell estimate is its arithmetic mean. This gives direct 1–5 scale-point contrasts, including the interaction, with equal story weights. Interpret these contrasts descriptively. A 4-or-5 rating share sensitivity check uses a high-score threshold without relying on equal distances between the scale categories. No covariate adjustment was needed for the descriptive question.
- Use 20,000 percentile bootstrap draws with random seed 20261203. Sample stories within each origin and carry both group means together for shared stories. This preserves within-story dependence and keeps origin counts fixed. The uncertainty is conditional on the observed panel and rating assignments. It does not estimate variability from resampling judges or any dependence between stories due to shared prompts or authors. Report 95% intervals and bootstrap standard errors. The identical non-expert point estimate receives slightly different simulated interval endpoints in the two runs because they use different draws.
- Verify the interaction through a direct difference in paired group gaps. Independently reconcile shared rating totals by joining the rater-story summaries to the shared story keys. Report only aggregate checks and results. `row_audit.csv` records before and after counts and reasons for filters, joins, grouping and origin splits.
- Save the independent conclusions and numerical outputs before inspecting the earlier results.

## Commands before comparison

The file editor created `inspect_sources.py`, `analyze.py`, this log, and `conclusions.md`. Shell commands, in execution order:

```powershell
Get-Content -LiteralPath AGENTS.md
Get-Content -LiteralPath 'C:/Users/arian/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1123.11515/skills/spreadsheets/SKILL.md'
Get-ChildItem -Force -Name; Get-Content -LiteralPath data/source/creative-story-gen/manifest.json; Get-ChildItem -LiteralPath data/source/creative-story-gen/human_eval | ForEach-Object { $_.Name; Get-Content -LiteralPath $_.FullName -TotalCount 1 }; Get-ChildItem -LiteralPath .venv-my-analysis/Scripts -Filter '*python*' -Name; Test-Path src/workflow_fresh; Test-Path results/workflow_fresh
.\.venv-my-analysis\Scripts\python.exe -B -c "import sys, pandas, numpy, scipy; print(sys.version.split()[0], pandas.__version__, numpy.__version__, scipy.__version__)"; New-Item -ItemType Directory -Path src/workflow_fresh,results/workflow_fresh | Out-Null
.\.venv-my-analysis\Scripts\python.exe -B src/workflow_fresh/inspect_sources.py
.\.venv-my-analysis\Scripts\python.exe -B src/workflow_fresh/analyze.py; if ($LASTEXITCODE -eq 0) { Get-Content -LiteralPath results/workflow_fresh/estimates.csv,results/workflow_fresh/row_audit.csv,results/workflow_fresh/composition.csv,results/workflow_fresh/checks.json }
```

Environment Python 3.12.16, pandas 3.1.1, NumPy 2.5.4, SciPy 1.18.1. The environment check continued in a shell session past the first tool wait and returned successfully. The combined tool display truncated the spreadsheet skill text. The relevant CSV analysis proceeded in the supplied environment. No analytical command failed before the comparison.

## Comparison after saving the independent results

The comparison first confirmed the independent files existed and then inventoried the earlier output directory. It only used the earlier output directory and the original source inputs. It reproduced the earlier metric overlap, story aggregations, descriptive statistics, HC3 regression and rating agreement. Running HC3 for the fresh non-expert mean and the story bootstrap for the earlier median isolates the effect of aggregation from the effect of interval construction. Both earlier plots were inspected.

```powershell
Get-Item -LiteralPath results/workflow_fresh/conclusions.md,results/workflow_fresh/session_log.md | Select-Object Name,Length; Get-ChildItem -LiteralPath results/human_ratings -Recurse -File | Select-Object FullName,Length | Format-Table -AutoSize
Get-ChildItem -LiteralPath results/human_ratings -Filter '*.csv' | ForEach-Object { $_.Name; Get-Content -LiteralPath $_.FullName -TotalCount 1 }; Get-Content -LiteralPath results/human_ratings/analysis_manifest.json
Get-Content -LiteralPath results/human_ratings/descriptive_by_origin.csv,results/human_ratings/regression_by_reference.csv,results/human_ratings/row_counts.csv
Import-Csv -LiteralPath results/human_ratings/sanity_checks.csv | Select-Object check,passed | Format-Table -AutoSize; Import-Csv -LiteralPath results/human_ratings/within_group_agreement.csv | Select-Object group,n_stories,pairs_per_story,pair_comparisons,exact_match_percent,mean_absolute_difference | Format-Table -AutoSize; Import-Csv -LiteralPath results/human_ratings/report_number_trace.csv | Group-Object table | Select-Object Name,Count
.\.venv-my-analysis\Scripts\python.exe -B src/workflow_fresh/compare.py; if ($LASTEXITCODE -eq 0) { Get-Content -LiteralPath results/workflow_fresh/comparison_hc3.csv,results/workflow_fresh/comparison_descriptives.csv,results/workflow_fresh/comparison_bootstrap.csv,results/workflow_fresh/comparison_row_audit.csv }
Get-ChildItem -LiteralPath src/workflow_fresh,results/workflow_fresh -File | Select-Object Name,Length; Import-Csv -LiteralPath results/workflow_fresh/estimates.csv | Where-Object { $_.pool -eq 'Shared stories' -and $_.outcome -eq 'score' } | Select-Object contrast,ai_minus_human,ci_low,ci_high | Format-Table -AutoSize
```

The file editor created `compare.py` and `comparison.md`. The comparison command ran twice. The first run failed because the assertion required identical inferred dtypes for quartiles serialized as integers in the earlier CSV and floats in the calculation. The comparison now tolerates numeric dtype differences while checking equality within 10⁻¹². The retry reproduced 32 descriptive, 14 regression, and 10 agreement cells. The independent analysis files were already saved when this happened.

The validation inventory command displayed earlier check names. Two names included a reference to the same individual story. Selecting the name column was a reporting mistake. The agreement audit selected the numeric aggregate columns only. No individual check values, ratings, or story text were selected for display. Published analysis files report aggregates and omit the story reference.
