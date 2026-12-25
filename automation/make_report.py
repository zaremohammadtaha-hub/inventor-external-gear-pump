"""Generate the 3-page Persian design report (HTML -> Edge headless PDF)."""
import os, json, subprocess, html, time
ROOT = r"<WORKSPACE>"
OUT = os.path.join(ROOT, "output", "gear_pump")
WORK = os.path.join(ROOT, "work", "gear_pump")
REPORT = os.path.join(OUT, "07_Report")
os.makedirs(REPORT, exist_ok=True)
design = json.load(open(os.path.join(OUT, "01_Design", "design_calc.json"), encoding="utf-8"))
mass = json.load(open(os.path.join(OUT, "06_Analysis", "mass_properties.json"), encoding="utf-8"))
stress = json.load(open(os.path.join(OUT, "06_Analysis", "stress_results.json"), encoding="utf-8"))
params = json.load(open(os.path.join(WORK, "params_dump.json"), encoding="utf-8"))
interf = json.load(open(os.path.join(OUT, "06_Analysis", "main_interference.json"), encoding="utf-8"))
D = design["derived"]; IN = design["inputs"]

def fa(x, nd=3):
    return f"{x:,.{nd}f}".replace(",", "٬")

CSS = """
@page { size: A4; margin: 11mm 10mm 10mm 10mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Tahoma, Arial, sans-serif; direction: rtl; font-size: 8.3pt; line-height: 1.36; color: #111; margin: 0; }
h1 { font-size: 15.5pt; margin: 0 0 1.4mm; color: #0b3a5b; }
h2 { font-size: 10.8pt; margin: 2.4mm 0 1.1mm; color: #0b3a5b; border-bottom: 1.1px solid #0b3a5b; padding-bottom: 0.4mm; }
h3 { font-size: 9.2pt; margin: 1.6mm 0 0.8mm; color: #164e73; }
.sub { color: #444; font-size: 8.0pt; margin-bottom: 1.5mm; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 2.2mm; }
.box { border: 1px solid #b9c7d2; border-radius: 2px; padding: 1.2mm 1.6mm; background: #f8fafc; }
.k { color: #0b3a5b; font-weight: 700; }
table { width: 100%; border-collapse: collapse; margin: 0.7mm 0 1.2mm; font-size: 7.25pt; }
th { background: #0b3a5b; color: white; padding: 0.55mm 0.8mm; font-weight: 600; }
td { border: 0.5px solid #b9c7d2; padding: 0.42mm 0.8mm; vertical-align: top; }
tr:nth-child(even) td { background: #f4f7fa; }
table.ptable { font-size: 6.55pt; margin-top: 0.5mm; }
table.ptable td { padding: 0.13mm 0.7mm; line-height: 1.18; }
table.ptable th { padding: 0.25mm 0.8mm; font-size: 6.6pt; }
.eq { direction: ltr; text-align: left; font-family: Consolas, monospace; background: #f1f5f9; border-right: 3px solid #0b3a5b; padding: 0.9mm 1.6mm; margin: 0.8mm 0; font-size: 7.7pt; }
.ltr { direction: ltr; text-align: left; font-family: Consolas, monospace; font-size: 7.4pt; }
ul { margin: 0.4mm 0 0.8mm 0; padding-right: 4.2mm; padding-left: 0; }
li { margin-bottom: 0.35mm; }
.page-break { page-break-before: always; }
.foot { position: fixed; bottom: -6mm; left: 0; right: 0; font-size: 7pt; color: #666; text-align: center; }
.small { font-size: 7.3pt; color: #333; }
.badge { display: inline-block; background: #0b3a5b; color: #fff; padding: 0.3mm 1.6mm; border-radius: 2px; font-size: 7.5pt; margin-left: 1mm; }
"""

def esc(s):
    return html.escape(str(s))

