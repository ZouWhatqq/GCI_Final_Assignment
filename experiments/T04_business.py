"""T04 — แปลงโมเดลเป็นเงิน: prior correction + จำลองแคมเปญ."""
import numpy as np, pandas as pd
from common import load, setup_print, ROOT
setup_print()
_, _, raw = load()
o = pd.read_csv(ROOT / "output/predictions/T03_oof.csv")
d = raw[["Customer_ID", "churn", "rev_Mean", "months"]].merge(o[["Customer_ID", "p_lgb_fe"]], on="Customer_ID")
d["rev"] = d.rev_Mean.fillna(d.rev_Mean.median()).clip(lower=0)
ps = d.churn.mean()
print(f"sample churn {ps:.4f}  mean ARPU ${d.rev.mean():.2f}  median ${d.rev.median():.2f}")

def scenario(r=0.015, margin=0.43, months_kept=24, cost=40, save=0.20, label=""):
    w1, w0 = r / ps, (1 - r) / (1 - ps)                      # reweight balanced sample -> real churn rate
    w = np.where(d.churn == 1, w1, w0); W = w.sum()
    scale = 100_000 / W                                        # Company A ~100k subscribers
    # calibrated real-world probability (prior correction of odds)
    odds = d.p_lgb_fe / (1 - d.p_lgb_fe) * (r / (1 - r)) / (ps / (1 - ps))
    p_real = odds / (1 + odds)
    V = margin * d.rev * months_kept                           # value of one saved customer
    ev = p_real * save * V - cost                              # expected net per targeted customer
    churners = (d.churn * w).sum() * scale
    lost_rev = (d.churn * w * d.rev).sum() * scale
    res = {}
    def evalmask(mask):
        n = (w * mask).sum() * scale
        saved = (d.churn * w * mask).sum() * scale * save
        value = (d.churn * w * mask * V).sum() * scale * save
        return n, saved, value - cost * n
    for name, order in [("prob", d.p_lgb_fe), ("value", ev)]:
        rk = order.rank(ascending=False, pct=True)
        best = max(((k, *evalmask(rk <= k)) for k in np.arange(0.01, 0.61, 0.01)), key=lambda t: t[3])
        res[name] = best
    rule = d.months.between(10, 13)
    res["rule_10_13"] = (None, *evalmask(rule))
    res["all"] = (1.0, *evalmask(np.ones(len(d), bool)))
    print(f"\n== {label} r={r:.3%} margin={margin} keep={months_kept}m cost=${cost} save={save:.0%}")
    print(f"   churners/month {churners:,.0f}  lost MRR ${lost_rev:,.0f}/month  lost value ${(d.churn*w*V).sum()*scale:,.0f}/month")
    for k, v in res.items():
        print(f"   {k:11s} target {'' if v[0] is None else f'top {v[0]:.0%}':8s} n={v[1]:8,.0f} saved={v[2]:6,.0f} net/month=${v[3]:12,.0f}")
    return res

scenario(label="BASE")
for kw in [dict(r=0.0112), dict(r=0.02), dict(save=0.10), dict(save=0.30), dict(cost=20), dict(cost=80), dict(months_kept=12), dict(margin=0.30)]:
    scenario(**kw, label=str(kw))

# lift table (sample) and real precision by decile at r=1.5%
r = 0.015; w1, w0 = r / ps, (1 - r) / (1 - ps)
d["dec"] = pd.qcut(d.p_lgb_fe.rank(method="first"), 10, labels=range(10, 0, -1))
g = d.groupby("dec", observed=True).agg(sample_churn=("churn", "mean"), n=("churn", "size"), arpu=("rev", "mean"))
g["real_churn"] = g.sample_churn * w1 / (g.sample_churn * w1 + (1 - g.sample_churn) * w0)
g["share_of_churners"] = d.groupby("dec", observed=True).churn.sum() / d.churn.sum()
print("\nby risk decile (10=highest)\n", g.sort_index(ascending=False).round(4).to_string())
g.to_csv(ROOT / "output/predictions/T04_deciles.csv")
