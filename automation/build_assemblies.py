import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

DD = load_design(); D = DD["derived"]; IN = DD["inputs"]
T = D["Body_Thickness_mm"]; a2 = D["Center_Distance_mm"] / 2.0


def M(origin_mm, lx=(1, 0, 0), ly=(0, 1, 0), lz=(0, 0, 1)):
    m = tg.CreateMatrix()
    m.SetCoordinateSystem(tg.CreatePoint(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2])),
                         tg.CreateVector(*lx), tg.CreateVector(*ly), tg.CreateVector(*lz))
    return m


def add_occ(ac, filename, origin_mm, name, ground=True, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    path = os.path.join(PARTS, filename)
    occ = ac.Occurrences.Add(path, M(origin_mm, *axes))
    try:
        occ.Name = name
    except Exception as e:
        print("  name warn", name, str(e)[:60])
    if ground:
        try:
            occ.Grounded = True
        except Exception as e:
            print("  ground warn", name, str(e)[:60])
    return occ


def circle_edge(part_doc, radius_mm=None, z_mm=None, tol_r=0.15, tol_z=0.2):
    comp = part_doc.ComponentDefinition
    for e in body_edges(comp):
        try:
            if e.CurveType != 5124:
                continue
            p = e.StartVertex.Point
            z = p.Z * 10.0
            if z_mm is not None and abs(z - z_mm) > tol_z:
                continue
            r = None
            try:
                r = e.Geometry.Radius * 10.0
            except Exception:
                pass
            if radius_mm is not None and (r is None or abs(r - radius_mm) > tol_r):
                continue
            return e
        except Exception:
            pass
    return None


def constraint_health(c):
    try:
        return c.HealthStatus
    except Exception:
        pass
    try:
        return (c.Health, c.Suppressed)
    except Exception:
        return "?"


# ============================================================
# 1) Pump_Assy (local = pump frame: XY gear plane, Z axial 0..T)
# ============================================================
def build_pump_assy():
    print("=== Pump_Assy ===")
    a = new_assembly(app); ac = a.ComponentDefinition
    a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    body = add_occ(ac, "Pump_Body.ipt", (0, 0, 0), "Pump_Body", True)
    rear = add_occ(ac, "Cover_Rear.ipt", (0, 0, -10.0), "Cover_Rear", True)
    front = add_occ(ac, "Cover_Front.ipt", (0, 0, T), "Cover_Front", True)
    # bushings 4x
    bush = {}
    bushing_path = os.path.join(PARTS, "Bushing_Bronze.ipt")
    for tag, x, z0 in [("Rear_Drive", -a2, -10.0), ("Rear_Driven", +a2, -10.0), ("Front_Drive", -a2, T), ("Front_Driven", +a2, T)]:
        bush[tag] = add_occ(ac, "Bushing_Bronze.ipt", (x, 0, z0), "Bushing_" + tag, True)
    # O-rings 2x (CC part native axis X -> assembly Z)
    oax = ((0, 0, 1), (0, 1, 0), (-1, 0, 0))
    add_occ(ac, "O_Ring.ipt", (0, 0, -1.05), "O_Ring_Rear", True, oax)
    add_occ(ac, "O_Ring.ipt", (0, 0, T + 1.05), "O_Ring_Front", True, oax)
    # shaft seal in front cover boss
    add_occ(ac, "Shaft_Seal.ipt", (-a2, 0, T + 10.0), "Shaft_Seal", True)
    # dowel pins
    add_occ(ac, "Dowel_Pin_5x44.ipt", (-(D["Bolt_Column_X_mm"] + 4), -(D["Bolt_Row_Y_mm"] + 14), -9.4), "Dowel_Pin_1", True)
    add_occ(ac, "Dowel_Pin_5x44.ipt", (+(D["Bolt_Column_X_mm"] + 4), +(D["Bolt_Row_Y_mm"] + 14), -9.4), "Dowel_Pin_2", True)
    # gear shafts: same relative transform as the DA generated pair
    rot_drive = -90.0
    cd, sd = math.cos(math.radians(rot_drive)), math.sin(math.radians(rot_drive))
    drive = add_occ(ac, "Gear_Shaft_Drive.ipt", (-a2, 0, 0.1), "Gear_Shaft_Drive", False, ((cd, sd, 0), (-sd, cd, 0), (0, 0, 1)))
    th2 = 180.0 - 180.0 / 14.0 - 90.0   # 77.142857 deg
    c2, s2 = math.cos(math.radians(th2)), math.sin(math.radians(th2))
    driven = add_occ(ac, "Gear_Shaft_Driven.ipt", (+a2, 0, 0.1), "Gear_Shaft_Driven", False, ((c2, s2, 0), (-s2, c2, 0), (0, 0, 1)))
    print("  occurrences", ac.Occurrences.Count)

    # constraints: Insert shaft rear journal to rear bushing bore (coaxial, axial fixed, rotation free)
    p_bush = cast(app.Documents.Open(bushing_path, False), "PartDocument")
    p_drive = cast(app.Documents.Open(os.path.join(PARTS, "Gear_Shaft_Drive.ipt"), False), "PartDocument")
    p_driven = cast(app.Documents.Open(os.path.join(PARTS, "Gear_Shaft_Driven.ipt"), False), "PartDocument")
    constraints = []
    for tag, shaft_occ, part, bx in [("Drive", drive, p_drive, -a2), ("Driven", driven, p_driven, +a2)]:
        be = circle_edge(p_bush, None, 0.0, tol_r=99, tol_z=0.3)
        # choose the bushing bore edge radius ~7.5 (chamfered inner) at z=0; try all circ edges at z=0
        cand_be = []
        for e in body_edges(p_bush.ComponentDefinition):
            try:
                if e.CurveType == 5124 and abs(e.StartVertex.Point.Z * 10.0) < 0.3:
                    r = None
                    try:
                        r = e.Geometry.Radius * 10.0
                    except Exception:
                        pass
                    cand_be.append((r, e))
            except Exception:
                pass
        print("  bushing z0 circle edges:", [(round(r, 2) if r else None) for r, _ in cand_be])
        # prefer radius 7.5 (inner bore edge after 0.5 chamfer)
        b_edge = None
        for r, e in cand_be:
            if r is not None and abs(r - 7.5) < 0.2:
                b_edge = e; break
        if b_edge is None and cand_be:
            b_edge = cand_be[0][1]
        # shaft rear end circle at local z=-10.1
        s_cands = []
        for e in body_edges(part.ComponentDefinition):
            try:
                if e.CurveType == 5124 and abs(e.StartVertex.Point.Z * 10.0 + 10.1) < 0.2:
                    s_cands.append(e)
            except Exception:
                pass
        print("  shaft", tag, "rear circle candidates", len(s_cands))
        if b_edge is not None and s_cands:
            try:
                pr_b = bush["Rear_" + tag].CreateGeometryProxy(b_edge)
                pr_s = shaft_occ.CreateGeometryProxy(s_cands[0])
                c = ac.Constraints.AddInsertConstraint(pr_s, pr_b, False, 0.0)
                c.Name = "Insert_" + tag + "_Shaft_Journal"
                constraints.append(c)
                print("  Insert", tag, "OK", constraint_health(c))
            except Exception as e:
                print("  Insert", tag, "ERR", repr(e)[:180])
        else:
            print("  Insert", tag, "skipped: edges missing")
    # rotation constraint 1:1 reverse between gear shafts (XY origin plane normal = shaft axis Z)
    try:
        wp_d = drive.CreateGeometryProxy(p_drive.ComponentDefinition.WorkPlanes.Item(3))
        wp_n = driven.CreateGeometryProxy(p_driven.ComponentDefinition.WorkPlanes.Item(3))
        rc = ac.Constraints.AddRotateRotateConstraint(wp_d, wp_n, 1, False)
        rc.Name = "Rotation_GearPair_1to1_Reverse"
        constraints.append(rc)
        print("  Rotational constraint OK", constraint_health(rc), "type", rc.Type)
    except Exception as e:
        print("  Rotational constraint ERR", repr(e)[:220])
    # close the referenced part docs (hidden ones) to keep memory low
    for dd in (p_bush, p_drive, p_driven):
        try:
            dd.Close(True)
        except Exception:
            pass
    # ---- hardware: 6 x M6x55 cover through-bolts with washers (both sides) and nuts ----
    z_face = T + 10.0
    bolt_pos = []
    for sx in (-1, 1):
        for yy in (-D["Bolt_Row_Y_mm"], 0.0, D["Bolt_Row_Y_mm"]):
            bolt_pos.append((sx * D["Bolt_Column_X_mm"], yy))
    for k, (bx_, by_) in enumerate(bolt_pos, 1):
        tag = f"{k:02d}"
        # front (outer) washer: +Z, 35.2..36.8
        add_occ(ac, "Washer_M6.ipt", (bx_, by_, z_face), "Washer_Front_" + tag, True, ((0, 0, 1), (1, 0, 0), (0, 1, 0)))
        # bolt: head bearing face at 36.8, shank toward -Z
        add_occ(ac, "Bolt_M6x55.ipt", (bx_, by_, z_face + 1.6), "Bolt_Cover_M6x55_" + tag, True, ((0, 0, -1), (1, 0, 0), (0, -1, 0)))
        # rear washer: -Z, -10.0..-11.6
        add_occ(ac, "Washer_M6.ipt", (bx_, by_, -10.0), "Washer_Rear_" + tag, True, ((0, 0, -1), (1, 0, 0), (0, -1, 0)))
        # rear nut: bearing at -11.6, extends -Z
        add_occ(ac, "Nut_M6.ipt", (bx_, by_, -11.6), "Nut_Cover_M6_" + tag, True, ((0, 0, -1), (1, 0, 0), (0, -1, 0)))
    print("  occurrences with hardware", ac.Occurrences.Count)
    # constraints report
    print("  constraints total", ac.Constraints.Count)
    for c in ac.Constraints:
        print("   ", c.Name, c.Type, constraint_health(c))
    # solver status? save
    save_doc(a, os.path.join(ASSY, "Pump_Assy.iam"))
    info("Pump_Assy", ac)
    # check shaft transforms after constraint solve
    for o in ac.Occurrences:
        if o.Name in ("Gear_Shaft_Drive", "Gear_Shaft_Driven"):
            tr = o.Transformation.Translation
            print("  ", o.Name, "origin mm", round(tr.X * 10, 3), round(tr.Y * 10, 3), round(tr.Z * 10, 3), "grounded", o.Grounded if hasattr(o, 'Grounded') else '?')
    return a


def build_guard_assy():
    print("=== Guard_Assy ===")
    a = new_assembly(app); ac = a.ComponentDefinition; a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    add_occ(ac, "Guard_SheetMetal.ipt", (0, 0, 0), "Guard_SheetMetal", True)
    save_doc(a, os.path.join(ASSY, "Guard_Assy.iam")); info("Guard_Assy", ac)
    a.Close(True)


def build_motor_assy():
    print("=== Motor_Assy ===")
    a = new_assembly(app); ac = a.ComponentDefinition; a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    add_occ(ac, "Motor_Housing.ipt", (0, 0, 0), "Motor_Housing", True)
    add_occ(ac, "Motor_Shaft.ipt", (0, 0, 0), "Motor_Shaft", True)
    save_doc(a, os.path.join(ASSY, "Motor_Assy.iam")); info("Motor_Assy", ac)
    a.Close(True)


def build_coupling_assy():
    print("=== Coupling_Assy ===")
    a = new_assembly(app); ac = a.ComponentDefinition; a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    # local +Z points from pump dog face toward motor; spider z=0..8; pump hub z=-24..0; motor hub z=8..32
    add_occ(ac, "Coupling_Half.ipt", (0, 0, -24.0), "Coupling_Half_Pump", True)
    add_occ(ac, "Coupling_Spider.ipt", (0, 0, 0), "Coupling_Spider", True)
    add_occ(ac, "Coupling_Half.ipt", (0, 0, 32.0), "Coupling_Half_Motor", True, ((-1, 0, 0), (0, 1, 0), (0, 0, -1)))
    # keys: local part x±2.5 y0..5 z0..25; sit on shaft top y=4..9
    add_occ(ac, "Key_5x5x25.ipt", (0, 6.5, -24.4), "Key_Pump_Shaft", True)
    add_occ(ac, "Key_5x5x25.ipt", (0, 6.5, 7.5), "Key_Motor_Shaft", True)
    save_doc(a, os.path.join(ASSY, "Coupling_Assy.iam")); info("Coupling_Assy", ac)
    a.Close(True)


def build_main_assy():
    print("=== Main_Assy ===")
    a = new_assembly(app); ac = a.ComponentDefinition; a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    # base plate local (X, -Zglobal, Y) -> global: X=X, Y=-Zlocal, Z=Ylocal => axes Lx=(1,0,0), Ly=(0,0,-1), Lz=(0,1,0)
    add_occ(ac, "Base_Plate.ipt", (0, 0, 0), "Base_Plate", True, ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    # Pump_Assy: local (X across gears, Y up, Z axial) -> global X=-Zlocal, Y=Ylocal, Z=Xlocal
    pump_path = os.path.join(ASSY, "Pump_Assy.iam")
    guard_path = os.path.join(ASSY, "Guard_Assy.iam")
    motor_path = os.path.join(ASSY, "Motor_Assy.iam")
    coup_path = os.path.join(ASSY, "Coupling_Assy.iam")
    def add_asm(path, origin, name, axes):
        occ = ac.Occurrences.Add(path, M(origin, *axes)); occ.Name = name
        try: occ.Grounded = True
        except Exception as e: print("  ground warn", name, str(e)[:60])
        return occ
    add_asm(pump_path, (0, 70, 0), "Pump_Assy", ((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
    add_asm(guard_path, (-118, 88, -17.5), "Guard_Assy", ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    add_asm(coup_path, (-68, 70, -17.5), "Coupling_Assy", ((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
    add_asm(motor_path, (-200, 70, -17.5), "Motor_Assy", ((0, 0, -1), (0, 1, 0), (1, 0, 0)))

    # ---- base mounting hardware (Content Center ISO parts, placed through slotted/hole patterns) ----
    DOWN = ((0, -1, 0), (1, 0, 0), (0, 0, 1))       # local +X (bolt axis) -> global -Y
    UP = ((0, 1, 0), (1, 0, 0), (0, 0, -1))         # local +X -> global +Y

    def mount_set(kind, idx, x, z, y_top, bolt_file, washer_file, nut_file, washer_t):
        t = f"{kind}_{idx:02d}"
        # top washer (sits on top of foot/flange)
        add_occ(ac, washer_file, (x, y_top, z), "Washer_Top_" + t, True, UP)
        # bolt: bearing face on top washer, shank downward
        add_occ(ac, bolt_file, (x, y_top + washer_t, z), "Bolt_" + t, True, DOWN)
        # washer under base plate (Y -t..0) and nut below it
        add_occ(ac, washer_file, (x, -washer_t, z), "Washer_Bottom_" + t, True, UP)
        add_occ(ac, nut_file, (x, -washer_t, z), "Nut_" + t, True, DOWN)

    # pump feet (4 x M8x30): global X = -6.6 / -18.6, Z = +72.0 / -72.0, foot top Y=16
    k = 0
    for xp in (-6.6, -18.6):
        for zp in (72.0, -72.0):
            k += 1
            mount_set("Pump_M8x30", k, xp, zp, 16.0, "Bolt_M8x30.ipt", "Washer_M8.ipt", "Nut_M8.ipt", 1.6)
    # motor feet (4 x M8x45): global X=-225/-305, Z=+28.5/-63.5, foot top Y=30
    k = 0
    for xm in (-225.0, -305.0):
        for zm in (28.5, -63.5):
            k += 1
            mount_set("Motor_M8x45", k, xm, zm, 30.0, "Bolt_M8x45.ipt", "Washer_M8.ipt", "Nut_M8.ipt", 1.6)
    # guard mounting (8 x M5x25): X -181,-145,-91,-55 ; Z +27.5 / -62.5 ; flange top Y=12
    k = 0
    for xg in (-181.0, -145.0, -91.0, -55.0):
        for zg in (27.5, -62.5):
            k += 1
            mount_set("Guard_M5x25", k, xg, zg, 12.0, "Bolt_M5x25.ipt", "Washer_M5.ipt", "Nut_M5.ipt", 1.0)
    print("  top-level occurrences with hardware:", ac.Occurrences.Count)

    save_doc(a, os.path.join(ASSY, "Main_Assy.iam")); info("Main_Assy", ac)
    print("  occ:", [(ac.Occurrences.Item(i).Name, ac.Occurrences.Item(i).Grounded) for i in range(1, ac.Occurrences.Count + 1)])
    return a


close_all(app, skip_save=True)
a = build_pump_assy()
a.Close(True)
build_guard_assy()
build_motor_assy()
build_coupling_assy()
m = build_main_assy()
try:
    iso_view(app, (1.2, -1.2, 1.0)); save_view_image(app, os.path.join(WORK, "Main_Assy.png"), 1600, 1000)
except Exception as e:
    print("preview warn", str(e)[:120])
print("ASSEMBLIES DONE")
