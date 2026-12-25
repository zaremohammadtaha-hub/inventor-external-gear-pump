# پمپ دنده‌ای خارجی با گارد کوپلینگ و پایه موتور — بسته تحویل

Inventor Professional 2027 (build 31.0) | طراحی و ساخت: OpenCode AI CAD Engineer | نسخه A

## ۱) اعداد کلیدی (یکسان در مدل، نقشه‌ها، JSON و گزارش)
| کمیت | مقدار |
|---|---|
| ماژول / دندانه / زاویه فشار / پهنای دنده | m = 2.5 mm، z = 14 (هر دو)، α = 20°، b = 25 mm |
| قطر گام / سر / پای / پایه | d = 35.000 / da = 40.000 / df = 28.750 / db = 32.889 mm |
| فاصله مرکز دو دنده | a = 35.000 mm |
| نسبت تماس | εα = 1.463 |
| قطر سوراخ بدنه / ضخامت بدنه | Ø40.4 mm / 25.2 mm (لقی شعاعی 0.2 mm، محوری 0.1 mm هر طرف) |
| شفت | Ø14 g6؛ بوش Ø14 H7 / Ø18 p6 × 10 |
| دبی نظری @ 1450 rpm | Vd = 13.744 cm³/rev → Qth = 19.93 L/min |
| گارد | U شکل 150×100×80 mm، ورق 2 mm، R=2 mm، استایل اختصاصی `GP_Guard_2mm_R2` |
| جرم کل مونتاژ | 14.9054 kg (۲۶ قلم یکتا در BOM) |

