import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

DD = load_design(); D = DD["derived"]; IN = DD["inputs"]


def finish_part(doc, comp, name, partno, desc, material, preview=True):
    hide_work(comp)
    set_material(comp, material)
    set_iprops(doc, partno, desc, material=material, title=name.replace("_", " "))
    out = os.path.join(PARTS, name + ".ipt")
    save_doc(doc, out)
    export_file(app, doc, os.path.join(EXCH, name + ".step"))
    rec = {"part": name, "file": doc.FullFileName, "material": comp.Material.Name, **info("FINAL " + name, comp)}
    write_json("info_" + name + ".json", rec)
    if preview:
        try:
            iso_view(app, (1.2, -1.0, 0.9)); save_view_image(app, os.path.join(WORK, name + ".png"), 1200, 800)
        except Exception as e:
            print(" preview warn", str(e)[:80])
    return rec


def cyl_edges_at_z(comp, z_mm, tol=0.02):
    out = []
    for e in body_edges(comp):
        try:
            p1, p2 = e.StartVertex.Point, e.StopVertex.Point
            if abs(p1.Z * 10 - z_mm) < tol and abs(p2.Z * 10 - z_mm) < tol:
                # closed circle edges have same start/stop
                out.append(e)
        except Exception:
            pass
    return out


close_all(app, skip_save=True)

# ---------------- Bushing_Bronze: D18 p6 / D14 H7 x 10 ----------------
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Bushing_OD_Sketch"); circle_mm(app, sk, 0, 0, 18.0)
f = extrude_mm(comp, sk, 10.0, "join", "positive"); f.Name = "Bushing_Blank_D18"
sk = add_sketch(comp, "XY", "Bushing_Bore_Sketch"); circle_mm(app, sk, 0, 0, 14.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Bushing_Bore_D14H7"
try:
    ch_edges = cyl_edges_at_z(comp, 0.0) + cyl_edges_at_z(comp, 10.0)
    print("bushing chamfer edges", len(ch_edges))
    chamfer_mm(comp, ch_edges, 0.5).Name = "Chamfers_0_5x45"
except Exception as e:
    print("bushing chamfer warn", str(e)[:140])
finish_part(doc, comp, "Bushing_Bronze", "GP-106", "Bushing Bronze CuSn8 - OD18p6 / ID14H7 x 10", "Bronze, Cast")
doc.Close(True)

# ---------------- Shaft_Seal: D24 x D14 x 7 NBR ----------------
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Seal_OD_Sketch"); circle_mm(app, sk, 0, 0, 24.0)
f = extrude_mm(comp, sk, 7.0, "join", "positive"); f.Name = "Seal_Ring_Blank_D24"
sk = add_sketch(comp, "XY", "Seal_ID_Sketch"); circle_mm(app, sk, 0, 0, 14.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Seal_Bore_D14"
try:
    ch_edges = cyl_edges_at_z(comp, 0.0) + cyl_edges_at_z(comp, 7.0)
    chamfer_mm(comp, ch_edges, 0.4).Name = "Chamfers_0_4"
except Exception as e:
    print("seal chamfer warn", str(e)[:100])
finish_part(doc, comp, "Shaft_Seal", "GP-107", "Rotary Shaft Seal 14x24x7 - NBR 70", "Rubber")
doc.Close(True)

# ---------------- Dowel_Pin: D5 x 44 ----------------
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Pin_Sketch"); circle_mm(app, sk, 0, 0, 5.0)
f = extrude_mm(comp, sk, 44.0, "join", "positive"); f.Name = "Dowel_Pin_D5x44"
try:
    ch_edges = cyl_edges_at_z(comp, 0.0) + cyl_edges_at_z(comp, 44.0)
    chamfer_mm(comp, ch_edges, 0.5).Name = "Chamfers_0_5"
except Exception as e:
    print("pin chamfer warn", str(e)[:100])
finish_part(doc, comp, "Dowel_Pin_5x44", "GP-108", "Dowel Pin D5 H7 x 44 - hardened steel", "Steel, Alloy")
doc.Close(True)

# ---------------- Key_5x5x25 ----------------
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
sk = add_sketch(comp, "XY", "Key_Plan_Sketch"); rect_mm(app, sk, 0, 0, 5.0, 5.0)
f = extrude_mm(comp, sk, 25.0, "join", "positive"); f.Name = "Key_Blank_5x5x25"
# move key to be centred in Z: cut? Easier model spans z=0..25; we'll offset in assembly by -12.5.
try:
    # chamfer the 4 long edges 0.3? select vertical edges
    es = []
    for e in body_edges(comp):
        p1, p2 = e.StartVertex.Point, e.StopVertex.Point
        if abs(p1.X - p2.X) < 1e-4 and abs(p1.Y - p2.Y) < 1e-4 and abs(p1.Z - p2.Z) * 10 > 20:
            es.append(e)
    print("key vertical edges", len(es))
    chamfer_mm(comp, es, 0.3).Name = "Chamfer_Edges_0_3"
except Exception as e:
    print("key chamfer warn", str(e)[:120])
finish_part(doc, comp, "Key_5x5x25", "GP-109", "Parallel Key 5x5x25 DIN 6885-A - C45 steel", "Steel, Carbon")
doc.Close(True)
print("MISC PARTS DONE")
