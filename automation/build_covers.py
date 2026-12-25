import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

D = load_design()["derived"]
T = D["Cover_Thickness_mm"] if "Cover_Thickness_mm" in D else load_design()["inputs"]["Cover_Thickness_mm"]
W = D["Cover_Envelope_W_mm"]; H = D["H_Cover_mm"]; a2 = D["Center_Distance_mm"] / 2.0
bx = D["Bolt_Column_X_mm"]; by = D["Bolt_Row_Y_mm"]
groove_in = D["ORing_Groove_Inner_Dia_mm"]; groove_out = D["ORing_Groove_Outer_Dia_mm"]
groove_depth = load_design()["inputs"]["Groove_Depth_mm"]
DRIVE_X = -a2; DRIVEN_X = +a2
print("Cover", W, H, T, "groove", groove_in, groove_out, "depth", groove_depth)


def build_cover(name, partno, front=True):
    doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    link_params(doc)
    # plate
    sk = add_sketch(comp, "XY", "Cover_Plate_Sketch"); rect_mm(app, sk, 0, 0, W, H)
    f = extrude_mm(comp, sk, T, "join", "positive"); f.Name = "Cover_Plate"
    vedges = []
    for e in body_edges(comp):
        try:
            p1, p2 = e.StartVertex.Point, e.StopVertex.Point
            if abs(p1.X - p2.X) < 1e-4 and abs(p1.Y - p2.Y) < 1e-4 and abs(abs(p1.X) * 10 - W / 2) < 0.05 and abs(abs(p1.Y) * 10 - H / 2) < 0.05:
                vedges.append(e)
        except Exception:
            pass
    ff = fillet_constant_mm(comp, vedges, 12.0); ff.Name = "Corner_Fillets_R12"
    # bushing bores 2 x D18 H7
    sk = add_sketch(comp, "XY", "Bushing_Bores"); circle_mm(app, sk, DRIVE_X, 0, 18.0); circle_mm(app, sk, DRIVEN_X, 0, 18.0)
    f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Bushing_Bores_2xD18H7"
    # bolt holes 6 x D6.6 and dowel holes 2 x D5
    sk = add_sketch(comp, "XY", "Bolt_Holes"); 
    for sx in (-1, 1):
        for yy in (-by, 0.0, by):
            circle_mm(app, sk, sx * bx, yy, 6.6)
    f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Cover_Bolt_Clearance_6xD6_6"
    sk = add_sketch(comp, "XY", "Dowel_Holes"); circle_mm(app, sk, -(bx + 4), -(by + 14), 5.0); circle_mm(app, sk, (bx + 4), (by + 14), 5.0)
    f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Dowel_Holes_2xD5H7"
    # O-ring groove on inner face
    if front:
        sk = add_sketch(comp, "XY", "ORing_Groove_Sketch")
        circle_mm(app, sk, 0, 0, groove_in); circle_mm(app, sk, 0, 0, groove_out)
        f = extrude_mm(comp, sk, groove_depth, "cut", "positive"); f.Name = "ORing_Groove_Front"
    else:
        wp = offset_workplane(comp, "XY", T, "WP_Inner_Rear")
        sk = add_sketch(comp, wp, "ORing_Groove_Sketch")
        circle_mm(app, sk, 0, 0, groove_in); circle_mm(app, sk, 0, 0, groove_out)
        f = extrude_mm(comp, sk, groove_depth, "cut", "negative"); f.Name = "ORing_Groove_Rear"
    # front cover: seal boss D30 x 7 + counterbore D24 x 7 (shaft seal seat)
    if front:
        wp = offset_workplane(comp, "XY", T, "WP_Outer_Front")
        sk = add_sketch(comp, wp, "Seal_Boss_Sketch"); circle_mm(app, sk, DRIVE_X, 0, 30.0)
        f = extrude_mm(comp, sk, 7.0, "join", "positive"); f.Name = "Seal_Boss_D30"
        wp2 = offset_workplane(comp, "XY", T + 7.0, "WP_Seal_Bore")
        sk = add_sketch(comp, wp2, "Seal_Bore_Sketch"); circle_mm(app, sk, DRIVE_X, 0, 24.0)
        f = extrude_mm(comp, sk, 7.0, "cut", "negative"); f.Name = "Seal_Bore_D24x7"
    hide_work(comp)
    set_material(comp, "Iron, Gray")
    desc = "Front Cover - O-ring groove + shaft seal boss - EN-GJL-250" if front else "Rear Cover - O-ring groove - EN-GJL-250"
    set_iprops(doc, partno, desc, material="Iron, Gray", title=name.replace("_", " "))
    save_doc(doc, os.path.join(PARTS, name + ".ipt"))
    export_file(app, doc, os.path.join(EXCH, name + ".step"))
    rec = {"part": name, "file": doc.FullFileName, "material": comp.Material.Name, **info("FINAL " + name, comp)}
    write_json("info_" + name + ".json", rec)
    try:
        iso_view(app, (1.2, -1.0, 1.0)); save_view_image(app, os.path.join(WORK, name + ".png"), 1400, 950)
    except Exception as e:
        print("preview warn", str(e)[:100])
    doc.Close(True)
    return rec


close_all(app, skip_save=True)
build_cover("Cover_Front", "GP-102", True)
build_cover("Cover_Rear", "GP-103", False)