## ۲) پوشه‌ها و فایل‌های اصلی
- `01_Design/` — `Pump_Params.ipt` (۴۸ پارامتر؛ ورودی‌های مستقل + مشتق‌های بدون حلقه)، `design_calc.json`، `parametric_check.json`
- `02_Parts/` — ۲۸ فایل IPT: بدنه `Pump_Body`، درپوش‌ها `Cover_Front/Rear`، شفت‌دنده‌ها `Gear_Shaft_Drive/Driven` (ساخته‌شده با **Design Accelerator – Spur Gears**؛ ویژگی `Spur Gear` در درخت)، بوش برنزی، کاسه‌نمد، پین‌ها، خارها، Base Plate، موتور (Housing/Shaft)، کوپلینگ (Half/Spider)، گارد ورق‌کاری‌شده `Guard_SheetMetal`، Flat Blank مشتق `Guard_FlatBlank`، اورینگ Content Center `O_Ring` و پیچ/واشر/مهره‌های ISO 4017/7089/4032
- `03_Assemblies/` — `Pump_Assy.iam`، `Coupling_Assy.iam`، `Motor_Assy.iam`، `Guard_Assy.iam`، `Main_Assy.iam` (۶۹ Occurrence)، `Exploded_Display.iam` (نمایش انفجاری استاتیک)
- `04_Presentation/` — `GearPump_Assembly_1080p.mp4` (۱۸٫۲۵ ثانیه، 1920×1080، H.264، 24 fps)، `Snapshots/Snapshot_01_Exploded.png`، `Snapshots/Snapshot_02_Assembled.png`، `Renders/`
- `05_Drawings/` — **۱۹ شیت** با IDW/PDF/PNG + بسته ادغام‌شده `GearPump_Drawing_Package.pdf` (۱۹ صفحه) + `GearPump_Drawing_Package_contact_sheet.png` (پیش‌نمای همه شیت‌ها) + `package_manifest.json`:
  - **مونتاژ (A2، ۲ شیت):** ۱) `GA_Assembly_Sheet1_A2` — نمای جلو/بالا/چپ + Section A-A + ایزومتریک رنگی؛ ۲) `GA_Assembly_Sheet2_A2` — Exploded + Parts List بومی Inventor (۲ ستون، ۲۶ آیتم) + BOM ساختاری + ایندکس Balloon
  - **قطعات طراحی‌شده (A3، ۱۵ شیت؛ هر قطعه شیت اختصاصی خودش):**
    - `GP-101_Pump_Body_A3` — نمای اصلی، Section A-A، Detail B شیار اورینگ، Hole Table، Ra 1.6، H7/g6، H7/p6، FCF موازی 0.02 با Datum A
    - `GP-102_Cover_Front_A3` و `GP-103_Cover_Rear_A3` — نما، Section A-A بومی، ابعاد ۱۲۴/۱۰۸، Ø18 H7، Ø6.6، باس Ø30 (جلو)، شیار اورینگ و یادداشت‌های Ra/fit
    - `GP-104_Gear_Shaft_Drive_A3` — نمای انتهایی، نمای جانبی، Dimension طول کل ۷۹٫۱، Detail C بزرگ‌نمایی جای‌خار، Gear Data Table، تلورانس‌های 5 N9 / t1=3.0 / L=25
    - `GP-105_Gear_Shaft_Driven_A3` — نمای انتهایی و جانبی، Dimension طول کل ۴۵٫۲، Gear Data Table، مشخصات شفت متحرک (بدون جای‌خار)
    - `GP-106_Bushing_Bronze_A3` — Ø18 p6، Ø14 H7، طول ۱۰، Ra 1.6، جدول فیت H7/p6 و H7/g6
    - `GP-107_Shaft_Seal_A3` (۱۴×۲۴×۷)، `GP-108_Dowel_Pin_5x44_A3` (Ø5×۴۴)، `GP-109_Key_5x5x25_A3` (۵×۵×۲۵ با Dimensionهای 5 h9 / 5 h11 / 25 h14)
    - `GP-110_Base_Plate_A3` — نماهای بالا/جلو/جانب، Dimensionهای ۳۹۰ و ۲۱۰، جدول کامل اسلات‌ها و سوراخ‌های گارد
    - `GP-111_Coupling_Half_A3` — نما و نمای جانبی، مشخصات Ø32×۲۴، بور Ø14 H7، جای‌خار 5 JS9×2.3، سه دگ Ø9؛ `GP-112_Coupling_Spider_A3` (Ø32×۸، Ø20، ۶×Ø4)
    - `GP-113_Motor_Housing_A3` — نماهای موتور ساده‌شده Ø96/Ø110×۱۳۶، پره‌ها، جعبه ترمینال، پاچه‌ها و ۴×Ø9؛ `GP-114_Motor_Shaft_A3` — Ø14 g6×۱۲۵، جای‌خار ۵×۲۵×۳ با موقعیت Z=۹۹٫۵..۱۲۴٫۵
    - `GP-120_Guard_FlatPattern_A3` — Formed Views + Flat Pattern واقعی (۲۵۰٫۱×۱۵۰) + Bend Table + الگوهای Rectangular Pattern و یادداشت Corner Relief
  - **داده/سخت‌افزار (A3، ۲ شیت):** `ISO3601_B0850G_ORing_A3` — شیت داده O-ring Content Center (ISO 3601-1 B 0850 G؛ ID 85.0، CS 2.65، OD 90.3)؛ `GP-HW-001_Hardware_Schedule_A3` — جدول ۱۰ قلم پیچ/واشر/مهره ISO 4017/7089/4032 با Qty، محل مصرف و کنترل استک/درگیری رزوه (۸۸ قطعه سخت‌افزار)
- `06_Analysis/` — `mass_properties.json/.csv`، `main_interference.json`، `stress_results.json`، `stress_7_0mm.png`، `stress_4_5mm.png`
- `07_Report/GearPump_Design_Report.pdf` — گزارش فارسی ۳ صفحه‌ای (محاسبات و استخراج دبی، جدول ۴۸ پارامتر، جرم ۲۶ قطعه، تداخل، تحلیل تنش دو مش، مشکلات/راه‌حل‌ها)
- `08_Exchange/` — STEP قطعات و `Main_Assy.step`
- `QA/qa_report.txt` — ۱۱۵ کنترل PASS، ۰ FAIL، ۴ یادداشت شفافیت (شامل کنترل وجود ۱۹ شیت، اندازه A2/A3، متن‌های کلیدی و پوشش همه ۱۵ قطعه طراحی‌شده)
- اسکریپت‌های بازتولید: `scripts/gear_pump/` (طراحی، ساخت قطعات، گارد، مونتاژ، FEA، نقشه‌ها، گزارش، QA)

