import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)
DD = load_design(); D = DD["derived"]; IN = DD["inputs"]


def start_part(part_file):
    close_all(app, skip_save=True)
    return cast(app.Documents.Open(os.path.join(PARTS, part_file), True), "PartDocument")


def dim_circle(s, v, cx, cy, radius_mm, scale, tag, expect, override=None, pos_off=(1.6, 1.0)):
    try:
        c = fd.circle(v, cx, cy, r=radius_mm * scale / 10.0)
        return fd.dim_dia(s, tag, (cx + pos_off[0], cy + pos_off[1]), c, expect=expect, override=override)
    except Exception as e:
        print("  dim skip", tag, str(e)[:100]); return None


def dim_len_vertical(s, v, z0, z1, sheet_x, y_pos_x, scale, tag, expect):
    try:
        p0 = fd.mp(v, 0.0, 0.0, z0); p1 = fd.mp(v, 0.0, 0.0, z1)
        h0 = fd.hline(v, p0[1], x=sheet_x, tol=0.12); h1 = fd.hline(v, p1[1], x=sheet_x, tol=0.12)
        return fd.dim_lin(s, tag, (y_pos_x, (p0[1] + p1[1]) / 2.0), fd.gi(s, h0), fd.gi(s, h1), C.kVerticalDimensionType, expect=expect)
    except Exception as e:
        print("  dim skip", tag, str(e)[:110]); return None


