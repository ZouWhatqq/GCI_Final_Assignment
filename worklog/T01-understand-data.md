# T01 — รู้จักข้อมูล   (แตกมาจาก: — · ขั้น: Problem Understanding → Data Understanding)

## 1. เห็นอะไร / จะทำอะไร
- อ่าน `README.ipynb` + `tutorial.ipynb` แล้ว:
  - งาน = ทำนาย **ความน่าจะเป็น** ผิดนัดชำระ (`TARGET`=1) → binary classification, วัดด้วย **ROC-AUC** (ดูแค่ "การเรียงลำดับ" ไม่ดูว่า prob calibrate ไหม)
  - กฎสำคัญ: ห้ามใช้ข้อมูลภายนอก · **ห้าม hand-labeling** (รวมถึง "ตั้งกฎจาก EDA แล้วกำหนดค่าทำนายเองบางแถว") → ทุกการจัดการความผิดปกติต้องทำเป็น *feature / preprocessing* ที่ใช้กับข้อมูลใหม่ได้ ไม่ใช่ไปแก้ค่าทำนาย · ตั้ง seed · อ้างอิงโค้ดที่ยืมมา
  - tutorial ใช้ 5 features (`NAME_CONTRACT_TYPE, AMT_INCOME_TOTAL, EXT_SOURCE_2, OWN_CAR_AGE, ORGANIZATION_TYPE`), holdout 70/30, LogReg + RandomForest
  - ⚠️ ข้อสังเกต: `CLAUDE.md` เดิมเขียนว่า tutorial ใช้ EXT_SOURCE_1/2/3 + DAYS_BIRTH + AMT_CREDIT — **ไม่ตรงกับ tutorial จริง**
- **คาดไว้ก่อนรัน:** tabular ~30 features, imbalance ~8%, มี `DAYS_EMPLOYED=365243`, EXT_SOURCE_1 หายเยอะ (จาก Kaggle ต้นฉบับ)

## 2. Code เช็ค → `experiments/T01_overview.py`
shape · dtype · % missing (train vs test) · describe · value counts + target rate ของทุกคอลัมน์หมวดหมู่ · AUC ของ ID

## 3. อ่านผล
- **ชนิดข้อมูล: tabular** แถวละ 1 ใบสมัคร ไม่มีเวลาต่อเนื่อง (ไม่ใช่ time series) → `DAYS_*` คือ "นับถอยหลังจากวันยื่นกู้"
- train 171,202 × 34 · test 61,500 × 33 · `TARGET` = **8.07%**
- 33 features: ตัวเลข 22 · หมวดหมู่ (object) 10 · ID 1
- **% missing ของ train กับ test แทบเท่ากันทุกคอลัมน์** (ต่างกัน ≤0.5%) → น่าจะสุ่มแบ่ง train/test → CV แบบ stratified สุ่มน่าจะสะท้อน LB ได้ดี ✅ ตรงที่คาด
- `SK_ID_CURR`: train = 0…171201, test = 171202…232701 (เรียงใหม่), AUC(ID→TARGET) = **0.503** → ID ไม่มีสัญญาณ ✅ ไม่ต้องใช้
- คอลัมน์ที่หายเยอะ: `EXT_SOURCE_1` 69.5% · `OWN_CAR_AGE` 66% · `EXT_SOURCE_3` 32% · `AMT_REQ_CREDIT_BUREAU_*` 13.5% (4 คอลัมน์หายเท่ากันเป๊ะ)
- อายุ = −DAYS_BIRTH/365.25 → **21.0 – 69.1 ปี** ✅ สมเหตุสมผล (ไม่มีเด็กกู้)
- **เซอร์ไพรส์ (ไม่ตรงที่คาด):**
  1. `OCCUPATION_TYPE` **ไม่มี missing** แต่มีค่า `"Other"` 31% — ใน Kaggle ต้นฉบับคอลัมน์นี้หาย ~31% → ผู้จัดน่าจะ **เติม missing เป็น "Other"**
  2. `ORGANIZATION_TYPE = XNA` 30,898 แถว ≈ `NAME_INCOME_TYPE = Pensioner` 30,895 แถว → น่าจะเป็นกลุ่มเดียวกัน (+ `DAYS_EMPLOYED=365243`)
  3. `REGION_POPULATION_RELATIVE` มีแค่ **81 ค่า** และ test ไม่มีค่าใหม่เลย → จริง ๆ คือ **รหัสภูมิภาค** ไม่ใช่ตัวเลขต่อเนื่อง
  4. `EXT_SOURCE_3` มีแค่ 784 ค่า (EXT_SOURCE_1 มี 49k) → ถูก discretize มาแบบไหนสักอย่าง
  5. `AMT_REQ_CREDIT_BUREAU_QRT` max = **261** (75% = 0) · `OWN_CAR_AGE` max 91 · `AMT_INCOME_TOTAL` max 13.5 ล้าน
  6. `AMT_GOODS_PRICE` ไม่หายเลย (ต้นฉบับหายในสินเชื่อ revolving) → อาจถูกเติมค่า
  7. คอลัมน์ที่มีใน Kaggle แต่ไม่มีในชุดนี้: `FLAG_OWN_CAR`, `FLAG_OWN_REALTY`, `AMT_REQ_CREDIT_BUREAU_DAY/WEEK` ฯลฯ → `OWN_CAR_AGE` หาย ≈ "ไม่มีรถ"

