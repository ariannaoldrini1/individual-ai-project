# Creativity ratings by story origin

On the 273 stories rated by both groups, experts scored human-written stories higher on creativity, while non-experts scored AI-written stories higher. The two groups differed by 2.29 scale points in how their mean rating changed between human and AI stories.

| Rater group | Human mean | AI mean | AI minus human | 95% bootstrap CI |
|---|---:|---:|---:|---:|
| Experts | 3.61 | 2.38 | −1.23 | [−1.39, −1.07] |
| Non-experts | 2.56 | 3.62 | +1.06 | [+0.92, +1.21] |
| Expert minus non-expert | +1.05 | −1.25 | −2.29 | [−2.50, −2.09] |

The shared pool contained 132 human-written and 141 AI-written stories, with two expert and five non-expert ratings per story. Each story received equal weight. The last row is the difference of the two groups’ AI-minus-human contrasts, equivalently the difference between origins in the expert-minus-non-expert gap.

On the same stories, the average share of ratings at 4 or 5 was 57.2% for human stories and 8.5% for AI stories among experts, a difference of −48.7 percentage points (95% CI −55.8 to −41.2). Among non-experts, the corresponding shares were 22.7% and 61.8%, a difference of +39.1 points (95% CI +33.4 to +44.8). Using all 479 stories available to experts gave a mean contrast of −1.28 (95% CI −1.40 to −1.16). All 273 non-expert-rated stories were already in the shared pool.

The intervals resample stories within each origin and preserve the pairing between groups. They describe story-level variation conditional on the observed judges and assignments. The two experts provide limited information about variation across expert judges. These are associations in the evaluated story pools.

Computed by `src/workflow_fresh/analyze.py`. Full-precision estimates, cell counts, row accounting, and verification checks are in `estimates.csv`, `composition.csv`, `row_audit.csv`, and `checks.json`.
