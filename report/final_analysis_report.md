# Do expert and non-expert creativity ratings differ between human-written and AI-written stories?

*Arianna Oldrini · Individual AI Project, 20595 Business Analytics · 5 December 2026*

## 1. Summary

I compared existing human creativity ratings of 273 short stories, 132 written by humans and 141 by AI. The two rater groups disagree in opposite directions:

- **Experts** rated AI-written stories **1.23 points lower** than human-written stories on a 1–5 scale (95% CI −1.39 to −1.07).
- **Non-experts** rated AI-written stories **1.19 points higher** (95% CI 1.01 to 1.37).

The finding that experts rate AI-written stories lower while non-experts rate them higher remains consistent across different analytical methods. In the main analysis, expert ratings were summarised using the mean and non-expert ratings using the median, following the original study. However, when the mean is used for both groups, non-experts still rate AI-written stories 1.06 points higher than human-written stories, showing that the reversal does not depend on the choice of summary method. The difference between the two groups’ rating gaps is −2.42 points, and both methods used to estimate its uncertainty produce confidence intervals well away from zero, providing strong statistical evidence of disagreement between the groups. Moreover, the pattern is consistent at the individual level: both experts rate AI-written stories lower, while 73 of the 76 non-experts who rated at least five stories of each origin rate them higher. This suggests that the overall finding is not driven by a small number of raters with extreme opinions. These results also closely reproduce the findings of the original study. However, the main limitation is that the expert group consists of only two trained research assistants. Although both show the same preference, this sample is too small to generalise the findings to experts more broadly.

## 2. Data

