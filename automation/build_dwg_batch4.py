import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)


def start_part(part_file):
    close_all(app, skip_save=True)
    return cast(app.Documents.Open(os.path.join(PARTS, part_file), True), "PartDocument")


def grid_table(s, x, y, title, headers, rows, col_w, size=0.16, lh=0.36, title_size=None):
    """Fixed-column text table: each cell is a separate note placed at column x offset (cm)."""
    yy = y
    if title:
        gn(s, x, yy, title, title_size or (size + 0.05)); yy -= lh * 1.05
    xx = x
    for h, w in zip(headers, col_w):
        gn(s, xx, yy, str(h)[:max(4, int(w / 0.16))], size + 0.005); xx += w
    yy -= lh * 0.55
    gn(s, x, yy, "-" * 145, size * 0.95); yy -= lh * 0.55
    for r in rows:
        xx = x
        for val, w in zip(r, col_w):
            txt = str(val)
            lim = max(4, int(w / 0.155))
            if len(txt) > lim:
                txt = txt[:lim - 1] + "."
            gn(s, xx, yy, txt, size); xx += w
        yy -= lh
    return yy


# ============================================================
# GP-110 BASE PLATE
# ============================================================
print("=== GP-110 Base Plate ===")
pdoc = start_part("Base_Plate.ipt")
fd.reset_manifest("GP-110_Base_Plate_A3", "Base Plate")
d, s = make_sheet("BASE PLATE - GP-110", "GP-110", "Base Plate 390x210x10 - S355 slotted mounting plate", size='A3')
gn(s, 2.2, 28.15, "BASE PLATE  (GP-110)  -  SLOTTED MOUNTING PLATE", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: S355JR STRUCTURAL STEEL (Steel, High Strength, Low Alloy)  |  ISO 128 / ISO 2768-mK  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.225)
VT = fd.add_view(s, pdoc, 14.8, 20.2, 0.42, C.kDefaultViewOrientation, fd.HLR0, settle=0.9)
VF = fd.add_view(s, pdoc, 14.8, 13.2, 0.42, C.kTopViewOrientation, fd.HLR0, settle=0.8)
VR = fd.add_view(s, pdoc, 36.2, 11.0, 0.28, C.kRightViewOrientation, fd.HLR0, settle=0.8)
print("  VT", round(VT.Width, 2), round(VT.Height, 2), "VF", round(VF.Width, 2), round(VF.Height, 2), "VR", round(VR.Width, 2), round(VR.Height, 2))
gn(s, 7.8, 25.7, "TOP VIEW (X-Y MODEL; LOCAL Y = -GLOBAL Z) - SCALE 0.42 : 1", 0.235)
gn(s, 8.0, 14.3, "FRONT ELEVATION (X-Z) - THK 10", 0.22)
gn(s, 34.3, 14.4, "SIDE ELEVATION (Y-Z) - THK 10", 0.21)
# native dims on top view
try:
    pL = fd.mp(VT, -350.0, 0.0, 0.0); pR = fd.mp(VT, 40.0, 0.0, 0.0)
    pB0 = fd.mp(VT, 0.0, -105.0, 0.0)
    vl = fd.vline(VT, pL[0], y=pL[1], tol=0.1); vr = fd.vline(VT, pR[0], y=pR[1], tol=0.1)
    fd.dim_lin(s, "Base_Length_390", ((pL[0] + pR[0]) / 2, pB0[1] - 0.75), fd.gi(s, vl), fd.gi(s, vr), C.kHorizontalDimensionType, expect=390.0)
except Exception as e:
    print("  dim length skip", str(e)[:100])
try:
    pB = fd.mp(VT, 0.0, -105.0, 0.0); pT = fd.mp(VT, 0.0, 105.0, 0.0)
    hb = fd.hline(VT, pB[1], x=pB[0] - 2.0, tol=0.1); ht = fd.hline(VT, pT[1], x=pT[0] - 2.0, tol=0.1)
    fd.dim_lin(s, "Base_Width_210", (pB[0] - 1.4, (pB[1] + pT[1]) / 2), fd.gi(s, hb), fd.gi(s, ht), C.kVerticalDimensionType, expect=210.0)
except Exception as e:
    print("  dim width skip", str(e)[:100])
