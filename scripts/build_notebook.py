"""Build deliverables/Zou_What.ipynb from the worklog experiments (T01-T12)."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Company A — Contract-Renewal Retention Program
**GCI World 2026 · Final Assignment · Zou_What**

This notebook reproduces every number from Company A's data that appears on the slides.
It follows the data science life cycle, one step at a time. Each section starts with **what we look at and why**,
runs the code, and ends with **what we learned**.

| Section | What it does | Slides |
|---|---|---|
| 0 | Setup: hardware check, seeds, data download | – |
| 1 | Data understanding & quality checks | 4 |
| 2 | Cleaning | 4 |
| 3 | EDA: where do customers leave? | 5–7 |
| 4 | Feature engineering & correlation | 9 |
| 5 | Models & experiments (5-fold CV) | 10 |
| 6 | What the model tells us (risk groups, SHAP reasons) | 11 |
| 7 | Business impact: who to contact, how much we earn | 8, 13, 14 |
| 8 | Summary, limits and next steps | 14 |

External market figures (churn of AT&T / T-Mobile / Verizon, margin 43%) come from the sources listed on slide 15.
Runtime: about 10 minutes on a Colab CPU. No GPU needed (gradient boosting on 100k rows is fast on CPU).
""")

md("## 0. Setup")
code("""
import os, sys, random, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")

# Hardware acceleration detection (project doctrine). The models below run on CPU either way.
try:
    import torch
    use_gpu = torch.cuda.is_available()
    print(f"Runtime Mode: {'GPU (' + torch.cuda.get_device_name(0) + ')' if use_gpu else 'Standard CPU'}")
except ImportError:
    use_gpu = False
    print("Runtime Mode: Standard CPU (torch not installed)")

SEED = 42
random.seed(SEED); np.random.seed(SEED)
try:
    torch.manual_seed(SEED)
except NameError:
    pass
pd.set_option("display.width", 200, "display.max_columns", 40)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
""")
code("""
# Data: on Colab, download the official public folder; locally, use data/ next to this notebook.
IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    import gdown
    if not Path("/content/gci_data").exists():
        gdown.download_folder(id="1ukp7rSVVg-S0BMNehL5PZniqr5qSyXZh", output="/content/gci_data", quiet=True)
    search_root = Path("/content/gci_data")
else:
    search_root = Path.cwd().parent / "data" if (Path.cwd().parent / "data").exists() else Path("data")
DATA = next(search_root.rglob("Client.csv")).parent
print("Data folder:", DATA)

import lightgbm as lgb
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
print("lightgbm", lgb.__version__)
""")