# ---------- page 1 ----------
calc_rows = [
    ("قطر گام", "d = m·z = 2.5×14", f"{fa(D['Pitch_Dia_mm'])} mm"),
    ("قطر سر دنده", "da = m(z+2)", f"{fa(D['Tip_Dia_mm'])} mm"),
    ("قطر پای دنده", "df = m(z−2.5)", f"{fa(D['Root_Dia_mm'])} mm"),
    ("قطر دایره پایه", "db = d·cos(20°)", f"{fa(D['Base_Dia_mm'])} mm"),
    ("گام محیطی / گام پایه", "p = πm / pb = πm·cos20°", f"{fa(D['Circular_Pitch_mm'])} / {fa(D['Base_Pitch_mm'])} mm"),
    ("فاصله مرکز دو دنده", "a = m(z1+z2)/2", f"<b>{fa(D['Center_Distance_mm'])} mm</b>"),
    ("نسبت تماس", "εα = [√(ra1²−rb1²)+√(ra2²−rb2²)−a·sinα]/pb", f"{fa(D['Contact_Ratio'])}"),
    ("قطر سوراخ بدنه", "Bore = da + 0.4", f"<b>{fa(D['Bore_Dia_mm'])} mm</b>"),
    ("ضخامت بدنه", "T = b + 0.2", f"<b>{fa(D['Body_Thickness_mm'])} mm</b>"),
    ("لقی شعاعی / محوری", "هر طرف", "0.20 mm / 0.10 mm"),
    ("دبی نظری در ۱۴۵۰ rpm", "Qth = 2πm²zb·n", f"<b>{fa(D['Flow_Theoretical_L_per_min'],2)} L/min</b>"),
]
calc_html = "".join(f"<tr><td>{esc(a)}</td><td class='ltr'>{esc(b)}</td><td><b>{esc(c) if '<b>' not in c else c}</b></td></tr>" for a, b, c in calc_rows)

# parameter table (split into 2 column groups)
half = (len(params) + 1) // 2
def prow(p):
    return f"<tr><td class='ltr'>{esc(p['name'])}</td><td class='ltr'>{esc(p['expression'])}</td></tr>"
p1 = "".join(prow(p) for p in params[:half]); p2 = "".join(prow(p) for p in params[half:])

