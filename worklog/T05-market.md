# T05 — ตลาด + อ้างอิง   (แตกมาจาก: T01 · ขั้น: Introduction & Market Analysis)

## 1. เห็นอะไร / จะทำอะไร
- T01: บริษัทอยู่ในตลาดมือถือสหรัฐฯ (`area`), ARPU ในข้อมูล $58.68/เดือน · T04 ต้องใช้ churn จริง + margin จากภายนอก
- หาข้อมูลอ้างอิงที่ตรวจสอบได้: ขนาด/ความอิ่มตัวของตลาด, churn จริง, ARPU, margin, ต้นทุนหาลูกค้าใหม่ vs รักษา
- **คาดไว้ก่อน:** ตลาดอิ่มตัว, churn postpaid ~1%/เดือน, หาลูกค้าใหม่แพงกว่ารักษาหลายเท่า

## 2. แหล่งข้อมูล (WebSearch + อ่านหน้าแหล่งตรง)
| ข้อมูล | ตัวเลข | แหล่ง |
|---|---|---|
| ตลาดอิ่มตัว | 579 ล้านการเชื่อมต่อ (1.7 ต่อคน) ปี 2024 | CTIA 2025 Annual Survey (ผ่าน RCR Wireless) https://www.rcrwireless.com/20250919/5g/cellular-demand-in-2025-ctia |
| รายได้อุตสาหกรรม | $326.4B, ลดลงเฉลี่ย −0.8%/ปี | IBISWorld https://img3.ibisworld.com/united-states/market-research-reports/wireless-telecommunications-carriers-industry |
| churn รายใหญ่ | Verizon consumer postpaid **1.12%/เดือน**, phone 0.91% (3Q25) · Consumer segment EBITDA margin **43.0%** | Verizon 3Q25 earnings https://www.verizon.com/about/news/verizon-reports-3q-2025-earnings-reiterates-full-year-financial-guidance |
| churn รายใหญ่ | AT&T postpaid phone **0.92%** (3Q25, เพิ่มจาก 0.78%) | PhoneArena https://www.phonearena.com/news/hidden-in-its-q3-report-is-news-that-could-lead-to-big-problems-at-at-t_id175350 |
| churn "จริง" | ใกล้ **2%/เดือน** (นักวิเคราะห์) | Recon Analytics https://www.reconanalytics.com/promises-versus-prices-five-carriers-one-question/ |
| ARPU | AT&T postpaid phone ARPU **$56.57** (4Q25) · ราคาค่าบริการแทบไม่ขึ้นตามเงินเฟ้อ | Light Reading https://lightreading.com/wireless/inflation-mostly-skipped-the-wireless-bill |
| retention economics | หาลูกค้าใหม่แพงกว่า 5–25 เท่า; retention +5% → กำไร +25–95% | Bain & Company https://bain.com/insights/retaining-customers-is-the-real-challenge |
| ข้อมูลตัวอย่างสมดุล | ชุดข้อมูล churn ของ Duke/Teradata (Cell2Cell) ใช้ตัวอย่าง churn 50% สำหรับ modeling | Cell2Cell documentation https://www.scribd.com/document/387018835/Cell2Cell-Data-Documentation-pdf |

## 3. อ่านผล
- ตลาดอิ่มตัว (1.7 เครื่อง/คน) + รายได้อุตสาหกรรมทรงตัว/ลดลง → **โตได้ทางเดียวคือแย่งลูกค้า → การรักษาลูกค้าเดิมคือสนามรบหลัก** ✅ ตรงที่คาด
- ARPU ของ Company A ($58.68) ใกล้ AT&T ($56.57) → ใช้สมมติฐานจากรายใหญ่ได้สมเหตุสมผล
- Company A เป็นรายเล็ก (~100k ลูกค้า) → churn น่าจะสูงกว่ารายใหญ่ → ใช้ **1.5%/เดือนเป็นฐาน** (ระหว่าง 1.12% ของ Verizon กับ ~2% ของ Recon) + sensitivity 1.12% / 2%

## 4. สรุป
- **ข้อความหลักสำหรับสไลด์ Market:** "ตลาดอิ่มตัว — ทุกลูกค้าที่เสียไปคือรายได้ที่คู่แข่งได้ และหาคนใหม่มาแทนแพงกว่า 5–25 เท่า"
- **⚠️ จุดที่ต้องระวัง:** บางตัวเลขมาจากแหล่งรอง (PhoneArena, Light Reading) — ระบุแหล่งชัดเจน · Bain เป็นตัวเลขข้ามอุตสาหกรรม ไม่ใช่เฉพาะ telecom · ตัวเลข IBISWorld ปีไม่ชัด (2025/2026)
- **การตัดสินใจ:** ใช้ Verizon/AT&T/CTIA เป็นหลัก (แหล่งตรงหรือรายงานบริษัท), Bain เป็นบริบท
- **task ใหม่:** ใส่ทุกแหล่งลง `deliverables/references.md` ตอนทำ T09