# slot & hole table bottom-left
slots = [
    ["PUMP FOOT SLOTS", "4", "30.0 x 9.5", "(-0.6, -72), (-0.6, +72), (-24.6, -72), (-24.6, +72)", "ALONG X; 4 x M8x30 + WASHERS/NUTS"],
    ["MOTOR FOOT SLOTS", "4", "30.0 x 9.5", "(-225, -28.5), (-225, +63.5), (-305, -28.5), (-305, +63.5)", "ALONG X; 4 x M8x45 + WASHERS/NUTS"],
    ["ANCHOR / FOUNDATION SLOTS", "4", "32.0 x 14.0", "(-325, -88), (-325, +88), (+15, -88), (+15, +88)", "ALONG X; FOR M12 FOUNDATION BOLTS"],
    ["GUARD MOUNTING HOLES", "8", "D5.5 THRU", "X=-181,-145,-91,-55; Y=-27.5 (Z=+27.5) & Y=+62.5 (Z=-62.5)", "8 x M5x25 + WASHERS (TOP/BOTTOM) + NUTS"],
]
table(s, 2.2, 11.7, "SLOT AND HOLE TABLE (COORDINATES IN MODEL X-Y, mm; ORIGIN AT PLATE CENTRE-LINE INTERSECTION)", ["FEATURE", "QTY", "SIZE (mm)", "CENTERS (X, Y) MODEL", "NOTE / FASTENER"], slots, widths=[24, 4, 11, 48, 34], size=0.17, lh=0.37)
# right column data & notes
data = [
    ["ENVELOPE", "390.0 x 210.0 x 10.0 mm", "CORNER FILLETS", "R15 (4x)"],
    ["MATERIAL", "S355JR (Steel, High Str., Low Alloy)", "MASS (INVENTOR)", "6.1108 kg"],
    ["TOP / BOTTOM", "FLAT, Ra 3.2 um", "FLATNESS", "0.5 mm OVER FULL PLATE"],
    ["THICKNESS TOL.", "10.0 +-0.2 mm", "EDGES", "DEBURR ALL SLOTS / HOLES"],
    ["QUANTITY", "1 OFF", "DATUM A", "TOP MOUNTING FACE"],
]
table(s, 28.8, 25.8, "BASE PLATE DATA", ["PARAMETER", "VALUE", "PARAMETER", "VALUE"], data, widths=[17, 30, 17, 25], size=0.16, lh=0.40)
gn(s, 28.8, 22.3, "TECHNICAL REQUIREMENTS:", 0.24)
notes = [
    "1. PLATE 390 x 210 x 10 mm, S355JR; CUT / MACHINE SLOTS AND HOLES; DEBURR; FLATNESS 0.5 mm.",
    "2. DATUM A = TOP MOUNTING FACE (MODEL Z = 0, GLOBAL Y = 10). PUMP CENTERLINE AT GLOBAL Y=70, Z=-17.5;",
    "   MOTOR CENTERLINE COAXIAL WITH PUMP DRIVE SHAFT; GUARD CENTERED AT Z=-17.5.",
    "3. MODEL LOCAL Y = -GLOBAL Z (ASSEMBLY MAPPING Lx=(1,0,0), Ly=(0,0,-1), Lz=(0,1,0)).",
    "   TO CONVERT TABLE Y TO GLOBAL Z: Z_GLOBAL = -Y_MODEL. X IS IDENTICAL.",
    "4. PUMP & MOTOR MOUNTING SLOTS ALLOW AXIAL ALIGNMENT; TIGHTEN M8 HARDWARE AFTER COUPLING ALIGNMENT",
    "   (CONCENTRICITY / ANGULAR MISALIGNMENT PER COUPLING MANUFACTURER, TYP. < 0.1 mm).",
    "5. GUARD MOUNTING HOLES D5.5 THRU (8x) MATCH GUARD FLANGES (GP-120); USE ISO 7089 5 WASHERS BOTH SIDES + ISO 4032 M5 NUTS.",
    "6. ANCHOR SLOTS (4x 32x14) FOR M12 FOUNDATION BOLTS / BASE FRAME (NOT PART OF DELIVERED BOM).",
    "7. GENERAL TOLERANCES ISO 2768-mK; BREAK SHARP EDGES 0.5 x 45; SURFACE FINISH AS-ROLLED / MACHINED TOP.",
    "8. PAINT / COATING: PRIMER + TOP COAT (SUGGESTED); MASS 6.1108 kg; QTY 1 OFF.",
]
yy = 21.7
for t in notes:
    gn(s, 28.8, yy, t, 0.155); yy -= 0.42
