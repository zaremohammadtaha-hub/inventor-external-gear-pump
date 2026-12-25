import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)
close_all(app, skip_save=True)
mass = json.load(open(os.path.join(ANAL, "mass_properties.json"), encoding="utf-8"))
rows = mass["rows"]
main_path = os.path.join(ASSY, "Main_Assy.iam")
exp_path = os.path.join(ASSY, "Exploded_Display.iam")

# ============================ SHEET 1: A2, 3 views + Section A-A + iso ============================
print("=== Assembly Sheet 1 ===")
fd.reset_manifest("GA_Assy_Sheet1_A2", "Assembly Sheet 1")
mdoc = cast(app.Documents.Open(main_path, True), "AssemblyDocument")
d, s = make_sheet("GA - GEAR PUMP ASSEMBLY", "GP-100", "External Gear Pump Assembly - General Arrangement", size='A2')
gn(s, 2.2, 40.6, "GEAR PUMP ASSEMBLY - GENERAL ARRANGEMENT", 0.42)
gn(s, 2.2, 39.8, "SHEET 1 - GENERAL ARRANGEMENT  |  ISO 128 / ISO 5457 / ISO 7200  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.25)
VF = fd.add_view(s, mdoc, 17.0, 31.5, 0.45, C.kDefaultViewOrientation, fd.HLR0, settle=0.9)
VT = fd.add_view(s, mdoc, 36.5, 22.0, 0.45, C.kTopViewOrientation, fd.HLR0, settle=0.9)
VL = fd.add_view(s, mdoc, 34.5, 31.5, 0.45, C.kLeftViewOrientation, fd.HLR0, settle=0.9)
print("  VF W/H", round(VF.Width, 2), round(VF.Height, 2), "VT", round(VT.Width, 2), round(VT.Height, 2), "VL", round(VL.Width, 2), round(VL.Height, 2))
gn(s, 8.5, 37.9, "FRONT VIEW (X-Y)", 0.27); gn(s, 28.2, 16.6, "TOP VIEW (X-Z) - FIRST ANGLE", 0.27); gn(s, 30.0, 37.9, "LEFT VIEW (Z-Y)", 0.27)
# section line across front view at shaft axis height (strictly inside view extents)
p_axis = fd.mp(VF, -350.0, 70.0, 0.0)
sy = p_axis[1]
x0 = 8.6; x1 = 25.4
print("  section line y", round(sy, 3), x0, x1)
try:
    dy_local = sy - 31.5
    # horizontal section line -> section view stays vertically aligned below the front view (x = VF center = 17.0)
    SEC = add_section_edit(s, VF, (17.0, 20.8), ((-8.0, dy_local), (8.0, dy_local)), 0.42, style=fd.HLR, name="A")
    print("  SEC W/H", round(SEC.Width, 2), round(SEC.Height, 2), "pos", round(SEC.Position.X, 2), round(SEC.Position.Y, 2))
    gn(s, 11.0, 24.5, "SECTION A-A  (0.42 : 1)", 0.27)
    gn(s, 8.8, 23.9, "HORIZONTAL CUT THROUGH SHAFT AXIS (Y=70 mm) - PUMP / COUPLING / MOTOR DRIVE TRAIN", 0.175)
except Exception as e:
    print("  SECTION ERR", repr(e)[:180]); SEC = None
# iso shaded view top-right (set camera on model doc, then add CurrentViewOrientation view)
try:
    mdoc.Activate(); iso_view(app, (-1.5, 1.2, 1.2), up=(0, 1, 0)); mdoc.Save(); d.Activate()
    ISO = fd.add_iso(s, mdoc, 48.5, 34.5, 0.32, cam=(-1.5, 1.2, 1.2), up=(0, 1, 0), style=fd.SH, set_camera=False)
    print("  ISO W/H", round(ISO.Width, 2), round(ISO.Height, 2))
except Exception as e:
    print("  ISO ERR", repr(e)[:160])
# labels and notes
gn(s, 2.4, 12.2, "NOTES / GENERAL REQUIREMENTS", 0.28)
notes1 = [
    "1. ASSEMBLY: EXTERNAL GEAR PUMP, m=2.5, z=14/14, PRESSURE ANGLE 20 deg, FACE WIDTH 25 mm; CENTER DISTANCE 35.00 mm.",
    "2. BODY BORE D40.4 mm (RADIAL CLEARANCE 0.2 mm/SIDE), BODY THICKNESS 25.2 mm (AXIAL CLEARANCE 0.1 mm/SIDE).",
    "3. SHAFT D14 g6 IN BUSHING D14 H7 (H7/g6); BUSHING OD18 p6 IN COVER D18 H7 (H7/p6). RA 1.6 ON BEARING BORES.",
    "4. DOWEL PINS 2 x D5 x 44 H7; COVER BOLTS 6 x ISO 4017 M6x55 WITH ISO 7089 WASHERS (BOTH SIDES) AND ISO 4032 NUTS.",
    "5. PORTS: G1/4 (ISO 228-1) TOP INLET AND BOTTOM OUTLET AT MESH ZONE; THREADS SIMPLIFIED IN MODEL.",
    "6. PUMP MOUNTS: 4 x M8x30, MOTOR MOUNTS: 4 x M8x45, GUARD MOUNTS: 8 x M5x25 - ALL WITH WASHERS AND NUTS.",
    "7. BASE PLATE 390 x 210 x 10 - S355JR; GUARD: 2 mm STEEL, BEND RADIUS 2 mm, CUSTOM SHEET METAL STYLE GP_Guard_2mm_R2.",
    "8. DIMENSIONS IN mm. GENERAL TOLERANCES ISO 2768-mK; DATUM SYSTEM ISO 5459:2024; INDEPENDENCY PER ISO 8015:2011.",
    "9. INTENTIONAL CONTACTS: THREAD ENGAGEMENT, DA GEAR MESH (17.07 mm3), O-RING SQUEEZE 0.55 mm (20.8%); ZERO UNINTENDED FUNCTIONAL INTERFERENCE.",
]
yy = 11.4
for t in notes1:
    gn(s, 2.4, yy, t, 0.205); yy -= 0.48
# key interface data box
gn(s, 2.4, yy - 0.15, "INSTALLATION / INTERFACE DATA (from model MassProperties):", 0.25)
interface = [
    "OVERALL BASE PLATE: 390.0 x 210.0 x 10.0 mm | SHAFT AXIS HEIGHT ABOVE BASE TOP: 60.0 mm (Y=70.0 mm).",
    "GEAR PUMP MASS (Pump_Assy): 4.364 kg | TOTAL ASSEMBLY MASS: %.3f kg | CENTRE OF MASS: (%.1f, %.1f, %.1f) cm." % (mass["assembly_mass_kg"], *mass["center_of_mass_cm"]),
    "DRIVE SHAFT: D14 g6, 3.0 mm KEYSEAT, KEY 5x5x25 DIN 6885-A; COUPLING: 2 x JAW HALF D32 + NBR SPIDER; GUARD 150x100x80.",
]
for t in interface:
    gn(s, 2.4, yy - 0.55, t, 0.205); yy -= 0.48
files1 = export_one(d, "GA_Assembly_Sheet1_A2")
print("  exported", files1)
try: d.Close(True)
except Exception: pass

# ============================ SHEET 2: A2 exploded iso + Parts List + BOM ============================
print("=== Assembly Sheet 2 ===")
fd.reset_manifest("GA_Assy_Sheet2_A2", "Assembly Sheet 2")
edoc = cast(app.Documents.Open(exp_path, True), "AssemblyDocument")
d, s = make_sheet("GA - EXPLODED ASSEMBLY + BOM", "GP-100", "External Gear Pump - Exploded View, Parts List and BOM", size='A2')
gn(s, 2.2, 40.6, "EXPLODED ASSEMBLY - PARTS LIST & BILL OF MATERIALS", 0.42)
gn(s, 2.2, 39.8, "SHEET 2 - EXPLODED + BOM  |  ISO 7573 / ISO 6433  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.25)
try:
    edoc.Activate(); iso_view(app, (-1.6, 1.3, 1.3), up=(0, 1, 0)); edoc.Save(); d.Activate()
    ISOE = fd.add_iso(s, edoc, 14.5, 25.2, 0.30, cam=(-1.6, 1.3, 1.3), up=(0, 1, 0), style=fd.SH, set_camera=False)
    print("  exploded ISO W/H", round(ISOE.Width, 2), round(ISOE.Height, 2))
except Exception as e:
    print("  exploded ISO ERR", repr(e)[:160]); ISOE = None
# balloon-style callouts (text markers) above the exploded view
callouts = [
    "A) PUMP_ASSY  [GP-101..109 + ISO 3601-1 O-ring + 6 x M6 cover hardware]",
    "B) GUARD_ASSY  [GP-120 + 8 x M5 hardware]",
    "C) COUPLING_ASSY  [GP-111 x2, GP-112, GP-109 x2]",
    "D) MOTOR_ASSY  [GP-113, GP-114]",
    "E) BASE_PLATE  [GP-110]",
    "F) MOUNTING HARDWARE  [ISO 4017 bolts + ISO 7089 washers + ISO 4032 nuts]",
]
gn(s, 2.6, 36.5, "SUBASSEMBLY / GROUP INDEX  (CALLOUTS A-F - SEE NATIVE PARTS LIST ITEM NUMBERS 1-26)", 0.225)
yy = 35.8
for txt in callouts:
    gn(s, 2.8, yy, txt, 0.195); yy -= 0.42
gn(s, 2.6, 18.5, "NOTE: EXPLODED DISPLAY MODEL - SUBASSEMBLIES DISPLACED FOR CLARITY (STATIC DISPLAY COPY).", 0.19)
# native Inventor Parts List (Parts Only), placed at top-right (placement point = top-right corner)
pl_ok = False
try:
    if ISOE is None: raise RuntimeError("exploded iso missing")
    pl = s.PartsLists.Add(ISOE, fd.p2(57.0, 38.6), C.kPartsOnly, None, 2, True)
    pl_ok = True
    print("  native PartsList added (2 sections)")
except Exception as e:
    print("  native PartsList ERR", repr(e)[:180])
# BOM structured summary (compact) at lower-left
bom_rows = [
    ["1", "Pump_Assy", "Pump subassembly: body, covers, gear shafts, bushings, O-rings, seal, pins, 6x M6 bolts", "1", "4.364"],
    ["2", "Coupling_Assy", "Coupling: 2 x Coupling_Half, Spider, 2 x Key 5x5x25", "1", "0.197"],
    ["3", "Guard_Assy", "Sheet metal guard 150x100x80 (t=2) + 8 x M5x25 hardware", "1", "0.611"],
    ["4", "Motor_Assy", "Simplified motor: housing + shaft", "1", "3.393"],
    ["5", "Base_Plate", "Slotted base plate 390x210x10, S355", "1", "6.111"],
    ["6", "Mounting hardware", "4 x M8x30, 4 x M8x45, 8 x M5x25 + washers/nuts", "1 set", "0.229"],
]
grid_table(s, 2.4, 17.6, "BILL OF MATERIALS (FIRST LEVEL / STRUCTURED)", ["ITEM", "COMPONENT", "DESCRIPTION", "QTY", "MASS kg"], bom_rows, col_w=[0.9, 2.9, 16.2, 1.3, 1.7], size=0.16, lh=0.38)
gn(s, 2.4, 13.4, "BOM STRUCTURE: Normal (fabricated parts and subassemblies); Purchased (Content Center hardware ISO 4017, ISO 7089, ISO 4032, ISO 3601-1).", 0.19)
gn(s, 2.4, 12.85, "PART NUMBER, DESCRIPTION, MATERIAL, MASS: taken from model iProperties and live Inventor MassProperties.", 0.19)
gn(s, 2.4, 12.3, "NATIVE INVENTOR PARTS LIST (PARTS ONLY) IS PLACED AT UPPER RIGHT, GENERATED FROM THE EXPLODED VIEW MODEL BOM.", 0.19)
gn(s, 2.4, 11.2, "TOTAL ASSEMBLY MASS (Inventor MassProperties): %.4f kg  |  UNIQUE PARTS: %d  |  SUM OF ROWS: %.4f kg" % (mass["assembly_mass_kg"], mass["unique_parts"], mass["sum_of_rows_kg"]), 0.24)
files2 = export_one(d, "GA_Assembly_Sheet2_A2")
print("  exported", files2)
print("ASSEMBLY DRAWINGS DONE. parts_list_ok=", pl_ok)
