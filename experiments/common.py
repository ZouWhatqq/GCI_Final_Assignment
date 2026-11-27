"""Shared loader for Company A telecom data."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "Final Assignment" / "telecom"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
SEED = 42

def setup_print():
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 220, "display.max_rows", 200, "display.max_columns", 60)

def load():
    client = pd.read_csv(DATA / "Client.csv")
    record = pd.read_csv(DATA / "Record.csv")
    return client, record, record.merge(client, on="Customer_ID", how="inner")
