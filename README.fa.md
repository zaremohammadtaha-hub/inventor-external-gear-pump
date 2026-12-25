# پمپ دنده‌ای خارجی — ۱۳٫۷۴ cm³/rev با محافظ کوپلینگ و پایهٔ موتور

**پمپ دنده‌ای سادهٔ خارجی (m = 2.5 mm، z = 14، عرض 25 mm) روی صفحهٔ پایه همراه با پوستهٔ موتور، کوپلینگ پنجه‌ای و محافظ ورق‌کاری — اسمبلی کامل، ۱۹ شیت نقشه، FEA و گزارش QA با ۱۱۵ بررسی.**

![پمپ دنده‌ای خارجی — نمای اسمبلی](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-CAD%20%2B%20QA%20complete%20%C2%B7%20prototype-yellow)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## نگاه کلی

| | |
|---|---|
| **نوع** | پمپ دنده‌ای خارجی با محرک: بدنهٔ پمپ، درپوش جلو/عقب، دو شفت‌دندهٔ محرک و متحرک، بوش‌های برنزی، O-ring، کاسه‌نمد، پین‌های لوکیت و خار؛ صفحهٔ پایه، پوستهٔ موتور، شفت موتور، کوپلینگ پنجه‌ای (۲ توپی + اسپایدر) و محافظ کوپلینگ |
| **شماره‌قطعه‌های کلیدی** | `GP-102` درپوش جلو · `GP-103` درپوش عقب · `GP-104/105` شفت‌دندهٔ محرک/متحرک · `GP-110` صفحهٔ پایه · `GP-111…114` کوپلینگ و موتور · `GP-120` محافظ · `GP-HW-001` سخت‌افزار · `ISO3601_B0850G` O-ring |
| **بازنگری** | مدل نسخهٔ ۱ — CAD، نقشه‌ها، تحلیل و QA کامل |
| **ابزار** | Autodesk Inventor Professional 2027 · واحدها: mm، L/min، rpm، MPa |
| **QA** | **۱۱۵ PASS / ۰ FAIL / ۴ INFO** ([`reports/qa_report.txt`](reports/qa_report.txt)) |
| **طراح** | Taha Zare |