md("""
## 1. Data understanding
**What we look at:** two tables (`Client.csv`, `Record.csv`) with one row per customer. This is **tabular, cross-sectional** data
(one snapshot, no time series). Target `churn` = 1 if the customer left 31–60 days after the snapshot.
**Questions:** do the two files join cleanly? Any duplicates? How much is missing? Is the target balanced? Any impossible values?
""")
code("""
client = pd.read_csv(DATA / "Client.csv")
record = pd.read_csv(DATA / "Record.csv")
df = record.merge(client, on="Customer_ID", how="inner")
print("Client", client.shape, "| Record", record.shape, "| joined", df.shape)
print("IDs unique in both files:", client.Customer_ID.is_unique and record.Customer_ID.is_unique,
      "| same ID set:", set(client.Customer_ID) == set(record.Customer_ID))
print("Duplicate rows (ignoring ID):", df.drop(columns="Customer_ID").duplicated().sum())
print("Column types:", df.dtypes.value_counts().to_dict())
print(f"Churn rate in the data: {df.churn.mean():.1%}")
""")
code("""
miss = df.isna().mean().sort_values(ascending=False)
print("Columns with missing values:", (miss > 0).sum(), "of", df.shape[1])
miss[miss > 0].head(12).round(3).to_frame("share missing")
""")
md("""
**Drill-down on missing values:** missing values come in blocks, not at random. The 7 household columns are missing together,
current-usage columns are missing together (357 rows), and the 6-month averages are missing only for customers with ≤ 6 months of tenure.
So "missing" is usually a fact about the customer, and we keep it as information rather than filling it blindly.
""")
code("""
demo = ["kid0_2", "truck", "rv", "marital", "ethnic", "creditcd", "forgntvl"]
print("household block missing all-or-nothing:", df[demo].isna().sum(axis=1).isin([0, len(demo)]).all())
print("usage rows missing (rev_Mean):", df.rev_Mean.isna().sum(), "| same rows as mou_Mean:", (df.rev_Mean.isna() == df.mou_Mean.isna()).all())
print("avg6mou missing -> max tenure of those rows:", df.loc[df.avg6mou.isna(), "months"].max())
""")
md("""
**Sanity checks (impossible or suspicious values).** Once we find one problem, we step back and test the same kind of problem
in other columns (drill-up).
""")
code("""
checks = {
    "handset age < 0 days (eqpdays)": (df.eqpdays < 0).sum(),
    "handset older than the account": (df.eqpdays > df.months * 31).sum(),
    "active subscribers > unique subscribers": (df.actvsubs > df.uniqsubs).sum(),
    "more than 10 subscribers on one account": (df.uniqsubs > 10).sum(),
    "negative monthly revenue": (df.rev_Mean < 0).sum(),
}
print(pd.Series(checks).to_string())
print("\\nchange_mou matches its definition (mou_Mean - avg3mou): corr =", round(df.change_mou.corr(df.mou_Mean - df.avg3mou), 2))
# Is the customer ID secretly informative (leakage)? AUC 0.5 = no information.
print("AUC of Customer_ID alone:", round(roc_auc_score(df.churn, df.Customer_ID), 3),
      "| churn by ID decile:", df.groupby(pd.qcut(df.Customer_ID, 10, labels=False)).churn.mean().round(2).tolist())
""")
md("""
**What we learned**
- 100,000 customers × 100 columns, joined 1:1, no duplicates.
- **Churn is 49.6%** — far above the real ~1–3% a month of US carriers. The data is a **balanced sample**, so every dollar figure later is
  corrected back to a real churn rate (section 7).
- Only 133 truly impossible values (negative handset age). A handset older than the account (5,145 rows) is possible (customer brought a phone).
- `Customer_ID` carries a small order effect (AUC ≠ 0.5), so it must not be used as a feature.
""")

md("""
## 2. Cleaning
- Negative handset age → missing.
- Drop `Customer_ID` (no business meaning, order effect) and `ethnic` (fairness: we do not target offers by ethnicity).
- Keep missing values as they are for LightGBM (it learns a direction for "missing"). The Logistic Regression pipeline fills them inside each fold.
- Do **not** remove outliers by default; section 5 tests whether removing them helps.
""")
code("""
df.loc[df.eqpdays < 0, "eqpdays"] = np.nan
y = df.churn.values
DROP = ["Customer_ID", "churn", "ethnic"]
""")

