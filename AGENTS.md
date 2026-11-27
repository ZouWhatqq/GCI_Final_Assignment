# AGENTS.md — GCI Agent Team (shared by every agent, Claude and Gemini)

Every agent working in this folder reads this file first. Your role brief is in `team/<role>.md`.

## 1. Mission

GCI Global 2026 — Home Credit Default Risk. Predict `TARGET` (1 = payment difficulty) per `SK_ID_CURR`.
Metric: **ROC-AUC**. Submission: CSV `SK_ID_CURR,TARGET`, 61,500 rows, same ID order as `sample_submission.csv`.
Full competition doctrine (Colab rules, roadmap, data notes): `E:\GCI\CLAUDE.md`.

## 2. Team (one human gate)

```
             You (human) ── approve spec ── approve ship
                   │
            LEAD  Opus 5.5 · high        (main T3 thread, this folder)
     ┌─────────────┼──────────────────────────┐
 Builder A        Builder B               Copywriter
 Opus 5.5         Opus 5.5                Gemini 4 Neon
 t3/feat-fe       t3/feat-model           docs / notebook prose
     └──────┬──────┘
        Playtester  Gemini 4 Neon · read-only
            │ bugs → Lead (max 3 rounds)
```

| Role | Model (T3 `delegate_task` target) | Checkout | Owns |
|---|---|---|---|
| Lead | `claudeAgent` / `claude-opus-5-5`, effort `high` | project root | specs, task split, merges, final submission |
| Builder A | `claudeAgent` / `claude-opus-5-5` | worktree, branch `t3/feat-fe` | data cleaning, feature engineering (`src/features*.py`, FE notebook cells) |
| Builder B | `claudeAgent` / `claude-opus-5-5` | worktree, branch `t3/feat-model` | CV, LightGBM / CatBoost / XGBoost, tuning, ensembling (`src/models*.py`) |
| Copywriter | `antigravity` / `gemini-4-neon` | project root, `docs/` only | markdown cells, `docs/`, memo, citations |
| Playtester | `antigravity` / `gemini-4-neon` | project root, **read-only** | review: leakage, CV validity, seeds, submission format |

## 3. Workflow (every task)

1. **Spec** — Lead writes `specs/NNN-<slug>.md` from `specs/_TEMPLATE.md`.
2. **Gate 1: approve spec** — human says "approve" before any build starts.
3. **Build** — Lead delegates to Builder A and/or B in parallel worktrees; Copywriter in parallel when docs needed.
4. **Playtest** — Playtester reviews builder diffs + outputs, writes `reviews/NNN-round-K.md` (template `reviews/_TEMPLATE.md`).
5. **Bug loop** — bugs go to Lead → Lead re-delegates fixes → re-playtest. **Max 3 rounds.** After round 3 Lead stops and escalates to human.
6. **Gate 2: approve ship** — Lead merges branches to `main`, runs `scripts/check_submission.py`, shows OOF AUC + checklist. Human uploads to Omnicampus only after "approve ship".

## 4. Hard rules (all agents)

- **No external data.** Only `train.csv` / `test.csv`. **No hand-labeling** of test rows.
- `SEED = 42` everywhere (random, numpy, torch, every model). `StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)`.
- Never fit anything (encoders, scalers, target stats) on validation fold or test target info. Target encoding = in-fold only.
- Notebooks run on **Google Colab** (CPU or T4). Include the hardware-detection + path cells from `E:\GCI\CLAUDE.md`. Agents edit notebooks; the human runs them on Colab.
- Local Python: only `E:\GCI\venv\Scripts\python.exe` (3.11.9).
- Data is **not** copied into this repo. Local path: `E:\GCI\Competition\input\` (read-only). Colab: download via gdown from the official GCI folder.
- Cite borrowed code in a markdown cell / comment.
- Builders commit only on their own branch. Only Lead merges to `main`. Playtester never edits files except its review report.

## 5. Output convention

- OOF / test predictions: `output/predictions/<model>_<tag>_{oof,test}.npy`
- Submitted CSVs: `output/submitted/<YYYYMMDD>_<model>_lb<score>.csv`
- Log every submission (OOF AUC, public LB) in `docs/leaderboard.md`.
- Score history so far: LB 0.76507 → 0.76914 → 0.76961.
