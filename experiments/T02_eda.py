"""T02 — EDA หา pain point: churn ตามกลุ่ม/พฤติกรรม."""
import numpy as np, pandas as pd
from common import load, setup_print
setup_print()
_, _, df = load()
df.loc[df.eqpdays < 0, "eqpdays"] = np.nan

def rate(col, bins=None, q=None):
    s = df[col]
    if q: s = pd.qcut(s, q, duplicates="drop")
    elif bins is not None: s = pd.cut(s, bins)
    g = df.groupby(s, observed=True).agg(n=("churn", "size"), churn=("churn", "mean"), rev=("rev_Mean", "median"))
    print(f"\n[{col}]\n" + g.round(3).to_string())

rate("months", bins=[5, 8, 10, 11, 12, 13, 15, 18, 22, 23, 24, 25, 30, 36, 61])
rate("eqpdays", bins=[-1, 90, 180, 270, 365, 450, 540, 730, 1000, 2000])
# contract window x equipment age
df["mo_grp"] = pd.cut(df.months, [5, 9, 13, 61], labels=["6-9", "10-13", "14+"])
df["eq_grp"] = pd.cut(df.eqpdays, [-1, 365, 730, 2000], labels=["<1y", "1-2y", "2y+"])
print("\nchurn: months x eqpdays\n", df.pivot_table(index="mo_grp", columns="eq_grp", values="churn", aggfunc="mean", observed=True).round(3).to_string())
print(df.pivot_table(index="mo_grp", columns="eq_grp", values="churn", aggfunc="size", observed=True).to_string())
rate("change_mou", q=10)
rate("mou_Mean", q=10)
rate("rev_Mean", q=10)
rate("custcare_Mean", bins=[-1, 0, 1, 3, 10, 1000])
df["drop_rate"] = df.drop_blk_Mean / df.attempt_Mean.replace(0, np.nan)
rate("drop_rate", q=10)
rate("hnd_price", bins=[0, 10, 40, 60, 100, 150, 200, 500])
rate("ovrrev_Mean", bins=[-1, 0, 10, 30, 1e5])
df["mrc_share"] = df.totmrc_Mean / df.rev_Mean.replace(0, np.nan)
rate("mrc_share", q=10)
for c in ["crclscod", "asl_flag", "refurb_new", "hnd_webcap", "dualband", "creditcd", "area"]:
    g = df.groupby(c).churn.agg(["size", "mean"]); g = g[g["size"] > 500].sort_values("mean")
    print(f"\n[{c}] lowest/highest\n", pd.concat([g.head(3), g.tail(3)]).round(3).to_string())
# revenue at stake (sample-level)
print("\nmonthly revenue: churners total=", round(df.loc[df.churn == 1, "rev_Mean"].sum()), "stayers=", round(df.loc[df.churn == 0, "rev_Mean"].sum()))
top = df.rev_Mean >= df.rev_Mean.quantile(.8)
print("top20% rev customers: share of revenue", round(df.loc[top, "rev_Mean"].sum() / df.rev_Mean.sum(), 3), "churn", round(df.loc[top, "churn"].mean(), 3))
