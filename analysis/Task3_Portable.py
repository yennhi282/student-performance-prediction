"""Reproduce the Task 3 OLS estimates using standard Python packages.

The submitted workbook is preserved under results/task3. This script writes
a fresh workbook under results/generated, without changing submitted results.
"""
from pathlib import Path
import pandas as pd
import statsmodels.formula.api as smf

root = Path(__file__).resolve().parent.parent
df = pd.read_csv(root / "data/student-mat.csv")
required = ["G3", "studytime", "absences", "G1", "G2", "failures"]
assert not df[required].isna().any().any(), "Missing regression values"
formulas = {
    "Model A": "G3 ~ studytime + absences + G1 + G2 + failures",
    "Model B": "G3 ~ studytime + absences + failures",
}
out = root / "results/generated/Task3_Portable_Results.xlsx"
out.parent.mkdir(parents=True, exist_ok=True)
summary = []
with pd.ExcelWriter(out, engine="openpyxl") as writer:
    for name, formula in formulas.items():
        model = smf.ols(formula, data=df).fit()
        ci = model.conf_int()
        table = pd.DataFrame({
            "coefficient": model.params,
            "p_value": model.pvalues,
            "CI_95_lower": ci[0],
            "CI_95_upper": ci[1],
        })
        table.to_excel(writer, sheet_name=name, index_label="variable")
        summary.append({"model": name, "N": int(model.nobs), "R_squared": model.rsquared,
                        "adjusted_R_squared": model.rsquared_adj, "AIC": model.aic, "BIC": model.bic})
        print(model.summary())
    pd.DataFrame(summary).to_excel(writer, sheet_name="Comparison", index=False)
print(f"Saved {out}")
