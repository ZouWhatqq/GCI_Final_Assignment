"""T10c — feature ที่ SHAP สูงแต่ MI ต่ำ: สัญญาณจริง (interaction) หรือ overfit? ทดสอบตัดทิ้งแล้วดู AUC."""
from common import load, setup_print
from features import make_features
from cvlib import cv_lgb, to_lgb
setup_print()
_, _, raw = load(); y = raw.churn.values
X = to_lgb(make_features(raw))
base = cv_lgb(X, y)["auc"]; print(f"baseline {base:.4f}")
for cols in [["area"], ["prizm_social_one", "lor"], ["drop_vce_Mean", "drop_rate", "complete_rate"], ["rev_Mean", "mou_Mean", "totrev", "eqp_over_1y"]]:
    a = cv_lgb(X.drop(columns=cols), y)["auc"]; print(f"drop {cols}: {a:.4f} ({a - base:+.4f})")