md("""
## 3. EDA — where do customers leave?
The sample is 50/50, so compare groups **with each other**, not with real-world rates.
""")
code("""
def churn_by(s, bins, labels=None):
    g = df.groupby(pd.cut(s, bins, labels=labels), observed=True).churn.agg(n="size", churn="mean")
    return g

def bar(ax, g, title, xlabel, hot=()):
    colors = ["#d9480f" if i in hot else "#4c6ef5" for i in range(len(g))]
    ax.bar(range(len(g)), g.churn * 100, color=colors)
    for i, v in enumerate(g.churn * 100):
        ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontsize=8)
    ax.set_xticks(range(len(g))); ax.set_xticklabels(g.index.astype(str), fontsize=8)
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel("churn %"); ax.set_ylim(0, 90)
""")
md("### Finding 1 — churn doubles when the 1-year contract ends (slide 5)")
code("""
tenure = churn_by(df.months, [5, 8, 10, 11, 12, 13, 15, 18, 22, 24, 30, 36, 100],
                  ["6–8", "9–10", "11", "12", "13", "14–15", "16–18", "19–22", "23–24", "25–30", "31–36", "37+"])
fig, ax = plt.subplots(figsize=(10, 3.5)); bar(ax, tenure, "Churn by customer tenure", "tenure (months)", hot=(2, 3)); plt.show()
print(tenure.round(3).T.to_string())
print("customers in months 11–13:", df.months.between(11, 13).sum())
""")
md("### Finding 2 — old and cheap handsets push customers out (slide 6)")
code("""
age_m = df.eqpdays / 30.4
hand_age = churn_by(age_m, [-1, 3, 6, 9, 12, 15, 18, 24, 33, 1000], ["0–3", "3–6", "6–9", "9–12", "12–15", "15–18", "18–24", "24–33", "33+"])
price = churn_by(df.hnd_price, [0, 10, 40, 60, 100, 150, 200, 1e4], ["≤10", "10–40", "40–60", "60–100", "100–150", "150–200", "200+"])
fig, ax = plt.subplots(1, 2, figsize=(12, 3.5))
bar(ax[0], hand_age, "Churn by handset age", "handset age (months)", hot=range(3, 9))
bar(ax[1], price, "Churn by handset price", "handset price (US$)", hot=(0, 1)); plt.show()
print(hand_age.round(3).T.to_string()); print(price.round(3).T.to_string())
print("handset ≤ $40:", round(df.churn[df.hnd_price <= 40].mean(), 3), "| > $150:", round(df.churn[df.hnd_price > 150].mean(), 3))
""")
md("""
### Finding 3 — silence is the warning sign, not complaints (slide 7)
We split customers whose minutes fell more than 20% versus their 3-month average by how often they called customer care.
""")
code("""
mou_trend3 = df.mou_Mean / df.avg3mou.replace(0, np.nan)
falling = mou_trend3 < 0.8
care = pd.cut(df.custcare_Mean, [-1, 0, 3, 1e4], labels=["0 calls", "1–3", ">3"])
print("churn among customers with usage falling >20%, by care calls:")
print(df[falling].groupby(care[falling], observed=True).churn.agg(n="size", churn="mean").round(3).to_string())
allc = df.groupby(pd.cut(df.custcare_Mean, [-1, 0, 10, 1e4], labels=["0", "0–10", "10+"]), observed=True).churn.mean()
print("\\nall customers: churn with 0 care calls", round(allc["0"], 3), "| with 10+:", round(allc["10+"], 3))

# Is the network to blame? Compare areas.
drop_rate = df.drop_blk_Mean / df.attempt_Mean.replace(0, np.nan)
area = df.assign(drop_rate=drop_rate).groupby("area").agg(churn=("churn", "mean"), drop=("drop_rate", "median"))
print(f"\\nareas: {len(area)} | correlation(area drop rate, area churn) = {area['drop'].corr(area.churn):.2f}")
""")
md("""
**What we learned (EDA)**
1. Churn jumps from ~35% to ~65% at month 11 → the end of a 1-year contract.
2. After ~9 months of handset age churn rises from ~40% to ~55%; cheap handsets churn more.
3. Customers whose usage quietly falls and who never call care churn most (72%). Customers who call care stay more (48%).
4. Areas with more dropped calls do **not** lose more customers (corr −0.15) → network spending is not the lever.

A simple rule ("contact everyone in months 10–13") finds risk, but section 7 shows it loses money. We need a model to pick **who**.
""")

