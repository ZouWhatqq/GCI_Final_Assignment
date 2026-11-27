"""T01 drill-down / drill-up checks."""
import numpy as np, pandas as pd
from common import load, setup_print
setup_print()
_, _, df = load()
print("churn by Customer_ID decile:", df.groupby(pd.qcut(df.Customer_ID, 10, labels=False)).churn.mean().round(3).tolist())
print("\navg6* missing vs months:", df.groupby(df.avg6mou.isna()).months.describe()[["min","50%","max"]].to_string())
print("\nrev_Mean missing rows:", df.rev_Mean.isna().sum(), "| same rows as mou_Mean missing:", (df.rev_Mean.isna() == df.mou_Mean.isna()).all(),
      "| churn:", df[df.rev_Mean.isna()].churn.mean().round(3))
print(df[df.rev_Mean.isna()][["months","totrev","avgrev","avg3rev","eqpdays"]].describe().round(1).to_string())
demo = ["kid0_2","truck","rv","marital","ethnic","creditcd","forgntvl"]
print("\ndemographic block missing together:", (df[demo].isna().sum(axis=1).isin([0, len(demo)])).all(), "churn:", df[df.marital.isna()].churn.mean().round(3))
print("\neqpdays<0:", (df.eqpdays < 0).sum(), "churn", df[df.eqpdays < 0].churn.mean().round(3), "months", df[df.eqpdays < 0].months.describe()[["min","50%"]].tolist())
print("eqpdays > months*31 (phone older than account):", (df.eqpdays > df.months * 31).sum(), "churn", df[df.eqpdays > df.months*31].churn.mean().round(3))
print("\nrev negatives:", df[(df.rev_Mean < 0) | (df.totmrc_Mean < 0)][["rev_Mean","totmrc_Mean","mou_Mean","months"]].head(8).to_string())
print("\nactvsubs > uniqsubs:", (df.actvsubs > df.uniqsubs).sum(), "| uniqsubs>10:", (df.uniqsubs > 10).sum())
print("change_mou consistency: corr(change_mou, avg3mou-avg6mou)=", round(df.change_mou.corr(df.mou_Mean - df.avg3mou), 3))
print("\nmonths distribution:", df.months.value_counts().sort_index().head(15).to_dict())
print("churn by months bucket:", df.groupby(pd.cut(df.months, [5, 9, 11, 12, 13, 18, 24, 36, 61])).churn.agg(["size","mean"]).round(3).to_string())
