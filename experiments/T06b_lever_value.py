"""T06b — มูลค่าแต่ละข้อเสนอ (กฎจาก EDA vs ใช้โมเดลเลือกในกลุ่ม) ด้วยสมมติฐานเดียวกับ T04b."""
import numpy as np, pandas as pd
from common import load, setup_print, ROOT
from features import make_features
setup_print()
_, _, raw = load()
d = make_features(raw).merge(pd.read_csv(ROOT / "output/predictions/T03_oof.csv")[["Customer_ID", "p_lgb_fe"]], on="Customer_ID")
d["rev"] = d.rev_Mean.fillna(d.rev_Mean.median()).clip(lower=0)
ps, r, H, margin, keep = d.churn.mean(), 0.015, 12, 0.43, 24
odds = d.p_lgb_fe / (1 - d.p_lgb_fe) * (r / (1 - r)) / (ps / (1 - ps)); pm = odds / (1 + odds)
py = 1 - (1 - pm) ** H; V = margin * d.rev * keep
offers = {  # name: (segment mask, cost per contact, save rate)  -- assumptions
    "P1 Renewal offer (contract 10-13m)": (d.contract_window == 1, 40, 0.20),
    "P2 Handset upgrade (eqp>18m or <=$40 or non-web)": ((d.eqpdays > 540) | (d.hnd_price <= 40) | d.hnd_webcap.isna() | (d.hnd_webcap == "WC"), 60, 0.25),
    "P3 Silent-churner call (0 care calls & usage -20%)": ((d.custcare_Mean == 0) & (d.mou_trend3 < 0.8), 8, 0.10),
    "P4 Plan right-size (overage >30% of bill)": (d.overage_share > 0.3, 15, 0.15),
}
rows = []
for nm, (m, c, s) in offers.items():
    ev = s * py * V - c
    for how, mask in [("rule: whole segment", m), ("model: positive-EV only", m & (ev > 0))]:
        n = mask.sum(); gain = (s * py * V * mask).sum()
        rows.append(dict(offer=nm, targeting=how, cost=c, save=s, contacted=n, saved=(s * py * mask).sum(), gain=gain, spend=c * n, net=gain - c * n))
T = pd.DataFrame(rows); print(T.round(0).to_string(index=False)); T.to_csv(ROOT / "output/predictions/T06_offers.csv", index=False)
