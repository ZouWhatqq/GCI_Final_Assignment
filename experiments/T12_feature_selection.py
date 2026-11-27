"""T12 — Feature selection: ตัด feature ตาม importance / correlation แล้ว AUC ดีขึ้นไหม (เลือกใน train fold)."""
import numpy as np, pandas as pd, lightgbm as lgb
from common import load, setup_print, ROOT, SEED
from features import make_features
from cvlib import cv_lgb, to_lgb, lift10, LGB_PARAMS
setup_print()
_, _, raw = load(); y = raw.churn.values
X = to_lgb(make_features(raw))
glob_imp = pd.read_csv(ROOT / "output/predictions/T03_importance.csv", index_col=0).iloc[:, 0]   # importance from ALL data (T03)
clusters = pd.read_csv(ROOT / "output/predictions/T10_clusters.csv", index_col=0).iloc[:, 0]
mi = pd.read_csv(ROOT / "output/predictions/T10_target_corr.csv", index_col=0)["MI"]

def topk_infold(k):
    def f(Xtr, ytr, Xva):
        m = lgb.LGBMClassifier(**{**LGB_PARAMS, "n_estimators": 400}).fit(Xtr, ytr)   # importance learned on train fold only
        keep = pd.Series(m.booster_.feature_importance("gain"), index=Xtr.columns).nlargest(k).index
        return Xtr[keep], ytr, Xva[keep]
    return f
def fixed_cols(cols):
    return lambda Xtr, ytr, Xva: (Xtr[cols], ytr, Xva[cols])
# correlation pruning: keep 1 feature per cluster (highest MI); clusters are label-free -> no leakage
rep = mi.reindex(clusters.index).groupby(clusters).idxmax()
pruned_num = [c for c in clusters.index if clusters[c] not in rep.index or c in rep.values]
pruned_num = list(dict.fromkeys(rep.values.tolist() + [c for c in clusters.index if (clusters == clusters[c]).sum() == 1]))
cats = X.select_dtypes("category").columns.tolist()
rows = []
def add(name, hook):
    r = cv_lgb(X, y, hook); rows.append(dict(variant=name, auc=r["auc"], fold_std=r["std"], top10_churn=lift10(y, r["oof"]))); print(rows[-1])
add(f"all features ({X.shape[1]})", None)
for k in [10, 20, 30, 50]:
    add(f"top-{k} by importance (in-fold)", topk_infold(k))
add(f"top-20 by importance from ALL data (leaky)", fixed_cols(glob_imp.nlargest(20).index.tolist()))
add(f"corr-pruned: 1 per cluster ({len(pruned_num)} num + {len(cats)} cat)", fixed_cols(pruned_num + cats))
add("drop EDA-threshold flags (contract_window, eqp_over_1y)", fixed_cols([c for c in X.columns if c not in ["contract_window", "eqp_over_1y"]]))
T = pd.DataFrame(rows); T["diff_vs_all"] = T.auc - T.auc.iloc[0]
print("\n", T.round(4).to_string(index=False)); T.to_csv(ROOT / "output/predictions/T12_selection.csv", index=False)
