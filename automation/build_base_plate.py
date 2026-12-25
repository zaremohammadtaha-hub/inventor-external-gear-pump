import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
link_params(doc)

# local u = global X, local v = -global Z, local thickness Z -> global Y
X0, X1 = -350.0, 40.0
V0, V1 = -105.0, 105.0
TH = 10.0
U_C = (X0 + X1) / 2.0; W_PLATE = X1 - X0; H_PLATE = V1 - V0
print("Base plate", W_PLATE, H_PLATE, TH, "center", U_C)

sk = add_sketch(comp, "XY", "Base_Outline_Sketch"); rect_mm(app, sk, U_C, 0, W_PLATE, H_PLATE)
f = extrude_mm(comp, sk, TH, "join", "positive"); f.Name = "Base_Plate_10mm"
# corner fillets R15
es = []
for e in body_edges(comp):
    try:
        p1, p2 = e.StartVertex.Point, e.StopVertex.Point
        if abs(p1.X - p2.X) < 1e-4 and abs(p1.Y - p2.Y) < 1e-4 and abs(abs(p1.X) * 10 - abs(X0)) < 0.1 and abs(abs(p1.Y) * 10 - 105.0) < 0.1:
            es.append(e)
        elif abs(p1.X - p2.X) < 1e-4 and abs(p1.Y - p2.Y) < 1e-4 and abs(p1.X * 10 - X1) < 0.1 and abs(abs(p1.Y) * 10 - 105.0) < 0.1:
            es.append(e)
    except Exception:
        pass
print("plate corner edges", len(es))
try:
    fillet_constant_mm(comp, es, 15.0).Name = "Corner_Fillets_R15"
    print("plate fillet OK")
except Exception as e:
    print("plate fillet warn", str(e)[:120])
info("plate", comp)

# slot definitions in global (X, Z); local v = -Z
pump_slots = [(-0.6, 72.0), (-0.6, -72.0), (-24.6, 72.0), (-24.6, -72.0)]
motor_slots = [(-225.0, 28.5), (-225.0, -63.5), (-305.0, 28.5), (-305.0, -63.5)]
anchor_slots = [(-325.0, 88.0), (-325.0, -88.0), (15.0, 88.0), (15.0, -88.0)]
guard_holes = [(-181.0, 27.5), (-145.0, 27.5), (-91.0, 27.5), (-55.0, 27.5),
               (-181.0, -62.5), (-145.0, -62.5), (-91.0, -62.5), (-55.0, -62.5)]

rects = []
circs = []
for slots, L, Wd in [(pump_slots, 30.0, 9.5), (motor_slots, 30.0, 9.5), (anchor_slots, 32.0, 14.0)]:
    for (x, z) in slots:
        v = -z
        half_rect = (L - Wd) / 2.0
        rects.append((x - half_rect, v - Wd / 2.0, x + half_rect, v + Wd / 2.0))
        circs.append((x - half_rect, v, Wd))
        circs.append((x + half_rect, v, Wd))

sk = add_sketch(comp, "XY", "Slots_Rect_Sketch")
for (a, b, c, d) in rects:
    rect_corners_mm(app, sk, a, b, c, d)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Slot_Rectangle_Cuts"
sk = add_sketch(comp, "XY", "Slots_Ends_Sketch")
for (x, v, dia) in circs:
    circle_mm(app, sk, x, v, dia)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Slot_RoundEnd_Cuts"
info("slots", comp)

sk = add_sketch(comp, "XY", "Guard_Mount_Holes_Sketch")
for (x, z) in guard_holes:
    circle_mm(app, sk, x, -z, 5.5)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Guard_Mount_Holes_8xD5_5"
info("guard holes", comp)

hide_work(comp)
set_material(comp, "Steel, High Strength, Low Alloy")
set_iprops(doc, "GP-110", "Base Plate 390x210x10 - S355 slotted mounting plate", material="S355", title="Base Plate")
save_doc(doc, os.path.join(PARTS, "Base_Plate.ipt"))
export_file(app, doc, os.path.join(EXCH, "Base_Plate.step"))
rec = {"part": "Base_Plate", "file": doc.FullFileName, "material": comp.Material.Name,
       "layout_global": {"x_range": [X0, X1], "z_range": [V0, V1], "thickness": TH, "pump_slots": pump_slots, "motor_slots": motor_slots, "anchor_slots": anchor_slots, "guard_holes": guard_holes},
       **info("FINAL Base_Plate", comp)}
write_json("info_Base_Plate.json", rec)
try:
    iso_view(app, (1.2, -1.2, 1.0)); save_view_image(app, os.path.join(WORK, "Base_Plate.png"), 1500, 900)
except Exception as e:
    print("preview warn", str(e)[:100])
