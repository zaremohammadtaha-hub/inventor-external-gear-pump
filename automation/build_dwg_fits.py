import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)
close_all(app, skip_save=True)
print("=== Bushing & Cover Fits Drawing ===")
fd.reset_manifest("GP-106_Bushing_Cover_Fits_A3", "Bushing & Cover Fits")
b = cast(app.Documents.Open(os.path.join(PARTS, "Bushing_Bronze.ipt"), True), "PartDocument")
c = cast(app.Documents.Open(os.path.join(PARTS, "Cover_Front.ipt"), True), "PartDocument")
d, s = make_sheet("BUSHING & COVER FITS - GP-106 / GP-102", "GP-106", "Bushing Bronze CuSn8 and Front Cover Fits - H7/g6, H7/p6, Ra 1.6, parallelism 0.02 A", size='A3')
gn(s, 2.2, 28.15, "BUSHING BRONZE (GP-106) & COVER_FRONT (GP-102) - FITS AND TOLERANCES", 0.38)
gn(s, 2.2, 27.45, "MATERIALS: CuSn8 BRONZE (BUSHING) / EN-GJL-250 GRAY CAST IRON (COVER)  |  ISO 286-2 / ISO 1101 / ISO 1302  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.22)
VB = fd.add_view(s, b, 8.8, 20.6, 2.5, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VC = fd.add_view(s, c, 27.5, 19.6, 0.62, C.kDefaultViewOrientation, fd.HLR, settle=0.8)
print("  VB", round(VB.Width, 2), round(VB.Height, 2), "VC", round(VC.Width, 2), round(VC.Height, 2))
gn(s, 4.8, 25.4, "BUSHING BRONZE - END VIEW (SCALE 2.5 : 1)", 0.24)
gn(s, 21.5, 24.7, "COVER_FRONT - SEAL FACE VIEW, HIDDEN LINES (SCALE 0.62 : 1)", 0.24)
# dims on bushing end view
p = fd.mp(VB, 0.0, 0.0, 0.0)
try:
    c_out = fd.circle(VB, p[0], p[1], r=9.0 * 2.5 / 10.0)
    fd.dim_dia(s, "Bushing_OD18p6", (p[0] + 2.2, p[1] + 1.8), c_out, expect=18.0, override="Ø18 p6")
except Exception as e:
    print("  bushing OD dim skip", str(e)[:100])
try:
    c_in = fd.circle(VB, p[0], p[1], r=7.0 * 2.5 / 10.0)
    fd.dim_dia(s, "Bushing_ID14H7", (p[0] - 2.0, p[1] - 1.8), c_in, expect=14.0, override="Ø14 H7")
except Exception as e:
    print("  bushing ID dim skip", str(e)[:100])
# notes left lower
gn(s, 2.2, 15.6, "BUSHING GP-106 (4 OFF: 2 PER COVER):", 0.25)
bnotes = [
    "MATERIAL: CuSn8 BRONZE (CAST BRONZE ALLOY, SELF-LUBRICATING PLAIN SLEEVE).",
    "DIMENSIONS: OD 18 p6 (+0.029 / +0.018) mm; ID 14 H7 (+0.018 / 0) mm; LENGTH 10.0 mm.",
    "CHAMFERS: 0.5 x 45 deg BOTH ENDS INSIDE AND OUTSIDE; SURFACE FINISH Ra 1.6 um ON ID AND OD.",
    "GEOMETRY: COAXIALITY OF ID TO OD WITHIN 0.01 mm (DRAWING MODEL SIMPLIFIED TO NOMINAL).",
    "PRESS FIT INTO COVER BORE D18 H7: D18 H7/p6 (INTERFERENCE 0.000 ... 0.029 mm AT NOMINAL LIMITS).",
    "RUNNING FIT WITH SHAFT D14 g6 (-0.006 / -0.017): D14 H7/g6 (CLEARANCE 0.006 ... 0.035 mm).",
    "LUBRICATION: INTERNAL GROOVE/FLATS OMITTED IN SIMPLIFIED MODEL; ASSEMBLY WITH CLEAN OIL FILM.",
]
yy = 15.0
for t in bnotes:
    gn(s, 2.2, yy, t, 0.18); yy -= 0.48
gn(s, 2.2, 10.2, "COVER GP-102 / GP-103 (FRONT COVER SHOWN):", 0.25)
cnotes = [
    "BEARING BORES: 2 x D18 H7 (+0.018 / 0) THROUGH, AT X = -17.5 (DRIVE) AND X = +17.5 (DRIVEN), CENTER DISTANCE 35.0 +- 0.02 mm.",
    "PARALLELISM / ORIENTATION: BOTH BEARING BORE AXES PARALLEL TO EACH OTHER WITHIN 0.02 mm RELATIVE TO DATUM A.",
    "DATUM A = COVER INNER SEAL FACE (MATING BODY FACE) / EQUIVALENT MOUNTING PLANE IN BODY DRAWING GP-101.",
    "SURFACE FINISH: Ra 1.6 um ON BOTH D18 H7 BEARING BORES AND INNER SEAL FACE; Ra 3.2 um ELSEWHERE.",
    "O-RING GROOVE (INNER FACE): MEAN DIA 88.0 mm, WIDTH 4.0 (D84.0 / D92.0), DEPTH 2.1 mm; O-RING ISO 3601-1 B 0850 G (85 x 2.65).",
    "SHAFT SEAL BOSS (FRONT COVER): D30 x 7 WITH D24 x 7 SEAT FOR SEAL 14x24x7 (GP-107); COVER PLATE THICKNESS 10.0 mm.",
    "FASTENERS: 6 x D6.6 THRU COVER CLEARANCE HOLES + 2 x D5 H7 DOWEL HOLES; COVER BOLTS M6 x 55 WITH WASHERS / NUTS.",
    "GENERAL TOLERANCES ISO 2768-mK; BREAK SHARP EDGES 0.5 x 45; CORNER FILLETS R12; UNSPECIFIED RADIUS R1.",
]
yy = 9.6
for t in cnotes:
    gn(s, 2.2, yy, t, 0.175); yy -= 0.46
files = export_one(d, "GP-106_Bushing_Cover_Fits_A3")
print("  exported", files)
print("FITS DRAWING DONE")
