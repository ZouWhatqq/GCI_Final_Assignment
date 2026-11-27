"""Gate-2 check: validate a submission CSV against sample_submission.csv.

Usage: E:\\GCI\\venv\\Scripts\\python.exe scripts/check_submission.py <submission.csv> [sample_submission.csv]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_SAMPLE = Path(r"E:\GCI\Competition\input\sample_submission.csv")


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    sub_path = Path(sys.argv[1])
    sample_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SAMPLE

    sub = pd.read_csv(sub_path)
    sample = pd.read_csv(sample_path)
    checks = {
        "columns == ['SK_ID_CURR', 'TARGET']": list(sub.columns) == ["SK_ID_CURR", "TARGET"],
        f"rows == {len(sample)}": len(sub) == len(sample),
        "ID order matches sample": len(sub) == len(sample)
        and (sub["SK_ID_CURR"].values == sample["SK_ID_CURR"].values).all(),
        "SK_ID_CURR is integer": pd.api.types.is_integer_dtype(sub["SK_ID_CURR"]),
        "no NaN / inf in TARGET": bool(np.isfinite(sub["TARGET"].to_numpy(dtype=float)).all()),
        "TARGET in [0, 1]": bool(sub["TARGET"].between(0, 1).all()),
        "TARGET not constant": sub["TARGET"].nunique() > 1,
    }
    for name, ok in checks.items():
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    passed = all(checks.values())
    print("RESULT:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