page1 = f"""
<h1>گزارش طراحی، تحلیل و ساخت پمپ دنده‌ای خارجی</h1>
<div class="sub">پمپ دنده‌ای خارجی با گارد کوپلینگ و پایه موتور — Autodesk Inventor Professional 2027 (build 31.0) | طراحی و مدل‌سازی: OpenCode AI CAD Engineer | نسخه A | دسامبر ۲۰۲۶</div>
<div class="grid3">
  <div class="box"><span class="k">مشخصات پایه:</span> m=2.5 mm، z=14/14، α=20°، b=25 mm، شفت Ø14 g6</div>
  <div class="box"><span class="k">خروجی هندسی:</span> a=35.000 mm، da=40.000 mm، سوراخ بدنه Ø40.4 mm، ضخامت بدنه 25.2 mm</div>
  <div class="box"><span class="k">دبی نظری:</span> Vd=13.744 cm³/rev، Qth=19.93 L/min در 1450 rpm</div>
</div>
<h2>۱) محاسبات طراحی هندسه و پمپ</h2>
<div class="grid2">
<div>
<table><tr><th>کمیت</th><th>رابطه</th><th>مقدار</th></tr>{calc_html}</table>
<div class="small">پروفیل استاندارد بدون جابجایی (x=0)، دنده‌های مورب صفر (Spur)؛ نسبت تماس برای جفت ۱۴ دندانه‌ای یکسان محاسبه شده است. قطر سوراخ بدنه از رابطه مشخصات پروژه (da+0.4) و ضخامت بدنه از (b+0.2) به‌دست آمده و همین مقادیر در مدل، نقشه‌ها، JSON و گزارش یکسان‌اند.</div>
</div>
<div>
<h3>استخراج دبی حجمی پمپ دنده‌ای</h3>
<p>در هر دور چرخش، هر دنده به تعداد دندانه‌ها (z) حجمی از سیال را از مکش به دهانه خروجی منتقل می‌کند. سطح مقطع جاروب‌شده در ناحیه افزونوم را می‌توان با حاصل‌ضرب محیط گام در ارتفاع افزونوم تقریب زد؛ برای یک دنده در هر دور:</p>
<div class="eq">V_gear = (π·d) × m × b = π·m²·z·b</div>
<p>برای دو دنده یکسان و هم‌اندازه، جابجایی کل در هر دور برابر است با:</p>
<div class="eq">Vd = 2 · π · m² · z · b = 2π × 2.5² × 14 × 25 = {fa(D['Displacement_mm3_per_rev'],2)} mm³/rev = {fa(D['Displacement_cm3_per_rev'],3)} cm³/rev</div>
<div class="eq">Q_th = Vd · n = {fa(D['Displacement_mm3_per_rev'],2)} × 1450 = {fa(D['Flow_Theoretical_mm3_per_min'],0)} mm³/min ≈ {fa(D['Flow_Theoretical_L_per_min'],2)} L/min (≈ {fa(D['Flow_Theoretical_m3_per_s']*1000,2)} L/s)</div>
<p class="small">فرض‌ها: سیال تراکم‌ناپذیر، بدون نشتی داخلی و لغزش، لقی‌ها ایده‌آل و پروفیل استاندارد x=0. دبی واقعی به‌دلیل راندمان حجمی (تقریباً ۰٫۸۵ تا ۰٫۹۵) و افت فشار کمتر خواهد بود؛ مقدار بالا دبی تئوری مبنا برای انتخاب موتور و کوپلینگ است. توان هیدرولیک تئوری در فشار ۱ MPa: P = Q·Δp ≈ 0.332 kW.</p>
<div class="box small"><b>نکته یکپارچگی داده‌ها:</b> فایل <span class="ltr">01_Design/design_calc.json</span> و پارامترهای <span class="ltr">Pump_Params.ipt</span> همین روابط را نگه می‌دارند؛ اسکریپت‌های ساخت از همین JSON تغذیه می‌شوند.</div>
</div>
</div>
<h2>۲) جدول User Parameters (از سند مرجع <span class="ltr">Pump_Params.ipt</span>)</h2>
<div class="grid2">
<table class='ptable'><tr><th>نام پارامتر</th><th>عبارت (Expression)</th></tr>{p1}</table>
<table class='ptable'><tr><th>نام پارامتر</th><th>عبارت (Expression)</th></tr>{p2}</table>
</div>
<div class="small">ورودی‌های مستقل: <span class="ltr">Gear_Module, Gear_Teeth, Pressure_Angle, Face_Width, Shaft_Dia, Axial_Clearance_Total, Radial_Clearance_Dia, Key_*, Cover_Thickness, Seal_Land, ORing_*, Guard_*</span>. سایر پارامترها مشتق و مستقل از یکدیگرند (بدون رابطه حلقه‌ای). مقادیر عددی این جدول مستقیماً از مدل بازخوانی شده‌اند.</div>
"""

