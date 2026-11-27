"""T09 — แก้ leakage: clip quantile ใน LogReg ต้อง fit ใน train fold เท่านั้น + drill-up หา global statistics อื่น."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from common import load, setup_print
from features import make_features
from cvlib import SKF, QuantileClipper
setup_print()
_, _, raw = load(); y = raw.churn.values
DROP = ["Customer_ID", "churn", "ethnic"]

def run(df, leaky):
    X = df.drop(columns=DROP)
    cats = X.select_dtypes("object").columns.tolist(); nums = [c for c in X if c not in cats]
    if leaky:  # T03 version: quantiles from the full data set
        X[nums] = X[nums].clip(X[nums].quantile(.01), X[nums].quantile(.99), axis=1)
        num_pipe = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    else:      # fixed: clipper learns quantiles inside each train fold
        num_pipe = make_pipeline(QuantileClipper(), SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    ct = make_column_transformer((num_pipe, nums),
        (make_pipeline(SimpleImputer(strategy="constant", fill_value="MISSING"), OneHotEncoder(handle_unknown="ignore", min_frequency=200)), cats))
    oof = np.zeros(len(X)); f = []
    for tr, va in SKF.split(X, y):
        m = make_pipeline(ct, LogisticRegression(C=0.1, max_iter=3000)).fit(X.iloc[tr], y[tr])
        oof[va] = m.predict_proba(X.iloc[va])[:, 1]; f.append(roc_auc_score(y[va], oof[va]))
    return roc_auc_score(y, oof), np.std(f), oof

fe = make_features(raw)
for name, df in [("raw", raw), ("+FE", fe)]:
    a1, s1, o1 = run(df, leaky=True); a2, s2, o2 = run(df, leaky=False)
    print(f"LogReg {name:4s} leaky(T03) AUC {a1:.4f} (std {s1:.4f}) | fixed AUC {a2:.4f} (std {s2:.4f}) | diff {a2 - a1:+.5f} | max |p diff| {np.abs(o1 - o2).max():.4f}")
    if name == "+FE": pd.DataFrame({"Customer_ID": raw.Customer_ID, "p_lr_fe_fixed": o2}).to_csv("../output/predictions/T09_lr_oof.csv", index=False)
