"""Feature engineering from T02 pain points."""
import numpy as np, pandas as pd

def make_features(df):
    d = df.copy()
    d.loc[d.eqpdays < 0, "eqpdays"] = np.nan
    d["contract_window"] = d.months.between(10, 13).astype(int)          # T02: churn cliff
    d["eqp_age_ratio"] = d.eqpdays / (d.months * 30.4)                    # phone age vs tenure
    d["eqp_over_1y"] = (d.eqpdays > 270).astype(int)
    d["mou_trend3"] = d.mou_Mean / d.avg3mou.replace(0, np.nan)           # current vs last 3m
    d["mou_trend6"] = d.avg3mou / d.avg6mou.replace(0, np.nan)
    d["rev_trend3"] = d.rev_Mean / d.avg3rev.replace(0, np.nan)
    d["mou_vs_life"] = d.mou_Mean / d.avgmou.replace(0, np.nan)
    d["overage_share"] = d.ovrrev_Mean / d.rev_Mean.replace(0, np.nan)    # plan mismatch
    d["mrc_share"] = d.totmrc_Mean / d.rev_Mean.replace(0, np.nan)
    d["drop_rate"] = d.drop_blk_Mean / d.attempt_Mean.replace(0, np.nan)  # network quality
    d["complete_rate"] = d.complete_Mean / d.attempt_Mean.replace(0, np.nan)
    d["rev_per_min"] = d.rev_Mean / d.mou_Mean.replace(0, np.nan)
    d["usage_missing"] = d.rev_Mean.isna().astype(int)
    d["cc_per_call"] = d.custcare_Mean / d.attempt_Mean.replace(0, np.nan)
    d["subs_active_ratio"] = d.actvsubs / d.uniqsubs.replace(0, np.nan)
    return d
