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

---

## แก้ไข (28 พ.ย.): ตรวจแหล่งอ้างอิงซ้ำ

ผู้ใช้พบว่าบางแหล่งเก่ามาก จึงเปิดทุกลิงก์ตรวจวันที่และตัวเลขอีกรอบ

| แหล่ง | วันที่ | ผลตรวจ | การตัดสินใจ |
|---|---|---|---|
| Bain "Retaining customers…" | 20 ม.ค. 2006 | ❗ เก่า 20 ปี และในบทความ**ไม่มี**ตัวเลข 5–25× | ตัดออก แทนด้วย Simon-Kucher 2025: 95% ของ CLTV มาจากลูกค้าอายุ 3 ปีขึ้นไป |
| IBISWorld (img3 subdomain) | เปิดไม่ได้ (DNS error) | ❗ ตรวจตัวเลข −0.8% ไม่ได้ | ตัดออก แทนด้วย Simon-Kucher Jun 2026: 30% กำลังคิดจะย้ายค่าย (2024: 28%) |
| PhoneArena (AT&T 0.92%) | เปิดไม่ได้ (403) | ❗ ตรวจไม่ได้ | ตัดออก ใช้ Recon Analytics แทน |
| Recon Analytics | 11 พ.ค. 2026 | ❗ ไม่มีคำว่า "churn จริงใกล้ 2%" มีแต่ churn ที่บริษัทรายงาน 0.89–1.32% (Q1'24–Q4'25) | ใช้ตัวเลข 0.9–1.3% แทน · แถว "2% (analysts)" ในตาราง sensitivity เปลี่ยนเป็น "stress test" |
| Verizon 3Q25 | 29 ต.ค. 2025 | 🔍→ แก้คำ: 1.12% คือ Consumer postpaid churn ทั้งหมด (phone churn = 0.91%) · 43% คือ EBITDA margin ของ Consumer segment | เก็บไว้ ระบุให้ตรงใน references |
| Cell2Cell (Scribd) | ไม่ระบุ | ❗ หน้าเว็บไม่ได้บอกว่าข้อมูลถูกทำให้สมดุล | ตัดออก หลักฐานว่าสมดุลมาจากข้อมูลเอง (churn 49.6%) |
| CTIA via RCR | 19 ก.ย. 2025 | ✖️ ตรงตามที่อ้าง | เก็บ |
| Light Reading | 7 ต.ค. 2026 | ✖️ ตรง ($56.57 คือ AT&T Q4 2025) | เก็บ |

**ฐาน churn จริง 1.5%/เดือน** ไม่ได้มาจาก "นักวิเคราะห์บอก 2%" แล้ว เหตุผลใหม่: สูงกว่าช่วง 0.9–1.3% ของรายใหญ่ เพราะ Company A เล็กกว่า (สมมติฐาน) และทดสอบ 1.12% / 2% ไว้ใน sensitivity แล้ว ตัวเลขกำไรทุกตัวไม่เปลี่ยน

**ถอยดูภาพรวม (drill-up):** แหล่งที่อ้างตัวเลขผิดมาจากการเชื่อสรุปของ search โดยไม่เปิดหน้าจริง ต่อไปทุกแหล่งต้องเปิดอ่านหน้าจริงและจดวันที่ก่อนใส่สไลด์

### รอบ 2: เปลี่ยนเป็นแหล่งต้นทาง (28 พ.ย.)
ผู้ใช้เปิดได้แค่ RCR Wireless, Simon-Kucher, Verizon และไม่รู้จัก Recon Analytics / Light Reading → เปลี่ยนตัวเลข churn มาใช้**ประกาศผลประกอบการของบริษัทเอง**

| ตัวเลข | แหล่ง (วันที่) | ประโยคที่ยืนยันแล้ว |
|---|---|---|
| AT&T postpaid phone churn 0.98% | AT&T 4Q25 (28 ม.ค. 2026) | "421,000 postpaid phone net adds with postpaid phone churn of 0.98%" |
| T-Mobile postpaid phone churn 1.02% · prepaid 2.76% | T-Mobile Q4 2025 (11 ก.พ. 2026) | "Postpaid phone churn of 1.02% in Q4 2025 and 0.93% in 2025" · "Prepaid churn of 2.76% in Q4 2025" |
| Verizon postpaid phone churn 0.91% · Consumer EBITDA margin 43.0% | Verizon 3Q25 (29 ต.ค. 2025) | "wireless retail postpaid phone churn was 0.91 percent" |

- เว็บ AT&T / T-Mobile บล็อก bot (403) จึงตรวจผ่านสำเนา Wayback Machine (ก.ค. และ พ.ย. 2026) ผู้ใช้เปิดในเบราว์เซอร์ได้ปกติ
- ตัด Recon Analytics และ Light Reading ออก · ตัดประโยค "ARPU ใกล้ AT&T ($56.57)" เพราะหน้า AT&T 4Q25 ไม่มีตัวเลขนี้ และโมเดลเงินใช้ `rev_Mean` ของ Company A เองอยู่แล้ว
- **เหตุผลใหม่ของฐาน 1.5%/เดือน:** อยู่ระหว่าง postpaid ≈1% กับ prepaid 2.76% (สมมติฐาน) · ตัวเลขกำไรไม่เปลี่ยน