md("""
## 4. Feature engineering
Each new feature comes from an EDA finding.
""")
code("""
def make_features(d):
    d = d.copy()
    d.loc[d.eqpdays < 0, "eqpdays"] = np.nan
    d["contract_window"] = d.months.between(10, 13).astype(int)          # Finding 1: contract end
    d["eqp_age_ratio"] = d.eqpdays / (d.months * 30.4)                    # Finding 2: handset age vs tenure
    d["eqp_over_1y"] = (d.eqpdays > 270).astype(int)
    d["mou_trend3"] = d.mou_Mean / d.avg3mou.replace(0, np.nan)           # Finding 3: usage trend
    d["mou_trend6"] = d.avg3mou / d.avg6mou.replace(0, np.nan)
    d["rev_trend3"] = d.rev_Mean / d.avg3rev.replace(0, np.nan)
    d["mou_vs_life"] = d.mou_Mean / d.avgmou.replace(0, np.nan)
    d["overage_share"] = d.ovrrev_Mean / d.rev_Mean.replace(0, np.nan)    # plan does not fit usage
    d["mrc_share"] = d.totmrc_Mean / d.rev_Mean.replace(0, np.nan)
    d["drop_rate"] = d.drop_blk_Mean / d.attempt_Mean.replace(0, np.nan)  # network quality (test the idea)
    d["complete_rate"] = d.complete_Mean / d.attempt_Mean.replace(0, np.nan)
    d["rev_per_min"] = d.rev_Mean / d.mou_Mean.replace(0, np.nan)
    d["usage_missing"] = d.rev_Mean.isna().astype(int)                    # data-quality flag
    d["cc_per_call"] = d.custcare_Mean / d.attempt_Mean.replace(0, np.nan)
    d["subs_active_ratio"] = d.actvsubs / d.uniqsubs.replace(0, np.nan)
    return d

fe = make_features(df)
new_cols = [c for c in fe.columns if c not in df.columns]
print(len(new_cols), "new features:", new_cols)
""")
md("""
### Correlation: useful for redundancy, misleading for importance
""")
code("""
cats = fe.select_dtypes("object").columns.drop("ethnic").tolist()
nums = [c for c in fe.columns if c not in cats + DROP]
S = fe[nums].corr(method="spearman")
upper = S.where(np.triu(np.ones(S.shape, bool), 1)).stack().abs()
print(f"numeric features: {len(nums)} | pairs with |rho| > 0.9: {(upper > 0.9).sum()}")
target_corr = fe[nums].corrwith(fe.churn).abs().sort_values(ascending=False)
print("strongest linear correlation with churn:", target_corr.index[0], round(target_corr.iloc[0], 3))
print("tenure (months): |corr| =", round(target_corr["months"], 3), "→ rank", target_corr.index.get_loc("months") + 1, "of", len(nums))
print("new feature contract_window: |corr| =", round(target_corr["contract_window"], 3))
""")
md("""
Tenure has almost no **linear** correlation with churn, because churn rises to month 11 and then falls back.
The tree model still ranks it as a top driver (section 6). We therefore do **not** select features by correlation;
in the worklog (T10) mutual information and SHAP agreed far better (rank agreement 0.57 vs 0.38) and removing a feature and re-training was the final judge.
""")

