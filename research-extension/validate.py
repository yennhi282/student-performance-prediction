"""Reproducible independent validation of the original student performance models."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, RepeatedKFold
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

HERE = Path(__file__).resolve().parent
SEED = 2026
SPECS = {
    "Mean baseline": ["studytime"],
    "Early / no absences": ["studytime", "failures"],
    "Early / original B": ["studytime", "absences", "failures"],
    "Later / original A": ["studytime", "absences", "G1", "G2", "failures"],
}
COLORS = ["#94a3b8", "#bc846c", "#705493", "#247c82"]

def model(name):
    return DummyRegressor(strategy="mean") if name == "Mean baseline" else LinearRegression()

def scores(y, pred):
    return {
        "RMSE": float(np.sqrt(mean_squared_error(y, pred))),
        "MAE": float(mean_absolute_error(y, pred)),
        "R2": float(r2_score(y, pred)),
    }

def support_metrics(y, pred):
    # Illustrative flag for support review only, not an automated decision.
    true = np.asarray(y) < 10
    flag = np.asarray(pred) < 10
    tp, fp, fn = np.sum(true & flag), np.sum(~true & flag), np.sum(true & ~flag)
    return {
        "actual_below_10": int(true.sum()), "flagged_below_10": int(flag.sum()),
        "true_positive": int(tp), "false_positive": int(fp), "false_negative": int(fn),
        "precision": float(tp/(tp+fp)) if tp+fp else None,
        "recall": float(tp/(tp+fn)) if tp+fn else None,
    }

def draw_plots(holdout, cv_summary, preds, out):
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10, "axes.spines.top":False, "axes.spines.right":False,
                         "axes.labelcolor":"#344054", "xtick.color":"#344054", "ytick.color":"#344054",
                         "axes.titleweight":"bold", "axes.titlecolor":"#172636", "figure.facecolor":"white"})
    names = list(SPECS)
    labels = ["Mean baseline", "Early without absences", "Early Model B", "Later Model A"]
    h = holdout.set_index("model").loc[names]
    c = cv_summary.set_index("model").loc[names]
    fig, ax = plt.subplots(figsize=(10, 5))
    y = np.arange(len(names))
    ax.barh(y+.18,h["RMSE"],height=.32,color=COLORS,label="Held-out test")
    ax.barh(y-.18,c["RMSE_mean"],xerr=c["RMSE_sd"],height=.32,color=COLORS,alpha=.37,label="Repeated CV mean ± fold SD")
    ax.set_yticks(y,labels)
    ax.invert_yaxis(); ax.set_xlabel("RMSE (grade points; lower is better)")
    ax.set_title("Out-of-sample prediction error"); ax.grid(axis="x",alpha=.18); ax.set_axisbelow(True)
    for iy,val in enumerate(h["RMSE"]): ax.text(val+.05,iy+.18,f"{val:.2f}",va="center",fontsize=10)
    ax.set_xlim(0,max(6.1,float(h.RMSE.max())+.65,float((c.RMSE_mean+c.RMSE_sd).max())+.65))
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.16),ncol=2,frameon=False)
    fig.subplots_adjust(left=.25,right=.96,top=.88,bottom=.25)
    fig.savefig(out/"validation_rmse.png",dpi=180);plt.close(fig)

    fig,axs=plt.subplots(1,2,figsize=(10,4.8),sharex=True,sharey=True)
    for ax,name,color,title in zip(axs,["Early / original B","Later / original A"],COLORS[2:],["Early Model B","Later Model A"]):
        ax.scatter(preds["actual_G3"],preds[name],alpha=.68,s=32,color=color,edgecolors="white",linewidth=.35)
        limits=[min(-1,preds[name].min()-1),max(21,preds[name].max()+1)]
        ax.plot(limits,limits,linestyle="--",color="#64748b",lw=1)
        ax.set_title(title);ax.set_xlabel("Observed final grade (G3)")
        ax.set_xticks([0,5,10,15,20]);ax.set_yticks([0,5,10,15,20]);ax.grid(alpha=.14);ax.set_axisbelow(True)
        ax.text(.04,.95,f"Test R² = {h.loc[name,'R2']:.3f}\nRMSE = {h.loc[name,'RMSE']:.2f}",transform=ax.transAxes,va="top",
                bbox=dict(facecolor="white",alpha=.9,edgecolor="none"))
    overall_min=min(-1,preds[["Early / original B","Later / original A"]].min().min()-1)
    overall_max=max(21,preds[["Early / original B","Later / original A"]].max().max()+1)
    axs[0].set(xlim=(overall_min,overall_max),ylim=(overall_min,overall_max),ylabel="Predicted final grade")
    fig.suptitle("Observed vs. predicted final grades · held-out students",fontsize=13,fontweight="bold")
    fig.tight_layout(rect=(0,0,1,.92));fig.savefig(out/"observed_vs_predicted.png",dpi=180);plt.close(fig)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=HERE.parent/"data/student-mat.csv")
    p.add_argument("--output",type=Path,default=HERE/"outputs")
    p.add_argument("--figures",type=Path,default=HERE/"figures")
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);a.figures.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(a.data)
    columns=["G3",*sorted(set().union(*SPECS.values()))]
    assert len(df)==395 and len(df.columns)==33, "Unexpected dataset shape"
    assert not df[columns].isna().any().any(), "Missing model values"
    assert df.G3.between(0,20).all(), "Unexpected final grade"
    train,test=train_test_split(np.arange(len(df)),test_size=.2,random_state=SEED,stratify=df.G3.lt(10))
    assert not set(train)&set(test) and len(train)+len(test)==len(df)
    df_train,df_test=df.iloc[train],df.iloc[test]
    folds=list(RepeatedKFold(n_splits=5,n_repeats=3,random_state=SEED).split(df_train))
    cv=[];hold=[];flags=[]
    predictions=pd.DataFrame({"source_row":test,"actual_G3":df_test.G3.to_numpy()})
    for name,cols in SPECS.items():
        for i,(tr,va) in enumerate(folds,1):
            # Each fixed model is fit only on its fold's training observations.
            m=model(name)
            m.fit(df_train.iloc[tr][cols],df_train.iloc[tr].G3)
            y=df_train.iloc[va].G3
            cv.append({"model":name,"repeat":(i-1)//5+1,"fold":(i-1)%5+1,
                       "validation_n":len(va),**scores(y,m.predict(df_train.iloc[va][cols]))})
        m=model(name).fit(df_train[cols],df_train.G3)
        pred=m.predict(df_test[cols])
        predictions[name]=pred
        hold.append({"model":name,"train_n":len(train),"test_n":len(test),**scores(df_test.G3,pred)})
        flags.append({"model":name,**support_metrics(df_test.G3,pred)})
    cv=pd.DataFrame(cv)
    hold=pd.DataFrame(hold)
    flags=pd.DataFrame(flags)
    summary=cv.groupby("model",sort=False).agg(
        RMSE_mean=("RMSE","mean"),RMSE_sd=("RMSE","std"),
        MAE_mean=("MAE","mean"),MAE_sd=("MAE","std"),
        R2_mean=("R2","mean"),R2_sd=("R2","std")).reset_index()
    assert len(cv)==60 and len(hold)==4 and len(predictions)==79
    for frame,name in [(cv,"cv_folds"),(summary,"cv_summary"),(hold,"holdout_metrics"),(flags,"illustrative_support_flags"),(predictions,"holdout_predictions")]:
        frame.to_csv(a.output/f"{name}.csv",index=False,float_format="%.10f")
    manifest={"seed":SEED,"dataset_sha256":hashlib.sha256(a.data.read_bytes()).hexdigest(),"observations":len(df),
              "variables":len(df.columns),"train_n":len(train),"test_n":len(test),"cv_splits":5,"cv_repeats":3,
              "y_lt_10":int(df.G3.lt(10).sum()),"g3_zero":int(df.G3.eq(0).sum()),
              "test_below_10":int(df_test.G3.lt(10).sum()),"models":SPECS,
              "versions":{"numpy":np.__version__,"pandas":pd.__version__,"scikit-learn":sklearn.__version__,"matplotlib":matplotlib.__version__}}
    (a.output/"run_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    draw_plots(hold,summary,predictions,a.figures)
    print(hold.round(4).to_string(index=False))
    print(summary.round(4).to_string(index=False))
    print(flags.to_string(index=False))

if __name__=="__main__":
    main()
