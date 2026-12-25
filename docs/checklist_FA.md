# چک‌لیست انطباق با صورت پروژه

| بند | وضعیت | شاهد |
|---|---|---|
| مشخصات طراحی (m=2.5، z=14، α=20°، b=25، شفت Ø14) | انجام شد | `01_Design/design_calc.json`, `Pump_Params.ipt`, `07_Report/GearPump_Design_Report.pdf` |
| محاسبه a، da، df، db، Ø40.4، 25.2 | انجام شد (همه یکسان) | جدول اعداد کلیدی README و گزارش؛ کنترل QA |
| ≥۱۵ قطعه یکتا | انجام شد (۲۶ قلم در BOM: ۱۵ طراحی + CC) | `02_Parts/`, `06_Analysis/mass_properties.json` |
| چرخ‌دنده‌ها با Design Accelerator | انجام شد | `Gear_Shaft_Drive/Driven` دارای ویژگی `Spur Gear`؛ seed در `work/gear_pump/da_generated/` |
| اتصال ابعاد به User Parameters | جزئی/محدود | ۴۸ پارامتر در `Pump_Params.ipt`؛ تست زنده m=3.0/b=30 موفق؛ قطعات standalone (بدون لینک DerivedParameter) |
| پورت‌های G1/4، ۶×M6، ۲×Ø5، فیلت R12، پخ ۱، ۴×Ø9 | انجام شد (رزوه کازمتیک) | `Pump_Body.ipt`, `GP-101_Pump_Body_A3.pdf` |
| شیار اورینگ هر درپوش + اورینگ Content Center | انجام شد | شیار Ø88×4×2.7 در Cover_Front/Rear؛ `O_Ring.ipt` = ISO 3601-1 B 0850 G از CC |
| ماده و iProperties قطعات | انجام شد | Material و Part Number/Description/Designer در IPTها و Title Block نقشه‌ها |
| ورق‌کاری گارد (استایل اختصاصی، U، دو فلنج، Rectangular Pattern، Corner Relief، Flat/Bend Table) | انجام شد | `Guard_SheetMetal.ipt`, `GP-120_Guard_FlatPattern_A3.pdf`؛ ریلف/خم در استایل `GP_Guard_2mm_R2` |
| ساختار Main_Assy (Pump/Guard/Motor/Coupling/Base) | انجام شد | `03_Assemblies/Main_Assy.iam` (۶۹ Occurrence) |
| Joint و Constraint ترکیبی؛ Rotational 1:1 معکوس؛ فقط دو دوران آزاد؛ بدون قید قرمز/زرد | انجام شد | Pump_Assy: ۲ Insert + ۱ Rotational Constraint (نسبت ۱:۱، معکوس)؛ HealthStatus همه OK؛ سایر اجزا Ground |
| Bolted Connection Generator + Content Center + واشر + Pattern وابسته | جزئی | پیچ/واشر/مهره از Content Center ISO تولید و روی همه سوراخ‌ها Pattern شدند؛ خود Generator اجرا نشد |
| Interference Analysis صفر تداخل ناخواسته | انجام شد با استثناهای مستند | `06_Analysis/main_interference.json`: ۲۲ رزوه عمدی + ۱ تماس دندانه DA + ۱۰ اثر تماس تلورانسی کوچک؛ صفر تداخل عملکردی |
| Mass Properties و جدول جرم | انجام شد | `06_Analysis/mass_properties.json/.csv`، 14.9054 kg، ۲۶ قلم |
| Stress Analysis بدنه، ۱ MPa، قید روی سوراخ پیچ، چدن، دو مش | انجام شد (FEA مستقل) | `06_Analysis/stress_results.json` (مش ۷ و ۴٫۵ mm)؛ محیط داخلی Stress Analysis اینونتور نیست |
| فایل `.ipn` با Exploded/Trail/دو Snapshot | جزئی/انجام نشد | `.ipn` ساخته نشد؛ `Exploded_Display.iam` + دو Snapshot 1080p ارائه شد |
| انیمیشن ۱۵–۲۰ ثانیه ۱۰۸۰p | انجام شد | `04_Presentation/GearPump_Assembly_1080p.mp4` (۱۸٫۲۵ s، 1920×1080، H.264، 24 fps) از ۷۳ فریم رندر Inventor |
| نقشه مونتاژ A2 (۳ نما + Exploded + Section A-A + Balloon + Parts List/BOM) | انجام شد (Balloonها متنی) | `GA_Assembly_Sheet1_A2.pdf`, `GA_Assembly_Sheet2_A2.pdf` |
| نقشه بدنه A3 (نمای اصلی، Section، Detail B شیار اورینگ، Hole Table، تلورانس H7/g6، Ra 1.6، موازی 0.02 با Datum A) | انجام شد (جدول/یادداشت متنی) | `GP-101_Pump_Body_A3.pdf` |
| نقشه شفت‌دنده محرک (Gear Data Table، جای‌خار با تلورانس، Detail C) | انجام شد | `GP-104_Gear_Shaft_Drive_A3.pdf` |
| نقشه گارد (Flat Pattern + Bend Table) | انجام شد | `GP-120_Guard_FlatPattern_A3.pdf` |
| نقشه اختصاصی هر ۱۵ قطعه طراحی‌شده | انجام شد | `GP-101` … `GP-114` + `GP-120`؛ ۱۵ شیت A3 در `05_Drawings/` |
| شیت O-ring Content Center و شیت سخت‌افزار | انجام شد | `ISO3601_B0850G_ORing_A3.pdf`، `GP-HW-001_Hardware_Schedule_A3.pdf` (۱۰ قلم CC) |
| بسته نهایی نقشه‌ها | انجام شد | `GearPump_Drawing_Package.pdf` (۱۹ صفحه: ۲×A2 + ۱۷×A3) + Contact Sheet |
| Title Block از iProperties | انجام شد | Title/Part Number/Author/Rev/Date در همه ۱۹ شیت از iProperties سند نقشه |
| گزارش PDF ۲–۳ صفحه (محاسبات، پارامترها، جرم/آنالیز، مشکلات) | انجام شد (۳ صفحه) | `07_Report/GearPump_Design_Report.pdf` |
| بونوس (iLogic، iFeature، Studio، Contact Set/DS) | انجام نشد | در README و QA ثبت شده است |