## ۳) نتایج تحلیل
- **Interference (Main_Assy):** ۲۲ درگیری رزوه‌ای پیچ/مهره (عمدی)، ۱ تماس دندانه DA با 17.07 mm³ (عمدی؛ در مونتاژ مرجع خود Design Accelerator نیز همان مقدار دیده شد) و ۱۰ اثر تماس سطحی بسیار کوچک (واشر M5 روی ناحیه خم فلنج گارد: ۸×2.61 mm³؛ سرپیچ M8 موتور: ۲×0.37 mm³). **تداخل عملکردی ناخواسته = صفر.**
- **Mass:** جمع ردیف‌ها 14.9054 kg = جرم زنده Inventor؛ مرکز جرم (cm): `(13.516, 4.027, -0.503)`.
- **Stress (بدنه، فشار ۱ MPa روی حفره‌ها، قید ثابت روی ۶ سوراخ M6، چدن خاکستری EN-GJL-250):**

| مش | نود / المان | حداکثر von Mises | حداقل FoS (Rm=250 MPa) | حداکثر جابه‌جایی |
|---|---|---|---|---|
| 7.0 mm | 2889 / 10150 | 3.979 MPa | 62.83 | 0.001403 mm |
| 4.5 mm | 5618 / 21796 | 4.453 MPa | 56.15 | 0.001463 mm |

## ۴) محدودیت‌ها و اقلام تکمیل‌نشده (صادقانه)
1. **فایل `.ipn` ارائه نشد:** ساخت Presentation کامل با Tweaks/Trails/Snapshots از طریق COM/UI در زمان موجود کامل نشد؛ به‌جای آن `Exploded_Display.iam` (نمایش انفجاری استاتیک)، دو Snapshot 1080p و انیمیشن ۱۸ ثانیه‌ای از بازگشت گروه‌ها به حالت مونتاژ ارائه شده است.
2. **Bolted Connection Generator:** پیچ/واشر/مهره‌ها از **Content Center** (ISO 4017/7089/4032) با API تولید و روی الگوهای سوراخ قرار گرفتند، اما خودِ Generator با قیود Pattern وابسته اجرا نشد.
3. **Stress Analysis:** به‌دلیل محدودیت اتوماسیون پایدار محیط داخلی Inventor، تحلیل با FEA سه‌بعدی مستقل (Gmsh + scikit-fem + PyAMG) روی همان `Pump_Body.step` با همان بار/قید/ماده انجام شد.
4. **بونوس‌ها:** iLogic Rule، iFeature، Inventor Studio Rendering و Contact Set/Dynamic Simulation انجام نشدند.
5. **پارامتریک:**`Pump_Params.ipt` و روابط آن به‌صورت زنده تست شد (m=3.0 و b=30 → a=42، Bore=48.4، Body=30.2 و بازگشت موفق)، اما قطعات standalone هستند و تغییر پارامترها نیازمند اجرای مجدد اسکریپت‌های ساخت (از همان فرمول‌ها/JSON) است؛ لینک DerivedParameter داخل قطعات به‌دلیل خطای Resolve Link حذف شد.
6. رزوه‌های G1/4 و پیچ‌ها ساده/کازمتیک‌اند؛ فشردگی اورینگ در مدل جامد لحاظ نشده (اورینگ آزاد در شیار ۲٫۷ mm)؛ پیچ‌های M8 موتور و واشرهای M5 گارد اثر تماس تلورانسی کوچک دارند.
7. تلورانس‌ها و GD&T روی نقشه‌ها بیشتر به‌صورت یادداشت/جدول متنی خوانا درج شده‌اند تا Annotation بومی GD&T؛ Hole Table، Bend Table، Gear Data Table و ایندکس Balloonها جدول متنی‌اند (Parts List شیت مونتاژ و Section/Detail Viewها و Dimensionهای اصلی بومی Inventor هستند). نقشه‌های همه ۱۵ قطعه طراحی‌شده + شیت O-ring + شیت سخت‌افزار اکنون موجود است (۱۹ صفحه).
