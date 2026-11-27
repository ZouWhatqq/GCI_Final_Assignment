"""T01 — รู้จักข้อมูล: shape, dtype, target, missing, cardinality, train/test diff."""
import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 200, "display.max_rows", 100, "display.max_columns", 50)

tr = pd.read_csv("data/input/train.csv")
te = pd.read_csv("data/input/test.csv")
print("train", tr.shape, "test", te.shape)
print("ID range train", tr.SK_ID_CURR.min(), tr.SK_ID_CURR.max(), "test", te.SK_ID_CURR.min(), te.SK_ID_CURR.max())
print("TARGET mean", tr.TARGET.mean().round(4), "\n")

rows = []
for c in te.columns:
    rows.append(dict(col=c, dtype=str(tr[c].dtype), nuniq=tr[c].nunique(),
                     miss_tr=round(tr[c].isna().mean(), 3), miss_te=round(te[c].isna().mean(), 3),
                     sample=str(tr[c].dropna().unique()[:4].tolist())[:60]))
print(pd.DataFrame(rows).to_string(index=False))

print("\nnumeric describe")
print(tr.describe().T[["min", "25%", "50%", "75%", "max"]].round(3).to_string())

# --- drill: categorical value counts + target rate, ID order vs target
from sklearn.metrics import roc_auc_score
print("\nAUC(SK_ID_CURR -> TARGET) =", round(roc_auc_score(tr.TARGET, tr.SK_ID_CURR), 4))
for c in tr.select_dtypes("object").columns:
    g = tr.groupby(c).TARGET.agg(["size", "mean"]).sort_values("size", ascending=False)
    g["test_n"] = te[c].value_counts().reindex(g.index).fillna(0).astype(int)
    print(f"\n[{c}]\n" + g.head(12).round(3).to_string())
print("\nREGION_POPULATION_RELATIVE nunique train/test:", tr.REGION_POPULATION_RELATIVE.nunique(), te.REGION_POPULATION_RELATIVE.nunique(),
      "| test values unseen in train:", (~te.REGION_POPULATION_RELATIVE.isin(tr.REGION_POPULATION_RELATIVE)).sum())
print("EXT_SOURCE_3 top values:", tr.EXT_SOURCE_3.value_counts().head(5).to_dict())
