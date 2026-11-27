"""T07 — อธิบายโมเดล: SHAP (LightGBM pred_contrib) ระดับภาพรวม + เหตุผลรายคน."""
import numpy as np, pandas as pd, lightgbm as lgb
from common import load, setup_print, ROOT, SEED
from features import make_features
setup_print()
_, _, raw = load()
d = make_features(raw)
X = d.drop(columns=["Customer_ID", "churn", "ethnic"])
for c in X.select_dtypes("object"): X[c] = X[c].astype("category")
y = d.churn.values
m = lgb.LGBMClassifier(n_estimators=430, learning_rate=0.03, num_leaves=63, min_child_samples=50, colsample_bytree=0.7,
                       subsample=0.8, subsample_freq=1, reg_lambda=1.0, random_state=SEED, n_jobs=4, verbose=-1).fit(X, y)
S = pd.DataFrame(m.predict(X, pred_contrib=True)[:, :-1], columns=X.columns)
imp = S.abs().mean().sort_values(ascending=False)
print("mean |SHAP| top 20:\n", (imp / imp.sum()).head(20).round(4).to_string())
groups = {
    "Handset (age/price/capability)": ["eqpdays", "eqp_age_ratio", "eqp_over_1y", "hnd_price", "hnd_webcap", "refurb_new", "dualband", "phones", "models"],
    "Contract stage (tenure)": ["months", "contract_window"],
    "Usage trend (declining use)": ["mou_trend3", "mou_trend6", "rev_trend3", "mou_vs_life", "change_mou", "change_rev", "usage_missing"],
    "Plan fit / billing": ["mrc_share", "overage_share", "totmrc_Mean", "ovrrev_Mean", "ovrmou_Mean", "vceovr_Mean", "datovr_Mean", "rev_per_min", "rev_Mean", "avgrev", "avg3rev", "avg6rev", "adjrev", "totrev"],
    "Network quality": ["drop_rate", "complete_rate", "drop_vce_Mean", "blck_vce_Mean", "drop_blk_Mean", "unan_vce_Mean", "drop_dat_Mean", "blck_dat_Mean"],
    "Customer care contact": ["custcare_Mean", "ccrndmou_Mean", "cc_mou_Mean", "cc_per_call"],
    "Credit / account": ["crclscod", "asl_flag", "uniqsubs", "actvsubs", "subs_active_ratio", "creditcd"],
    "Region": ["area"],
}
used = set(sum(groups.values(), []))
groups["Other usage volume & demographics"] = [c for c in X.columns if c not in used]
G = pd.Series({k: S[v].abs().sum(axis=1).mean() for k, v in groups.items()}).sort_values(ascending=False)
print("\nshare of explanation by driver group:\n", (G / G.sum()).round(3).to_string())
actionable = {"Handset (age/price/capability)", "Contract stage (tenure)", "Usage trend (declining use)", "Plan fit / billing", "Customer care contact", "Network quality"}
print("actionable share:", round(G[[g for g in G.index if g in actionable]].sum() / G.sum(), 3))
# per-customer top reason (positive push toward churn) among top-15% risk
p = m.predict_proba(X)[:, 1]; top = p >= np.quantile(p, 0.85)
GS = pd.DataFrame({k: S[v].sum(axis=1) for k, v in groups.items()})
reason = GS[top].drop(columns=["Other usage volume & demographics", "Region", "Credit / account"]).idxmax(axis=1)
print("\nmain actionable reason among top-15% risk customers:\n", reason.value_counts(normalize=True).round(3).to_string())
# dependence: mean SHAP by eqpdays / months bins
for c, bins in [("eqpdays", [-1, 180, 270, 365, 540, 730, 2000]), ("months", [5, 9, 10, 11, 12, 13, 18, 24, 61]), ("mou_trend3", [0, .5, .8, 1, 1.2, 2, 1e9])]:
    print(f"\nmean SHAP by {c}:", S[c].groupby(pd.cut(X[c], bins), observed=True).mean().round(3).to_dict())
(G / G.sum()).to_csv(ROOT / "output/predictions/T07_driver_groups.csv"); (imp / imp.sum()).to_csv(ROOT / "output/predictions/T07_shap_imp.csv")
reason.value_counts().to_csv(ROOT / "output/predictions/T07_reasons.csv")