**Source.** The creative story generation dataset of Ismayilzada, Stevenson and van der Plas ([paper](https://arxiv.org/abs/2411.02316); [dataset card](https://huggingface.co/datasets/mismayil/creative_story_generation_dataset)). I use five CSV files from the study's repository, pinned to commit `e0a187cd9a54c7a7772ace4c655526efd23bacea` and checked against their SHA-256 hashes before every analysis. Creativity is rated on a 1–5 scale.

**Which stories.** The analysis uses the 273 stories that appear in both `filtered_non_expert_data.csv` (the non-expert ratings) and `autometric_data.csv`, which are exactly the stories rated by both groups: 132 human-written and 141 AI-written. Origin comes from the dataset's own human/AI label, never from raters' guesses.

**Which ratings.** The expert ratings were cleaned in three steps. First, the test account (user 106) was excluded, reducing the number of ratings from 1,078 to 1,030. Second, only ratings with a numeric creativity score were retained, leaving 958 ratings. Finally, the data were restricted to the 273 stories rated by both groups, resulting in 546 expert ratings, exactly two per story. All 1,365 non-expert ratings were retained: each story has five ratings from five different people.

**Who rated.** The expert group consisted of two trained research assistants, both of whom rated all 273 stories. The non-expert ratings come from participants recruited by the original study through Prolific; 90 different non-experts appear in these 273 stories, with each story rated by five of them.

## 3. Method

1.  **One score per story and group.** Following the methodology of the original study, I calculated the mean of the two expert ratings and the median of the five non-expert ratings for each story. This produces one creativity score per story for each rater group, ensuring that all stories receive equal weight in the analysis.
2.  **Comparison by origin.** I estimated a separate linear regression for each rater group, using the aggregated creativity score as the dependent variable and story origin as the independent variable. Story origin is represented by a binary variable (AI), equal to 0 for human-written stories and 1 for AI-written stories. The intercept therefore represents the average creativity score of human-written stories, while the coefficient measures the difference between the average scores of AI-written and human-written stories.
3.  **Uncertainty.** I calculated 95% confidence intervals using HC3 robust standard errors, which account for the possibility that creativity scores vary more within one story origin than the other. However, this method assumes that stories are independent observations, an assumption that may not fully hold in this dataset (see Limitations). I also report R², which measures the proportion of variation in creativity scores explained by story origin.
4.  **Agreement within each group.** I examined how consistently raters within each group evaluated the same stories. For experts, I directly compared the two ratings assigned to each story. For non-experts, I compared all ten possible pairs of ratings among the five ratings assigned to each story. Agreement measures were first calculated for each story and then averaged across all stories. I report two measures: the percentage of rating pairs that assign exactly the same score and the average absolute difference between their scores. These measures assess consistency between raters rather than the accuracy of their judgements.

## 4. Results

*Source: `results/human_ratings/` (produced by `src/01_analyze_human_ratings.py`), reproduced exactly by the generalised tool in `results/ratings_tool/creative_story_canonical_nonexpert/`.*

**Story scores by origin**

| Score             | Origin | Stories |  Mean |    SD | Median | Q1–Q3   | Range   |
|-------------------|--------|--------:|------:|------:|-------:|---------|---------|
| Expert mean       | Human  |     132 | 3.606 | 0.782 |    3.5 | 3.0–4.0 | 1.5–5.0 |
| Expert mean       | AI     |     141 | 2.376 | 0.551 |    2.5 | 2.0–2.5 | 1.5–4.0 |
| Non-expert median | Human  |     132 | 2.455 | 0.765 |    2.0 | 2.0–3.0 | 1.0–4.0 |
| Non-expert median | AI     |     141 | 3.645 | 0.776 |    4.0 | 3.0–4.0 | 2.0–5.0 |

The SD describes how much story scores vary within a group, not how much raters disagree.

**AI-minus-human differences**

| Score             | Human average | AI − human | HC3 SE | 95% CI           |    R² |
|-------------------|--------------:|-----------:|-------:|------------------|------:|
| Expert mean       |         3.606 |     −1.230 |  0.083 | [−1.392, −1.068] | 0.457 |
| Non-expert median |         2.455 |     +1.191 |  0.094 | [1.007, 1.374]   | 0.375 |

![Mean scores by origin for each rater group](figures/reversal_plot.png)

**Agreement within each group**

| Group       | Stories | Pairs |   Exact agreement | Average gap |
|-------------|--------:|------:|------------------:|------------:|
| Experts     |     273 |   273 | 37.4% (102 pairs) | 0.82 points |
| Non-experts |     273 | 2,730 | 28.7% (784 pairs) | 1.07 points |

Even the two experts give the same score on only about a third of the stories.

## 5. Robustness

*Sources: `results/workflow_fresh/` (fresh session, `src/workflow_fresh/analyze.py`); `results/ratings_tool/creative_story_means/` and `results/ratings_tool/creative_story_canonical_nonexpert/` (generalised tool, `src/03_run_ratings_tool.py`).*

| Check | Result |
|----|----|
| Non-experts summarised by the **mean** instead of the median | AI − human = **+1.064**, HC3 SE 0.077, 95% CI [0.912, 1.215], R² 0.413 |
| Difference between the two gaps (expert gap − non-expert gap), means | **−2.294**; item-clustered 95% CI [−2.499, −2.089]; bootstrap 95% CI [−2.500, −2.086] |
| Same, with the canonical median for non-experts | **−2.421**; item-clustered 95% CI [−2.654, −2.188]; bootstrap 95% CI [−2.654, −2.187] |
| Experts, all 479 stories with expert ratings | AI − human = −1.282 |
| Bootstrap instead of HC3 (expert mean) | SE 0.082 vs 0.083 |
| Rater by rater (raters with at least 5 ratings of each origin) | Experts: both of 2 below zero. Non-experts: 73 of 76 above zero, 3 below |

Four main conclusions emerge from these robustness checks. First, the opposite preferences of experts and non-experts are not explained by the different methods used to aggregate their ratings, as the same pattern remains when the mean is used for both groups. Second, the difference between the two groups’ preferences is statistically significant regardless of the aggregation method, with the item-clustered and bootstrap confidence intervals producing almost identical results. The similarity between the bootstrap and HC3 standard errors also supports the stability of the expert estimate. Third, the expert preference for human-written stories remains largely unchanged when the analysis is extended to include stories that were not rated by non-experts. Finally, the individual rater analysis shows that the overall pattern is not driven by a small number of raters with extreme opinions, but reflects the preferences of both experts and the vast majority of non-experts included in this check.

## 6. How the results were checked

The main analysis was reproduced in three separate Codex sessions (step by step, autonomously, and in a fresh session that chose its own methods), and by the generalised tool. I recomputed every headline number, standard error, interval, R² and the robustness figures myself in Excel, without an agent. All agree to three decimals; the only differences between runs come from documented method choices. The results also match the figures published by the study that created the dataset, which I checked in the paper myself. Details, and every error found along the way, are in `error_analysis.md`.

## 7. A generalised version of the analysis

To make the analysis reusable on other datasets, I had Codex build a tool (`src/ratings_tool/`, run with `src/03_run_ratings_tool.py --config <file>`) and a local interface (`app/app.py`, Streamlit). It takes any table with one row per rating (item, group, rating, and optionally rater and rater group), compares any number of groups with a chosen baseline, measures agreement within each rater group and, where items are rated by more than one rater group, tests the difference between the gaps on the shared items.

The interface is designed for users without a statistical background: a Setup page (data, columns, settings, a ready-to-run check, example data, automatic column detection with a "please check" notice) and a Results page where every table and plot comes with a plain-language explanation and interpretation, automatic cautions (few raters, few shared items, multiple comparisons), a glossary, a comparison of two runs and a printable PDF report. Everything runs locally and only aggregates are shown.

The tool was accepted only after it (A) reproduced the results above to 10⁻⁹, (B) matched the fresh session's robustness numbers, (C) recovered six known values in synthetic data generated with a seed fixed in advance, (D) handled messy data through configuration alone, (E) stopped with clear messages on broken input, and (F) gave identical results through the interface and the command line. I also tested the interface myself as a user, which revealed problems its automated tests had missed (see `error_analysis.md`).

**Demonstration on a second dataset (HANNA).** HANNA (Chhun et al., 2022) contains 1,056 stories, 96 written by humans and 96 by each of ten older story-generation systems (such as GPT-2, BERT and CTRL), each rated by three crowd workers. Using the Surprise criterion, the tool found that all ten systems were rated lower than the human-written stories, by 0.94 to 1.60 points, with intervals not adjusted for the ten comparisons. Agreement among the 22 raters was low (26.9% exact matches).

To check the tool independently, I recalculated in Excel the mean Surprise score of the human-written stories (3.153) and the difference between the HINT system and the human-written stories (−1.597); both matched the tool.

This is a demonstration that the tool works on a differently shaped dataset (eleven groups, one rater group), not evidence on my research question: the systems are much older, Surprise is not overall creativity, and HANNA raters saw the human story alongside each generated one. HANNA has no stated licence, so the raw file is not included in this repository; story text, prompts and a free-text name field were dropped and worker IDs replaced by neutral codes before any analysis.

## 8. Interpretation

In this dataset, the two rater groups judge AI-written stories in opposite ways: the experts find them clearly less creative than human stories, while non-experts find them clearly more creative. This reproduces the findings of the study that created the dataset, which reports experts rating human stories 1.25 points higher (t = −19.34, p \< .001) and non-experts rating AI stories 1.19 points higher (t = 12.76, p \< .001); its table of mean creativity ratings (experts: human 3.58, AI 2.33; non-experts: human 2.45, AI 3.65) is very close to my figures, standard deviations included. My analysis adds a direct test that the two gaps differ, shows the result does not depend on using a median for non-experts, and shows it holds rater by rater.

The data cannot say which group is "right". The source study adds useful context: experts identified whether a story was written by a human or by AI correctly 94% of the time, and non-experts 81% of the time. Non-experts could therefore usually tell AI stories apart and still rated them as more creative. The study's automated metrics also describe AI stories as linguistically more complex and verbose but less creative than human stories, which may help explain why the two groups judge them differently; my analysis does not test this. All results are associations in this set of stories, not causal effects of AI authorship.

## 9. Limitations

- **Two experts.** "Experts" here means two specific people, described by the source study as trained research assistants. Their exact agreement is only 37%. Both individually rate AI stories lower, but the result may not hold for other experts, for example professional writers.
- **Story selection.** 206 stories with expert ratings have no non-expert ratings in the filtered file, and the files do not say why. Results describe the 273 stories rated by both groups.
- **Dependence.** The same raters rate many stories, and writers may contribute several stories. HC3 intervals do not account for this; the item-clustered and bootstrap intervals account only for the pairing within stories.
- **Rating scale.** Ratings are ordinal 1–5 scores, treated as numbers. The original rater questionnaire is not available, so it is unconfirmed which verbal labels the raters saw.
- **Provenance.** The local files match the pinned repository commit; the exact revision of the online release is not established, and the raw non-expert file needed for a full reconciliation is not available.

## 10. Scope and reproducibility

The project started from the course's "synthetic judges" idea; new AI judgments were explored, and the final analysis focuses on the human ratings already in the dataset to keep it focused and reproducible.

From the project root, with the project environment:

``` powershell
# Original analysis
& .\.venv-my-analysis\Scripts\python.exe -B -I -X utf8 .\src\01_analyze_human_ratings.py
# Generalised tool: prepare the data, then run the canonical configuration
& .\.venv-my-analysis\Scripts\python.exe -B -X utf8 .\src\02_prepare_creative_story.py
& .\.venv-my-analysis\Scripts\python.exe -B -X utf8 .\src\03_run_ratings_tool.py --config configs\creative_story_canonical.json
# Interface
& .\.venv-my-analysis\Scripts\python.exe -B -X utf8 -m streamlit run app\app.py
```

HANNA must be downloaded separately (see `data/external/hanna/SOURCE.txt` for source and checksum) before running `src/04_prepare_hanna.py` and `configs/hanna_surprise.json`. Input hashes, package versions and output hashes are in each run's manifest; every number in this report comes from a file in `results/`, apart from the figures quoted from the source study.

## References

- Chhun, C., Colombo, P., Suchanek, F. M., & Clavel, C. (2022). Of Human Criteria and Automatic Metrics: A Benchmark of the Evaluation of Story Generation. COLING 2022.
- Ismayilzada, M., Stevenson, C., & van der Plas, L. Evaluating Creative Short Story Generation in Humans and Large Language Models. arXiv:2411.02316 (v5, accessed 5 December 2026).
