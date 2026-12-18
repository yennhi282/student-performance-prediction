"""Task 3 - Inferential Lead. Run: python Task3_Inferential_Lead.py
Requires: pandas, statsmodels, artifact_tool; student-mat.csv in ../data.
"""
from pathlib import Path
import pandas as pd
import statsmodels.formula.api as smf
from artifact_tool import Workbook, SpreadsheetFile

ROOT = Path(__file__).resolve().parent
source = ROOT.parent / 'data' / 'student-mat.csv'
if not source.exists():
    raise FileNotFoundError(f'Missing {source}')
# Detect whether source uses comma (team copy) or semicolon (UCI original).
df = pd.read_csv(source, sep=None, engine='python')
columns = ['G3', 'studytime', 'absences', 'G1', 'G2', 'failures']
missing = sorted(set(columns) - set(df.columns))
if missing:
    raise ValueError(f'Missing required columns: {missing}')
if df[columns].isna().any().any():
    raise ValueError('Required regression columns contain missing values.')
models = {
    'Model A': smf.ols('G3 ~ studytime + absences + G1 + G2 + failures', data=df).fit(),
    'Model B': smf.ols('G3 ~ studytime + absences + failures', data=df).fit(),
}
wb = Workbook.create()
for name, model in models.items():
    sheet = wb.worksheets.add(name)
    sheet.merge_cells('A1:E1')
    sheet.get_range('A1').values = [[f'{name} | OLS regression results']]
    sheet.get_range('A2:E2').values = [['Source: student-mat.csv', 'N', int(model.nobs), 'Dependent variable', 'G3']]
    sheet.get_range('A3:E3').values = [['R-squared', float(model.rsquared), 'Adjusted R-squared', float(model.rsquared_adj), None]]
    sheet.get_range('A5:E5').values = [['Variable', 'Coefficient (beta)', 'p-value', '95% CI lower', '95% CI upper']]
    ci = model.conf_int(alpha=0.05)
    rows = [[str(k), float(model.params[k]), float(model.pvalues[k]), float(ci.loc[k, 0]), float(ci.loc[k, 1])] for k in model.params.index]
    sheet.get_range(f'A6:E{5+len(rows)}').values = rows
    sheet.get_range('A1:E1').format = {'fill':'#17324F','font':{'bold':True,'color':'#FFFFFF','size':15},'row_height':32}
    sheet.get_range('A5:E5').format = {'fill':'#176B78','font':{'bold':True,'color':'#FFFFFF'},'row_height':28}
    sheet.get_range('A2:E3').format.row_height = 25
    sheet.get_range('A1:A18').format.column_width = 24
    sheet.get_range('B1:E18').format.column_width = 22
    sheet.get_range('B6:E15').set_number_format('0.000000')
    sheet.get_range('B3').set_number_format('0.0000')
    sheet.get_range('D3').set_number_format('0.0000')
    sheet.freeze_panes.freeze_rows(5)
    sheet.get_range(f'C6:C{5+len(rows)}').conditional_formats.add_cell_is({'operator':'lessThan','formula':0.05,'format':{'font':{'color':'#0C7A52','bold':True}}})
    sheet.get_range('A17').values = [['OLS 95% confidence intervals use conventional standard errors.']]
    sheet.get_range('A18').values = [['Significance threshold: p < 0.05; unrounded numerical values are retained.']]
    print(f'\n{name} (N={int(model.nobs)}, R²={model.rsquared:.6f}, adjusted R²={model.rsquared_adj:.6f})')
    print(pd.DataFrame(rows, columns=['Variable','Coefficient','p-value','CI lower','CI upper']).to_string(index=False))
comparison = wb.worksheets.add('Comparison')
comparison.get_range('A1:D1').values = [['Model', 'N', 'R-squared', 'Adjusted R-squared']]
comparison.get_range('A2:D3').values = [[name, int(m.nobs), float(m.rsquared), float(m.rsquared_adj)] for name,m in models.items()]
comparison.get_range('A1:D1').format = {'fill':'#17324F','font':{'bold':True,'color':'#FFFFFF'}}
comparison.get_range('A1:D3').format.column_width = 26
comparison.get_range('C2:D3').set_number_format('0.0000')
out = ROOT.parent / 'results' / 'generated' / 'Task3_Model_A_B_Results.xlsx'
out.parent.mkdir(parents=True, exist_ok=True)
SpreadsheetFile.export_xlsx(wb).save(str(out))
print(f'\nSaved: {out}')
