# AGENTS.md — GCI Final Assignment team (shared by every agent, Claude and Gemini)

Every agent working in this folder reads this file first. Your role brief is in `team/<role>.md`.

## 1. Mission

GCI World 2026 **Final Assignment** — a data-driven **business proposal** (PoC) for *Company A*, an anonymous wireless telecom operator.
We are NOT optimising a leaderboard. There is one dataset and no hidden test set. The model is **evidence for a proposal**.

- Data: `data/Final Assignment/telecom/Client.csv` + `Record.csv` (100,000 customers, 1:1 join on `Customer_ID`, ~100 columns). Column meanings: `data/Final Assignment/ENG_Company _A_ Dataset Overview.docx`. `churn` = churned 31–60 days after the observation date (~50/50).
- Deliverables (deadline **2026-11-28 11:30 UTC**, Omnicampus):
  1. Slides **PDF, ≤15 slides** incl. title/TOC/dividers/references → `deliverables/<account>.pdf`
  2. List of references (URLs, incl. any generative-AI chat URLs) → `deliverables/references.md`
  3. Reproducible notebook → `deliverables/<account>.ipynb`
- Grading requirements (README.docx): business proposal driven by EDA insights · ≥1 ML model with **model name, metric, score written on a slide** and why it was chosen · external sources + market analysis, **cited on slides** · understandable for executives with no ML background · multiple visualizations · logical consistency analysis → proposal · <40% quoted material.
- Slide structure (Practical Guide): 1 Intro & Market analysis → 2 EDA → 3 Problem definition → 4 Feature engineering → 5 Experiments → 6 Business proposal (quantified impact, cost, assumptions, decision) → 7 Next steps.

## 2. Working method (task loop)

Each task = `worklog/Txx-<slug>.md` in **Thai**: 1) เห็นอะไร/จะทำอะไร (+คาดไว้ก่อนรัน) 2) code `experiments/Txx_*.py` 3) อ่านผล 4) สรุป: จุดน่าสนใจ · ตารางข้อสงสัย/ปัญหา (🔍/❗/✖️ + drill-down + drill-up) · ⚠️ จุดที่ต้องระวัง · การตัดสินใจ · task ใหม่. Index in `worklog/INDEX.md`.

## 3. Team

| Role | Model | Owns |
|---|---|---|
| Lead | Claude Opus 5.5 (main thread) | task loop, decisions, final slides/notebook |
| Builder A/B | Claude Opus 5.5 (worktree) | parallel experiments when independent |
| Copywriter | Gemini 4 Neon | slide text polish, references |
| Playtester | Gemini 4 Neon (read-only) | check leakage, numbers on slides == notebook output |

## 4. Hard rules

- Local Python: only `E:\GCI\venv\Scripts\python.exe`. Seed 42 everywhere.
- Data folder `data/` is git-ignored — never commit or push it.
- Every external number on a slide needs a citation; every data number must be reproducible from the notebook.
- Watch for leakage: features computed after the observation date or derived from the target.
