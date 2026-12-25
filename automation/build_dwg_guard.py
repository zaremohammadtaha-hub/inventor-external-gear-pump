import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)
close_all(app, skip_save=True)
print("=== Guard Drawing ===")
fd.reset_manifest("GP-120_Guard_FlatPattern_A3", "Coupling Guard")
gdoc = cast(app.Documents.Open(os.path.join(PARTS, "Guard_SheetMetal.ipt"), True), "PartDocument")
fdoc = cast(app.Documents.Open(os.path.join(PARTS, "Guard_FlatBlank.ipt"), True), "PartDocument")
d, s = make_sheet("COUPLING GUARD - FLAT PATTERN", "GP-120", "Coupling Guard - Sheet Metal U 150x100x80, t=2, R=2, custom style GP_Guard_2mm_R2", size='A3')
gn(s, 2.2, 28.15, "COUPLING GUARD - SHEET METAL & FLAT PATTERN  (GP-120)", 0.40)
gn(s, 2.2, 27.45, "SHEET METAL STYLE: GP_Guard_2mm_R2 (LOCAL CUSTOM)  |  t = 2.0 mm, R = 2.0 mm, K = 0.44  |  ISO 128 / ISO 5457 / ISO 7200 / ISO 2768-mK  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.22)
VT = fd.add_view(s, gdoc, 9.4, 20.6, 0.72, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VU = fd.add_view(s, gdoc, 23.2, 20.6, 0.72, C.kRightViewOrientation, fd.HLR0, settle=0.8)
VF = fd.add_view(s, fdoc, 16.0, 10.6, 0.55, C.kDefaultViewOrientation, fd.HLR0, settle=0.9)
print("  VT", round(VT.Width, 2), round(VT.Height, 2), "VU", round(VU.Width, 2), round(VU.Height, 2), "FLAT", round(VF.Width, 2), round(VF.Height, 2))
gn(s, 5.5, 25.1, "FORMED TOP VIEW (X-Y): 150 x 100 (INCL. MOUNTING FLANGES)", 0.23)
gn(s, 19.5, 25.1, "FORMED U-PROFILE (Z-Y): 100 x 80", 0.23)
gn(s, 9.4, 15.5, "FLAT PATTERN - TRUE SHEET METAL FLAT BODY (GP-121) - 250.09 x 150.00 mm - SCALE 0.55", 0.23)
# dims on flat pattern (overall length and width)
try:
    pL = fd.mp(VF, -165.57, -75.0, 0.0); pR = fd.mp(VF, 84.52, -75.0, 0.0)
    pB = fd.mp(VF, -40.0, -150.0, 0.0); pT = fd.mp(VF, -40.0, 0.0, 0.0)
    # outer boundary lines near these coords
    vl = fd.vline(VF, pL[0], y=pL[1], tol=0.12); vr = fd.vline(VF, pR[0], y=pR[1], tol=0.12)
    fd.dim_lin(s, "Flat_Length_250_1", ((pL[0] + pR[0]) / 2, pT[1] + 0.8), fd.gi(s, vl), fd.gi(s, vr), C.kHorizontalDimensionType, expect=250.1)
except Exception as e:
    print("  flat length dim skip", str(e)[:110])
try:
    pB = fd.mp(VF, -40.0, -150.0, 0.0); pT = fd.mp(VF, -40.0, 0.0, 0.0)
    # bottom boundary line at y=pB[1], top at y=pT[1], probe near middle x offset where no slot
    hb = fd.hline(VF, pB[1], x=pB[0] + 2.0, tol=0.12); ht = fd.hline(VF, pT[1], x=pT[0] + 2.0, tol=0.12)
    fd.dim_lin(s, "Flat_Width_150", (pR[0] + 0.6, (pB[1] + pT[1]) / 2), fd.gi(s, hb), fd.gi(s, ht), C.kVerticalDimensionType, expect=150.0)
except Exception as e:
    print("  flat width dim skip", str(e)[:110])
# BEND TABLE (text table)
bend_rows = [
    ["B1", "SIDE_WALL_FRONT", "UP", "90", "2.0", "0.44", "4.524", "3.476", "1"],
    ["B2", "SIDE_WALL_REAR", "UP", "90", "2.0", "0.44", "4.524", "3.476", "2"],
    ["B3", "MOUNT_FLANGE_FRONT", "DOWN", "90", "2.0", "0.44", "4.524", "3.476", "3"],
    ["B4", "MOUNT_FLANGE_REAR", "DOWN", "90", "2.0", "0.44", "4.524", "3.476", "4"],
]
table(s, 29.2, 25.4, "BEND TABLE (K-FACTOR UNFOLD, t=2, R=2)", ["ID", "BEND LINE", "DIR", "ANG", "R", "K", "BA", "BD", "ORD"], bend_rows, widths=[3, 20, 5, 4, 4, 5, 6, 6, 4], size=0.165, lh=0.36)
notes = [
    "SHEET METAL STYLE GP_Guard_2mm_R2 (CUSTOM LOCAL):",
    "  THICKNESS 2.0 mm; BEND RADIUS 2.0 mm; BEND RELIEF ROUND, WIDTH 2.0, DEPTH 2.0;",
    "  CORNER/BEND RELIEF SIZE 3.0; GAP 0.5; UNFOLD METHOD K-FACTOR K = 0.44.",
    "BEND ALLOWANCE: BA = PI*(ANGLE/180)*(R + K*t) = 4.524 mm (90 deg, R2, t2).",
    "BEND DEDUCTION: BD = 2*(R+t)*TAN(45 deg) - BA = 3.476 mm.",
    "FLAT PATTERN: TRUE INVENTOR FLAT PATTERN BODY (GP-121 DISPLAY PART),",
    "  BLANK 250.09 x 150.00 mm, THICKNESS 2.0 mm; 1:1 DXF/STEP AVAILABLE IN 08_EXCHANGE.",
    "VENTILATION SLOTS - RECTANGULAR PATTERN:",
    "  TOP WEB: 4 x 2 SLOTS 24 x 4 mm, PITCH 32 mm (X) x 28 mm (Y);",
    "  SIDE WALLS: 4 x 2 SLOTS 24 x 4 mm, PITCH 32 mm (X) x 30 mm (Z), THRU BOTH WALLS.",
    "MOUNTING FLANGES: 2 x 10 mm WIDE OUTWARD FLANGES (OVERALL WIDTH 100 mm);",
    "  8 x D6.5 HOLES: X = -63, -27, +27, +63 mm; Y = +-45 mm (4 PER FLANGE).",
    "  FASTENERS: 8 x ISO 4017 M5x25 + ISO 7089 5 WASHERS (TOP/BOTTOM) + ISO 4032 M5 NUTS.",
    "MATERIAL: 2.0 mm MILD STEEL (DC01 / S235JR EQUIV.); DEBURR ALL EDGES;",
    "  REMOVE BURRS AND SHARP EDGES; GENERAL TOLERANCES ISO 2768-mK;",
    "  CORNER RELIEF APPLIED AT FLANGE/BEND ENDS; NO CRACKS AT BEND LINES.",
]
yy = 17.9
for t in notes:
    gn(s, 28.8, yy, t, 0.165 if not t.startswith('SHEET') else 0.18); yy -= 0.47
files = export_one(d, "GP-120_Guard_FlatPattern_A3")
print("  exported", files)
print("GUARD DRAWING DONE")