# ============================================================
# GP-106 BUSHING BRONZE
# ============================================================
print("=== GP-106 Bushing ===")
pdoc = start_part("Bushing_Bronze.ipt")
fd.reset_manifest("GP-106_Bushing_Bronze_A3", "Bushing Bronze")
d, s = make_sheet("BUSHING BRONZE - GP-106", "GP-106", "Bushing Bronze CuSn8 - OD18 p6 / ID14 H7 x 10", size='A3')
gn(s, 2.2, 28.15, "BUSHING BRONZE  (GP-106)  -  4 OFF", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: CuSn8 CAST BRONZE  |  ISO 286-2 / ISO 1302  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VE = fd.add_view(s, pdoc, 9.2, 20.4, 3.0, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VS = fd.add_view(s, pdoc, 22.0, 20.4, 2.0, C.kTopViewOrientation, fd.HLR, settle=0.8)
print("  VE", round(VE.Width, 2), round(VE.Height, 2), "VS", round(VS.Width, 2), round(VS.Height, 2))
gn(s, 5.6, 25.4, "END VIEW (SCALE 3 : 1)", 0.24); gn(s, 18.2, 25.4, "SIDE VIEW (SCALE 2 : 1)", 0.24)
pc = fd.mp(VE, 0.0, 0.0, 0.0)
dim_circle(s, VE, pc[0], pc[1], 9.0, 3.0, "Bushing_OD18p6", 18.0, override="Ø18 p6", pos_off=(2.9, 2.0))
dim_circle(s, VE, pc[0], pc[1], 7.0, 3.0, "Bushing_ID14H7", 14.0, override="Ø14 H7", pos_off=(-2.6, -2.0))
ps = fd.mp(VS, 0.0, 0.0, 0.0)
dim_len_vertical(s, VS, 0.0, 10.0, ps[0], ps[0] - 2.8, 2.0, "Bushing_Length_10", 10.0)
gn(s, 2.2, 14.0, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. MATERIAL: CuSn8 CAST BRONZE (SELF-LUBRICATING PLAIN SLEEVE); DENSITY 8.8 g/cm3; MASS 0.0087 kg EACH.",
    "2. DIMENSIONS: OD 18 p6 (+0.029 / +0.018) mm; ID 14 H7 (+0.018 / 0) mm; LENGTH 10.0 +-0.1 mm.",
    "3. CHAMFERS: 0.5 x 45 deg BOTH ENDS INSIDE AND OUTSIDE; BREAK SHARP EDGES; BURR-FREE.",
    "4. SURFACE FINISH: Ra 1.6 um ON BORE D14 H7 AND OD D18 p6 (ISO 1302 / ISO 21920-1); Ra 3.2 um ON END FACES.",
    "5. GEOMETRY: COAXIALITY OF ID TO OD WITHIN 0.01 mm; PERPENDICULARITY OF END FACES TO BORE 0.02 mm.",
    "6. FIT: PRESS FIT OD18 p6 INTO COVER BORE D18 H7 (H7/p6); RUNNING FIT ID14 H7 ON SHAFT D14 g6 (H7/g6).",
    "7. CLEARANCE IN RUNNING FIT: 0.006 ... 0.035 mm; INTERFERENCE IN PRESS FIT: 0.000 ... 0.029 mm.",
    "8. LUBRICATION GROOVES/FLATS ARE OMITTED IN THIS SIMPLIFIED MODEL; INSTALL WITH CLEAN OIL FILM.",
    "9. GENERAL TOLERANCES ISO 2768-mK; DATUM SYSTEM ISO 5459:2024; INDEPENDENCY PRINCIPLE ISO 8015:2011.",
]
yy = 13.4
for t in lines:
    gn(s, 2.2, yy, t, 0.19); yy -= 0.5
ft = [["ID", "FIT / TOLERANCE", "SHAFT (mm)", "HOLE (mm)", "CLEARANCE / INTERFERENCE"],
      ["RUNNING", "Ø14 H7/g6", "g6: -0.017 ... -0.006", "H7: 0.000 ... +0.018", "0.006 ... 0.035 mm"],
      ["PRESS", "Ø18 H7/p6", "p6: +0.018 ... +0.029", "H7: 0.000 ... +0.018", "INT. 0.000 ... 0.029 mm"]]
table(s, 21.8, 14.6, "FIT TABLE (ISO 286-2)", ["ID", "FIT / TOL.", "SHAFT / BUSHING OD", "HOLE / BORE", "CLEARANCE / INT."], ft[1:], widths=[8, 12, 22, 20, 22], size=0.175, lh=0.36)
gn(s, 21.8, 10.6, "BUSHING BORE: Ø14 H7 (+0.018 / 0)   |   BUSHING OD: Ø18 p6 (+0.029 / +0.018)", 0.2)
gn(s, 21.8, 10.0, "COVER BORE: Ø18 H7 (+0.018 / 0)   |   SHAFT JOURNAL: Ø14 g6 (-0.006 / -0.017)", 0.2)
files = export_one(d, "GP-106_Bushing_Bronze_A3"); print("  exported", files["pdf"])

# ============================================================
# GP-107 SHAFT SEAL
# ============================================================
print("=== GP-107 Shaft Seal ===")
pdoc = start_part("Shaft_Seal.ipt")
fd.reset_manifest("GP-107_Shaft_Seal_A3", "Shaft Seal")
d, s = make_sheet("ROTARY SHAFT SEAL - GP-107", "GP-107", "Rotary Shaft Seal 14x24x7 - NBR 70 - simplified model", size='A3')
gn(s, 2.2, 28.15, "ROTARY SHAFT SEAL  (GP-107)", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: NBR 70 SHORE A (SIMPLIFIED / PURCHASED PART)  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VE = fd.add_view(s, pdoc, 9.2, 20.4, 3.0, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VS = fd.add_view(s, pdoc, 22.5, 20.4, 2.0, C.kTopViewOrientation, fd.HLR, settle=0.8)
gn(s, 5.2, 26.0, "END VIEW (SCALE 3 : 1)", 0.24); gn(s, 18.5, 25.4, "SIDE VIEW (SCALE 2 : 1)", 0.24)
pc = fd.mp(VE, 0.0, 0.0, 0.0)
dim_circle(s, VE, pc[0], pc[1], 12.0, 3.0, "Seal_OD24", 24.0, override="Ø24 h11", pos_off=(3.8, 2.4))
dim_circle(s, VE, pc[0], pc[1], 7.0, 3.0, "Seal_ID14", 14.0, override="Ø14 H8", pos_off=(-2.6, -2.4))
ps = fd.mp(VS, 0.0, 0.0, 0.0)
dim_len_vertical(s, VS, 0.0, 7.0, ps[0], ps[0] - 2.8, 2.0, "Seal_Width_7", 7.0)
gn(s, 2.2, 14.0, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. TYPE / SIZE: ROTARY LIP SEAL 14 x 24 x 7 mm (SHAFT Ø14, BORE Ø24, WIDTH 7).",
    "2. MATERIAL: NBR 70 SHORE A ELASTOMER (TEMPERATURE -30 ... +100 degC); SPRING/GARTER OMITTED IN SIMPLIFIED MODEL.",
    "3. INSTALLATION: PRESS FIT OD Ø24 INTO FRONT COVER SEAL BOSS BORE Ø24 x 7 (GP-102); LIP FACES BEARING / OIL SIDE.",
    "4. SHAFT: RUNS ON DRIVE SHAFT EXTENSION Ø14 g6 (GP-104); APPLY CLEAN OIL TO LIP BEFORE ASSEMBLY.",
    "5. MODEL: SIMPLIFIED RING D24 / D14 x 7 (GP-107); MASS 0.0019 kg; QUANTITY 1 OFF.",
    "6. GENERAL TOLERANCES ISO 2768-mK; NO SHARP EDGES / FLASH; CLEAN AND DRY PACKAGING.",
]
yy = 13.4
for t in lines:
    gn(s, 2.2, yy, t, 0.2); yy -= 0.52
table(s, 22.0, 14.6, "SEAL DATA TABLE", ["PARAMETER", "VALUE"], [["SIZE (dxDxW)", "14 x 24 x 7 mm"], ["SHAFT TOLERANCE", "Ø14 g6 (-0.006 / -0.017)"], ["BORE TOLERANCE", "Ø24 H8 (+0.033 / 0)"], ["MATERIAL / HARDNESS", "NBR / 70 Shore A"], ["MASS (INVENTOR)", "0.00193 kg"], ["QUANTITY", "1"]], widths=[22, 28], size=0.19, lh=0.4)
files = export_one(d, "GP-107_Shaft_Seal_A3"); print("  exported", files["pdf"])

# ============================================================
# GP-108 DOWEL PIN 5x44
# ============================================================
print("=== GP-108 Dowel Pin ===")
pdoc = start_part("Dowel_Pin_5x44.ipt")
fd.reset_manifest("GP-108_Dowel_Pin_5x44_A3", "Dowel Pin")
d, s = make_sheet("DOWEL PIN D5 x 44 - GP-108", "GP-108", "Dowel Pin D5 H7 x 44 - hardened steel - 2 off", size='A3')
gn(s, 2.2, 28.15, "DOWEL PIN  Ø5 x 44  (GP-108)  -  2 OFF", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: HARDENED ALLOY STEEL (100Cr6 EQUIV.)  |  ISO 8734 / ISO 286  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VE = fd.add_view(s, pdoc, 9.0, 20.5, 4.0, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VS = fd.add_view(s, pdoc, 22.0, 19.8, 1.5, C.kTopViewOrientation, fd.HLR0, settle=0.8)
gn(s, 6.2, 23.8, "END VIEW (SCALE 4 : 1)", 0.24); gn(s, 18.6, 26.6, "SIDE VIEW (SCALE 1.5 : 1)", 0.24)
pc = fd.mp(VE, 0.0, 0.0, 0.0)
dim_circle(s, VE, pc[0], pc[1], 2.5, 4.0, "Pin_Dia5", 5.0, override="Ø5 m6 / H7 bore", pos_off=(1.5, 1.4))
ps = fd.mp(VS, 0.0, 0.0, 0.0)
dim_len_vertical(s, VS, 0.0, 44.0, ps[0], ps[0] - 2.4, 1.5, "Pin_Length_44", 44.0)
gn(s, 2.2, 14.0, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. DOWEL PIN Ø5 x 44 mm, HARDENED AND GROUND ALLOY STEEL (100Cr6 / AISI 52100 EQUIV.), 60-62 HRC.",
    "2. TOLERANCES: DIAMETER Ø5 m6 (+0.012 / +0.004) OR H7 FIT AS SPECIFIED; LENGTH 44.0 +-0.2 mm; CHAMFERS 0.5 x 45 deg BOTH ENDS.",
    "3. FIT: PRESS / TRANSITION FIT IN BODY AND COVER DOWEL HOLES Ø5 H7 (+0.012 / 0); TWO DOWEL PINS PER PUMP (GP-101 / GP-102 / GP-103).",
    "4. FUNCTION: ALIGN FRONT AND REAR COVERS TO PUMP BODY (CENTRE POSITIONS: (-56,-46) AND (+56,+46) mm).",
    "5. SURFACE FINISH Ra 0.8 um ON CYLINDRICAL SURFACE; NO BURRS; GENERAL TOLERANCES ISO 2768-mK.",
    "6. MASS 0.00665 kg EACH; QUANTITY 2 OFF.",
]
yy = 13.4
for t in lines:
    gn(s, 2.2, yy, t, 0.2); yy -= 0.52
files = export_one(d, "GP-108_Dowel_Pin_5x44_A3"); print("  exported", files["pdf"])

# ============================================================
# GP-109 KEY 5x5x25
# ============================================================
print("=== GP-109 Key ===")
pdoc = start_part("Key_5x5x25.ipt")
fd.reset_manifest("GP-109_Key_5x5x25_A3", "Parallel Key")
d, s = make_sheet("PARALLEL KEY 5x5x25 - GP-109", "GP-109", "Parallel Key 5x5x25 DIN 6885-A - C45 steel - 2 off", size='A3')
gn(s, 2.2, 28.15, "PARALLEL KEY  5 x 5 x 25  (GP-109)  -  2 OFF", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: C45 CARBON STEEL (Steel, Carbon)  |  DIN 6885-A / ISO 2491  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VE = fd.add_view(s, pdoc, 9.5, 19.8, 5.0, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VS = fd.add_view(s, pdoc, 21.5, 19.6, 2.2, C.kTopViewOrientation, fd.HLR0, settle=0.8)
gn(s, 6.2, 23.5, "END VIEW (SCALE 5 : 1)", 0.24); gn(s, 17.4, 26.5, "SIDE VIEW (SCALE 2.2 : 1)", 0.24)
# end view width 5
try:
    pL = fd.mp(VE, -2.5, 0.0, 0.0); pR = fd.mp(VE, 2.5, 0.0, 0.0)
    vl = fd.vline(VE, pL[0], y=pL[1], tol=0.12); vr = fd.vline(VE, pR[0], y=pR[1], tol=0.12)
    fd.dim_lin(s, "Key_Width_b5", ((pL[0] + pR[0]) / 2, pR[1] + 1.0), fd.gi(s, vl), fd.gi(s, vr), C.kHorizontalDimensionType, expect=5.0, override="5 h9")
except Exception as e:
    print("  dim key width skip", str(e)[:100])
try:
    pB = fd.mp(VE, 0.0, -2.5, 0.0); pT = fd.mp(VE, 0.0, 2.5, 0.0)
    hb = fd.hline(VE, pB[1], x=pB[0], tol=0.12); ht = fd.hline(VE, pT[1], x=pT[0], tol=0.12)
    fd.dim_lin(s, "Key_Height_h5", (pB[0] - 1.2, (pB[1] + pT[1]) / 2), fd.gi(s, hb), fd.gi(s, ht), C.kVerticalDimensionType, expect=5.0, override="5 h11")
except Exception as e:
    print("  dim key height skip", str(e)[:100])
try:
    p0 = fd.mp(VS, 0.0, 0.0, 0.0); p1 = fd.mp(VS, 0.0, 0.0, 25.0)
    h0 = fd.hline(VS, p0[1], x=p0[0], tol=0.12); h1 = fd.hline(VS, p1[1], x=p1[0], tol=0.12)
    fd.dim_lin(s, "Key_Length_25", (p0[0] + 1.6, (p0[1] + p1[1]) / 2), fd.gi(s, h0), fd.gi(s, h1), C.kVerticalDimensionType, expect=25.0, override="25 h14")
except Exception as e:
    print("  dim key length skip", str(e)[:100])
gn(s, 2.2, 14.0, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. PARALLEL KEY FORM A (ROUNDED/SQUARE ENDS AS MODELED): 5 x 5 x 25 mm PER DIN 6885-A / ISO 2491; MATERIAL C45 CARBON STEEL (Steel, Carbon).",
    "2. TOLERANCES: WIDTH b = 5 h9 (0 / -0.030); HEIGHT h = 5 h11 (0 / -0.075); LENGTH L = 25 h14 (0 / -0.52); CHAMFER 0.3 x 45 deg ALL EDGES.",
    "3. APPLICATION: ONE KEY ON DRIVE SHAFT EXTENSION (GP-104 / COUPLING HALF GP-111) AND ONE ON MOTOR SHAFT (GP-114 / COUPLING HALF GP-111).",
    "4. MATING KEYWAYS: SHAFT KEYSEAT 5 N9, t1 = 3.0 (+0.1 / 0); HUB KEYWAY 5 JS9, t2 = 2.3 (+0.1 / 0).",
    "5. SURFACE FINISH: Ra 1.6 um ON SIDES AND TOP; Ra 3.2 um ON BOTTOM; NO BURRS; GENERAL TOLERANCES ISO 2768-mK.",
    "6. MASS 0.00487 kg EACH; QUANTITY 2 OFF.",
]
yy = 13.4
for t in lines:
    gn(s, 2.2, yy, t, 0.2); yy -= 0.52
files = export_one(d, "GP-109_Key_5x5x25_A3"); print("  exported", files["pdf"])
print("BATCH 1 DONE")
