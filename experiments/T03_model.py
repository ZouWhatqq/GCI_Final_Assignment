"""T03 — โมเดล churn: LogReg vs LightGBM (raw vs +FE), 5-fold CV."""
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from common import load, setup_print, SEED, ROOT
from features import make_features
setup_print()
_, _, raw = load()
DROP = ["Customer_ID", "churn", "ethnic"]          # ethnic excluded on ethical grounds
y = raw.churn.values
skf = StratifiedKFold(5, shuffle=True, random_state=SEED)

def prep(df):
    X = df.drop(columns=DROP)
    for c in X.select_dtypes("object"): X[c] = X[c].astype("category")
    return X

def cv_lgb(X, name):
    oof = np.zeros(len(X)); imps = []; iters = []
    for tr, va in skf.split(X, y):
        m = lgb.LGBMClassifier(n_estimators=3000, learning_rate=0.03, num_leaves=63, min_child_samples=50,
                               colsample_bytree=0.7, subsample=0.8, subsample_freq=1, reg_lambda=1.0,
                               random_state=SEED, n_jobs=8, verbose=-1)
        m.fit(X.iloc[tr], y[tr], eval_set=[(X.iloc[va], y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
        oof[va] = m.predict_proba(X.iloc[va])[:, 1]; iters.append(m.best_iteration_)
        imps.append(pd.Series(m.booster_.feature_importance("gain"), index=X.columns))
    report(name, oof, [roc_auc_score(y[va], oof[va]) for _, va in skf.split(X, y)])
    return oof, pd.concat(imps, axis=1).mean(axis=1).sort_values(ascending=False), int(np.mean(iters))

def cv_lr(df, name):
    X = df.drop(columns=DROP)
    cats = X.select_dtypes("object").columns.tolist(); nums = [c for c in X if c not in cats]
    X[nums] = X[nums].clip(X[nums].quantile(.01), X[nums].quantile(.99), axis=1)
    ct = make_column_transformer(
        (make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), nums),
        (make_pipeline(SimpleImputer(strategy="constant", fill_value="MISSING"), OneHotEncoder(handle_unknown="ignore", min_frequency=200)), cats))
    oof = np.zeros(len(X))
    for tr, va in skf.split(X, y):
        m = make_pipeline(ct, LogisticRegression(C=0.1, max_iter=2000))
        m.fit(X.iloc[tr], y[tr]); oof[va] = m.predict_proba(X.iloc[va])[:, 1]
    report(name, oof, [roc_auc_score(y[va], oof[va]) for _, va in skf.split(X, y)])
    return oof

def report(name, oof, folds):
    dec = pd.qcut(pd.Series(oof).rank(method="first"), 10, labels=False)
    top = y[dec.values == 9].mean(); bot = y[dec.values == 0].mean()
    print(f"{name:28s} AUC {roc_auc_score(y, oof):.4f} (fold std {np.std(folds):.4f})  acc@0.5 {accuracy_score(y, oof > .5):.4f}  "
          f"top10% churn {top:.3f}  bottom10% {bot:.3f}  lift@10% {top / y.mean():.2f}")

fe = make_features(raw)
print("baseline always-stay: AUC 0.5000, acc", round(1 - y.mean(), 4))
oof_lr_raw = cv_lr(raw, "LogReg raw")
oof_lr_fe = cv_lr(fe, "LogReg +FE")
oof_raw, imp_raw, it_raw = cv_lgb(prep(raw), "LightGBM raw")
oof_fe, imp_fe, it_fe = cv_lgb(prep(fe), "LightGBM +FE")
print("best iters raw/fe:", it_raw, it_fe)
print("\nTop 20 gain (LightGBM +FE):\n", (imp_fe / imp_fe.sum()).head(20).round(4).to_string())
out = ROOT / "output" / "predictions"; out.mkdir(parents=True, exist_ok=True)
pd.DataFrame({"Customer_ID": raw.Customer_ID, "churn": y, "p_lgb_fe": oof_fe, "p_lgb_raw": oof_raw, "p_lr_fe": oof_lr_fe}).to_csv(out / "T03_oof.csv", index=False)
(imp_fe / imp_fe.sum()).to_csv(out / "T03_importance.csv")
