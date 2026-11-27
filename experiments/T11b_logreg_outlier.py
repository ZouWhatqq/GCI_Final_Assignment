"""T11b — LogReg: มี/ไม่มี clip outlier (in-fold) — โมเดลเส้นตรงไวต่อ outlier กว่าต้นไม้ไหม."""
import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from common import load, setup_print
from features import make_features
from cvlib import SKF, QuantileClipper
setup_print()
_, _, raw = load(); y = raw.churn.values
X = make_features(raw).drop(columns=["Customer_ID", "churn", "ethnic"])
cats = X.select_dtypes("object").columns.tolist(); nums = [c for c in X if c not in cats]
for name, steps in [("no clip", []), ("clip 1/99", [QuantileClipper(.01, .99)]), ("clip 0.1/99.9", [QuantileClipper(.001, .999)])]:
    ct = make_column_transformer((make_pipeline(*steps, SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), nums),
        (make_pipeline(SimpleImputer(strategy="constant", fill_value="MISSING"), OneHotEncoder(handle_unknown="ignore", min_frequency=200)), cats))
    oof = np.zeros(len(X))
    for tr, va in SKF.split(X, y):
        oof[va] = make_pipeline(ct, LogisticRegression(C=0.1, max_iter=3000)).fit(X.iloc[tr], y[tr]).predict_proba(X.iloc[va])[:, 1]
    print(f"LogReg +FE {name:14s} AUC {roc_auc_score(y, oof):.4f}")