md("""
## 5. Models & experiments
**Validation:** stratified 5-fold cross-validation, shuffle, seed 42. Every number is **out-of-fold** (each customer is scored by a model that never saw them).
**Metric:** ROC-AUC = chance that a leaver gets a higher risk score than a stayer (0.5 = coin flip). We also report fold spread as the noise level.
""")
code("""
SKF = StratifiedKFold(5, shuffle=True, random_state=SEED)
LGB_PARAMS = dict(n_estimators=3000, learning_rate=0.03, num_leaves=63, min_child_samples=50, colsample_bytree=0.7,
                  subsample=0.8, subsample_freq=1, reg_lambda=1.0, random_state=SEED, n_jobs=-1, verbose=-1)

def to_lgb(d):
    X = d.drop(columns=[c for c in DROP if c in d])
    for c in X.select_dtypes("object"): X[c] = X[c].astype("category")
    return X

def cv_lgb(X, hook=None):
    \"\"\"5-fold LightGBM. hook(X_tr, y_tr, X_va) applies preprocessing learned on the training fold only.\"\"\"
    oof = np.zeros(len(X)); folds = []
    for tr, va in SKF.split(X, y):
        Xtr, ytr, Xva = X.iloc[tr], y[tr], X.iloc[va]
        if hook: Xtr, ytr, Xva = hook(Xtr, ytr, Xva)
        m = lgb.LGBMClassifier(**LGB_PARAMS).fit(Xtr, ytr, eval_set=[(Xva, y[va])], callbacks=[lgb.early_stopping(100, verbose=False)])
        oof[va] = m.predict_proba(Xva)[:, 1]; folds.append(roc_auc_score(y[va], oof[va]))
    return dict(auc=roc_auc_score(y, oof), std=float(np.std(folds)), oof=oof)
""")
code("""
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

class QuantileClipper(BaseEstimator, TransformerMixin):
    \"\"\"Cap numeric columns at the 1%/99% quantiles learned on the training fold only (no leakage).\"\"\"
    def __init__(self, lo=0.01, hi=0.99): self.lo, self.hi = lo, hi
    def fit(self, X, y=None):
        X = pd.DataFrame(X); self.lo_, self.hi_ = X.quantile(self.lo), X.quantile(self.hi); return self
    def transform(self, X): return pd.DataFrame(X).clip(self.lo_, self.hi_, axis=1).values

def cv_logreg(d):
    X = d.drop(columns=DROP)
    c_cols = X.select_dtypes("object").columns.tolist(); n_cols = [c for c in X if c not in c_cols]
    ct = make_column_transformer(
        (make_pipeline(QuantileClipper(), SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), n_cols),
        (make_pipeline(SimpleImputer(strategy="constant", fill_value="MISSING"), OneHotEncoder(handle_unknown="ignore", min_frequency=200)), c_cols))
    oof = np.zeros(len(X)); folds = []
    for tr, va in SKF.split(X, y):
        m = make_pipeline(ct, LogisticRegression(C=0.1, max_iter=3000)).fit(X.iloc[tr], y[tr])
        oof[va] = m.predict_proba(X.iloc[va])[:, 1]; folds.append(roc_auc_score(y[va], oof[va]))
    return dict(auc=roc_auc_score(y, oof), std=float(np.std(folds)), oof=oof)
""")
code("""
results = {}
results["Logistic Regression (raw)"] = cv_logreg(df)
results["Logistic Regression (+FE)"] = cv_logreg(fe)
results["LightGBM (raw)"] = cv_lgb(to_lgb(df))
X = to_lgb(fe)
results["LightGBM (+FE)"] = base = cv_lgb(X)
pd.DataFrame({k: {"ROC-AUC": v["auc"], "fold std": v["std"]} for k, v in results.items()}).T.round(4)
""")
md("""
### Experiments: does "doing it another way" change the result?
All preprocessing is learned inside the training fold; validation folds always keep **all** customers (we cannot drop real customers).
""")
code("""
num_cols = X.select_dtypes("number").columns
KEY = ["rev_Mean", "mou_Mean", "totmrc_Mean", "ovrrev_Mean", "roam_Mean", "change_mou", "change_rev", "custcare_Mean",
       "drop_blk_Mean", "uniqsubs", "eqpdays", "hnd_price", "totrev", "avgrev"]

def cap_1_99(Xtr, ytr, Xva):
    lo, hi = Xtr[num_cols].quantile(.01), Xtr[num_cols].quantile(.99)
    Xtr, Xva = Xtr.copy(), Xva.copy()
    Xtr[num_cols] = Xtr[num_cols].clip(lo, hi, axis=1); Xva[num_cols] = Xva[num_cols].clip(lo, hi, axis=1)
    return Xtr, ytr, Xva

def drop_iqr(Xtr, ytr, Xva):
    q1, q3 = Xtr[KEY].quantile(.25), Xtr[KEY].quantile(.75)
    out = ((Xtr[KEY] < q1 - 3 * (q3 - q1)) | (Xtr[KEY] > q3 + 3 * (q3 - q1))).any(axis=1).values
    return Xtr[~out], ytr[~out], Xva

def top30(Xtr, ytr, Xva):
    m = lgb.LGBMClassifier(**{**LGB_PARAMS, "n_estimators": 400}).fit(Xtr, ytr)
    keep = pd.Series(m.booster_.feature_importance("gain"), index=Xtr.columns).nlargest(30).index
    return Xtr[keep], ytr, Xva[keep]

q1, q3 = X[KEY].quantile(.25), X[KEY].quantile(.75)
iqr_flag = ((X[KEY] < q1 - 3 * (q3 - q1)) | (X[KEY] > q3 + 3 * (q3 - q1))).any(axis=1)
print(f"3×IQR rule flags {iqr_flag.mean():.0%} of customers as outliers (e.g. roam_Mean is 0 for {(X.roam_Mean == 0).mean():.0%})")

exp = {"baseline: LightGBM +FE, all features": base}
for name, hook in [("cap extreme values at 1%/99%", cap_1_99), ("remove outlier rows (3×IQR)", drop_iqr), ("keep only top-30 features", top30)]:
    exp[name] = cv_lgb(X, hook)
E = pd.DataFrame({k: {"ROC-AUC": v["auc"], "fold std": v["std"]} for k, v in exp.items()}).T
E["vs baseline"] = E["ROC-AUC"] - base["auc"]
E.round(4)
""")
md("""
**AutoML check (AutoGluon).** We also trained AutoGluon (5-fold bagging + stacking, 40-minute budget). It is not re-run here because it takes
~36 minutes; set `RUN_AUTOGLUON = True` to reproduce. Recorded result (worklog T08): **ROC-AUC 0.708**, +0.002 over LightGBM — inside the fold noise
(±0.0025), with almost the same customer ranking (Spearman 0.96).
""")
code("""
RUN_AUTOGLUON = False
if RUN_AUTOGLUON:
    !pip install -q autogluon.tabular
    from autogluon.tabular import TabularPredictor
    ag = fe.drop(columns=["Customer_ID", "ethnic"])
    pred = TabularPredictor(label="churn", eval_metric="roc_auc", path="ag_models").fit(
        ag, presets="good_quality", num_bag_folds=5, num_stack_levels=1, time_limit=2400, excluded_model_types=["KNN"])
    print(pred.leaderboard(silent=True).head())
""")
md("""
**What we learned (models)**
- LightGBM + features: **ROC-AUC 0.706** (fold std ≈ 0.0025). Logistic Regression is lower because it cannot see "rise then fall" patterns like tenure.
- Capping extremes does nothing, removing "outliers" hurts (the IQR rule flags normal zero-heavy usage), dropping features hurts. AutoML adds only noise.
- The ceiling (~0.71) comes from the data (no contract end dates, no competitor offers), not from the model. **LightGBM is chosen**: fast, handles missing values, explainable.
""")

