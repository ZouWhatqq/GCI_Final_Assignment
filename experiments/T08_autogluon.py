"""T08 — AutoGluon เทียบกับ LightGBM+FE (OOF จาก bagging 5 fold)."""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from autogluon.tabular import TabularPredictor
from common import load, setup_print, ROOT
from features import make_features
setup_print()
_, _, raw = load()
df = make_features(raw).drop(columns=["Customer_ID", "ethnic"])
out = ROOT / "output" / "autogluon_T08"
pred = TabularPredictor(label="churn", eval_metric="roc_auc", path=str(out), verbosity=1).fit(
    df, num_bag_folds=5, num_bag_sets=1, num_stack_levels=1, time_limit=2400,
    excluded_model_types=["KNN"], ag_args_fit={"num_cpus": 8})
lb = pred.leaderboard(silent=True)
print(lb[["model", "score_val", "fit_time"]].head(15).to_string())
oof = pred.predict_proba_oof()[1]
print("AutoGluon best OOF AUC:", round(roc_auc_score(df.churn, oof), 4), "| best model:", pred.model_best)
pd.DataFrame({"Customer_ID": raw.Customer_ID, "p_ag": oof.values}).to_csv(ROOT / "output/predictions/T08_ag_oof.csv", index=False)
