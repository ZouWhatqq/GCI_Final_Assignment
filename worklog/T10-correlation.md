# T10 — Correlation analysis (ตัวเลข)   (แตกมาจาก: ผู้ใช้ขอ · ขั้น: EDA → ใช้ตัดสินใจ FE / feature selection)

## 1. เห็นอะไร / จะทำอะไร
- คำถาม: correlation matrix ช่วยตัดสินใจ FE และ feature importance ได้แค่ไหน?
- ทำ 4 อย่าง:
  1. **feature ซ้ำกันเอง** — Spearman matrix ของ 92 ตัวเลข (ใช้ Spearman เพราะข้อมูลเบ้ขวามาก/มี outlier) + จัดกลุ่ม (hierarchical clustering, |ρ| ≥ ~0.85)
  2. **ความสัมพันธ์กับ churn** 3 แบบ: Pearson (เส้นตรง), Spearman (ทิศเดียว), Mutual Information (รูปแบบไหนก็ได้) → เทียบลำดับกับ SHAP (T07)
  3. **FE ใหม่ซ้ำกับตัวแม่ไหม**
  4. หมวดหมู่: Cramér's V กับ churn
- **คาดไว้ก่อนรัน:** usage หลายคอลัมน์ซ้ำกันมาก · corr กับ churn ต่ำทุกตัว (เพราะ AUC แค่ 0.7) · ลำดับ corr ≈ ลำดับ importance

## 2. Code → `experiments/T10_correlation.py` (ผล `T10_output.txt`)

## 3. อ่านผล
**(1) ซ้ำกันเยอะมาก ✅**
- 67 คู่ |ρ| > 0.9 · 31 คู่ > 0.95 · ซ้ำเกือบ 100%: `totcalls`≈`adjqty`, `totmou`≈`adjmou`, `plcd_vce`≈`attempt`, `ovrmou`≈`ovrrev` (0.998)
- 17 กลุ่มรวม 56 feature → เหลือตัวแทน **53 จาก 92** ได้ เช่น กลุ่ม voice calls 9 ตัว, กลุ่ม mou 7 ตัว, กลุ่ม revenue 4 ตัว, กลุ่ม call center 4 ตัว

**(2) corr กับ churn ต่ำทุกตัว ✅ — สูงสุดแค่ 0.145** (`eqp_over_1y`) → ไม่มี feature ตัวเดียวที่ทำนายได้ ต้องรวมหลายตัว (สอดคล้อง AUC 0.71)
- ❌ **ไม่ตรงที่คาด: ลำดับ corr ≠ ลำดับ importance** — rank-agreement กับ SHAP แค่ 0.43 (Pearson), 0.38 (Spearman), 0.45 (MI)
- **feature สำคัญที่ corr แทบเป็นศูนย์ (ความสัมพันธ์ไม่เป็นเส้นตรง):**