md("## 6. What the model tells us")
code("""
oof = base["oof"]
dec = pd.qcut(pd.Series(oof).rank(method="first"), 10, labels=range(1, 11))
g = pd.Series(y).groupby(dec.values).mean()
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.bar(g.index.astype(str), g.values * 100, color=["#d9480f" if i == 10 else "#4c6ef5" for i in g.index])
for i, v in enumerate(g.values * 100): ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontsize=8)
ax.set_title("Churn rate by model risk group (out-of-fold)"); ax.set_xlabel("risk group (1 = lowest)"); ax.set_ylabel("churn %"); plt.show()
print(f"top group {g.iloc[-1]:.1%} vs bottom {g.iloc[0]:.1%} → {g.iloc[-1] / g.iloc[0]:.1f}×")
""")
md("""
**Why is each customer at risk?** We use SHAP values (LightGBM's built-in `pred_contrib`) from one model trained on all customers,
group features into business drivers, and find the main *actionable* reason for each top-15% risk customer.
""")
code("""
m_all = lgb.LGBMClassifier(**{**LGB_PARAMS, "n_estimators": 430, "n_jobs": 4}).fit(X, y)
SH = pd.DataFrame(m_all.predict(X, pred_contrib=True)[:, :-1], columns=X.columns)
groups = {
    "Handset": ["eqpdays", "eqp_age_ratio", "eqp_over_1y", "hnd_price", "hnd_webcap", "refurb_new", "dualband", "phones", "models"],
    "Contract ending": ["months", "contract_window"],
    "Usage falling": ["mou_trend3", "mou_trend6", "rev_trend3", "mou_vs_life", "change_mou", "change_rev", "usage_missing"],
    "Plan does not fit": ["mrc_share", "overage_share", "totmrc_Mean", "ovrrev_Mean", "ovrmou_Mean", "vceovr_Mean", "datovr_Mean",
                          "rev_per_min", "rev_Mean", "avgrev", "avg3rev", "avg6rev", "adjrev", "totrev"],
    "Network": ["drop_rate", "complete_rate", "drop_vce_Mean", "blck_vce_Mean", "drop_blk_Mean", "unan_vce_Mean", "drop_dat_Mean", "blck_dat_Mean"],
    "Customer care": ["custcare_Mean", "ccrndmou_Mean", "cc_mou_Mean", "cc_per_call"],
    "Credit / account": ["crclscod", "asl_flag", "uniqsubs", "actvsubs", "subs_active_ratio", "creditcd"],
    "Region": ["area"],
}
used = set(sum(groups.values(), []))
groups["Other usage & demographics"] = [c for c in X.columns if c not in used]
G = pd.Series({k: SH[v].abs().sum(axis=1).mean() for k, v in groups.items()}).sort_values(ascending=False)
actionable = ["Handset", "Contract ending", "Usage falling", "Plan does not fit", "Network", "Customer care"]
print("share of the model's explanation by driver:\\n", (G / G.sum()).round(3).to_string())
print(f"\\nactionable share: {G[actionable].sum() / G.sum():.0%}")

p_all = m_all.predict_proba(X)[:, 1]; top = p_all >= np.quantile(p_all, 0.85)
GS = pd.DataFrame({k: SH[v].sum(axis=1) for k, v in groups.items()})
reason = GS[top][actionable].idxmax(axis=1)
print("\\nmain reason among top-15% risk customers:\\n", reason.value_counts(normalize=True).round(3).to_string())
imp = SH.abs().mean().sort_values(ascending=False)
print("\\ntop 8 single features by mean |SHAP|:", imp.head(8).index.tolist())
""")

