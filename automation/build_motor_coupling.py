import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

DD = load_design(); D = DD["derived"]; IN = DD["inputs"]


def finish_part(doc, comp, name, partno, desc, material, preview=True):
    hide_work(comp)
    set_material(comp, material)
    set_iprops(doc, partno, desc, material=material, title=name.replace("_", " "))
    save_doc(doc, os.path.join(PARTS, name + ".ipt"))
    export_file(app, doc, os.path.join(EXCH, name + ".step"))
    rec = {"part": name, "file": doc.FullFileName, "material": comp.Material.Name, **info("FINAL " + name, comp)}
    write_json("info_" + name + ".json", rec)
    if preview:
        try:
            iso_view(app, (1.2, -1.0, 0.9)); save_view_image(app, os.path.join(WORK, name + ".png"), 1300, 850)
        except Exception as e:
            print(" preview warn", str(e)[:80])
    return rec


close_all(app, skip_save=True)

# ================= Coupling_Half =================
# axis +Z; hub back face z=0, hub D32 z=0..16, 3 dogs z=16..24, bore D14, keyway 5x2.3
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Hub_Blank_Sketch"); circle_mm(app, sk, 0, 0, 32.0)
f = extrude_mm(comp, sk, 16.0, "join", "positive"); f.Name = "Coupling_Hub_D32x16"
# 3 coupling dogs as D9 bosses at radius 11.5, angles 30,150,270 (z=15..24, 1 mm overlap into hub)
wp = offset_workplane(comp, "XY", 15.0, "WP_Dog_Face")
sk = add_sketch(comp, wp, "Dogs_3x")
for ang in (30.0, 150.0, 270.0):
    a = math.radians(ang)
    circle_mm(app, sk, 11.5 * math.cos(a), 11.5 * math.sin(a), 9.0)
