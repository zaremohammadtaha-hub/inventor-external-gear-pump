import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from dwg_common import *

bind_app(app)


def start_part(part_file):
    close_all(app, skip_save=True)
    return cast(app.Documents.Open(os.path.join(PARTS, part_file), True), "PartDocument")


def dim_circle(s, v, cx, cy, radius_mm, scale, tag, expect, override=None, pos_off=(1.6, 1.0)):
    try:
        c = fd.circle(v, cx, cy, r=radius_mm * scale / 10.0)
        return fd.dim_dia(s, tag, (cx + pos_off[0], cy + pos_off[1]), c, expect=expect, override=override)
    except Exception as e:
        print("  dim skip", tag, str(e)[:100]); return None


def dim_overall(s, V, tag_w, tag_h, exp_w, exp_h, wpos=None, hpos=None):
    try:
        # horizontal size using outer vertical lines / extents from mp of bbox corners
        pL = fd.mp(V, V.RangeBox.MinPoint.X * 10, V.RangeBox.MinPoint.Y * 10, 0.0) if False else None
    except Exception:
        pass


def render_cover(front=True):
    tag = "Cover_Front" if front else "Cover_Rear"
    partno = "GP-102" if front else "GP-103"
    desc = "Front Cover - EN-GJL-250 - O-ring groove + shaft seal boss" if front else "Rear Cover - EN-GJL-250 - O-ring groove"
    print("===", tag, "===")
    pdoc = start_part(tag + ".ipt")
    fd.reset_manifest(partno + "_" + tag + "_A3", tag)
    d, s = make_sheet(("FRONT COVER - GP-102" if front else "REAR COVER - GP-103"), partno, desc, size='A3')
    gn(s, 2.2, 28.15, ("FRONT COVER  (GP-102)" if front else "REAR COVER  (GP-103)"), 0.42)
    gn(s, 2.2, 27.45, "MATERIAL: EN-GJL-250 GRAY CAST IRON (Iron, Gray)  |  ISO GPS / ISO 286-2 / ISO 1302  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.225)
    V = fd.add_view(s, pdoc, 11.0, 20.0, 1.0, C.kDefaultViewOrientation, fd.HLR, settle=0.9)
    print("  V W/H", round(V.Width, 2), round(V.Height, 2))
    gn(s, 4.0, 26.5, "FRONT VIEW (LOOKING -Z; HIDDEN LINES DASHED) - SCALE 1:1", 0.21)
    # native dimensions
    try:
        pL = fd.mp(V, -62.0, 0.0, 0.0); pR = fd.mp(V, 62.0, 0.0, 0.0)
        vl = fd.vline(V, pL[0], y=pL[1], tol=0.08); vr = fd.vline(V, pR[0], y=pR[1], tol=0.08)
        fd.dim_lin(s, "Cover_W124", ((pL[0] + pR[0]) / 2, pL[1] + 5.8), fd.gi(s, vl), fd.gi(s, vr), C.kHorizontalDimensionType, expect=124.0)
    except Exception as e:
        print("  dim W124 skip", str(e)[:100])
    try:
        pB = fd.mp(V, 0.0, -54.0, 0.0); pT = fd.mp(V, 0.0, 54.0, 0.0)
        hb = fd.hline(V, pB[1], x=pB[0], tol=0.08); ht = fd.hline(V, pT[1], x=pT[0], tol=0.08)
        fd.dim_lin(s, "Cover_H108", (pB[0] - 7.7, (pB[1] + pT[1]) / 2), fd.gi(s, hb), fd.gi(s, ht), C.kVerticalDimensionType, expect=108.0)
    except Exception as e:
        print("  dim H108 skip", str(e)[:100])
    try:
        pc = fd.mp(V, 17.5, 0.0, 0.0)
        dim_circle(s, V, pc[0], pc[1], 9.0, 1.0, "Cover_Bore_18H7", 18.0, override="Ø18 H7", pos_off=(1.25, -1.3))
    except Exception as e:
        print("  dim bore skip", str(e)[:100])
    try:
        pc = list(fd.mp(V, 52.0, 32.0, 0.0))
        dim_circle(s, V, pc[0], pc[1], 3.3, 1.0, "Cover_Bolt_D6_6", 6.6, override=None, pos_off=(0.8, 0.75))
    except Exception as e:
        print("  dim bolt skip", str(e)[:100])
    try:
        pc = list(fd.mp(V, -17.5, 0.0, 0.0))
        if front:
            dim_circle(s, V, pc[0], pc[1], 15.0, 1.0, "Seal_Boss_D30", 30.0, override="Ø30", pos_off=(-2.3, 1.7))
        else:
            dim_circle(s, V, pc[0], pc[1], 9.0, 1.0, "Cover_Bore_18H7_Drive", 18.0, override="Ø18 H7", pos_off=(-2.2, 1.5))
    except Exception as e:
        print("  dim boss/bore skip", str(e)[:100])
    # native section A-A (horizontal cut through gear axis, view stays below front view)
    try:
        SEC = add_section_edit(s, V, (11.0, 11.3), ((-6.2, 0.0), (6.2, 0.0)), 1.0, style=fd.HLR, name="A-A")
        print("  SEC W/H", round(SEC.Width, 2), round(SEC.Height, 2), "pos", round(SEC.Position.X, 2), round(SEC.Position.Y, 2))
        gn(s, 4.8, 13.7, "SECTION A-A  (1 : 1) - HORIZONTAL CUT THROUGH GEAR AXIS (Y = 0)", 0.23)
    except Exception as e:
        print("  SECTION ERR", repr(e)[:160]); SEC = None
    # right column data table
    data = [
        ["ENVELOPE", "124.0 x 108.0 x 10.0 mm", "CORNER FILLETS", "R12 (4x)"],
        ["PLATE THICKNESS", "10.0 +-0.1 mm", "MASS (INVENTOR)", "0.8862 kg" if front else "0.8735 kg"],
        ["MATERIAL", "EN-GJL-250 (Iron, Gray)", "QUANTITY", "1 OFF"],
        ["BEARING BORES", "2 x Ø18 H7 (+0.018/0) THRU", "POSITIONS", "X=-17.5 (DRIVE), X=+17.5 (DRIVEN)"],
        ["CENTER DISTANCE", "35.00 +-0.02 mm", "BORE FINISH", "Ra 1.6 um"],
        ["COVER BOLT HOLES", "6 x Ø6.6 THRU", "POSITIONS", "X=+-52.0; Y=0, +-32.0"],
        ["DOWEL HOLES", "2 x Ø5 H7 (+0.012/0) THRU", "POSITIONS", "(-56,-46), (+56,+46)"],
        ["O-RING GROOVE", "MEAN Ø88.0; WIDTH 4.0; DEPTH 2.1", "LOCATION", "INNER FACE (Z=0) AROUND BOTH BORES"],
        ["GROOVE DIAMETERS", "Ø84.0 (INNER) / Ø92.0 (OUTER)", "GROOVE FINISH", "Ra 1.6 um, FLAT BOTTOM"],
        ["O-RING (CC)", "ISO 3601-1 B 0850 G, 85 x 2.65 NBR 70", "QUANTITY", "1 PER COVER"],
    ]
    if front:
        data.extend([
            ["SEAL BOSS (OUTER FACE)", "Ø30.0 x 7.0 HIGH AT DRIVE BORE", "BOSS POSITION", "X=-17.5, Y=0"],
            ["SEAL BORE / SEAT", "Ø24.0 x 7.0 DEEP", "MATING SEAL", "GP-107 (14 x 24 x 7 NBR)"],
        ])
    else:
        data.append(["OUTER FACE", "FLAT (NO SEAL BOSS) - DIFFERS FROM FRONT COVER", "IDENTIFICATION", "REAR COVER GP-103"])
    table(s, 23.6, 26.8, "COVER DATA TABLE", ["PARAMETER", "VALUE / TOLERANCE", "PARAMETER", "VALUE / LOCATION"], data, widths=[22, 30, 20, 38], size=0.172, lh=0.40)
    gn(s, 23.6, 15.6 if front else 16.8, "TECHNICAL REQUIREMENTS:", 0.24)
    lines = [
        "1. MATERIAL: EN-GJL-250 GRAY CAST IRON; STRESS-RELIEVED; MACHINED SEAL/BEARING FACES; NO POROSITY ON SEAL FACE.",
        "2. DATUM A = INNER SEAL FACE (Z = 0, MATING PUMP BODY FACE). BEARING BORE AXES: PARALLELISM 0.02 mm REL. DATUM A;",
        "   CENTER DISTANCE 35.00 +-0.02 mm; BORE AXES PERPENDICULARITY TO DATUM A 0.02 mm; COAXIALITY WITH BUSHING SEATS 0.01 mm.",
        "3. BEARING BORES 2 x Ø18 H7 (+0.018 / 0) THRU; Ra 1.6 um; BUSHING OD18 p6 PRESS FIT (H7/p6, INTERFERENCE 0.000 ... 0.029 mm).",
        "4. O-RING GROOVE ON INNER FACE: MEAN Ø88.0 mm (Ø84.0 INNER / Ø92.0 OUTER), WIDTH 4.0, DEPTH 2.1 mm; O-RING ISO 3601-1 B 0850 G.",
        "5. FRONT COVER GP-102 ONLY: SEAL BOSS Ø30 x 7 ON OUTER FACE WITH BORE Ø24 x 7 FOR SHAFT SEAL GP-107 (14 x 24 x 7); LIP TOWARD BEARING.",
        "6. COVER BOLTS 6 x ISO 4017 M6 x 55 WITH ISO 7089 6 WASHERS (BOTH SIDES) + ISO 4032 6 NUTS; DOWEL PINS 2 x Ø5 x 44 (GP-108).",
        "7. BREAK SHARP EDGES 0.5 x 45 deg; UNSPECIFIED RADII R1; GENERAL TOLERANCES ISO 2768-mK; INDEPENDENCY ISO 8015:2011.",
    ]
    yy = 15.0 if front else 16.2
    for t in lines:
        gn(s, 23.6, yy, t, 0.165); yy -= 0.47
    # bottom-left fit highlight
    gn(s, 2.2, 9.3, "FIT / FINISH CALLOUT (COVER-BUSHING-SHAFT):", 0.23)
    gn(s, 2.2, 8.7, "BUSHING OD Ø18 p6 IN COVER BORE Ø18 H7  =>  PRESS FIT Ø18 H7/p6  |  RA 1.6 ON BORE", 0.2)
    gn(s, 2.2, 8.15, "SHAFT JOURNAL Ø14 g6 IN BUSHING BORE Ø14 H7  =>  RUNNING FIT Ø14 H7/g6 (SEE GP-106)", 0.2)
    gn(s, 2.2, 7.6, "O-RING GROOVE DATA: SEE COVER DATA TABLE; GROOVE SEALS AGAINST PUMP BODY FACE (GP-101).", 0.2)
    gn(s, 2.2, 7.05, "FINISH: Ra 1.6 um ON Ø18 H7 BORES, INNER SEAL FACE AND GROOVE BOTTOM; Ra 3.2 um ON OTHER MACHINED FACES.", 0.2)
    name = partno + "_" + tag + "_A3"
    files = export_one(d, name); print("  exported", files["pdf"])


render_cover(True)
render_cover(False)

# ============================================================
# GP-111 COUPLING HALF
# ============================================================
print("=== GP-111 Coupling Half ===")
pdoc = start_part("Coupling_Half.ipt")
fd.reset_manifest("GP-111_Coupling_Half_A3", "Coupling Half")
d, s = make_sheet("JAW COUPLING HALF - GP-111", "GP-111", "Jaw Coupling Half D32 x 24 - bore D14 H7, keyway 5x2.3 - C45", size='A3')
gn(s, 2.2, 28.15, "JAW COUPLING HALF  (GP-111)  -  2 OFF", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: C45 CARBON STEEL (Steel, Carbon)  |  ISO GPS / ISO 286-2  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.235)
VE = fd.add_view(s, pdoc, 10.0, 20.4, 2.0, C.kDefaultViewOrientation, fd.HLR, settle=0.8)
VS = fd.add_view(s, pdoc, 24.0, 20.6, 1.6, C.kTopViewOrientation, fd.HLR, settle=0.8)
print("  VE", round(VE.Width, 2), round(VE.Height, 2), "VS", round(VS.Width, 2), round(VS.Height, 2))
gn(s, 5.6, 25.8, "END VIEW (SCALE 2 : 1)", 0.24); gn(s, 19.5, 25.8, "SIDE VIEW (SCALE 1.6 : 1)", 0.24)
pc = fd.mp(VE, 0.0, 0.0, 0.0)
dim_circle(s, VE, pc[0], pc[1], 16.0, 2.0, "Coupling_OD32", 32.0, override="Ø32 h11", pos_off=(4.2, 2.8))
dim_circle(s, VE, pc[0], pc[1], 7.0, 2.0, "Coupling_Bore_14H7", 14.0, override="Ø14 H7", pos_off=(-3.0, -2.8))
gn(s, 2.2, 14.2, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. BODY: HUB Ø32 x 16 LONG + 3 DOGS Ø9 x 8 LONG (TOTAL LENGTH 24 mm), DOGS AT R11.5 mm, ANGLES 30 / 150 / 270 deg, OVERLAP 1 mm INTO HUB.",
    "2. BORE: Ø14 H7 (+0.018 / 0) THROUGH ALL; Ra 1.6 um; RUNNING FIT ON SHAFT Ø14 g6 (-0.006 / -0.017) => Ø14 H7/g6.",
    "3. KEYWAY: WIDTH 5 JS9 (+-0.015), DEPTH t2 = 2.3 (+0.1 / 0) MEASURED FROM BORE CROWN (Y = +9.3 MAX), LENGTH 24 mm (FULL HUB LENGTH).",
    "4. KEY: 5 x 5 x 25 DIN 6885-A (GP-109); SHAFT KEYSEAT 5 N9 / 3.0 DEEP; KEY TOP CLEARANCE 0.3 mm IN HUB KEYWAY.",
    "5. DOGS: 3 x Ø9 BOSSES, HEIGHT 8.0 mm, RADIUS 11.5 mm, EQUALLY SPACED 120 deg; INTERLEAVE WITH MATING HALF (2nd GP-111 MIRRORED) AND SPIDER GP-112.",
    "6. MATERIAL: C45 CARBON STEEL (Steel, Carbon); MASS 0.0922 kg EACH; BREAK SHARP EDGES 0.5 x 45; GENERAL TOLERANCES ISO 2768-mK.",
    "7. SURFACE FINISH: Ra 1.6 um ON BORE AND KEYWAY SIDES; Ra 3.2 um ON DOG FACES / OUTER DIAMETER; DYNAMIC BALANCE G6.3 AT 1450 rpm.",
]
yy = 13.6
for t in lines:
    gn(s, 2.2, yy, t, 0.19); yy -= 0.5
table(s, 26.4, 14.4, "COUPLING HALF DATA", ["PARAMETER", "VALUE"], [["HUB OD x LENGTH", "Ø32 x 16 mm"], ["DOGS", "3 x Ø9 x 8 at R11.5, 120 deg"], ["TOTAL LENGTH", "24.0 mm"], ["BORE / FIT", "Ø14 H7 (shaft Ø14 g6)"], ["KEYWAY", "5 JS9 x 2.3 deep x 24 long"], ["MASS / QTY", "0.0922 kg / 2 OFF"], ["MATING PARTS", "GP-112 SPIDER, GP-109 KEY x2"]], widths=[22, 34], size=0.185, lh=0.4)
files = export_one(d, "GP-111_Coupling_Half_A3"); print("  exported", files["pdf"])

# ============================================================
# GP-112 COUPLING SPIDER
# ============================================================
print("=== GP-112 Coupling Spider ===")
pdoc = start_part("Coupling_Spider.ipt")
fd.reset_manifest("GP-112_Coupling_Spider_A3", "Coupling Spider")
d, s = make_sheet("COUPLING SPIDER - GP-112", "GP-112", "Coupling Spider - NBR 80 Shore A - D32 x 8 with 6 flex holes", size='A3')
gn(s, 2.2, 28.15, "COUPLING SPIDER  (GP-112)", 0.42)
gn(s, 2.2, 27.45, "MATERIAL: NBR 80 SHORE A RUBBER (Rubber)  |  FIRST ANGLE PROJECTION  |  UNITS: mm", 0.24)
VE = fd.add_view(s, pdoc, 10.0, 20.4, 2.4, C.kDefaultViewOrientation, fd.HLR0, settle=0.8)
VS = fd.add_view(s, pdoc, 24.0, 20.4, 2.0, C.kTopViewOrientation, fd.HLR0, settle=0.8)
gn(s, 5.2, 26.8, "END VIEW (SCALE 2.4 : 1)", 0.24); gn(s, 20.2, 26.0, "SIDE VIEW (SCALE 2 : 1)", 0.24)
pc = fd.mp(VE, 0.0, 0.0, 0.0)
dim_circle(s, VE, pc[0], pc[1], 16.0, 2.4, "Spider_OD32", 32.0, override="Ø32 h11", pos_off=(4.8, 3.0))
dim_circle(s, VE, pc[0], pc[1], 10.0, 2.4, "Spider_Bore_20", 20.0, override="Ø20 H11", pos_off=(-4.0, -3.2))
gn(s, 2.2, 14.2, "TECHNICAL REQUIREMENTS:", 0.25)
lines = [
    "1. ELASTOMER SPIDER FOR JAW COUPLING (2 x GP-111 HALVES): OUTER Ø32 x 8 THICK, CENTRAL BORE Ø20 (CLEARS SHAFTS & KEYS), 6 FLEX HOLES Ø4 AT R13 EVERY 60 deg.",
    "2. MATERIAL: NBR 80 SHORE A RUBBER; TEMPERATURE -30 ... +100 degC; OIL AND GREASE RESISTANT; MOLDED, FLASH-FREE.",
    "3. FUNCTION: DAMPING AND MISALIGNMENT COMPENSATION BETWEEN PUMP DRIVE SHAFT AND MOTOR SHAFT; INTERLEAVES WITH 3 DOGS OF EACH HALF.",
    "4. MASS 0.00309 kg; QUANTITY 1 OFF; NO SHARP EDGES; GENERAL TOLERANCES ISO 2768-mK.",
]
yy = 13.6
for t in lines:
    gn(s, 2.2, yy, t, 0.2); yy -= 0.52
table(s, 26.4, 14.4, "SPIDER DATA", ["PARAMETER", "VALUE"], [["OUTER DIA x WIDTH", "Ø32 x 8 mm"], ["BORE", "Ø20 H11"], ["FLEX HOLES", "6 x Ø4 at R13, 60 deg"], ["MATERIAL / HARDNESS", "NBR / 80 Shore A"], ["MASS / QTY", "0.00309 kg / 1 OFF"]], widths=[24, 26], size=0.19, lh=0.4)
files = export_one(d, "GP-112_Coupling_Spider_A3"); print("  exported", files["pdf"])
print("BATCH 2 DONE")
