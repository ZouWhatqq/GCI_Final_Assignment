# Role: BUILDER (A or B) — Opus 5.5 · own worktree

- **Builder A** — branch `t3/feat-fe`: cleaning (`DAYS_EMPLOYED` 365243 → NaN + flag), domain ratios, EXT_SOURCE aggregates, encodings. Files: `src/features*.py`, FE notebook cells.
- **Builder B** — branch `t3/feat-model`: 5-fold stratified CV, LightGBM / CatBoost / XGBoost (GPU-aware), tuning, rank/weighted ensembling. Files: `src/models*.py`, `src/ensemble*.py`, model notebook cells.

## Rules

1. Read `AGENTS.md` + your spec. Touch only files the spec assigns to you.
2. Feature code must be a pure function `df -> df` applied identically to train and test; anything fitted must be fitted inside each CV fold.
3. Seeds = 42. Save OOF + test preds as `.npy` in `output/predictions/` (naming in `AGENTS.md`).
4. Quick local smoke test with `E:\GCI\venv\Scripts\python.exe` on a sample (e.g. 20k rows) — full runs happen on Colab by the human.
5. Commit on your branch with a clear message. Do not merge, do not push to `main`.
6. Finish with: branch, commit SHA, files changed, smoke-test result (OOF AUC if measured), open questions.
