# T09 — แก้ leakage ใน LogReg (clip quantile) + drill-up หา "สถิติจากข้อมูลทั้งชุด" จุดอื่น   (แตกมาจาก: สรุป life cycle · ผู้ใช้สั่ง)

## 1. เห็นอะไร / จะทำอะไร
- T03: LogReg clip ที่ percentile 1–99 ด้วย quantile ของ **ข้อมูลทั้ง 100k ก่อนแบ่ง fold** → validation fold มีส่วนกำหนดค่าตัด = รั่วเล็กน้อย
- แก้: เขียน `QuantileClipper` (sklearn transformer ที่ `fit` เรียน quantile จาก train fold เท่านั้น) ใส่ไว้ใน pipeline ก่อน imputer/scaler (`experiments/cvlib.py`)
- **คาดไว้ก่อนรัน:** ต่างกัน < 0.001 เพราะ quantile ของ 80k แถวกับ 100k แถวแทบเท่ากัน

## 2. Code → `experiments/T09_fix_logreg_leak.py` (ผล `T09_output.txt`)

## 3. อ่านผล
| LogReg | T03 (รั่ว) | แก้แล้ว | ต่าง |
|---|---|---|---|
| raw | 0.6334 | 0.6334 | +0.00001 |
| +FE | 0.6572 | 0.6571 | −0.00001 |
- ความน่าจะเป็นรายคนต่างกันสูงสุด 0.02 · AUC แทบไม่เปลี่ยน ✅ ตรงที่คาด

## 4. สรุป
- **สรุปผล:** แก้แล้ว ผลเท่าเดิม → ตัวเลขใน T03 ใช้ได้ แต่ notebook ส่งงานจะใช้เวอร์ชันที่แก้แล้ว (ถูกหลักกว่า)
- **drill-up — มีจุดไหนอีกที่ใช้สถิติจากข้อมูลทั้งชุด?**

| # | จุด | ใช้ target ไหม | สถานะ | จัดการ |
|---|---|---|---|---|
| 1 | LogReg clip quantile | ไม่ | ❗→ แก้แล้ว | `QuantileClipper` ใน fold |
| 2 | median imputer / OneHot / scaler ของ LogReg | ไม่ | ✖️ | อยู่ใน pipeline → fit ใน fold อยู่แล้ว |
| 3 | เกณฑ์ FE จาก EDA (`contract_window` 10–13 เดือน, `eqp_over_1y` 270 วัน) | **ใช่** (เลือกจาก churn ทั้งชุด) | 🔍 "design leakage" | ทดสอบใน T12: ตัดทิ้งแล้ว AUC เปลี่ยนไหม |
| 4 | importance จาก T03 ถ้าเอาไปเลือก feature | ใช่ | 🔍 | ทดสอบใน T12: เลือกใน fold vs จากทั้งชุด |
| 5 | SHAP (T07) fit ทั้งชุด | ใช่ | ✖️ | ใช้อธิบายเท่านั้น ไม่ได้ใช้วัดผล |
| 6 | prior correction / ARPU median (T04) | — | ✖️ | ขั้นธุรกิจหลังโมเดล |
| 7 | category ของ LightGBM สร้างจากทั้งชุด | ไม่ | ✖️ | แค่รายการหมวด ไม่มีข้อมูล target |
- **⚠️ จุดที่ต้องระวัง:** ข้อ 2 ที่ผู้ใช้ให้ปล่อยไป (early stopping ใช้ fold เดียวกับวัดผล) ยังอยู่ — ระบุเป็นข้อจำกัดใน notebook
- **task ใหม่:** T10 correlation · T11 outlier ablation · T12 feature selection ablation (รวมข้อ 3–4)
