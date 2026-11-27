"""Shared CV helpers (same folds/params as T03) for ablation experiments."""
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.base import BaseEstimator, TransformerMixin
from common import SEED

SKF = StratifiedKFold(5, shuffle=True, random_state=SEED)
LGB_PARAMS = dict(n_estimators=3000, learning_rate=0.03, num_leaves=63, min_child_samples=50, colsample_bytree=0.7,
                  subsample=0.8, subsample_freq=1, reg_lambda=1.0, random_state=SEED, n_jobs=6, verbose=-1)

class QuantileClipper(BaseEstimator, TransformerMixin):
    """Winsorize numeric columns at quantiles learned on the TRAIN fold only (fixes T03 leakage)."""
    def __init__(self, lo=0.01, hi=0.99): self.lo, self.hi = lo, hi
    def fit(self, X, y=None):
        X = pd.DataFrame(X); self.lo_ = X.quantile(self.lo); self.hi_ = X.quantile(self.hi); return self
    def transform(self, X):
        X = pd.DataFrame(X); return X.clip(self.lo_, self.hi_, axis=1).values
    def get_feature_names_out(self, input_features=None): return input_features

def to_lgb(df, drop=("Customer_ID", "churn", "ethnic")):
    X = df.drop(columns=[c for c in drop if c in df])
    for c in X.select_dtypes("object"): X[c] = X[c].astype("category")
    return X

def cv_lgb(X, y, fit_transform=None, params=None):
    """fit_transform(X_tr, y_tr, X_va) -> (X_tr2, y_tr2, X_va2): in-fold preprocessing hook."""
    p = {**LGB_PARAMS, **(params or {})}
    oof = np.zeros(len(X)); folds = []; imps = []
    for tr, va in SKF.split(X, y):
        Xtr, ytr, Xva = X.iloc[tr], y[tr], X.iloc[va]
        if fit_transform: Xtr, ytr, Xva = fit_transform(Xtr, ytr, Xva)
        m = lgb.LGBMClassifier(**p).fit(Xtr, ytr, eval_set=[(Xva, y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
        oof[va] = m.predict_proba(Xva)[:, 1]; folds.append(roc_auc_score(y[va], oof[va]))
        imps.append(pd.Series(m.booster_.feature_importance("gain"), index=Xtr.columns))
    return dict(auc=roc_auc_score(y, oof), std=float(np.std(folds)), folds=folds, oof=oof,
                imp=pd.concat(imps, axis=1).fillna(0).mean(axis=1).sort_values(ascending=False))

def lift10(y, p):
    r = pd.Series(p).rank(ascending=False, pct=True).values
    return y[r <= .1].mean()