md("""
## 7. Business impact — who to contact, and is it worth it?
**Step 1: correct the balanced sample.** The model's probabilities assume 49.6% churn. We rescale the odds to a real churn of **1.5% a month**
(between the big carriers' postpaid ≈1% and prepaid 2.8%, slide 3), then turn it into a 12-month risk: `1 − (1 − p_month)^12`.

**Step 2: value of saving a customer** = 43% margin (Verizon Consumer segment, 3Q25) × monthly revenue × 24 months.

**Step 3: expected value of an offer** = save rate (20%) × 12-month risk × value − offer cost ($40). All figures are per 100,000 customers per year.
""")
code("""
dd = df[["Customer_ID", "churn", "rev_Mean", "months"]].copy()
dd["p"] = oof
dd["rev"] = dd.rev_Mean.fillna(dd.rev_Mean.median()).clip(lower=0)
p_sample = dd.churn.mean()

def simulate(r=0.015, H=12, margin=0.43, keep=24, cost=40, save=0.20):
    odds = dd.p / (1 - dd.p) * (r / (1 - r)) / (p_sample / (1 - p_sample))
    p_year = 1 - (1 - odds / (1 + odds)) ** H
    V = margin * dd.rev * keep
    ev = save * p_year * V - cost
    k = 100_000 / len(dd)
    def policy(mask):
        n = mask.sum() * k; saved = (save * p_year * mask).sum() * k
        gain = (save * p_year * V * mask).sum() * k; c = cost * n
        return dict(contacted=n, saved=saved, margin_kept=gain, offer_cost=c, net=gain - c)
    out = {}
    for name, score in [("Model, ranked by risk", dd.p), ("Model, ranked by revenue at risk", ev)]:
        rk = score.rank(ascending=False, pct=True)
        best = max((dict(share=q, **policy(rk <= q)) for q in np.arange(0.01, 0.61, 0.01)), key=lambda t: t["net"])
        out[name] = best
    out["Rule: tenure 10–13 months"] = dict(share=np.nan, **policy(dd.months.between(10, 13)))
    out["Offer to all customers"] = dict(share=1.0, **policy(np.ones(len(dd), bool)))
    return pd.DataFrame(out).T

P = simulate()
P.round(2)
""")
code("""
order = ["Offer to all customers", "Rule: tenure 10–13 months", "Model, ranked by risk", "Model, ranked by revenue at risk"]
fig, ax = plt.subplots(figsize=(8, 3))
vals = P.loc[order, "net"] / 1e6
ax.barh(order, vals, color=["#adb5bd" if v < 0 else "#2f9e44" for v in vals])
for i, v in enumerate(vals): ax.text(v + (0.03 if v >= 0 else -0.03), i, f"{v:+.2f}M", va="center", ha="left" if v >= 0 else "right", fontsize=9)
ax.axvline(0, color="k", lw=0.8); ax.set_xlabel("net profit per year, $M (per 100k customers)"); ax.set_xlim(-2.0, 0.8); plt.show()
best = P.loc["Model, ranked by revenue at risk"]
print(f"chosen policy: contact top {best.share:.0%} → {best.contacted:,.0f} customers, save {best.saved:,.0f}, "
      f"margin kept ${best.margin_kept:,.0f}, cost ${best.offer_cost:,.0f}, NET ${best.net:,.0f}, return on spend {best.net / best.offer_cost:.0%}")
print(f"revenue-at-risk ranking earns {best.net / P.loc['Model, ranked by risk', 'net']:.1f}× more than risk-only ranking")
""")
md("### Sensitivity: what if our assumptions are wrong? (slide 14)")
code("""
scen = [("Base case", {}), ("Real churn 1.12% / month", dict(r=0.0112)), ("Real churn 2% / month", dict(r=0.02)),
        ("Offer saves 10% of leavers", dict(save=0.10)), ("Offer saves 30% of leavers", dict(save=0.30)),
        ("Offer costs $20", dict(cost=20)), ("Offer costs $60", dict(cost=60)), ("Margin 30% instead of 43%", dict(margin=0.30)),
        ("Saved customer stays 12 months", dict(keep=12)), ("Look 6 months ahead, not 12", dict(H=6))]
sens = pd.DataFrame({n: simulate(**kw).loc["Model, ranked by revenue at risk", ["share", "net"]] for n, kw in scen}).T
print(sens.assign(net=lambda t: t.net.map("${:,.0f}".format)).to_string())
print("\\nall scenarios positive:", (sens.net > 0).all())
for s in [0.04, 0.05, 0.06, 0.08]:
    print(f"save rate {s:.0%}: best net ${simulate(save=s).loc['Model, ranked by revenue at risk', 'net']:,.0f}")
""")

