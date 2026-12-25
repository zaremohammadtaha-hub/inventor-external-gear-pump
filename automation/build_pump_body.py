import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

D = load_design()["derived"]
T = D["Body_Thickness_mm"]; W = D["Cover_Envelope_W_mm"]; H = D["H_Cover_mm"]
a2 = D["Center_Distance_mm"] / 2.0; bore = D["Bore_Dia_mm"]
bx = D["Bolt_Column_X_mm"]; by = D["Bolt_Row_Y_mm"]
print("Body dims", W, H, T, "centers", a2, "bore", bore, "bolts", bx, by)

close_all(app, skip_save=True)
doc = new_part(app); comp = doc.ComponentDefinition; doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
ok, names = link_params(doc); print("linked params:", ok, len(names) if isinstance(names, list) else names)

# 1) main plate W x H x T, then R12 corner fillets on the 4 vertical edges
sk = add_sketch(comp, "XY", "Outer_Profile")
rect_mm(app, sk, 0, 0, W, H)
f = extrude_mm(comp, sk, T, "join", "positive"); f.Name = "Body_Plate"
# fillet vertical edges at rectangle corners
vedges = []
for e in body_edges(comp):
    try:
        p1, p2 = e.StartVertex.Point, e.StopVertex.Point
        if abs(p1.X - p2.X) < 1e-4 and abs(p1.Y - p2.Y) < 1e-4 and abs(abs(p1.X) * 10 - W / 2) < 0.05 and abs(abs(p1.Y) * 10 - H / 2) < 0.05:
            vedges.append(e)
    except Exception:
        pass
print("vertical corner edges:", len(vedges))
try:
    ff = fillet_constant_mm(comp, vedges, 12.0); ff.Name = "Corner_Fillets_R12"
    print("corner fillet OK")
except Exception as e:
    print("corner fillet failed:", str(e)[:180])
info("plate", comp)

# 1b) outer perimeter chamfers 1 mm on top and bottom loops of the plate
outer = []
for e in body_edges(comp):
    try:
        p1, p2 = e.StartVertex.Point, e.StopVertex.Point
        if math.sqrt((p1.X - p2.X) ** 2 + (p1.Y - p2.Y) ** 2 + (p1.Z - p2.Z) ** 2) < 1e-4:
            continue
        zfaces = [(abs(p1.Z) < 0.002 and abs(p2.Z) < 0.002), (abs(p1.Z - mm(T)) < 0.002 and abs(p2.Z - mm(T)) < 0.002)]
        if any(zfaces) and min(math.hypot(p1.X, p1.Y), math.hypot(p2.X, p2.Y)) * 10 > 46.0:
            outer.append(e)
    except Exception:
        pass
print("plate outer chamfer edges:", len(outer))
try:
    ch = chamfer_mm(comp, outer, 1.0); ch.Name = "Chamfer_Outer_1mm"
    print("chamfer OK")
except Exception as e:
    print("chamfer failed:", str(e)[:180])
info("after chamfer", comp)

# 2) integral feet rails at bottom (extend in Z to support covers), centered on z=T/2
zc = T / 2.0
wp_mid = offset_workplane(comp, "XY", zc, "WP_Mid_Z")
sk = add_sketch(comp, wp_mid, "Feet_Rails")
rect_corners_mm(app, sk, -84.0, -60.0, -58.0, -54.0)
rect_corners_mm(app, sk, 58.0, -60.0, 84.0, -54.0)
f = extrude_mm(comp, sk, 52.0, "join", "symmetric"); f.Name = "Feet_Rails_Extrude"
info("feet rails", comp)

# 3) figure-8 cavity: two overlapping circles D=40.4 at x=±17.5, cut through all
sk = add_sketch(comp, "XY", "Gear_Chamber_Profile")
circle_mm(app, sk, -a2, 0, bore); circle_mm(app, sk, +a2, 0, bore)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Gear_Chamber_Cut"
info("cavity", comp)

# 4) 6 x M6 clearance holes D6.6, 2 x dowel D5 H7
sk = add_sketch(comp, "XY", "Cover_Bolt_Holes")
for sx in (-1, 1):
    for yy in (-by, 0.0, by):
        circle_mm(app, sk, sx * bx, yy, 6.6)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Bolt_Holes_6xM6"
sk = add_sketch(comp, "XY", "Dowel_Holes")
for (x, y) in [(-(bx + 4), -(by + 14)), ((bx + 4), (by + 14))]:
    circle_mm(app, sk, x, y, 5.0)
f = extrude_mm(comp, sk, 0, "cut", "positive", through_all=True); f.Name = "Dowel_Holes_2xD5_Cut"
info("holes", comp)

# 5) feet holes 4 x D9 along Y through rails at x=±48, z=zc±18
sk = add_sketch(comp, "XZ", "Foot_Holes")
for sx in (-1, 1):
    for zz in (zc - 12.0, zc + 12.0):
        # XZ sketch: x -> -X, y -> Z ; feet protrude beyond body width, holes at X=+-72, Z=zc+-6
        circle_mm(app, sk, -sx * 72.0, zz, 9.0)
f = extrude_mm(comp, sk, 160.0, "cut", "symmetric"); f.Name = "Foot_Holes_4xD9"
info("foot holes", comp)

# 6) G1/4 ports top and bottom at x=0 (mesh zone); tapping drill D11.8, depth 16 mm from each outer face
for sign, tag in [(1, "Top_Inlet"), (-1, "Bottom_Outlet")]:
    wp = offset_workplane(comp, "XZ", sign * (H / 2.0), "WP_Port_" + tag)
    sk = add_sketch(comp, wp, "Port_" + tag)
    circle_mm(app, sk, 0.0, zc, 11.8)
    # top plane at +H/2, normal +Y, cut toward -Y = negative; bottom plane at -H/2, cut toward +Y = positive
    direction = "negative" if sign > 0 else "positive"
    f = extrude_mm(comp, sk, 46.0, "cut", direction); f.Name = "Port_" + tag + "_G1_4_TapDrill"
# spotface D20 x 1 at port mouths
for sign, tag in [(1, "Top"), (-1, "Bottom")]:
    wp = offset_workplane(comp, "XZ", sign * (H / 2.0), "WP_Spot_" + tag)
    sk = add_sketch(comp, wp, "Spotface_" + tag)
    circle_mm(app, sk, 0.0, zc, 20.0)
    direction = "negative" if sign > 0 else "positive"
    f = extrude_mm(comp, sk, 1.0, "cut", direction); f.Name = "Port_Spotface_" + tag
info("ports", comp)

# 7) (outer chamfer applied on the plate before feet rails — step 1b)
# material / props
set_material(comp, "Iron, Gray")
set_iprops(doc, "GP-101", "Pump Body - Gray Cast Iron EN-GJL-250", material="Iron, Gray", title="Pump Body")
save_doc(doc, os.path.join(PARTS, "Pump_Body.ipt"))
export_file(app, doc, os.path.join(EXCH, "Pump_Body.step"))
# preview
try:
    iso_view(app, (1.2, -1.0, 1.0)); save_view_image(app, os.path.join(WORK, "Pump_Body.png"), 1400, 950)
except Exception as e:
    print("preview warn", str(e)[:120])
rec = {"part": "Pump_Body", "file": doc.FullFileName, "material": comp.Material.Name, **info("FINAL Pump_Body", comp)}
write_json("info_Pump_Body.json", rec)
