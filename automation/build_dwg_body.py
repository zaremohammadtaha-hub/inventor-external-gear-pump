import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)
close_all(app, skip_save=True)
DD = load_design(); D = DD["derived"]; IN = DD["inputs"]
print("=== Pump Body Drawing ===")
fd.reset_manifest("GP-101_Pump_Body_A3", "Pump Body")
body = cast(app.Documents.Open(os.path.join(PARTS, "Pump_Body.ipt"), True), "PartDocument")
frontcov = cast(app.Documents.Open(os.path.join(PARTS, "Cover_Front.ipt"), True), "PartDocument")
d, s = make_sheet("PUMP BODY - GP-101", "GP-101", "Pump Body - Gray Cast Iron EN-GJL-250", size='A3')
gn(s, 2.2, 28.15, "PUMP BODY  (GP-101)", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: EN-GJL-250 GRAY CAST IRON  |  ISO GPS  |  FIRST ANGLE PROJECTION  |  UNITS: mm  |  SCALE 1:1.18 / SEE VIEW LABELS", 0.24)
V = fd.add_view(s, body, 9.8, 19.2, 0.85, C.kDefaultViewOrientation, fd.HLR0, settle=0.9)
print("  MAIN W/H", round(V.Width, 2), round(V.Height, 2))
gn(s, 4.0, 25.7, "MAIN VIEW (FRONT FACE, LOOKING -Z)", 0.25)
# dimensions on main view: width 124, height 108, bolt hole dia, dowel dia
cxs = 9.8; cys = 19.2; sc = 0.85
try:
    pL = fd.mp(V, -62.0, 0.0, 0.0); pR = fd.mp(V, 62.0, 0.0, 0.0)
    vl1 = fd.vline(V, pL[0], y=pL[1], tol=0.08); vl2 = fd.vline(V, pR[0], y=pR[1], tol=0.08)
    fd.dim_lin(s, "Body_W124", ((pL[0] + pR[0]) / 2, pL[1] + 1.9), fd.gi(s, vl1), fd.gi(s, vl2), C.kHorizontalDimensionType, expect=124.0)
except Exception as e:
    print("  dim W124 skip", str(e)[:100])
try:
    pB = fd.mp(V, 0.0, -54.0, 0.0); pT = fd.mp(V, 0.0, 54.0, 0.0)
    hl1 = fd.hline(V, pB[1], x=pB[0], tol=0.08); hl2 = fd.hline(V, pT[1], x=pT[0], tol=0.08)
    fd.dim_lin(s, "Body_H108", (pB[0] - 6.8, (pB[1] + pT[1]) / 2), fd.gi(s, hl1), fd.gi(s, hl2), C.kVerticalDimensionType, expect=108.0)
except Exception as e:
    print("  dim H108 skip", str(e)[:100])
try:
    pc = fd.mp(V, 52.0, 32.0, 0.0)
    c = fd.circle(V, pc[0], pc[1], r=3.3 * sc / 10.0)
    fd.dim_dia(s, "Bolt_Hole_D6_6", (pc[0] + 1.9, pc[1] - 0.4), c, expect=6.6)
except Exception as e:
    print("  dim bolt skip", str(e)[:100])
try:
    pc = list(fd.mp(V, 56.0, 46.0, 0.0))
    c = fd.circle(V, pc[0], pc[1], r=2.5 * sc / 10.0)
    fd.dim_dia(s, "Dowel_Hole_D5", (pc[0] + 0.9, pc[1] + 1.2), c, expect=5.0, override="Ø5 H7")
except Exception as e:
    print("  dim dowel skip", str(e)[:100])
# native SECTION A-A: sketch must be in Edit mode with view-local coords (vertical line through view centre)
try:
    SEC = add_section_edit(s, V, (23.0, 19.2), ((0.0, -4.4), (0.0, 4.4)), 0.85, style=fd.HLR, name="A-A")
    print("  SECTION W/H", round(SEC.Width, 2), round(SEC.Height, 2), "pos", round(SEC.Position.X, 2), round(SEC.Position.Y, 2))
    gn(s, 20.3, 25.0, "SECTION A-A  (0.85 : 1)", 0.25)
    # thickness dim on section view using model->sheet mapping
    try:
        vsegs = []
        for c in fd.lines(SEC):
            sp, ep = c.StartPoint, c.EndPoint
            if abs(sp.X - ep.X) < 0.05 and abs(sp.Y - ep.Y) > 2.5:
                vsegs.append((sp.X, c))
        vsegs.sort(key=lambda t: t[0])
        print("  sec long vertical lines x:", [round(v[0], 3) for v in vsegs])
        ca, cb = vsegs[0][1], vsegs[-1][1]
        xa, xb = vsegs[0][0], vsegs[-1][0]
        fd.dim_lin(s, "Body_Thickness_25_2", ((xa + xb) / 2, 25.7), fd.gi(s, ca), fd.gi(s, cb), C.kHorizontalDimensionType, expect=25.2)
    except Exception as e:
        print("  dim thickness skip", str(e)[:110])
except Exception as e:
    print("  SECTION ERR", repr(e)[:180]); SEC = None
# DETAIL B: Cover_Front inner seal face with O-ring groove (hidden lines)
try:
    DB = fd.add_view(s, frontcov, 34.5, 20.7, 0.6, C.kDefaultViewOrientation, fd.HLR, settle=0.8)
    print("  DETAIL B W/H", round(DB.Width, 2), round(DB.Height, 2))
    gn(s, 29.4, 24.9, "DETAIL B - O-RING GROOVE (COVER_FRONT SEAL FACE)", 0.22)
except Exception as e:
    print("  DETAIL B ERR", repr(e)[:150])
# ------------------- HOLE TABLE (manual) -------------------
holes = [
    ["A", "6", "D6.6 THRU", "25.2", "(+-52, 0, +-32)", "M6 COVER BOLT CLEARANCE"],
    ["B", "2", "D5 H7 THRU", "25.2", "(-56,-46),(+56,+46)", "DOWEL PIN HOLES"],
    ["C", "4", "D9 THRU", "6.0", "(+-72, z=Zmid+-12)", "MOUNTING FOOT HOLES"],
    ["D", "2", "G1/4 ISO228-1", "TAP DRILL D11.8 x 46 TO CAVITY", "(0, +54 / -54, Zmid)", "INLET / OUTLET PORTS"],
]
table(s, 2.2, 12.9, "HOLE TABLE (BODY - ALL COORDINATES IN mm, ORIGIN AT GEAR-PAIR CENTRE, Z=0 AT REAR FACE)", ["TAG", "QTY", "SIZE / FIT", "DEPTH / NOTE", "X, Y, Z COORDS", "FEATURE"], holes, widths=[3, 3, 13, 20, 22, 30], size=0.175, lh=0.335)
gn(s, 2.2, 9.1, "PORT DETAIL: G1/4 TAPPED PORTS: THREAD DEPTH 12 mm, DRILL D11.8 THROUGH 46 mm FROM FACE INTO GEAR CHAMBER (OPENS TO CAVITY) + SPOTFACE D20 x 1; THREADS SHOWN AS COSMETIC / CALLOUT ONLY (ISO 6410-1).", 0.185)
gn(s, 2.2, 8.55, "BODY ENVELOPE 124 x 108 mm (R12 CORNERS), PLATE THICKNESS 25.2 mm; INTEGRAL FEET RAILS TO X = +-84 mm, 4 x D9 HOLES AT Z = Zmid +- 12.", 0.185)
# ------------------- GD&T / TOLERANCE / FINISH / FIT BLOCK -------------------
gn(s, 2.2, 7.55, "GEOMETRIC TOLERANCING, FITS & SURFACE FINISH (ISO GPS):", 0.24)
gdt = [
    "DATUM A = MOUNTING FOOT BASE PLANE (Y = -60.0 mm, COMMON BOTTOM FACE OF FEET).",
    "  | PARALLELISM | 0.02 | A |  APPLIED TO BOTH GEAR-CHAMBER BORE AXES (X = -17.5 AND X = +17.5) - 0.02 mm REL. DATUM A.",
    "  | POSITION | D0.02 | A |  AXIS CENTRE DISTANCE 35.00 +- 0.02 mm BETWEEN THE TWO BORE AXES (SAME DATUM A).",
    "CAVITY BORE: D40.4 H7 (+0.025 / 0) mm, TWO OVERLAPPING BORES (FIGURE-8), SURFACE FINISH Ra 1.6 um (ISO 1302 / ISO 21920-1).",
    "DOWEL HOLES: D5 H7 (+0.012 / 0), Ra 1.6 um.   COVER BOLT HOLES: 6 x D6.6 THRU.   FOOT HOLES: 4 x D9 THRU, Ra 3.2 um.",
    "BUSHING FIT DETAIL (COVER / BUSHING / SHAFT): SHAFT D14 g6 (-0.006 / -0.017) IN BUSHING D14 H7 (+0.018 / 0) => FIT D14 H7/g6, Ra 1.6.",
    "  BUSHING OD18 p6 (+0.029 / +0.018) IN COVER BORE D18 H7 (+0.018 / 0) => PRESS FIT D18 H7/p6; BUSHING LENGTH 10 mm, CHAMFER 0.5x45.",
    "UNSPECIFIED TOLERANCES: ISO 2768-mK; EDGES: BREAK SHARP EDGES 0.5x45; CORNER FILLETS R12; OUTER CHAMFER 1x45; CASTING DRAFT OMITTED (MACHINED MODEL).",
]
yy = 6.95
for t in gdt:
    gn(s, 2.2, yy, t, 0.175); yy -= 0.47
# O-ring groove detail notes (right lower)
gn(s, 28.6, 15.7, "DETAIL B - O-RING GROOVE DATA (COVER_FRONT):", 0.22)
bnotes = [
    "GROOVE: MEAN DIA 88.0 mm; WIDTH 4.0 (D84.0 / D92.0); DEPTH 2.1 mm.",
    "GROOVE CENTRE = GEAR-PAIR ORIGIN; GROOVE IS ON INNER FACE OF COVER.",
    "O-RING (CONTENT CENTER): ISO 3601-1  B 0850 G  -  ID 85.0 mm x CS 2.65 mm, NBR 70.",
    "SEAL FACE FLATNESS 0.05; GROOVE BOTTOM Ra 1.6 um; NO BURRS / RADIAL SCRATCHES.",
    "NOTE: GEOMETRY IS IN COVER_FRONT / COVER_REAR (GP-102 / GP-103); SHOWN HERE FOR SEAL INTERFACE.",
]
yy = 15.1
for t in bnotes:
    gn(s, 28.6, yy, t, 0.165); yy -= 0.44
files = export_one(d, "GP-101_Pump_Body_A3")
print("  exported", files)
print("PUMP BODY DRAWING DONE")
