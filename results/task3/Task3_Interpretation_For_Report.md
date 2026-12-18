# TASK 3 — INFERENTIAL LEAD

Project: Which factors predict higher student grades?  
Dataset: Team-supplied student-mat.csv (UCI Student Performance, Mathematics), 395 observations, 33 columns.  
Method: Ordinary Least Squares (OLS) regression using Python statsmodels.  
Outcome: G3 (final grade, 0–20).  
Significance level: α \= 0.05. Confidence intervals: 95%, conventional OLS standard errors.

## Model specification

Model A: `G3 ~ studytime + absences + G1 + G2 + failures`  
Model B: `G3 ~ studytime + absences + failures`

## Model A — With G1/G2

| Variable | Coefficient (β) | p-value | 95% CI lower | 95% CI upper |
| :---- | ----: | ----: | ----: | ----: |
| Intercept | \-1.44276 | 0.00093 | \-2.29303 | \-0.59248 |
| studytime | \-0.17817 | 0.12918 | \-0.40853 | 0.05220 |
| absences | 0.03664 | 0.00253 | 0.01294 | 0.06034 |
| G1 | 0.14996 | 0.00751 | 0.04025 | 0.25968 |
| G2 | 0.97726 | \<0.00001 | 0.88065 | 1.07387 |
| failures | \-0.28377 | 0.04397 | \-0.55984 | \-0.00771 |

N \= 395; R² \= 0.828711; adjusted R² \= 0.826509.

## Model B — Without G1/G2

| Variable | Coefficient (β) | p-value | 95% CI lower | 95% CI upper |
| :---- | ----: | ----: | ----: | ----: |
| Intercept | 10.51722 | \<0.00001 | 9.29393 | 11.74051 |
| studytime | 0.21579 | 0.40910 | \-0.29761 | 0.72918 |
| absences | 0.03406 | 0.20826 | \-0.01907 | 0.08719 |
| failures | \-2.20152 | \<0.00001 | \-2.78094 | \-1.62210 |

N \= 395; R² \= 0.134697; adjusted R² \= 0.128058.

## Report-ready interpretation (English)

Two multiple linear regression models were estimated to examine factors associated with students' final mathematics grades (G3). Model A included study time, absences, previous failures, and prior grades (G1 and G2), whereas Model B excluded G1 and G2 to examine the explanatory value of information available earlier in the academic year. Both models used 395 observations.

Model A explained 82.87% of the observed variation in G3 (R² \= 0.8287). Holding the other included variables constant, G2 was positively associated with G3 (β \= 0.9773, p \< 0.001, 95% CI \[0.8807, 1.0739\]), as was G1 (β \= 0.1500, p \= 0.0075, 95% CI \[0.0403, 0.2597\]). The coefficient for previous failures was negative (β \= −0.2838, p \= 0.0440). Absences had a small positive conditional association (β \= 0.0366, p \= 0.0025); this should not be interpreted as evidence that missing classes improves performance. Study time was not statistically significant (p \= 0.1292).

Model B explained only 13.47% of the observed variation in G3 (R² \= 0.1347). Previous failures were negatively associated with final grades (β \= −2.2015, p \< 0.001, 95% CI \[−2.7809, −1.6221\]), while study time and absences were not statistically significant at the 5% level. The 69.40 percentage-point difference in in-sample R² indicates that including prior grades substantially improves explanatory fit. However, R² measures in-sample fit rather than out-of-sample predictive accuracy; validation on held-out data would be required to establish forecasting performance.

## Diễn giải ngắn bằng tiếng Việt

- Model A giải thích 82,87% biến thiên G3; Model B giải thích 13,47%.  
- Khi giữ các biến khác không đổi, G2 tăng 1 điểm gắn với G3 cao hơn trung bình 0,9773 điểm trong Model A.  
- Model B: mỗi lần rớt môn trước đó tăng thêm 1 lần gắn với G3 thấp hơn trung bình 2,2015 điểm, CI 95% \[−2,7809; −1,6221\].  
- `studytime` không có ý nghĩa thống kê ở mức 5% trong cả hai mô hình.  
- Dấu dương của `absences` trong Model A chỉ là tương quan có điều kiện, không cho phép kết luận nghỉ học giúp tăng điểm.  
- Kết quả là liên hệ thống kê, không chứng minh quan hệ nhân quả. R² không phải độ chính xác dự báo trên dữ liệu mới.

## Handoff to teammates

- **Task 4 (Model Checker):** Reuse the same fitted Model A and Model B to calculate AIC/BIC, residual tests, and VIF.  
- **Task 5 (Inferential writer):** Use coefficients, p-values, and confidence intervals from the Excel tables; note 95% CI is about the population regression coefficient, not a prediction interval for an individual student.  
- **Task 6 (Results/discussion):** Compare in-sample R² and discuss early-prediction limitations and the conditional positive coefficient for absences.

## Reproducibility

Run `python Task3_Inferential_Lead.py` in the folder containing `student-mat.csv`. Required Python packages: `pandas`, `statsmodels`, `artifact_tool`. The script detects either comma- or semicolon-delimited CSV and exports `Task3_Model_A_B_Results.xlsx`.