files = export_one(d, "GP-110_Base_Plate_A3"); print("  exported", files["pdf"])

# ============================================================
# O-RING (CONTENT CENTER)
# ============================================================
print("=== O-Ring Sheet ===")
pdoc = start_part("O_Ring.ipt")
fd.reset_manifest("O_Ring_ISO3601_B0850G_A3", "O-Ring Content Center")
d, s = make_sheet("O-RING ISO 3601-1 B 0850 G", "ISO 3601-1 - B 0850 G", "Fluid power systems - O-ring - ID 85.0 x CS 2.65 mm - NBR 70 - Content Center", size='A3')
gn(s, 2.2, 28.15, "O-RING  ISO 3601-1  B 0850 G  (CONTENT CENTER)", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: RUBBER / NBR 70 SHORE A (Content Center library AI2027_Inventor ISO)  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VF = fd.add_view(s, pdoc, 10.5, 19.6, 0.9, C.kRightViewOrientation, fd.HLR0, settle=0.9)
VE = fd.add_view(s, pdoc, 23.0, 19.6, 0.9, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
print("  VF", round(VF.Width, 2), round(VF.Height, 2), "VE", round(VE.Width, 2), round(VE.Height, 2))
gn(s, 6.6, 24.7, "RING FACE VIEW (SCALE 0.9 : 1)", 0.24); gn(s, 19.6, 24.7, "EDGE VIEW", 0.24)
try:
    c = fd.circle(VF, 10.5, 19.6, r=45.15 * 0.9 / 10.0)
    fd.dim_dia(s, "ORing_OD_90_3", (10.5 + 1.4, 24.2), c, expect=90.3, override="Ø90.3 (OD)")
except Exception as e:
    print("  dim OR OD skip", str(e)[:100])
try:
    c = fd.circle(VF, 10.5, 19.6, r=42.5 * 0.9 / 10.0)
    fd.dim_dia(s, "ORing_ID_85_0", (10.5 - 2.8, 15.0), c, expect=85.0, override="Ø85.0 (ID)")
except Exception as e:
    print("  dim OR ID skip", str(e)[:100])
data = [
    ["STANDARD", "ISO 3601-1", "SIZE DESIGNATION", "B 0850 G"],
    ["INSIDE DIAMETER (ID)", "85.0 mm", "CROSS-SECTION (CS / W)", "2.65 mm"],
    ["OUTER DIAMETER (OD)", "90.3 mm", "MEAN DIAMETER", "87.65 mm"],
    ["MATERIAL / HARDNESS", "NBR / 70 Shore A", "TEMPERATURE RANGE", "-30 ... +100 degC"],
    ["COLOR / FINISH", "BLACK, SMOOTH, FLASH-FREE", "MASS (INVENTOR)", "0.00141 kg"],
    ["QUANTITY", "2 OFF (1 PER COVER)", "SOURCE", "INVENTOR CONTENT CENTER"],
    ["LIBRARY / FAMILY", "AI2027_Inventor ISO / ISO 3601-1", "MEMBER FILE", "O_Ring.ipt (CC member copy)"],
]
table(s, 27.0, 25.4, "O-RING DATA (CONTENT CENTER MEMBER)", ["PARAMETER", "VALUE", "PARAMETER", "VALUE"], data, widths=[20, 22, 22, 30], size=0.165, lh=0.42)
gn(s, 2.2, 12.7, "APPLICATION / GROOVE DATA:", 0.25)
notes = [
    "1. SEAL FOR PUMP BODY-TO-COVER INTERFACE: ONE STANDARD O-RING PER COVER (GP-102 FRONT, GP-103 REAR), TOTAL 2 OFF.",
    "2. COVER GROOVE (INNER FACE): MEAN DIA 88.0 mm, WIDTH 4.0 mm (D84.0 / D92.0), DEPTH 2.1 mm; GROOVE CENTERED ON GEAR-PAIR ORIGIN.",
    "3. FREE-STATE O-RING: ID 85.0, CS 2.65, OD 90.3, MEAN 87.65; MODELED CENTERED IN 4.0 WIDE GROOVE (RADIAL CLEARANCE 0.5 INNER / 0.85 OUTER).",
    "4. INSTALLATION: LUBRICATE WITH CLEAN PUMP OIL; SEAT WITHOUT TWIST; COMPRESS COVER AGAINST BODY EVENLY (6 x M6 BOLTS IN CROSS PATTERN).",
    "5. STATIC FACE SEAL, INTERNAL PRESSURE 1 MPa (DESIGN), FLUID: MINERAL HYDRAULIC OIL / DIESEL (COMPATIBLE WITH NBR).",
    "6. IN THE CAD SOLID MODEL THE O-RING IS SHOWN AT NOMINAL FREE STATE (GROOVE 2.1 DEEP; O-RING FREE CS 2.65 -> SQUEEZE 0.55 mm (20.8%) IS INTENTIONAL.",
    "7. PART NUMBER / DESCRIPTION / MATERIAL TAKEN FROM CONTENT CENTER MEMBER; GENERAL TOLERANCES ISO 3601-1 / ISO 2768-mK.",
]
yy = 12.1
for t in notes:
    gn(s, 2.2, yy, t, 0.18); yy -= 0.48
files = export_one(d, "ISO3601_B0850G_ORing_A3"); print("  exported", files["pdf"])

# ============================================================
# HARDWARE SCHEDULE
# ============================================================
print("=== Hardware Schedule ===")
close_all(app, skip_save=True)
fd.reset_manifest("GP-HW-001_Hardware_Schedule_A3", "Hardware Schedule")
d, s = make_sheet("HARDWARE SCHEDULE - GP-HW-001", "GP-HW-001", "Hardware Schedule - ISO 4017 / ISO 7089 / ISO 4032 Content Center Fasteners", size='A3')
gn(s, 2.2, 28.15, "HARDWARE SCHEDULE  -  CONTENT CENTER FASTENERS  (GP-HW-001)", 0.42)
gn(s, 2.2, 27.45, "STANDARDS: ISO 4017 (HEXAGON HEAD SCREWS) / ISO 7089 (PLAIN WASHERS) / ISO 4032 (HEXAGON NUTS)  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.225)
hw = [
    ["Bolt_M6x55", "ISO 4017", "M6 x 55", "Stainless 440C", "6", "Cover through-bolts (front+body+rear)", "Req 53.6; L=55; protrusion 1.4"],
    ["Bolt_M8x30", "ISO 4017", "M8 x 30", "Stainless 440C", "4", "Pump feet (6 mm rail) to base plate", "Req 25.7; L=30; protrusion 4.3"],
    ["Bolt_M8x45", "ISO 4017", "M8 x 45", "Stainless 440C", "4", "Motor feet (20 mm rail) to base plate", "Req 39.7; L=45; protrusion 5.3"],
    ["Bolt_M5x25", "ISO 4017", "M5 x 25", "Stainless 440C", "8", "Guard mounting flanges (2 mm) to base", "Req 18.7; L=25; protrusion 6.3"],
    ["Washer_M6", "ISO 7089", "6: ID6.4 OD12 t1.6", "Stainless Steel", "12", "Both sides of 6 cover bolts", "2 per bolt (front + rear)"],
    ["Washer_M8", "ISO 7089", "8: ID8.4 OD16 t1.6", "Stainless Steel", "16", "Top/bottom: 4 pump + 4 motor bolts", "2 per bolt (top + under base)"],
    ["Washer_M5", "ISO 7089", "5: ID5.3 OD10 t1.0", "Stainless Steel", "16", "Top/bottom: 8 guard bolts", "2 per bolt (top + under base)"],
    ["Nut_M6", "ISO 4032", "M6: AF10 h5.2", "Stainless 440C", "6", "Rear side of cover through-bolts", "Thread contact intentional"],
    ["Nut_M8", "ISO 4032", "M8: AF13 h6.5", "Stainless 440C", "8", "Under base: pump (4) + motor (4)", "Thread contact intentional"],
    ["Nut_M5", "ISO 4032", "M5: AF8 h4.7", "Stainless 440C", "8", "Under base: guard (8)", "Thread contact intentional"],
]
grid_table(s, 2.4, 25.3, "PURCHASED STANDARD HARDWARE - BILL OF MATERIALS (INVENTOR CONTENT CENTER, ISO LIBRARY)",
           ["FILE / PART", "STANDARD", "SIZE / DESIGNATION", "MATERIAL (CC)", "QTY", "LOCATION / APPLICATION", "STACK / ENGAGEMENT CHECK (mm)"],
           hw, col_w=[2.7, 1.9, 4.4, 3.6, 0.8, 10.6, 10.2], size=0.16, lh=0.39)
gn(s, 2.2, 19.6, "NOTES / VERIFICATION:", 0.25)
notes = [
    "1. ALL ITEMS ARE GENERATED FROM INVENTOR CONTENT CENTER LIBRARY 'AI2027_Inventor ISO' (FAMILIES ISO 4017, ISO 7089, ISO 4032) AND COPIED TO 02_Parts AS CC MEMBERS.",
    "2. MATERIAL COLUMN = ACTUAL MATERIAL IN THE LOCAL CONTENT CENTER LIBRARY (STAINLESS STEEL / 440C). IF CONTRACT REQUIRES CARBON STEEL 8.8 / HV 140-200, REPLACE MATERIAL IN CC FAMILY AND REGENERATE.",
    "3. THREADS ARE SIMPLIFIED IN THE SOLID MODEL: BOLT-NUT THREAD ENGAGEMENT APPEARS AS SOLID OVERLAP (0.0455 cm3 PER M6 PAIR); THIS IS INTENTIONAL AND EXCLUDED FROM 'UNINTENDED INTERFERENCE'.",
    "4. BOLT LENGTHS VERIFIED AGAINST STACK: M6x55 = 53.6 REQUIRED (1.4 PROTRUSION); M8x30 = 25.7 REQUIRED (4.3); M8x45 = 39.7 REQUIRED (5.3); M5x25 = 18.7 REQUIRED (6.3); ALL >= 1 THREAD PITCH ENGAGEMENT.",
    "5. ASSEMBLY: 6 x M6x55 + 12 x Washer_M6 + 6 x Nut_M6 IN Pump_Assy; 4 x M8x30 + 4 x M8x45 + 16 x Washer_M8 + 8 x Nut_M8 AND 8 x M5x25 + 16 x Washer_M5 + 8 x Nut_M5 IN Main_Assy.",
    "6. WASHERS: ISO 7089 PLAIN WASHERS PLACED ON BOTH SIDES OF EACH JOINT (UNDER HEAD AND UNDER NUT); NUTS ISO 4032 HEXAGON STYLE 1.",
    "7. BOLTED CONNECTION GENERATOR (DESIGN ACCELERATOR) WAS NOT USED FOR FINAL PLACEMENT; FASTENERS WERE PLACED FROM CONTENT CENTER ON THE HOLE COORDINATES / PATTERNS (SEE README LIMITATIONS).",
    "8. ALL HARDWARE OCCURRENCES ARE GROUNDED IN THEIR ASSEMBLIES; HARDWARE IS PURCHASED (BOM STRUCTURE 'PURCHASED' RECOMMENDED); NOT PART OF MANUFACTURING DRAWINGS.",
]
yy = 19.0
for t in notes:
    gn(s, 2.2, yy, t, 0.185); yy -= 0.5
# small summary table
summ = [["TOTAL BOLTS", "22 (6 + 4 + 4 + 8)"], ["TOTAL WASHERS", "44 (12 + 16 + 16)"], ["TOTAL NUTS", "22 (6 + 8 + 8)"], ["TOTAL STANDARD HARDWARE PIECES", "88"]]
table(s, 2.2, 12.6, "HARDWARE COUNT SUMMARY", ["ITEM", "TOTAL QTY"], summ, widths=[36, 24], size=0.2, lh=0.42)
files = export_one(d, "GP-HW-001_Hardware_Schedule_A3"); print("  exported", files["pdf"])
print("BATCH 4 DONE")