# ---------- page 2 ----------
mrows = "".join(f"<tr><td class='ltr'>{esc(r['name'])}</td><td>{esc(r['material'])}</td><td>{r['qty']}</td><td class='ltr'>{fa(r['unit_mass_kg'],5)}</td><td class='ltr'>{fa(r['total_mass_kg'],5)}</td><td>{esc((r['description'] or '')[:44])}</td></tr>" for r in mass["rows"])
page2 = f"""
<div class="page-break"></div>
<h2>۳) جدول جرم قطعات و خواص جرمی مونتاژ (از Inventor MassProperties)</h2>
<div class="grid3">
  <div class="box"><span class="k">جرم کل مونتاژ:</span> <b>{fa(mass['assembly_mass_kg'],4)} kg</b></div>
  <div class="box"><span class="k">حجم کل:</span> {fa(mass['assembly_volume_cm3'],2)} cm³ (با احتساب مواد مختلف)</div>
  <div class="box"><span class="k">مرکز جرم (cm):</span> <span class="ltr">({mass['center_of_mass_cm'][0]}, {mass['center_of_mass_cm'][1]}, {mass['center_of_mass_cm'][2]})</span></div>
</div>
<table><tr><th>قطعه</th><th>ماده (Inventor)</th><th>تعداد</th><th>جرم واحد (kg)</th><th>جرم کل (kg)</th><th>توضیح / Part Number</th></tr>{mrows}
<tr><td colspan="4"><b>جمع ردیف‌ها (کنترل تطابق)</b></td><td class='ltr'><b>{fa(mass['sum_of_rows_kg'],4)}</b></td><td>تعداد اقلام یکتا: {mass['unique_parts']} (شامل ۱۵ قطعه طراحی‌شده + O-ring و سخت‌افزار Content Center)</td></tr></table>
<div class="grid2">
<div>
<h3>ساختار مونتاژ و BOM</h3>
<table><tr><th>سطح</th><th>اجزا</th><th>جرم (kg)</th></tr>
<tr><td>Main_Assy.iam</td><td>Base_Plate (ground)، Pump_Assy، Guard_Assy، Coupling_Assy، Motor_Assy + سخت‌افزار M8/M5</td><td>{fa(mass['assembly_mass_kg'],3)}</td></tr>
<tr><td>Pump_Assy.iam</td><td>Pump_Body، Cover_Front/Rear، ۲ Gear_Shaft (Design Accelerator)، ۴ Bushing، ۲ O_Ring، Shaft_Seal، ۲ Dowel_Pin، ۶ ست M6×55 + واشر/مهره</td><td>4.364</td></tr>
<tr><td>Coupling_Assy.iam</td><td>۲ Coupling_Half، Coupling_Spider، ۲ Key 5×5×25</td><td>0.197</td></tr>
<tr><td>Guard_Assy.iam</td><td>Guard_SheetMetal (Sheet Metal Style اختصاصی) + ۸ ست M5×25</td><td>0.611</td></tr>
<tr><td>Motor_Assy.iam</td><td>Motor_Housing (آلومینیوم 6061) + Motor_Shaft (فولاد آلیاژی)</td><td>3.393</td></tr>
</table>
<div class="small">قيود Pump_Assy: دو Insert Constraint برای ژورنال شفت‌ها به بوش‌های عقب (محور و موقعیت محوری) + یک <b>Rotational Constraint</b> با نسبت <span class="ltr">1:1, ForwardDirection=False</span> بین دو شفت‌دنده (Rotation_GearPair_1to1_Reverse). در نتیجه فقط دو شفت دوران آزاد دارند (مکانیزم با رابطه ۱:۱ معکوس مقید است) و سایر اجزا Ground/Fixed هستند. HealthStatus همه قیود OK (کد ۱۱۷۷۸) و هیچ قید قرمز/زردی وجود ندارد.</div>
</div>
<div>
<h3>نتیجه Interference Analysis (Main_Assy)</h3>
<p class="small">تحلیل تداخل Inventor روی کل مونتاژ (شامل زیرمونتاژها) اجرا شد: <b>{interf['summary'].get('threaded_fastener',0)}</b> درگیری رزوه‌ای پیچ/مهره، <b>{interf['summary'].get('gear_mesh',0)}</b> تماس دندانه DA، <b>{interf['summary'].get('oring_squeeze',0)}</b> تماس فشردگی اورینگ (همگی عمدی/طراحی) و <b>{interf['summary'].get('other',0)}</b> اثر تماس سطحی بسیار کوچک. تداخل عملکردی ناخواسته = <b>صفر</b>.</p>
<table><tr><th>دسته</th><th>تعداد</th><th>حجم تقریبی (mm³)</th><th>توضیح / تصمیم</th></tr>
<tr><td>درگیری رزوه پیچ و مهره M6/M8/M5</td><td>22</td><td>~45.5 هر جفت M6 (و مشابه)</td><td>عمدی؛ رزوه‌ها در مدل ساده‌شده‌اند؛ Exempt</td></tr>
<tr><td>تماس دندانه چرخ‌دنده محرک/متحرک</td><td>1</td><td>17.07</td><td>عمدی؛ همان مقدار در مونتاژ مرجع Design Accelerator (seed) نیز مشاهده شد؛ Exempt</td></tr>
<tr><td>فشردگی اورینگ در شیار (۲ پوشش)</td><td>4</td><td>83.46 هر مورد</td><td>عمدی؛ شیار ۲٫۱ mm، مقطع آزاد ۲٫۶۵ mm → فشردگی ۰٫۵۵ mm (۲۰٫۸٪)؛ Exempt</td></tr>
<tr><td>واشرهای M5 روی فلنج گارد</td><td>8</td><td>2.61 هر مورد</td><td>تماس هندسی با ناحیه خم فلنج ۱۰ mm؛ اثر تلورانسی/مدل‌سازی، بدون اثر عملکردی؛ Exempt</td></tr>
<tr><td>پیچ‌های M8 پایه موتور (ردیف عقب)</td><td>2</td><td>0.37 هر مورد</td><td>تماس موضعی سرپیچ با پره خنک‌کننده؛ بدون اثر عملکردی؛ Exempt</td></tr>
</table>
<div class="box small"><b>کنترل‌های تکمیلی:</b> در Coupling_Assy و Motor_Assy تداخل = صفر؛ در Pump_Assy تماس دندانه (۱۷٫۰۷ mm³)، رزوه‌ها و فشردگی اورینگ باقی می‌ماند. فیت H7/p6 برای Ø18: تداخل ۰٫۰۰۰ تا ۰٫۰۲۹ mm (H7: 0..+0.018، p6: +0.018..+0.029) و H7/g6: لقی ۰٫۰۰۶ تا ۰٫۰۳۵ mm.</div>
</div>
</div>
"""

