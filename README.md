# Early Prediction of Students' Final Academic Performance

**The Impact of Study Habits, Absences, and Past Grades**

Statistics course group project · Department of Mathematics, International University (VNU-HCM) · December 2026.

## Research objective

Investigate factors associated with final mathematics grades (G3, 0–20) and compare a regression model that includes prior-period grades with a model that excludes them, to explore the accuracy-versus-timing trade-off in early academic support.

## Dataset and descriptive results

The team-supplied Mathematics subset of the UCI Student Performance dataset contains **395 observations and 33 variables**. The mean final grade is approximately **10.42/20**; 265 students scored at least 10, and 130 scored below 10 (32.91%).

![Descriptive statistics and final-grade distribution](results/dashboard/descriptive-statistics.png)

## Statistical analysis

| Full-sample OLS (Task 3, N = 395) | Model A | Model B |
| --- | ---: | ---: |
| Includes G1 and G2 | Yes | No |
| R-squared | 0.828711 | 0.134697 |
| Adjusted R-squared | 0.826509 | 0.128058 |

- Model A: `G3 ~ studytime + absences + G1 + G2 + failures`
- Model B: `G3 ~ studytime + absences + failures`

Prior grades improve in-sample explanatory fit. Past failures have a significant negative association with G3 in the early model; study time and absences are not significant at the 5% level in that model.

Task 4 checks model fit (AIC/BIC), residual normality, heteroscedasticity, multicollinearity (VIF), and the difference in mean G3 by gender using the filtered sample (G3 > 0). The separately captured dashboard uses additional predictors and the same 357-observation filter.

![Dashboard comparison, filtered sample; different model specification](results/dashboard/model-comparison.png)

## Repository structure

| Folder | Contents |
| --- | --- |
| [data/](data/) | Mathematics data (one canonical copy) |
| [sql/](sql/) | Original MySQL database setup |
| [analysis/](analysis/) | Inferential Python script, portable variant, diagnostics notebook |
| [results/task3/](results/task3/) | Original regression workbook, run output, and interpretation |
| [results/task4/](results/task4/) | Original diagnostics workbook |
| [results/dashboard/](results/dashboard/) | Original dashboard screenshots |
| [reports/](reports/) | Public report copy with personal identifiers removed |

## Reproduce analysis locally

From the repository root, with Python 3 installed:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis/Task3_Portable.py
jupyter notebook analysis/Task4.ipynb
```

The portable script exports a fresh workbook in `results/generated/`; the submitted workbooks remain unchanged. The original Task 3 script uses the separate `artifact_tool` dependency. The notebook's original Google Drive path was replaced with a repository-relative path; Colab-specific identifiers were removed.

## Interpretation and limitations

- Full-sample Task 3 and filtered Task 4 use different samples (395 and 357). The dashboard additionally uses a different set of predictors. Therefore their R-squared and information criteria should not be treated as directly interchangeable.
- The submitted report mentions 649 records in its abstract and introduction; the supplied Mathematics CSV actually contains 395 records. The report's filtered dashboard figures are retained as originally submitted, not presented as full-sample estimates.
- R-squared describes in-sample model fit, not validated predictive accuracy. Held-out validation is needed.
- Associations are not causal. Residual heteroscedasticity and multicollinearity require caution. Excluding zero grades may bias findings.
- Absences must be measured within a genuinely early observation window to serve an early-warning system; the supplied dataset does not establish such timing.

<!-- research-extension:start -->
## Independent portfolio extension · Out-of-sample validation

<!-- yenii-live-dashboard -->
**[Open the live interactive research dashboard](https://yennhi282.github.io/EARLY-PREDICTION-OF-STUDENTS-FINAL-ACADEMIC-PERFORMANCE-THE-IMPACT-OF-STUDY-HABITS-ABSENCES-AND-/)**


Yenii's original team contribution focused on **Task 3 — Inferential Statistics / OLS regression**. This independently documented follow-up, built with AI-assisted coding, preserves the collaborative submission while adding a reproducible predictive-evaluation layer.

Four fixed models are evaluated with repeated 5-fold cross-validation on 316 training observations and a separate 79-observation held-out test set. All 395 records, including zero final grades, are retained.

| Held-out test | RMSE ↓ | MAE ↓ | R² ↑ |
| --- | ---: | ---: | ---: |
| Mean baseline | 4.509 | 3.445 | -0.006 |
| Early without absences | 4.232 | 3.254 | 0.114 |
| Original early Model B | 4.239 | 3.287 | 0.111 |
| Original later Model A | 1.914 | 1.257 | 0.819 |

![Independent validation RMSE comparison](research-extension/figures/validation_rmse.png)

Later Model A lowers test error substantially but depends on G1 and G2. Removing absences barely changes early-model error on this dataset; this helps distinguish genuinely early information from potentially retrospective records. Results do not establish causal effects or operational readiness.

- [Read the extension methodology, findings, limitations and individual contribution](research-extension/README.md)
- [Interactive dashboard HTML (download and open locally)](research-extension/dashboard.html)
- [Reproducible validation code](research-extension/validate.py)
<!-- research-extension:end -->

## Source and credit

Data source: UCI Machine Learning Repository, Student Performance dataset (Mathematics subset, as identified in the course report). This repository archives a collaborative course project, not a sole-authored publication. Personal identifiers are omitted from the public report copy.
