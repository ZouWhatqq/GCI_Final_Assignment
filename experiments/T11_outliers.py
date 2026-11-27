"""T11 — Outlier: ตัด/ลดค่าสุดโต่งแล้วผลเปลี่ยนไหม (LightGBM + LogReg), ทุกอย่าง fit ใน train fold."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from common import load, setup_print, ROOT
from features import make_features
from cvlib import cv_lgb, to_lgb, lift10
setup_print()
_, _, raw = load(); y = raw.churn.values
X = to_lgb(make_features(raw)); nums = X.select_dtypes("number").columns
KEY = ["rev_Mean", "mou_Mean", "totmrc_Mean", "ovrrev_Mean", "roam_Mean", "change_mou", "change_rev", "custcare_Mean",
       "drop_blk_Mean", "uniqsubs", "eqpdays", "hnd_price", "totrev", "avgrev"]

# drill-down first: who are the outliers and do they churn differently?
q999 = X[KEY].quantile(.999); flag = (X[KEY] > q999).any(axis=1)
Q1, Q3 = X[KEY].quantile(.25), X[KEY].quantile(.75); iqr_flag = ((X[KEY] < Q1 - 3 * (Q3 - Q1)) | (X[KEY] > Q3 + 3 * (Q3 - Q1))).any(axis=1)
print(f"rows with any KEY > p99.9: {flag.sum()} ({flag.mean():.2%}) churn {y[flag].mean():.3f} vs rest {y[~flag].mean():.3f}")
print(f"rows with any KEY outside 3*IQR: {iqr_flag.sum()} ({iqr_flag.mean():.2%}) churn {y[iqr_flag].mean():.3f} vs rest {y[~iqr_flag].mean():.3f}")
print("3*IQR flags per column:", ((X[KEY] < Q1 - 3 * (Q3 - Q1)) | (X[KEY] > Q3 + 3 * (Q3 - Q1))).sum().sort_values(ascending=False).head(8).to_dict())

def winsor(lo, hi):
    def f(Xtr, ytr, Xva):
        a, b = Xtr[nums].quantile(lo), Xtr[nums].quantile(hi)
        Xtr = Xtr.copy(); Xva = Xva.copy()
        Xtr[nums] = Xtr[nums].clip(a, b, axis=1); Xva[nums] = Xva[nums].clip(a, b, axis=1)
        return Xtr, ytr, Xva
    return f
def drop_rows(method):
    def f(Xtr, ytr, Xva):
        if method == "p999":
            m = (Xtr[KEY] > Xtr[KEY].quantile(.999)).any(axis=1)
        else:
            q1, q3 = Xtr[KEY].quantile(.25), Xtr[KEY].quantile(.75)
            m = ((Xtr[KEY] < q1 - 3 * (q3 - q1)) | (Xtr[KEY] > q3 + 3 * (q3 - q1))).any(axis=1)
        return Xtr[~m.values], ytr[~m.values], Xva      # validation keeps ALL rows (real customers can't be dropped)
    return f
rows = []
for name, hook in [("baseline (no treatment)", None), ("winsorize 1%/99% in-fold", winsor(.01, .99)), ("winsorize 0.1%/99.9% in-fold", winsor(.001, .999)),
                   ("drop train rows > p99.9", drop_rows("p999")), ("drop train rows outside 3*IQR", drop_rows("iqr"))]:
    r = cv_lgb(X, y, hook)
    rows.append(dict(variant=name, auc=r["auc"], fold_std=r["std"], top10_churn=lift10(y, r["oof"]),
                     auc_on_outliers=roc_auc_score(y[flag], r["oof"][flag]), auc_on_normal=roc_auc_score(y[~flag], r["oof"][~flag])))
    print(rows[-1])
T = pd.DataFrame(rows); T["diff_vs_base"] = T.auc - T.auc.iloc[0]
print("\n", T.round(4).to_string(index=False)); T.to_csv(ROOT / "output/predictions/T11_outliers.csv", index=False)
