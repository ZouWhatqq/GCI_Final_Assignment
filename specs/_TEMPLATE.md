# Spec NNN — <title>

Status: DRAFT | APPROVED | SHIPPED

## Goal
<what and why; expected effect on OOF AUC>

## Split
- **Builder A (t3/feat-fe):** <tasks, files>
- **Builder B (t3/feat-model):** <tasks, files>
- **Copywriter:** <docs, or "none">

## Acceptance checks
- [ ] OOF AUC ≥ <baseline> (5-fold, seed 42)
- [ ] No leakage (Playtester PASS)
- [ ] `scripts/check_submission.py` passes (if shipping)

## Gate log
- Spec approved: <date>
- Ship approved: <date>
