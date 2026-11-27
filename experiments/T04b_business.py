"""T04b — แคมเปญรายปี: ความเสี่ยง 12 เดือน (hazard คงที่) + prior correction."""
import numpy as np, pandas as pd
from common import load, setup_print, ROOT
setup_print()
_, _, raw = load()
o = pd.read_csv(ROOT / "output/predictions/T03_oof.csv")
d = raw[["Customer_ID", "churn", "rev_Mean", "months", "eqpdays"]].merge(o[["Customer_ID", "p_lgb_fe"]], on="Customer_ID")
d["rev"] = d.rev_Mean.fillna(d.rev_Mean.median()).clip(lower=0)
ps = d.churn.mean()
cal = d.groupby(pd.qcut(d.p_lgb_fe, 10), observed=True).agg(pred=("p_lgb_fe", "mean"), actual=("churn", "mean"))
print("calibration (sample):", list(zip(cal.pred.round(3), cal.actual.round(3))))

def run(r=0.015, H=12, margin=0.43, keep=24, cost=40, save=0.20, label="", verbose=True):
    odds = d.p_lgb_fe / (1 - d.p_lgb_fe) * (r / (1 - r)) / (ps / (1 - ps))
    pm = odds / (1 + odds)                                   # real monthly churn prob
    py = 1 - (1 - pm) ** H                                   # risk over campaign horizon
    V = margin * d.rev * keep                                # margin kept if saved
    ev = save * py * V - cost
    k = 100_000 / len(d)                                     # client base ~100k
    def pol(mask):
        n = mask.sum() * k; saved = (save * py * mask).sum() * k
        gain = (save * py * V * mask).sum() * k; c = cost * n
        return n, saved, gain, c, gain - c
    out = {}
    for name, score in [("model_prob", d.p_lgb_fe), ("model_value", ev)]:
        rk = score.rank(ascending=False, pct=True)
        best = max(((q, *pol(rk <= q)) for q in np.arange(0.01, 0.61, 0.01)), key=lambda t: t[5])
        out[name] = best
    out["rule_10-13m"] = (np.nan, *pol(d.months.between(10, 13)))
    out["everyone"] = (1.0, *pol(np.ones(len(d), bool)))
    exp_churn_year = py.sum() * k
    if verbose:
        print(f"\n== {label} r={r:.2%}/mo H={H} margin={margin:.0%} keep={keep}m cost=${cost} save={save:.0%} | expected churners in {H}m: {exp_churn_year:,.0f}")
        for nm, v in out.items():
            print(f"   {nm:12s} top={v[0]:5.0%} n={v[1]:7,.0f} saved={v[2]:6,.0f} gain=${v[3]:11,.0f} cost=${v[4]:11,.0f} NET=${v[5]:11,.0f}")
    return out, py, ev

base, py, ev = run(label="BASE")
rows = []
for nm, kw in [("base", {}), ("churn 1.12%", dict(r=0.0112)), ("churn 2%", dict(r=0.02)), ("save 10%", dict(save=0.10)), ("save 30%", dict(save=0.30)),
               ("cost $20", dict(cost=20)), ("cost $60", dict(cost=60)), ("horizon 6m", dict(H=6)), ("keep 12m", dict(keep=12)), ("margin 30%", dict(margin=0.30))]:
    o_, _, _ = run(**kw, label=nm, verbose=(nm != "base"))
    rows.append(dict(scenario=nm, top=o_["model_value"][0], n=o_["model_value"][1], saved=o_["model_value"][2], net=o_["model_value"][5],
                     net_prob=o_["model_prob"][5], rule=o_["rule_10-13m"][5], everyone=o_["everyone"][5]))
sens = pd.DataFrame(rows); print("\nSENSITIVITY\n", sens.round(0).to_string()); sens.to_csv(ROOT / "output/predictions/T04_sensitivity.csv", index=False)
# break-even save rate for base targeting
for s in [0.05, 0.08, 0.10, 0.12, 0.15]:
    o_, _, _ = run(save=s, verbose=False); print(f"save {s:.0%}: best net ${o_['model_value'][5]:,.0f} (top {o_['model_value'][0]:.0%})")
# net curve vs targeted share (base, value ranking)
rk = ev.rank(ascending=False, pct=True)
curve = []
for q in np.arange(0.01, 0.51, 0.01):
    m = rk <= q; k = 1.0
    gain = (0.2 * py * 0.43 * d.rev * 24 * m).sum(); c = 40 * m.sum()
    curve.append((round(q, 2), gain - c, (0.2 * py * m).sum()))
pd.DataFrame(curve, columns=["share", "net", "saved"]).to_csv(ROOT / "output/predictions/T04_curve.csv", index=False)
tgt = rk <= base["model_value"][0]
print("\ntargeted profile vs rest: months 10-13 share", round(d[tgt].months.between(10, 13).mean(), 3), "vs", round(d[~tgt].months.between(10, 13).mean(), 3),
      "| eqpdays median", d[tgt].eqpdays.median(), "vs", d[~tgt].eqpdays.median(), "| ARPU", round(d[tgt].rev.mean(), 1), "vs", round(d[~tgt].rev.mean(), 1),
      "| 12m risk", round(py[tgt].mean(), 3), "vs", round(py[~tgt].mean(), 3))