| feature | Pearson กับ churn (อันดับ) | SHAP อันดับ | ทำไม |
|---|---|---|---|
| `months` | 0.021 (#52) | **#2** | หน้าผาที่ 10–12 เดือน: ขึ้นแล้วลง → เส้นตรงหักล้างกันเอง |
| `mou_trend3` | −0.005 (#81) | **#3** | อันตรายเฉพาะช่วง 0.5–0.8; ค่าสุดโต่ง 2 ฝั่งทำ corr หาย |
| `change_mou` | −0.03 (#43) | #8 | เหมือนกัน |
| `mrc_share` | −0.04 (#30) | #9 | — |
  - Mutual Information จับได้ดีกว่า: `months` MI สูงสุด (0.019), `mou_trend3` อันดับต้น (0.015)
- **feature ที่ corr สูงแต่ importance ต่ำ (ถูกตัวอื่นแทนแล้ว):** `eqp_over_1y` corr อันดับ 1 แต่ SHAP #41 (เพราะ `eqpdays` มีข้อมูลเดียวกันละเอียดกว่า) · `mou_Mean`, `comp_vce_Mean`, `complete_Mean` corr อันดับ 9–13 แต่ SHAP #45–76 (อยู่ในกลุ่มซ้ำ → importance ถูกแบ่งกระจาย)

**(3) FE ใหม่:**
| FE | ซ้ำกับตัวแม่ (max |ρ|) | corr กับ churn เทียบตัวแม่ที่ดีสุด | สรุป |
|---|---|---|---|
| `contract_window` | 0.47 | **0.090 vs 0.044** (เพิ่ม 2 เท่า) | ✅ แปลงความไม่เป็นเส้นตรงให้เป็นเส้นตรง — ช่วย LogReg |
| `mou_vs_life` | 0.46 | **0.096 vs 0.068** | ✅ ข้อมูลใหม่ |
| `mou_trend3` | 0.86 | 0.079 vs 0.068 | ✅ (และ SHAP #3) |
| `overage_share` | **0.985** | 0.027 vs 0.026 | ❌ ซ้ำ `ovrrev_Mean` |
| `rev_trend3` | **0.94** | 0.010 vs 0.026 | ❌ ซ้ำ `change_rev` |
| `eqp_age_ratio`, `mrc_share`, `drop_rate` | 0.44–0.61 | ต่ำกว่าตัวแม่ | กลาง ๆ (แต่ `mrc_share` SHAP #9) |

**(4) หมวดหมู่ (Cramér's V):** `hnd_webcap` 0.091 · `crclscod` 0.081 · `asl_flag` 0.069 · `dualband` 0.054 · `area` 0.052 · ข้อมูลครัวเรือน (kid*, marital) < 0.03

## 4. สรุป
- **สรุปผล:** correlation matrix มีประโยชน์ **2 อย่าง**: (1) หา feature ซ้ำ → ลดจาก 92 เหลือ 53 ได้ (2) ตรวจว่า FE ใหม่ให้ข้อมูลใหม่หรือแค่ซ้ำตัวแม่ · แต่ **ห้ามใช้ corr กับ target เลือก feature** — จะทิ้ง `months` และ `mou_trend3` ซึ่งเป็นอันดับ 2–3 ของโมเดล
- **จุดน่าสนใจ (ใช้บนสไลด์ได้):** "ความสัมพันธ์ที่สำคัญที่สุดไม่ใช่เส้นตรง" — อายุสัญญามี corr แค่ 0.02 แต่เป็นปัจจัยอันดับ 2 เพราะความเสี่ยงพุ่งเฉพาะช่วงเดือน 10–12 → เหตุผลที่เลือกโมเดลต้นไม้ (LightGBM) แทนเส้นตรง (LogReg 0.657 vs 0.706)

| # | เจออะไร | หลักฐาน | สถานะ | ขุดลึก (drill-down) | ถอยดูภาพรวม (drill-up) |
|---|---|---|---|---|---|
| 1 | corr ทำนาย importance ไม่ได้ | rank-agreement 0.38–0.45 | ❗ | สาเหตุ: ความไม่เป็นเส้นตรง + feature ซ้ำแบ่ง importance | ใช้ MI/SHAP แทน corr เวลาคัด feature |
| 2 | feature ซ้ำแบ่ง importance กัน | `mou_Mean` corr #9 แต่ SHAP #45 | ❗ | gain ถูกกระจายไปทั้งกลุ่ม | อ่าน importance ราย feature ผิดได้ → ใช้ **SHAP แบบรวมกลุ่ม** (T07) ซึ่งถูกต้องกว่า |
| 3 | `overage_share`, `rev_trend3` ซ้ำตัวแม่ | ρ 0.985 / 0.94 | ✖️ ไม่เสียหาย | โมเดลต้นไม้ไม่เดือดร้อน | ตัดได้ใน notebook ส่ง ทำให้อธิบายง่ายขึ้น |
| 4 | multicollinearity กับ LogReg | 67 คู่ > 0.9 | ⚠️ | สัมประสิทธิ์ไม่เสถียร (ตีความ coef ไม่ได้) | มี regularization C=0.1 ช่วยอยู่ · ไม่ใช้ coef อธิบายธุรกิจ |
| 5 | corr กับ churn สูงสุดแค่ 0.145 | — | ✖️ | ปัญหานี้ยากโดยธรรมชาติ | ตรงกับ AutoGluon เพดาน 0.71 (T08) |

- **⚠️ จุดที่ต้องระวัง:** Pearson บนข้อมูลเบ้ขวา + outlier เชื่อไม่ได้ → ใช้ Spearman · MI คำนวณบน sample 30k (มีความแกว่ง)
- **การตัดสินใจ:** ใช้กลุ่ม correlation ไปทดสอบ "ตัด feature ซ้ำ" ใน T12 · ข้อความ "ความสัมพันธ์ไม่เป็นเส้นตรง" ใช้บนสไลด์ Experiments
- **task ใหม่:** T11 outlier ablation · T12 feature selection ablation (กำลังรัน)