> **دامنهٔ کار:** این یک بستهٔ CAD و تمرین مهندسی در سطح نمونهٔ اولیه (prototype) است، نه پمپ تأییدشده یا آمادهٔ تولید. فهرست صادقانهٔ ساده‌سازی‌ها را در بخش [وضعیت، محدودیت‌ها و موارد باز](#وضعیت-محدودیتها-و-موارد-باز) ببینید.

---

## معرفی

این اسمبلی یک بستهٔ کامل پمپ دنده‌ای موتوردار را مدل می‌کند:

- **پمپ** — یک جفت دندهٔ ۱۴ دندانه با ماژول 2.5 mm در بدنه‌ای به ضخامت 25.2 mm با سوراخ‌های Ø40.4 mm، مستقر روی شفت‌های Ø14 g6 در بوش‌های برنزی Ø14 H7 / Ø18 p6 × 10 mm، آب‌بندی‌شده با O-ring و کاسه‌نمد و موقعیت‌یافته با پین‌های لوکیت.
- **محرک** — پوستهٔ موتور و شفت موتور که از طریق کوپلینگ پنجه‌ای (دو توپی + اسپایدر) به شفت‌دندهٔ محرک وصل می‌شود و در محافظ U-شکل ورق 2 mm (ابعاد 150 × 100 × 80 mm با خم R2) محصور است.
- **استقرار** — صفحهٔ پایه حامل پمپ، پوستهٔ موتور و پایه‌های محافظ.
- **تحویلی‌ها** — ۲۷ فایل قطعه، ۶ اسمبلی، ۱۴ نقشهٔ بومی + بستهٔ نقشهٔ ۱۹ شیتی، ۱۶ فایل STEP، گزارش طراحی، نتایج تحلیل و QA.

README فارسی مفصل اولیه در [`docs/DETAILED_README_FA.md`](docs/DETAILED_README_FA.md) حفظ شده است.

---

## مشخصات کلیدی

| پارامتر | مقدار |
|---|---|
| ماژول / تعداد دندانه / زاویهٔ فشار / عرض دنده | m = 2.5 mm · z = 14 · α = 20° · b = 25 mm |
| قطر گام / نوک / ریشه / پایه | 35.000 / 40.000 / 28.750 / 32.889 mm |
| فاصلهٔ مرکزی | **35.000 mm** |
| ضریب پوشش εα | 1.463 |
| سوراخ بدنه / ضخامت بدنه | Ø40.4 mm / 25.2 mm |
| قطر شفت | Ø14 g6 |
| بوش‌ها | سوراخ Ø14 H7 / قطر خارجی Ø18 p6 × 10 mm، برنز |
| جابه‌جایی (displacement) | **13.744 cm³/rev** |
| دبی نظری | **19.93 L/min در 1450 rpm** |
| محافظ کوپلینگ | مقطع U به ابعاد 150 × 100 × 80 mm، ورق 2 mm، R2 |
| جرم اسمبلی (مدل) | 14.9054 kg |
| BOM / اندازهٔ اسمبلی | ۲۶ قلم یکتای BOM · ۲۷ جزء IPT · ۶ اسمبلی · `Main_Assy` با ۶۹ رخداد |
| تداخل | صفر تداخل ناخواسته (تماس‌های عمدی رزوه/دندانه؛ اثرات تماس ناچیز واشر/پیچ ثبت شده است) |

---

## خلاصهٔ صحت‌سنجی و تحلیل

- **QA — PASS ۱۱۵ / FAIL ۰ / INFO ۴.** نمونه‌ها: فاصلهٔ مرکزی 35.0000 mm؛ قطر نوک 40.0000 mm؛ سوراخ بدنه 40.4000 mm؛ ضخامت بدنه 25.2000 mm؛ دبی نظری 19.9295 L/min؛ پارامترهای اصلی برای m = 3.0 / b = 30 درست محاسبه و سپس بازگردانی می‌شوند؛ حداقل ۱۵ قطعهٔ یکتا؛ فایل‌های قطعهٔ مورد انتظار موجود و با اندازهٔ درست. گزارش کامل: [`reports/qa_report.txt`](reports/qa_report.txt).
- **خواص جرمی** — [`reports/analysis/mass_properties.json`](reports/analysis/mass_properties.json) و `.csv`.
- **نتایج تداخل** — [`reports/analysis/main_interference.json`](reports/analysis/main_interference.json) و [`interference_raw.json`](reports/analysis/interference_raw.json).
- **FEA — بدنهٔ پمپ (`Pump_Body`) تحت فشار داخلی 1 MPa** (مدل مستقل Python با Gmsh / scikit-fem، **نه** Inventor Stress Analysis):

| مش | گره / المان | حداکثر فون‌میزس | کمینه ضریب اطمینان (نسبت به تسلیم) | حداکثر جابه‌جایی | نمودار |
|---|---|---:|---:|---:|---|
| 7.0 mm | ۲٬۸۸۹ / ۱۰٬۱۵۰ | 3.979 MPa | 62.83 | 0.001403 mm | [`stress_7_0mm.png`](reports/analysis/stress_7_0mm.png) |
| 4.5 mm | ۵٬۶۱۸ / ۲۱٬۷۹۶ | 4.453 MPa | 56.15 | 0.001463 mm | [`stress_4_5mm.png`](reports/analysis/stress_4_5mm.png) |

  فایل نتایج: [`reports/analysis/stress_results.json`](reports/analysis/stress_results.json)؛ نمودار مش سوم `stress_3_2mm.png`.
- **گزارش طراحی** — [`docs/design_report/GearPump_Design_Report.pdf`](docs/design_report/GearPump_Design_Report.pdf) (+ نسخهٔ HTML و پیش‌نمایش صفحات).

---

## وضعیت، محدودیت‌ها و موارد باز

این بسته یک **نمونهٔ اولیه / تمرین آموزشی CAD** است و برای تولید اعتبارسنجی نشده است. ساده‌سازی‌ها و شکاف‌های شناخته‌شده:

- **بدون IPN.** نمای انفجاری یک اسمبلی ثابت (`Exploded_Display.iam`) به‌همراه ویدیوهای ارائه است؛ فایل ارائهٔ بومی `.ipn` وجود ندارد.
- **بدون Bolted Connection Generator.** اتصالات پیچی به‌صورت دستی و با قطعات ساده‌شده مدل و جای‌گذاری شده‌اند.
- **روش FEA.** تحلیل الاستیک خطی بدنهٔ پمپ با مدل مستقل Gmsh / scikit-fem در فشار داخلی 1 MPa انجام شده — این یک مطالعهٔ Autodesk Inventor Stress Analysis نیست. خستگی، حرارتی، نوسان فشار و بارهای تماس روتور تحلیل نشده‌اند.
- **بدون iLogic / iFeature / Studio / Contact Set** — اتوماسیون یا تعریف تماس وجود ندارد.
- **پارامترهای اصلی** درست بازمحاسبه می‌شوند (برای m = 3.0 / b = 30 تأیید و بازگردانی شده)، اما فایل‌های قطعهٔ مستقل به مدل پارامتری اصلی **لینک زنده ندارند**.
- **رزوه‌ها ساده‌شده/تزئینی‌اند**؛ **O-ring بدون فشردگی** مدل شده است (بدون تغییرشکل نصب).
- **GD&T** بیشتر به‌صورت جدول‌ها و یادداشت‌های خوانا روی شیت‌ها ارائه شده تا مجموعه نقشهٔ کامل با تلرانس‌گذاری؛ نقشه‌ها برای تولید آزاد نشده‌اند.
- **هیچ آزمون فیزیکی** (دبی، فشار، نشتی، راندمان، افزایش دما) انجام نشده؛ جابه‌جایی و دبی نظری مقادیر هندسی/ریاضی هستند.
- **ادعاهای کاتالوگ** (موتور، کوپلینگ، کاسه‌نمد، گرید برنز) پیش از هر ساخت باید با دادهٔ سازندگان تأیید شوند.

---

## ساختار مخزن

```text
inventor-external-gear-pump/
├─ cad/                              مدل بومی Inventor
│  ├─ 01_Design/                     پارامترهای اصلی / قطعهٔ طراحی + JSON
│  ├─ 02_Parts/                      ۲۷ فایل .ipt
│  ├─ 03_Assemblies/                 ۶ اسمبلی .iam (+ PDF اسمبلی)
│  ├─ 04_Presentation/               GearPump_Presentation.ipn
│  └─ 05_Drawings/                   ۱۴ فایل .idw + مانیفست‌های *.dims.json + package_manifest.json
├─ docs/                             DETAILED_README_FA.md، checklist_FA.md، design_report/
├─ drawings/                         GearPump_Drawing_Package.pdf، contact sheet، ۱۵ PDF + ۱۵ PNG
├─ exports/step/                     ۱۶ فایل STEP (Main_Assy + ۱۵ قطعه)
├─ media/                            hero.png، ۲ ویدیو MP4، renders/، snapshots/
├─ reports/                          qa_report.txt، analysis/ (JSON و نمودارهای جرم، تداخل، تنش)
└─ automation/                       اسکریپت‌های ساخت Python (نسخهٔ مرجع، ۳۹ فایل)
```

موارد مستثنی‌شده از انتشار: `OldVersions/`، `*.bak`، `*.000N.*`، اسکریپت‌های probe/اصلاحی و فایل‌های موقت.

---

## تحویلی‌ها

| تحویلی | مسیر |
|---|---|
| بستهٔ نقشه‌ها (۱۹ شیت) | [`drawings/GearPump_Drawing_Package.pdf`](drawings/GearPump_Drawing_Package.pdf) · contact sheet: [`drawings/GearPump_Drawing_Package_contact_sheet.png`](drawings/GearPump_Drawing_Package_contact_sheet.png) |
| نقشه‌های تک‌شیتی (PDF + PNG) | [`drawings/`](drawings) — شیت‌های GA ۱–۲ (A2)، GP-102…GP-120، GP-HW-001، O-ring ISO3601 |
| خروجی‌های STEP | [`exports/step/Main_Assy.step`](exports/step/Main_Assy.step) + ۱۵ فایل STEP قطعات در [`exports/step/`](exports/step) |
| گزارش طراحی | [`docs/design_report/GearPump_Design_Report.pdf`](docs/design_report/GearPump_Design_Report.pdf) · [`.html`](docs/design_report/GearPump_Design_Report.html) |
| README فارسی مفصل (اصلی) | [`docs/DETAILED_README_FA.md`](docs/DETAILED_README_FA.md) · چک‌لیست: [`docs/checklist_FA.md`](docs/checklist_FA.md) |
| گزارش QA | [`reports/qa_report.txt`](reports/qa_report.txt) |
| تحلیل | [`reports/analysis/mass_properties.json`](reports/analysis/mass_properties.json) · [`main_interference.json`](reports/analysis/main_interference.json) · [`stress_results.json`](reports/analysis/stress_results.json) |
| رندرها و اسنپ‌شات‌ها | [`media/renders/`](media/renders) · [`media/snapshots/`](media/snapshots) · [`media/hero.png`](media/hero.png) |
| ویدیوها | [`media/GearPump_Assembly_1080p.mp4`](media/GearPump_Assembly_1080p.mp4) · [`media/GearPump_Assembly_Sequence_1080p30.mp4`](media/GearPump_Assembly_Sequence_1080p30.mp4) |
| اسکریپت‌های اتوماسیون | [`automation/`](automation) |

---

## باز کردن مدل در Autodesk Inventor

1. مخزن را Clone کنید (یا ZIP را دانلود و **کل پوشه** را استخراج کنید).
2. در Autodesk Inventor Professional 2027 اسمبلی اصلی را از `cad/03_Assemblies/` (مثلاً `Main_Assy.iam`) باز کنید. قطعات از `cad/02_Parts/` ارجاع می‌گیرند؛ اگر پیوندی حل نشد، `cad/` را به مسیرهای جست‌وجوی پروژه اضافه کنید یا یک‌بار در Resolve Link آن را معرفی کنید.
3. **ساختار پوشه‌های `cad/` را حفظ کنید.** نقشه‌ها در `cad/05_Drawings/` و فایل ارائه در `cad/04_Presentation/` هستند.
4. در نسخه‌های قدیمی‌تر Inventor از [`exports/step/Main_Assy.step`](exports/step/Main_Assy.step) استفاده کنید (فقط هندسه).

---

## اسکریپت‌های اتوماسیون

پوشهٔ `automation/` شامل اسکریپت‌های Python/COM برای تولید و بررسی مدل است (اسکریپت پارامترهای اصلی و سازنده‌های قطعه/اسمبلی). این‌ها یک **نسخهٔ مرجع** هستند:

- برای Autodesk Inventor Professional 2027 + `win32com` و چیدمان اولیهٔ فضای کاری نویسنده نوشته شده‌اند (مسیرهای محلی با `<WORKSPACE>` / `<REPO_ROOT>` / `<USERPROFILE>` جایگزین شده‌اند).
- مسیرهای خروجی از چیدمان اولیه پیروی می‌کنند، نه پوشه‌های نرمال‌شدهٔ این مخزن.
- همهٔ ماژول‌های کمکی مشترک در مخزن نیستند؛ اسکریپت‌های probe و اصلاح یک‌بارمصرف عمداً حذف شده‌اند.
- چند اسکریپت فایل‌های مدل را بازنویسی می‌کنند — هرگز آن‌ها را روی تنها نسخهٔ خود اجرا نکنید.

---

## اعتبار و مجوز

- **طراحی، مدل‌سازی CAD، تحلیل و مستندسازی:** Taha Zare.
- **اتوماسیون:** اسکریپت‌های Python و Inventor COM (بخش `automation/`).
- **مجوز:** هنوز مجوزی برای این مخزن انتخاب نشده است. فایل `LICENSE` وجود ندارد؛ بنابراین به‌طور پیش‌فرض همهٔ حقوق محفوظ است. پیش از استفادهٔ مجدد یا توزیع، مجوز مناسب را اضافه کنید.
