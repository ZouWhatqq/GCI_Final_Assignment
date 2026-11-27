"""T06 — เทียบ 'คันโยก' ทางธุรกิจหลายแบบ: ขนาดกลุ่ม × churn ส่วนเกิน × รายได้ที่เสี่ยง."""
import numpy as np, pandas as pd
from common import load, setup_print
from features import make_features
setup_print()
_, _, raw = load()
d = make_features(raw)
d["rev"] = d.rev_Mean.fillna(d.rev_Mean.median()).clip(lower=0)
ps, r = d.churn.mean(), 0.015
def real(p):  # sample churn -> real monthly churn via odds correction
    o = p / (1 - p) * (r / (1 - r)) / (ps / (1 - ps)); return o / (1 + o)
d["rev_q"] = pd.qcut(d.rev, 4, labels=["Q1 low", "Q2", "Q3", "Q4 high"])

print("== (a) call-center paradox: churn by custcare within revenue quartile")
d["cc_grp"] = pd.cut(d.custcare_Mean, [-1, 0, 3, 1000], labels=["0 calls", "1-3", ">3"])
print(d.pivot_table(index="rev_q", columns="cc_grp", values="churn", aggfunc="mean", observed=True).round(3).to_string())
print("unresolved? churn by custcare & mou_trend3<0.8:")
d["drop_use"] = d.mou_trend3 < 0.8
print(d.pivot_table(index="drop_use", columns="cc_grp", values="churn", aggfunc="mean", observed=True).round(3).to_string())

print("\n== (b) handset: churn by eqpdays group within contract window & web capability")
d["eq"] = pd.cut(d.eqpdays, [-1, 270, 540, 3000], labels=["<9m", "9-18m", ">18m"])
print(d.pivot_table(index="contract_window", columns="eq", values="churn", aggfunc="mean", observed=True).round(3).to_string())
print(d.pivot_table(index="hnd_webcap", columns="eq", values="churn", aggfunc="mean", observed=True).round(3).to_string())

print("\n== (c) plan fit: overage share within revenue quartile")
d["ov"] = pd.cut(d.overage_share.fillna(0), [-1, 0, 0.1, 0.3, 10], labels=["none", "<10%", "10-30%", ">30%"])
print(d.pivot_table(index="rev_q", columns="ov", values="churn", aggfunc="mean", observed=True).round(3).to_string())
print(d.pivot_table(index="rev_q", columns="ov", values="churn", aggfunc="size", observed=True).to_string())

print("\n== (d) usage-decline early warning")
d["trend"] = pd.cut(d.mou_trend3, [-1, 0.5, 0.8, 1.2, 1e9], labels=["<50%", "50-80%", "80-120%", ">120%"])
print(d.groupby("trend", observed=True).agg(n=("churn", "size"), churn=("churn", "mean"), arpu=("rev", "mean")).round(3).to_string())

print("\n== (e) network quality by area")
a = d.groupby("area").agg(n=("churn", "size"), churn=("churn", "mean"), drop=("drop_rate", "median"), arpu=("rev", "mean")).sort_values("churn")
print(a.round(3).to_string()); print("corr(area drop, area churn) =", round(a["drop"].corr(a.churn), 3))

print("\n== LEVER SIZING (segment vs rest; real churn at 1.5%/mo; per 100k base)")
levers = {
    "Contract window (10-13m)": d.contract_window == 1,
    "Old handset >18m": d.eqpdays > 540,
    "Low-end handset <=$40": d.hnd_price <= 40,
    "Non-web handset (WC/unknown)": d.hnd_webcap.isin(["WC"]) | d.hnd_webcap.isna(),
    "Usage dropped >20%": d.mou_trend3 < 0.8,
    "Bill mostly overage (mrc_share<0.5)": d.mrc_share < 0.5,
    "Bad network (drop_rate top 20%)": d.drop_rate > d.drop_rate.quantile(.8),
    "Silent (0 care calls) & usage dropped": (d.custcare_Mean == 0) & (d.mou_trend3 < 0.8),
}
rows = []
for k, m in levers.items():
    pin, pout = d.churn[m].mean(), d.churn[~m].mean()
    rin, rout = real(pin), real(pout)
    n = m.mean() * 100_000
    excess = (rin - rout) * n                        # extra churners/month vs rest
    rows.append(dict(lever=k, share=m.mean(), churn_sample=pin, churn_rest=pout, real_in=rin, real_rest=rout,
                     excess_churners_mo=excess, excess_mrr_lost_yr=excess * d.rev[m].mean() * 12, arpu=d.rev[m].mean()))
L = pd.DataFrame(rows).sort_values("excess_mrr_lost_yr", ascending=False)
print(L.round(3).to_string(index=False))
L.to_csv("../output/predictions/T06_levers.csv", index=False)
