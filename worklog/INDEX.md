# Worklog index — Final Assignment (Company A telecom)

| Task | เรื่อง | สถานะ | ผลหลัก |
|---|---|---|---|
| T01 | รู้จักข้อมูล + คุณภาพ | ✅ | 100k × 100, join สมบูรณ์, churn 49.6% (ถูกทำให้สมดุล), ตลาดสหรัฐฯ, churn พุ่งที่อายุสัญญา 10–12 เดือน |
| T02 | EDA หา pain point | ✅ | 3 pain points: หน้าผาหมดสัญญา (33%→65%) · เครื่องเก่า/ถูก · แพ็กเกจไม่เหมาะ+usage ลด · call center กลับด้าน |
| T03 | นิยามปัญหา + โมเดล | ✅ | LightGBM+FE AUC 0.706 (LogReg 0.657) · top10% churn 81% vs bottom 18% · driver = อายุเครื่อง, อายุสัญญา, usage trend |
| T04 | แปลงเป็นเงิน | ✅ | top 15% ตามเงินที่เสี่ยงหาย → +$0.43M/ปี ต่อ 100k ลูกค้า; กฎง่าย −$0.23M; ทุกคน −$1.63M; บวกทุก sensitivity |
| T05 | ตลาด + อ้างอิง | ✅ | ตลาดอิ่มตัว (1.7 เครื่อง/คน), churn Verizon 1.12% / AT&T 0.92% / จริง ~2%, margin 43%, ARPU AT&T $56.57 ≈ ของเรา $58.68 |
| T06 | ทางเลือกข้อเสนอ (คันโยก) | ✅ | **ลูกค้าเงียบ + usage ลด churn 72%** · เครือข่ายไม่ใช่ driver · ข้อเสนอแพงต้องใช้โมเดลเลือกคน · 3 ทิศทาง A/B/C ให้เลือก |
| T07 | อธิบายโมเดล (SHAP) | ✅ | 64% ของความเสี่ยงมาจากปัจจัยที่แก้ได้ · เหตุผลหลักของกลุ่มเสี่ยง: usage ลด 57%, หมดสัญญา 21%, เครื่อง 12% |
| T08 | AutoGluon (ผู้ใช้ขอ) | ✅ | AUC 0.708 vs LightGBM 0.706 (+0.0017 = noise) · เวลา 36 นาที vs 1 นาที · กำไร $413k vs $434k → ใช้ LightGBM เป็นหลัก, AutoGluon เป็นหลักฐานเปรียบเทียบ |
| T09 | แก้ leakage LogReg (clip ใน fold) + drill-up | ✅ | AUC เท่าเดิม (±0.00001) · ไล่หา global statistics อื่น 7 จุด → ส่งต่อ T12 |
| T10 | Correlation (ตัวเลข) | ✅ | 67 คู่ |ρ|>0.9 → ลด 92→53 ได้ · corr กับ churn สูงสุด 0.145 · **corr ≠ importance** (months corr 0.02 แต่ SHAP #2: ไม่เป็นเส้นตรง) · overage_share/rev_trend3 ซ้ำตัวแม่ |
| T11 | Outlier ablation | ✅ | LightGBM: winsorize/ตัด p99.9 ไม่เปลี่ยน · ตัดด้วย 3×IQR ลบลูกค้า 37% → AUC −0.009 · LogReg clip +0.002 |
| T12 | Feature selection ablation | ✅ | ตัด feature ไม่เคยดีขึ้น (top-30 −0.004, top-10 −0.022, ตัดซ้ำ −0.002) · leaky selection ไม่มีผล · flag จาก EDA ไม่จำเป็นกับต้นไม้ |
| T13 | slides (artifact, 15 หน้า) | ✅ | https://claude.ai/artifact/TD16wcViF6QqX335TJDtjD · ทิศทาง: A (Contract-Renewal) + เลือกข้อเสนอตามเหตุผลรายคน + insight ลูกค้าเงียบ · ไฟล์ใน deliverables/deck |
| T14 | notebook `Zou_What.ipynb` + references.md | ✅ | รันจบ 632 วิ ไม่มี error · ตัวเลขทุกตัวตรงสไลด์ (แก้สไลด์ 4 จุดที่ปัดเศษต่าง: handset 37%/56%, area corr −0.14, 4.6×, 2.8×) · สร้างจาก scripts/build_notebook.py |

## สรุปข้าม task (Lead)
- เส้นเรื่องเชื่อมกันครบ: EDA เจอ "หน้าผาหมดสัญญา + เครื่องเก่า" (T02) → โมเดลยืนยันว่าเป็น driver อันดับต้น (T03) → ข้อเสนอเน้นจังหวะต่อสัญญา/เปลี่ยนเครื่อง (T04)
- แต่ **กฎง่ายจาก EDA อย่างเดียว (ติดต่อทุกคนเดือน 10–13) ขาดทุน** → เหตุผลที่ต้องใช้ ML = เลือกคนในกลุ่มนั้นให้แม่น + ถ่วงด้วยมูลค่า
- ความเสี่ยงหลักของข้อเสนอ = save rate จริง → pilot A/B
