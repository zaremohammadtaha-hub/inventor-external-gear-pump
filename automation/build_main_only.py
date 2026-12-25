import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

DD = load_design(); D = DD["derived"]; IN = DD["inputs"]


def M(origin_mm, lx=(1, 0, 0), ly=(0, 1, 0), lz=(0, 0, 1)):
    m = tg.CreateMatrix()
    m.SetCoordinateSystem(tg.CreatePoint(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2])),
                         tg.CreateVector(*lx), tg.CreateVector(*ly), tg.CreateVector(*lz))
    return m


def add_occ(ac, filename, origin_mm, name, ground=True, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    path = filename if os.path.isabs(filename) else os.path.join(PARTS, filename)
    occ = ac.Occurrences.Add(path, M(origin_mm, *axes))
    try: occ.Name = name
    except Exception as e: print("  name warn", name, str(e)[:60])
    if ground:
        try: occ.Grounded = True
        except Exception as e: print("  ground warn", name, str(e)[:60])
    return occ


close_all(app, skip_save=True)
print("=== Main_Assy (fresh) ===")
a = new_assembly(app); ac = a.ComponentDefinition; a.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
add_occ(ac, "Base_Plate.ipt", (0, 0, 0), "Base_Plate", True, ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
add_occ(ac, os.path.join(ASSY, "Pump_Assy.iam"), (0, 70, 0), "Pump_Assy", True, ((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
add_occ(ac, os.path.join(ASSY, "Guard_Assy.iam"), (-118, 88, -17.5), "Guard_Assy", True, ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
add_occ(ac, os.path.join(ASSY, "Coupling_Assy.iam"), (-68, 70, -17.5), "Coupling_Assy", True, ((0, 0, 1), (0, 1, 0), (-1, 0, 0)))
add_occ(ac, os.path.join(ASSY, "Motor_Assy.iam"), (-200, 70, -17.5), "Motor_Assy", True, ((0, 0, -1), (0, 1, 0), (1, 0, 0)))
print("  subassemblies added")
save_doc(a, os.path.join(ASSY, "Main_Assy.iam"))

DOWN = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
UP = ((0, 1, 0), (1, 0, 0), (0, 0, -1))


def mount_set(kind, idx, x, z, y_top, bolt_file, washer_file, nut_file, washer_t):
    t = f"{kind}_{idx:02d}"
    add_occ(ac, washer_file, (x, y_top, z), "Washer_Top_" + t, True, UP)
    add_occ(ac, bolt_file, (x, y_top + washer_t, z), "Bolt_" + t, True, DOWN)
    add_occ(ac, washer_file, (x, -washer_t, z), "Washer_Bottom_" + t, True, UP)
    add_occ(ac, nut_file, (x, -washer_t, z), "Nut_" + t, True, DOWN)


# pump feet (4 x M8x30): global X = -18.6 / -6.6, Z = +72.0 / -72.0, foot top Y=16
k = 0
for xp in (-0.6, -24.6):
    for zp in (72.0, -72.0):
        k += 1; mount_set("Pump_M8x30", k, xp, zp, 16.0, "Bolt_M8x30.ipt", "Washer_M8.ipt", "Nut_M8.ipt", 1.6)
print("  pump mounts added")
k = 0
for xm in (-225.0, -305.0):
    for zm in (28.5, -63.5):
        k += 1; mount_set("Motor_M8x45", k, xm, zm, 30.05, "Bolt_M8x45.ipt", "Washer_M8.ipt", "Nut_M8.ipt", 1.6)
print("  motor mounts added")
k = 0
for xg in (-181.0, -145.0, -91.0, -55.0):
    for zg in (27.5, -62.5):
        k += 1; mount_set("Guard_M5x25", k, xg, zg, 12.05, "Bolt_M5x25.ipt", "Washer_M5.ipt", "Nut_M5.ipt", 1.0)
print("  guard mounts added; occurrences", ac.Occurrences.Count)
try:
    save_doc(a, os.path.join(ASSY, "Main_Assy.iam"))
except Exception as e:
    print("  first save warn:", str(e)[:80])
    save_doc(a, os.path.join(ASSY, "Main_Assy_tmp.iam"))
    save_doc(a, os.path.join(ASSY, "Main_Assy.iam"))
info("Main_Assy", ac)
try:
    iso_view(app, (-1.4, 1.0, 1.2), up=(0, 1, 0)); save_view_image(app, os.path.join(WORK, "Main_Assy.png"), 1600, 1000)
except Exception as e:
    print("preview warn", str(e)[:120])
print("MAIN DONE")
