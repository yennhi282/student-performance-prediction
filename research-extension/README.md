# Research Extension | Academic Performance Forecasting

**Independent follow-up to the Statistics course group project (International University, VNU-HCM).**  
Portfolio author: Yenii · December 2026

## Research question

How much predictive performance is gained from later-period grades, and how useful is a genuinely earlier model when previous grades and potentially late-recorded absences are unavailable?

This extension adds held-out validation to the original group study. It does not replace the submitted report or claim sole authorship of the original collaborative work.

## Individual contribution

In the original team project, Yenii was primarily responsible for **Task 3 — Inferential Statistics and Ordinary Least Squares (OLS) regression**, including the comparison of Model A (with prior-period grades) and Model B (without prior-period grades). This independently documented portfolio extension adds a reproducible validation workflow, sensitivity analysis, performance visualizations, and an interactive dashboard, developed with AI-assisted coding.

Other original tasks and contributions remain credited to the project team.

## Methodology

```mermaid
flowchart LR
 A["395 records"] --> B["Stratified 80/20 split"]
 B --> C["Training: 316"]
 B --> D["Held-out test: 79"]
 C --> E["Repeated 5-fold CV × 3"]
 C --> F["Refit fixed models"]
 E --> G["CV error and variation"]
 F --> H["Evaluate once on held-out test"]
 D --> H
 H --> I["Compare error, R² and timing"]
```

- Source: the same 395-record Mathematics CSV included in the original repository. All 38 zero final grades are retained, rather than dropping possible non-completion cases.
- The target is G3 (final grade, 0–20). A fixed seed of 2026 and grade-below-10 stratification ensure the same 316/79 training/test split for each model.
- Repeated 5-fold cross-validation (3 repeats; 15 folds per model) operates **only on the training partition**. The fold standard deviation describes dispersion across folds, not a confidence interval.
- All four specifications are fixed before evaluation; no hyperparameter selection uses the test partition.
- The model is fit again on all 316 training records and evaluated on the 79 held-out observations. The additional models check a mean-only baseline and sensitivity to withdrawing absences.
- OLS gives unbounded predictions; the scores use raw predictions, with no clipping.

### Fixed specifications

| Model | Predictors | Information timing |
| --- | --- | --- |
| Mean baseline | Training mean of G3 | Benchmark only |
| Early / no absences | studytime, failures | Earlier-data sensitivity model; survey timing must be confirmed |
| Early / original B | studytime, absences, failures | Original Task 3; absence count may be retrospective |
| Later / original A | studytime, absences, G1, G2, failures | Prior grades required; not suitable for start-of-term prediction |

## Results

### Untouched held-out test set (79 observations)

| Model | RMSE ↓ | MAE ↓ | Test R² ↑ |
| --- | ---: | ---: | ---: |
| Mean baseline | 4.509 | 3.445 | -0.006 |
| Early / no absences | 4.232 | 3.254 | 0.114 |
| Early / original B | 4.239 | 3.287 | 0.111 |
| Later / original A | 1.914 | 1.257 | 0.819 |

![Held-out vs repeated CV RMSE](figures/validation_rmse.png)

### Repeated cross-validation, training partition only

| Model | Mean RMSE | Fold SD (RMSE) | Mean R² |
| --- | ---: | ---: | ---: |
| Mean baseline | 4.584 | 0.575 | -0.032 |
| Early / no absences | 4.299 | 0.567 | 0.089 |
| Early / original B | 4.312 | 0.550 | 0.083 |
| Later / original A | 1.901 | 0.416 | 0.820 |

![Observed and predicted final grades](figures/observed_vs_predicted.png)

### Findings

1. The later model improves held-out RMSE from 4.239 to 1.914 grade points relative to original Model B, approximately a 55% reduction. Its stronger fit depends on G1 and G2 becoming available.
2. Removing absences changes the test RMSE from 4.239 to 4.232, a negligible difference of 0.007 grade points on this split; mean CV RMSE also remains close. This provides a useful sensitivity check, not proof that absences have no value.
3. Earlier models outperform the mean baseline modestly, but their held-out R² is low. This limits their use as standalone early-warning tools.

## Practical implications

A staged support workflow could begin with voluntary conversations and non-model information before G1/G2 become available, then reconsider support after prior-period grades are recorded. A model should inform human review rather than determine eligibility, course access, or penalties.

For a descriptive illustration only, the original early model flagged 19 of 79 held-out records when predicted G3 was below 10; 12 of 26 observed sub-10 cases were flagged (recall 46.2%), and 12 of 19 flags were correct (precision 63.2%). The later model attained higher recall (96.2%) but still produced 11 false positives. These are sample-level historical classification summaries, not a deployed decision rule or a recommended operational cutoff.

- Timing matters: recorded study time and absences may not be known at the intended intervention date.
- One small held-out partition and correlated CV folds limit the precision of performance estimates.
- The observations are from an external school dataset, with no independent validation on current IU students or a future cohort.
- The original group report and dashboard use different samples/specifications; the extension's test and CV results are not directly comparable to the original adjusted R² or AIC/BIC.
- Associations do not establish causal effects or interventions that improve grades.
- Model fairness, calibration, privacy, and stakeholder oversight require separate evaluation before any real educational use.

## Reproduce

From the repository root, use a dedicated virtual environment with Python 3.11 or newer (the packages are pinned to the versions used for the saved results).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r research-extension/requirements.txt
python research-extension/validate.py
python research-extension/build_dashboard.py
open research-extension/dashboard.html
```

For Windows, activate the environment using `.venv\Scripts\activate` and open the HTML with a browser.

| File | Description |
| --- | --- |
| [validate.py](validate.py) | Fixed model specifications, split, repeated CV, test evaluation, plots |
| [outputs/holdout_metrics.csv](outputs/holdout_metrics.csv) | Held-out test metrics |
| [outputs/cv_summary.csv](outputs/cv_summary.csv) | CV means and fold standard deviations |
| [outputs/cv_folds.csv](outputs/cv_folds.csv) | All 60 fold-model scores |
| [outputs/holdout_predictions.csv](outputs/holdout_predictions.csv) | Reproducible test predictions by source row |
| [outputs/illustrative_support_flags.csv](outputs/illustrative_support_flags.csv) | Descriptive threshold illustration |
| [outputs/run_manifest.json](outputs/run_manifest.json) | Source checksum, seed, packages and model definitions |
| [dashboard.html](dashboard.html) | Self-contained interactive HTML (download/open locally) |

## Credit

The original project is a collaborative academic submission. The follow-up uses its publicly supplied data and regression specifications, and adds an independent validation and interpretation layer. The underlying dataset is the UCI Student Performance Mathematics dataset, as identified in the original course report.