## 4. สรุป
- **สรุปผล:** tabular binary classification, ข้อมูลสะอาดระดับหนึ่งแต่มี "ร่องรอยการเติมค่า" และค่าพิเศษซ่อนอยู่หลายจุด, train/test มาจากการกระจายเดียวกัน
- **จุดน่าสนใจ:**
  - ค่า missing / ค่าพิเศษ (365243, XNA, "Other") น่าจะ **เป็นสัญญาณ** ไม่ใช่แค่ขยะ — เช่น Pensioner ผิดนัด 5.4% vs Working 9.5%
  - target rate ต่างกันชัดในหลายหมวด: Rented apartment 12.9%, With parents 11.8%, Drivers 11.7%, Academic degree 1.0%
- **ตารางข้อสงสัย/ปัญหา**

| # | เจออะไร | หลักฐาน | สถานะ | ขุดลึก (drill-down) | ถอยดูภาพรวม (drill-up) |
|---|---|---|---|---|---|
| 1 | "Other" ใน OCCUPATION_TYPE = missing ที่ถูกเติม? | 31% (train/test เท่ากัน) | 🔍 | เช็คว่า Other กระจุกกับ Pensioner/XNA ไหม → T02 | มีคอลัมน์ไหนอีกที่ถูกเติม missing? (`AMT_GOODS_PRICE`, `CNT_FAM_MEMBERS`) → T03 |
| 2 | ORG=XNA ≈ Pensioner ≈ DAYS_EMPLOYED=365243 | 30,898 vs 30,895 | 🔍 | cross-tab 3 คอลัมน์ → T02 | ค่าพิเศษแบบ 365243 มีใน `DAYS_*` อื่นไหม → T02 |
| 3 | REGION_POPULATION_RELATIVE เป็นรหัสภูมิภาค | 81 ค่า, test ไม่มีค่าใหม่ | ❗ (ยืนยันจากจำนวนค่า) | ใช้เป็น categorical / group-key ได้ → T06 | คอลัมน์ไหนอีกที่ "ดูเหมือนตัวเลขแต่จริงเป็นหมวด" (EXT_SOURCE_3 784 ค่า?) |
| 4 | ค่าสุดโต่ง: BUREAU_QRT 261, CAR_AGE 91, INCOME 13.5M | 1–2 แถว/คอลัมน์ | 🔍 | ดูแถวจริง → T02 | ไล่เช็คทุกคอลัมน์ด้วยกฎเดียวกัน → T02 |
| 5 | CODE_GENDER=XNA 4 แถว, FAMILY=Unknown 2 แถว, Income type หายาก (<15 แถว) | มีแค่ใน train | ❗ | น้อยมาก ไม่กระทบโมเดล | ⚠️ ต้องจัดการตอน encode (test ไม่มีหมวดนี้) |
| 6 | ID มีสัญญาณไหม | AUC 0.503 | ✖️ | — | — |

- **⚠️ จุดที่ต้องระวัง**
  - ห้ามแก้/ตัดสิน test แบบเฉพาะแถว (hand-labeling) — ทุกการแก้ต้องเป็นกฎเดียวที่ใช้กับ train+test
  - imbalance 8% → ใช้ StratifiedKFold, ไม่ต้อง oversample (AUC ไม่สนเรื่อง threshold)
  - `CLAUDE.md` เดิมอธิบาย tutorial ผิด → อย่าอ้างอิงจุดนั้น
  - ⏰ README บอก deadline **20 พ.ย. 2026** (วันนี้ 27 พ.ย.) → ต้องถามผู้ใช้ว่ายังส่ง Omnicampus ได้ไหม
- **การตัดสินใจ:** ยังไม่แก้อะไร — T01 เป็นการสำรวจอย่างเดียว · ใช้ 5-fold Stratified CV + LightGBM เป็นเครื่องวัดกลาง
- **task ใหม่**
  - **T02 (สูง)** ตรวจความสมเหตุสมผลของตัวเลข + ค่าพิเศษ (#2, #4) + ความสัมพันธ์ที่เป็นไปไม่ได้ข้ามคอลัมน์
  - **T03 (สูง)** รูปแบบ missing / ค่าที่ถูกเติม (#1) — missing เป็นสัญญาณไหม
  - **T04 (สูง)** สร้าง baseline + CV harness กลาง + วัด noise ของ CV (ทุก task หลังจากนี้ใช้ตัวนี้วัด)
  - T06 (กลาง) ใช้ REGION เป็นกลุ่ม → feature เทียบกับกลุ่ม (#3)
  - แผนการทำ: T02 ‖ T03 ‖ T04 ไม่พึ่งกัน → **T04 ส่ง Builder B ทำคู่ขนาน**, T02/T03 Lead ทำเอง (ผลจะเปลี่ยนแผน feature)