md("""
## 8. Summary
**Problem.** Customers leave when the 1-year contract ends, when the handset gets old or cheap, and when usage quietly falls.
A blanket offer or a simple rule loses money because most customers in risky groups would stay anyway.

**Solution — Contract-Renewal Retention Program.** Every quarter the LightGBM model (ROC-AUC 0.706, 5-fold CV) scores all customers.
Company A contacts the top 15% by *revenue at risk* and picks the offer from each customer's main reason
(usage check-in, renewal bonus, handset upgrade, plan right-sizing).

**Impact.** About **+$434k net profit a year per 100,000 customers** (72% return on offer spend), positive in all 10 sensitivity scenarios;
break-even when the offer keeps ≈5% of would-be leavers.

**Limits.**
- Save rate (20%) and offer cost ($40) are assumptions → a 3-month pilot with a random holdout must measure them.
- The care-call effect is a correlation, not proven cause.
- The data is a balanced sample; dollar figures depend on the assumed real churn (tested 1.12%–2%).
- The model ceiling (~0.71 AUC) comes from missing data: contract end dates and competitor offers would help most.

**Generative AI disclosure.** Claude (Anthropic) was used for code assistance, analysis discussion and slide drafting; all results were checked by the author.
The chat link is in the list of references.
""")

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                                  "language_info": {"name": "python"}})
out = ROOT / "deliverables" / "Zou_What.ipynb"
nbf.write(nb, out)
print("wrote", out, len(cells), "cells")
