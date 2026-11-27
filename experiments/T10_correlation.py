"""T10 — Correlation analysis (ตัวเลข): redundancy, corr กับ target vs importance, ความไม่เป็นเส้นตรง."""
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.stats import chi2_contingency
from sklearn.feature_selection import mutual_info_classif
from common import load, setup_print, ROOT, SEED
from features import make_features
setup_print()
_, _, raw = load()
d = make_features(raw)
cats = d.select_dtypes("object").columns.drop("ethnic").tolist()
nums = [c for c in d.columns if c not in cats + ["Customer_ID", "churn", "ethnic"]]
N = d[nums]

# 1) redundancy among numeric features (Spearman, robust to skew/outliers)
S = N.corr(method="spearman")
pairs = S.where(np.triu(np.ones(S.shape, bool), 1)).stack().rename("rho").reset_index()
pairs["abs"] = pairs.rho.abs()
print(f"numeric features: {len(nums)} | pairs |rho|>0.9: {(pairs['abs'] > .9).sum()} | >0.95: {(pairs['abs'] > .95).sum()}")
print(pairs.sort_values("abs", ascending=False).head(25).round(3).to_string(index=False))
dist = 1 - S.abs().fillna(0).values; np.fill_diagonal(dist, 0)
cl = fcluster(linkage(squareform(dist, checks=False), "average"), t=0.15, criterion="distance")
clusters = pd.Series(cl, index=nums)
big = clusters.value_counts(); big = big[big > 1]
print(f"\nclusters at |rho|>=~0.85: {len(big)} groups contain {big.sum()} features -> could keep {len(big)} + {len(nums) - big.sum()} singles = {len(big) + len(nums) - big.sum()} features")
for g in big.index:
    print("  group:", clusters[clusters == g].index.tolist())

# 2) relation to target: Pearson (linear), Spearman (monotonic), Mutual Information (any shape)
y = d.churn
tgt = pd.DataFrame({"pearson": N.corrwith(y), "spearman": N.corrwith(y, method="spearman")})
samp = d.sample(30000, random_state=SEED)
Xmi = samp[nums].fillna(samp[nums].median())
tgt["MI"] = mutual_info_classif(Xmi, samp.churn, random_state=SEED, n_neighbors=5)
imp = pd.read_csv(ROOT / "output/predictions/T07_shap_imp.csv", index_col=0).iloc[:, 0]
tgt["shap_share"] = imp.reindex(tgt.index)
for c in ["pearson", "spearman"]: tgt[c + "_rank"] = tgt[c].abs().rank(ascending=False)
tgt["MI_rank"] = tgt.MI.rank(ascending=False); tgt["shap_rank"] = tgt.shap_share.rank(ascending=False)
print("\nTop 20 by |Spearman| with churn:\n", tgt.sort_values("spearman_rank").head(20)[["pearson", "spearman", "MI", "shap_share", "shap_rank"]].round(4).to_string())
print("\nrank agreement (Spearman between rankings): |pearson| vs SHAP", round(tgt.pearson_rank.corr(tgt.shap_rank, method="spearman"), 3),
      "| |spearman| vs SHAP", round(tgt.spearman_rank.corr(tgt.shap_rank, method="spearman"), 3), "| MI vs SHAP", round(tgt.MI_rank.corr(tgt.shap_rank, method="spearman"), 3))
print("\nHIGH importance but LOW linear corr (non-linear signals):")
print(tgt[(tgt.shap_rank <= 20) & (tgt.pearson_rank > 25)][["pearson", "spearman", "MI", "shap_rank", "pearson_rank"]].round(4).to_string())
print("\nHIGH linear corr but LOW importance (redundant with others?):")
print(tgt[(tgt.pearson_rank <= 15) & (tgt.shap_rank > 30)][["pearson", "spearman", "shap_rank", "pearson_rank"]].round(4).to_string())

# 3) engineered features: new info or duplicate of parents?
fe_parents = {"mou_trend3": ["mou_Mean", "avg3mou", "change_mou"], "mou_vs_life": ["mou_Mean", "avgmou"], "eqp_age_ratio": ["eqpdays", "months"],
              "mrc_share": ["totmrc_Mean", "rev_Mean"], "overage_share": ["ovrrev_Mean", "rev_Mean"], "drop_rate": ["drop_blk_Mean", "attempt_Mean"],
              "rev_trend3": ["rev_Mean", "avg3rev", "change_rev"], "contract_window": ["months"]}
print("\nFE feature: max |rho| with its parents | own |spearman| with churn vs best parent")
for f, ps_ in fe_parents.items():
    print(f"  {f:16s} max|rho| parents {S.loc[f, ps_].abs().max():.3f} | churn rho {abs(tgt.loc[f, 'spearman']):.4f} vs best parent {tgt.loc[ps_, 'spearman'].abs().max():.4f}")

# 4) categorical: Cramer's V with churn
def cramers_v(a, b):
    t = pd.crosstab(a.fillna("NA"), b); chi2 = chi2_contingency(t)[0]; n = t.values.sum()
    return np.sqrt(chi2 / (n * (min(t.shape) - 1)))
cv = pd.Series({c: cramers_v(d[c], y) for c in cats}).sort_values(ascending=False)
print("\nCramer's V (categorical vs churn):\n", cv.round(4).to_string())
tgt.to_csv(ROOT / "output/predictions/T10_target_corr.csv"); clusters.to_csv(ROOT / "output/predictions/T10_clusters.csv")
