"""Build a self-contained HTML dashboard from the saved validation outputs."""
import json
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
out = HERE / "outputs"
manifest = json.loads((out / "run_manifest.json").read_text())
def rows(name):
    return json.loads(pd.read_csv(out/f"{name}.csv").to_json(orient="records",double_precision=10))
data = {
    "manifest": manifest, "holdout": rows("holdout_metrics"), "cv": rows("cv_summary"),
    "predictions": rows("holdout_predictions"), "flags": rows("illustrative_support_flags")
}
template = (HERE / "dashboard_template.html").read_text()
(HERE / "dashboard.html").write_text(template.replace("__VALIDATION_DATA__",json.dumps(data,ensure_ascii=False).replace("</","<\\/")))
print("Built", HERE/"dashboard.html")
