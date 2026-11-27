"""T01 — รู้จักข้อมูล + คุณภาพข้อมูล (Company A telecom)."""
import numpy as np, pandas as pd
from common import load, setup_print
setup_print()
client, record, df = load()
print("client", client.shape, "record", record.shape, "merged", df.shape)
print("ID unique client/record:", client.Customer_ID.is_unique, record.Customer_ID.is_unique,
      "| IDs match:", set(client.Customer_ID) == set(record.Customer_ID),
      "| ID range", df.Customer_ID.min(), df.Customer_ID.max())
print("duplicate rows (excl ID):", df.drop(columns="Customer_ID").duplicated().sum())
print("churn rate:", df.churn.mean().round(4))
from sklearn.metrics import roc_auc_score
print("AUC(Customer_ID -> churn):", round(roc_auc_score(df.churn, df.Customer_ID), 4))

obj = df.select_dtypes("object").columns.tolist()
num = [c for c in df.columns if c not in obj + ["Customer_ID", "churn"]]
print(f"\n{len(num)} numeric, {len(obj)} object")

miss = df.isna().mean().sort_values(ascending=False)
print("\nmissing > 0:\n", miss[miss > 0].round(3).to_string())

print("\nnumeric summary")
d = df[num].describe(percentiles=[.01, .5, .99]).T
d["n_neg"] = (df[num] < 0).sum()
d["n_zero"] = (df[num] == 0).sum()
print(d[["min", "1%", "50%", "99%", "max", "n_neg", "n_zero"]].round(2).to_string())

print("\ncategorical: values + churn rate")
for c in obj:
    g = df.groupby(c, dropna=False).churn.agg(["size", "mean"]).sort_values("size", ascending=False)
    print(f"\n[{c}] nunique={df[c].nunique()} missing={df[c].isna().mean():.3f}")
    print(g.head(10).round(3).to_string())
