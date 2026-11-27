"""T10b — MI vs SHAP แบบเต็ม: ทุก feature (รวมหมวดหมู่), ข้อมูลทั้ง 100k, เช็คความนิ่งของ MI (2 seeds)."""
import numpy as np, pandas as pd
from sklearn.feature_selection import mutual_info_classif
from common import load, setup_print, ROOT
from features import make_features
setup_print()
_, _, raw = load()
d = make_features(raw)
X = d.drop(columns=["Customer_ID", "churn", "ethnic"]); y = d.churn.values
cats = X.select_dtypes("object").columns
for c in cats: X[c] = X[c].astype("category").cat.codes          # NaN -> -1 (own category)
X = X.fillna(X.median()); disc = np.isin(X.columns, cats)
mi = pd.DataFrame({f"MI_s{s}": mutual_info_classif(X, y, discrete_features=disc, random_state=s, n_neighbors=5) for s in [0, 1]}, index=X.columns)
mi["MI"] = mi.mean(axis=1)
shap = pd.read_csv(ROOT / "output/predictions/T07_shap_imp.csv", index_col=0).iloc[:, 0]
t = pd.read_csv(ROOT / "output/predictions/T10_target_corr.csv", index_col=0)
T = pd.DataFrame({"MI": mi.MI, "SHAP": shap.reindex(mi.index), "spearman": t.spearman.reindex(mi.index).abs()})
T["MI_rank"] = T.MI.rank(ascending=False); T["SHAP_rank"] = T.SHAP.rank(ascending=False); T["corr_rank"] = T.spearman.rank(ascending=False)
print("MI stability across seeds (Spearman of rankings):", round(mi.MI_s0.corr(mi.MI_s1, method="spearman"), 3))
print("rank agreement with SHAP: MI", round(T.MI_rank.corr(T.SHAP_rank, method="spearman"), 3), "| |spearman corr| (numeric only)", round(T.corr_rank.corr(T.SHAP_rank, method="spearman"), 3))
top = lambda col, k=20: set(T[col].nlargest(k).index)
print(f"overlap of top-20: MI∩SHAP {len(top('MI') & top('SHAP'))} | corr∩SHAP {len(top('spearman') & top('SHAP'))}")
print("\nTop 20 SHAP with MI / corr ranks:\n", T.sort_values("SHAP_rank").head(20)[["SHAP", "SHAP_rank", "MI", "MI_rank", "corr_rank"]].round(4).to_string())
print("\nTop-20 MI but NOT top-30 SHAP (MI says important, model doesn't use):\n", T[(T.MI_rank <= 20) & (T.SHAP_rank > 30)][["MI_rank", "SHAP_rank", "corr_rank"]].to_string())
print("\nTop-20 SHAP but NOT top-30 MI (model finds via interactions):\n", T[(T.SHAP_rank <= 20) & (T.MI_rank > 30)][["SHAP_rank", "MI_rank", "corr_rank"]].to_string())
T.to_csv(ROOT / "output/predictions/T10b_mi_shap.csv")