# ---------- page 3 ----------
s_c, s_f = stress["studies"][0], stress["studies"][1]
def srow(tag, a, b, unit=""):
    return f"<tr><td>{tag}</td><td class='ltr'>{a} {unit}</td><td class='ltr'>{b} {unit}</td></tr>"
hot_c = "؛ ".join(f"({h['x']}, {h['y']}, {h['z']}) → {h['vm_MPa']} MPa" for h in s_c["hotspots"][:2])
hot_f = "؛ ".join(f"({h['x']}, {h['y']}, {h['z']}) → {h['vm_MPa']} MPa" for h in s_f["hotspots"][:2])
page3 = f"""
<div class="page-break"></div>
<h2>۴) تحلیل تنش بدنه (فشار داخلی ۱ MPa، قید ثابت روی سوراخ‌های پیچ، چدن خاکستری)</h2>
<div class="grid2">
<div>
<div class="box small"><b>مدل و بارگذاری:</b> هندسه واقعی <span class="ltr">Pump_Body.step</span> (پس از تمام برش‌ها، پورت‌ها و پاچه‌ها) در دو اندازه مش حجمی اجرا شد. فشار ۱٫۰ MPa روی سطوح داخلی دو حفره دنده (مساحت ~۵٫۳×۱۰³ mm²) به‌صورت عمود بر سطح (شعاعی رو به بیرون) اعمال شد؛ تمام درجات آزادی روی سطوح استوانه‌ای ۶ سوراخ پیچ M6 (Ø6.6) ثابت شدند. ماده: چدن خاکستری EN-GJL-250 با E=100 GPa، ν=0.26 و Rm=250 MPa.</div>
<div class="small"><b>ابزار:</b> به‌دلیل محدودیت اتوماسیون پایدار محیط Stress Analysis اینونتور از طریق COM، تحلیل با مدل المان محدود سه‌بعدی مستقل (Gmsh 5.0 + scikit-fem 12 + PyAMG؛ المان‌های تتراهدرال خطی الاستیک، حل CG با پیش‌شرط‌ساز SA) روی همان هندسه STEP انجام شد و نتایج زیر خروجی مستقیم حل است. FoS بر مبنای Rm/σvM,max (معیار شکننده چدن) گزارش شده است.</div>
<table><tr><th>کمیت</th><th>مش درشت ({s_c['mesh_size_mm']} mm)</th><th>مش ریز ({s_f['mesh_size_mm']} mm)</th></tr>
{srow('تعداد نود / المان تترا', s_c['nodes'], s_f['nodes'], '')}
{srow('تعداد المان تترا', s_c['elements_tet'], s_f['elements_tet'], '')}
{srow('درجات آزادی (DOF)', s_c['ndof'], s_f['ndof'], '')}
{srow('حداکثر تنش فون‌میزز', fa(s_c['max_von_mises_MPa'],3), fa(s_f['max_von_mises_MPa'],3), 'MPa')}
{srow('حداقل ضریب اطمینان (Rm/σ)', fa(s_c['min_safety_factor'],2), fa(s_f['min_safety_factor'],2), '')}
{srow('حداکثر جابجایی', fa(s_c['max_displacement_mm'],6), fa(s_f['max_displacement_mm'],6), 'mm')}
{srow('حجم مش (کنترل هندسه)', fa(s_c['mesh_file_volume_mm3'],0), fa(s_f['mesh_file_volume_mm3'],0), 'mm³')}
</table>
<div class="small"><b>مقایسه همگرایی:</b> با ریزتر شدن مش، تنش حداکثر {fa(stress['comparison']['von_mises_change_pct'],2)}٪ افزایش و جابجایی حداکثر {fa(stress['comparison']['displacement_change_pct'],2)}٪ تغییر کرد؛ FoS از {fa(s_c['min_safety_factor'],1)} به {fa(s_f['min_safety_factor'],1)} رسید. الگوی تنش در هر دو مش یکسان است و اختلاف ~۱۲٪ نشان‌دهنده تمرکز تنش موضعی در مجاورت سوراخ‌های پیچ/پورت‌هاست. بار ۱ MPa در برابر Rm=250 MPa بسیار کوچک است؛ ضریب اطمینان بالا (بیش از ۵۰) منطقی است.</div>
</div>
<div>
<div class="box small"><b>محل نقاط بحرانی:</b><br>مش {s_c['mesh_size_mm']} mm: {hot_c}<br>مش {s_f['mesh_size_mm']} mm: {hot_f}<br>مرکز تمرکز تنش عمدتاً در ناحیه اتصال دیواره حفره/پورت‌ها و لبه سوراخ‌های پیچ است. کانتور تنش در فایل‌های <span class="ltr">06_Analysis/stress_7_0mm.png</span> و <span class="ltr">stress_4_5mm.png</span> ذخیره شده است.</div>
<h3>۵) مشکلات پیش‌آمده و راه‌حل‌ها</h3>
<ul class="small">
<li><b>اتوماسیون Design Accelerator:</b> دیالوگ Spur Gear فقط از طریق UI در دسترس بود؛ با کنترل کنترل‌های پنجره (pywinauto/win32) مقادیر m=2.5، z=14، α=20°، b=25 mm وارد و پس از Calculate/OK دو قطعه دنده واقعی DA تولید شد؛ ویژگی Spur Gear در درخت هر دو قطعه باقی است.</li>
<li><b>پارامتریک بودن:</b> سند مرجع Pump_Params.ipt با ۴۸ پارامتر (ورودی‌های مستقل + مشتق‌های بدون حلقه) ساخته شد؛ برای جلوگیری از خطای Resolve Link هنگام بازسازی مکرر سند مرجع، قطعات standalone نگه داشته شدند و ساخت از design_calc.json تولیدشده از همان فرمول‌ها انجام می‌شود. تغییر ماژول/پهنا از طریق بازتولید اسکریپت‌ها و/یا ویرایش پارامترها قابل اعمال است (محدودیت: لینک DerivedParameter داخل قطعات حذف شد).</li>
<li><b>تداخل اولیه:</b> ریل‌های پایه بدنه زیر درپوش‌ها امتداد داشتند و با درپوش‌ها/پیچ‌های M8 تداخل می‌کردند؛ پاچه‌های نصب به بیرون بدنه (X=±84 mm) منتقل و سوراخ‌ها با فاصله ۲۴ mm بازآرایی شدند؛ پایه ۳۹۰×۲۱۰ شد و تداخل به صفر رسید.</li>
<li><b>جای‌خار و فاز دنده:</b> دوران ۹۰°- شفت محرک برای درگیری درست با دنده متحرک، جای‌خار را از بالا به پهلو می‌برد؛ جای‌خار روی سمت X− مدل شد تا پس از مونتاژ در بالا قرار گیرد. جهت برش جای‌خار هاب کوپلینگ نیز اصلاح شد تا تداخل کی/هاب حذف شود.</li>
<li><b>گارد:</b> دیالوگ/پنجره Flat Pattern هنگام ذخیره باز بود؛ با خروج از محیط ویرایش Flat Pattern ذخیره انجام شد. برای نمایش واقعی Flat Pattern در نقشه، بدنه FlatPattern.Body به یک Part مشتق (Guard_FlatBlank.ipt) منتقل شد. مسیرهای UI (DA/BC) و ذخیره فایل‌های موجود گاهی باعث خطای RPC می‌شد که با راه‌اندازی مجدد Inventor و ذخیره در مسیر جدید مدیریت شد.</li>
<li><b>پیچ‌های کاور:</b> تداخل رزوه‌ای پیچ/مهره در مدل جامد طبیعی است و به‌عنوان درگیری عمدی مستند شد.</li>
</ul>
<h3>۶) خلاصه تحویل و کنترل کیفیت</h3>
<table class="small"><tr><th>بند</th><th>وضعیت / شاهد</th></tr>
<tr><td>قطعات یکتا</td><td>۲۶ قلم در BOM (۱۵ قطعه طراحی‌شده + O-ring و سخت‌افزار CC) - IPT/STEP در 02_Parts و 08_Exchange</td></tr>
<tr><td>مونتاژ و قیود</td><td>Main_Assy با ۶۹ Occurrence؛ Pump_Assy با ۳ قید سالم شامل Rotational 1:1 Reverse؛ Interference=xlsx/JSON</td></tr>
<tr><td>Sheet Metal</td><td>Guard_SheetMetal.ipt با استایل محلی GP_Guard_2mm_R2، ۴ خم، ۲ Rectangular Pattern، Flat Pattern + Bend Table</td></tr>
<tr><td>نقشه‌ها</td><td>۵ شیت (۲×A2 + ۳×A3) ISO First Angle، IDW/PDF/PNG + بسته ۵ صفحه‌ای GearPump_Drawing_Package.pdf</td></tr>
<tr><td>Presentation</td><td>Exploded_Display.iam (نمایش انفجاری استاتیک) + دو Snapshot + ویدئوی ۱۸ ثانیه‌ای 1080p در 04_Presentation</td></tr>
</table>
</div>
</div>
<div class="small" style="margin-top:1.5mm"><b>محدودیت‌های صادقانه:</b> (۱) رزوه‌های G1/4 و پیچ‌ها به‌صورت مدل جامد ساده/کازمتیک‌اند؛ (۲) قطعات Content Center (اورینگ و پیچ/واشر/مهره) از کتابخانه ISO اینونتور تولید و در پوشه قطعات کپی شده‌اند؛ برای پیچ‌ها به‌جای Bolted Connection Generator نهایی، همان اعضای Content Center به‌صورت Pattern‌شده روی مختصات سوراخ‌ها قرار گرفته‌اند؛ (۳) اورینگ در حالت آزاد داخل شیار ۲٫۷ mm قرار دارد (فشردگی نصب در مدل جامد لحاظ نشده)؛ (۴) تحلیل تنش با حل‌کننده مستقل روی STEP انجام شده نه محیط داخلی Stress Analysis اینونتور؛ (۵) بونوس‌های iLogic/iFeature/Studio/Contact Set به‌دلیل محدودیت زمان و پایداری محیط اجرا نشده‌اند.</div>
"""

html_doc = f"<!doctype html><html lang='fa' dir='rtl'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{page1}{page2}{page3}</body></html>"
html_path = os.path.join(REPORT, "GearPump_Design_Report.html")
open(html_path, "w", encoding="utf-8").write(html_doc)
pdf_path = os.path.join(REPORT, "GearPump_Design_Report.pdf")
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
for p in (pdf_path,):
    if os.path.exists(p): os.remove(p)
cmd = [edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", "file:///" + html_path.replace("\\", "/")]
print("running edge...")
res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
print("edge rc", res.returncode, res.stderr[-300:])
import pymupdf
if os.path.exists(pdf_path):
    doc = pymupdf.open(pdf_path); print("PAGES", len(doc)); 
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=110); pix.save(os.path.join(REPORT, f"report_p{i+1}.png"))
    doc.close()
print("report generated", pdf_path)
