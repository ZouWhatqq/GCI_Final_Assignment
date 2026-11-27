"""T08b — AutoGluon vs LightGBM+FE: AUC, lift, and business net (same T04b assumptions)."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from common import load, setup_print, ROOT
setup_print()
_, _, raw = load()
d = raw[["Customer_ID", "churn", "rev_Mean"]].merge(pd.read_csv(ROOT / "output/predictions/T03_oof.csv")[["Customer_ID", "p_lgb_fe"]], on="Customer_ID") \
       .merge(pd.read_csv(ROOT / "output/predictions/T08_ag_oof.csv"), on="Customer_ID")
d["rev"] = d.rev_Mean.fillna(d.rev_Mean.median()).clip(lower=0)
ps, r = d.churn.mean(), 0.015
d["p_blend"] = (d.p_lgb_fe.rank() + d.p_ag.rank()) / (2 * len(d))
for col in ["p_lgb_fe", "p_ag"]:
    p = d[col].clip(1e-4, 1 - 1e-4)
    odds = p / (1 - p) * (r / (1 - r)) / (ps / (1 - ps)); pm = odds / (1 + odds); py = 1 - (1 - pm) ** 12
    V = 0.43 * d.rev * 24; ev = 0.2 * py * V - 40
    # realised check with labels: churners among targeted (sample) for top 15% by ev
    rk = ev.rank(ascending=False, pct=True)
    best = max(((q, ((0.2 * py * V - 40) * (rk <= q)).sum()) for q in np.arange(0.01, 0.61, 0.01)), key=lambda t: t[1])
    top10 = d.churn[d[col].rank(ascending=False, pct=True) <= .1].mean()
    print(f"{col:9s} AUC {roc_auc_score(d.churn, d[col]):.4f}  top10% churn {top10:.3f}  best net ${best[1]:,.0f} at top {best[0]:.0%}")
print("rank-corr LGB vs AG:", round(d.p_lgb_fe.corr(d.p_ag, method='spearman'), 3))
print("blend AUC:", round(roc_auc_score(d.churn, d.p_blend), 4))