f = extrude_mm(comp, sk, 9.0, "join", "positive"); f.Name = "Coupling_Dogs_3xD9"
info("hub+dogs", comp)
# bore D14 through all
sk = add_sketch(comp, "XY", "Coupling_Bore_Sketch"); circle_mm(app, sk, 0, 0, 14.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Coupling_Bore_D14H7"
# keyway 5 wide x 24 long, depth 2.3 on +Y
wp = offset_workplane(comp, "XZ", 6.0, "WP_Coupling_Keyway_Y6")
sk = add_sketch(comp, wp, "Coupling_Keyway_Sketch")
rect_mm(app, sk, 0.0, 12.0, 5.0, 24.0)
f = extrude_mm(comp, sk, 3.3, "cut", "positive"); f.Name = "Coupling_Keyway_5x24_Depth2_3"
info("coupling half", comp)
finish_part(doc, comp, "Coupling_Half", "GP-111", "Jaw Coupling Half D32 x 24 - bore D14 H7, keyway 5x2.3 - C45", "Steel, Carbon")
doc.Close(True)

# ================= Coupling_Spider =================
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Spider_Blank_Sketch"); circle_mm(app, sk, 0, 0, 32.0)
f = extrude_mm(comp, sk, 8.0, "join", "positive"); f.Name = "Spider_Blank_D32x8"
sk = add_sketch(comp, "XY", "Spider_Bore_Sketch"); circle_mm(app, sk, 0, 0, 20.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Spider_Bore_D20"
# 6 elastomer flex cutouts (D5 holes) around radius 13 on both faces? simple axial holes
sk = add_sketch(comp, "XY", "Spider_Flex_Holes_Sketch")
for k in range(6):
    ang = math.radians(30 + k * 60)
    circle_mm(app, sk, 13.0 * math.cos(ang), 13.0 * math.sin(ang), 4.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Spider_Flex_Holes_6xD4"
finish_part(doc, comp, "Coupling_Spider", "GP-112", "Coupling Spider - NBR 80 Shore A - D32 x 8", "Rubber")
doc.Close(True)

# ================= Motor_Housing =================
# local +Z = shaft direction/front; housing extends -Z; axis at (0,0); foot bottom y=-60
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Motor_Body_Sketch"); circle_mm(app, sk, 0, 0, 96.0)
f = extrude_mm(comp, sk, 136.0, "join", "negative"); f.Name = "Motor_Body_D96x136"
# front flange D110 x 6
sk = add_sketch(comp, "XY", "Motor_Front_Flange_Sketch"); circle_mm(app, sk, 0, 0, 110.0)
f = extrude_mm(comp, sk, 6.0, "join", "negative"); f.Name = "Motor_Front_Flange_D110"
info("motor body", comp)
# cooling fins D104 x 3.2 at z=-18..-108
for i, zc in enumerate([-18, -36, -54, -72, -90, -108]):
    wp = offset_workplane(comp, "XY", zc, f"WP_Fin_{i+1}")
    sk = add_sketch(comp, wp, f"Fin_{i+1}_Sketch"); circle_mm(app, sk, 0, 0, 104.0)
    try:
        f = extrude_mm(comp, sk, 3.2, "join", "symmetric"); f.Name = f"Cooling_Fin_{i+1}"
    except Exception as e:
        print("fin warn", i, str(e)[:100])
info("with fins", comp)
# terminal box on top: z -84..-54 + cap z -54..-49
wp = offset_workplane(comp, "XY", -84.0, "WP_Terminal_Box")
sk = add_sketch(comp, wp, "Terminal_Box_Sketch"); rect_mm(app, sk, 0, 58, 34, 34)
f = extrude_mm(comp, sk, 30.0, "join", "positive"); f.Name = "Terminal_Box"
wp = offset_workplane(comp, "XY", -54.0, "WP_Terminal_Cap")
sk = add_sketch(comp, wp, "Terminal_Cap_Sketch"); rect_mm(app, sk, 0, 58, 38, 38)
f = extrude_mm(comp, sk, 5.0, "join", "positive"); f.Name = "Terminal_Box_Cover"
info("with terminal box", comp)
# feet rails: z -115..-15 (start at z=-15 extrude negative 100), x +/-[26..66], y -60..-40
wp = offset_workplane(comp, "XY", -15.0, "WP_Motor_Feet")
sk = add_sketch(comp, wp, "Motor_Feet_Sketch")
rect_corners_mm(app, sk, -66, -60, -26, -40); rect_corners_mm(app, sk, 26, -60, 66, -40)
f = extrude_mm(comp, sk, 100.0, "join", "negative"); f.Name = "Motor_Feet_Rails"
info("with feet", comp)
# 4 foot holes D9 along Y at x=+/-46, z=-25,-105
sk = add_sketch(comp, "XZ", "Motor_Foot_Holes_Sketch")
for sx in (-1, 1):
    for zz in (-25.0, -105.0):
        circle_mm(app, sk, -sx * 46.0, zz, 9.0)   # XZ: x->-X, y->Z
f = extrude_mm(comp, sk, 220.0, "cut", "symmetric"); f.Name = "Motor_Foot_Holes_4xD9"
info("motor housing", comp)
finish_part(doc, comp, "Motor_Housing", "GP-113", "Simplified Electric Motor Housing 96x136 - Al 6061-T6, fins, terminal box, feet", "Aluminum 6061")
doc.Close(True)

# ================= Motor_Shaft =================
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Motor_Shaft_Sketch"); circle_mm(app, sk, 0, 0, 14.0)
f = extrude_mm(comp, sk, 125.0, "join", "positive"); f.Name = "Motor_Shaft_D14x125"
wp = offset_workplane(comp, "XZ", 7.0, "WP_Motor_Keyway_Y7")
sk = add_sketch(comp, wp, "Motor_Keyway_Sketch"); rect_mm(app, sk, 0.0, 112.0, 5.0, 25.0)
f = extrude_mm(comp, sk, 3.0, "cut", "negative"); f.Name = "Motor_Keyway_5x25_Depth3"
finish_part(doc, comp, "Motor_Shaft", "GP-114", "Motor Shaft D14 g6 x 125 with keyway 5x25 - 42CrMo4", "Steel, Alloy")
doc.Close(True)
print("MOTOR + COUPLING DONE")
