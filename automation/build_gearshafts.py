import sys, shutil
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

DD = load_design(); D = DD["derived"]; IN = DD["inputs"]
REAR_EXT = 10.1          # local z below gear (rear cover + 0.1 clearance)
DRIVE_TIP = 69.0         # local z at drive shaft tip (assembly 69.1 from gear origin at 0.1)
DRIVEN_TIP = 35.1        # flush with front cover outer face (assembly 35.2)
KEY_Z_CENTER = 56.0
KEY_LEN = IN["Key_Length_mm"]; KEY_W = IN["Key_Width_mm"]; KEY_DEPTH = IN["Key_Shaft_Depth_mm"]
print("Gear shafts:", "drive tip", DRIVE_TIP, "driven tip", DRIVEN_TIP, "key center", KEY_Z_CENTER)


def build_gear_shaft(seed_name, out_name, partno, desc, is_drive):
    seed = os.path.join(WORK, "da_generated", seed_name)
    out = os.path.join(PARTS, out_name + ".ipt")
    shutil.copyfile(seed, out)
    doc = open_doc(app, out, True); doc = cast(doc, "PartDocument")
    # activate
    try:
        doc.Activate()
    except Exception:
        pass
    comp = doc.ComponentDefinition
    doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
    set_material(comp, "Steel, Alloy")
    info("seed " + out_name, comp)
    # shafts D14 on both sides of gear (z=0..25)
    sk = add_sketch(comp, "XY", "Shaft_Front_Journal")
    circle_mm(app, sk, 0, 0, IN["Shaft_Dia_mm"])
    tip = DRIVE_TIP if is_drive else DRIVEN_TIP
    f = extrude_mm(comp, sk, tip, "join", "positive"); f.Name = "Shaft_Positive_D14g6"
    sk = add_sketch(comp, "XY", "Shaft_Rear_Journal")
    circle_mm(app, sk, 0, 0, IN["Shaft_Dia_mm"])
    f = extrude_mm(comp, sk, REAR_EXT, "join", "negative"); f.Name = "Shaft_Rear_D14g6"
    info("with shaft", comp)
    if is_drive:
        # keyway 5 x 3.0 depth, length 25 on the local -X side of the shaft.
        # The drive gear is rotated -90 deg about Z in Pump_Assy to mesh with the driven gear
        # (same relative pose as the DA pair), which brings this keyway to the +Y (top) side.
        wp = offset_workplane(comp, "YZ", -IN["Shaft_Dia_mm"] / 2.0, "WP_Keyway_Side_Xminus7")
        sk = add_sketch(comp, wp, "Keyway_5x25")
        # YZ sketch: local x -> +Y, local y -> +Z. width along Y, length along Z.
        rect_mm(app, sk, 0.0, KEY_Z_CENTER, KEY_W, KEY_LEN)
        f = extrude_mm(comp, sk, KEY_DEPTH, "cut", "positive"); f.Name = "Keyway_5N9_L25_Depth3"
        info("with keyway", comp)
    hide_work(comp)
    set_iprops(doc, partno, desc, material="Steel, Alloy", title=out_name.replace("_", " "))
    doc.Save()
    export_file(app, doc, os.path.join(EXCH, out_name + ".step"))
    rec = {"part": out_name, "file": doc.FullFileName, "material": comp.Material.Name, "drive": is_drive, **info("FINAL " + out_name, comp)}
    # list features for evidence
    try:
        rec["features"] = [(comp.Features.Item(i).Name, comp.Features.Item(i).Type) for i in range(1, comp.Features.Count + 1)]
    except Exception:
        pass
    write_json("info_" + out_name + ".json", rec)
    try:
        iso_view(app, (1.3, -1.0, 0.8)); save_view_image(app, os.path.join(WORK, out_name + ".png"), 1500, 900)
    except Exception as e:
        print("preview warn", str(e)[:100])
    doc.Close(True)
    return rec


close_all(app, skip_save=True)
build_gear_shaft("DA_Gear_Drive_seed.ipt", "Gear_Shaft_Drive", "GP-104", "Drive Gear-Shaft - m2.5 z14 20deg b25 - 42CrMo4 (DA Spur Gear)", True)
build_gear_shaft("DA_Gear_Driven_seed.ipt", "Gear_Shaft_Driven", "GP-105", "Driven Gear-Shaft - m2.5 z14 20deg b25 - 42CrMo4 (DA Spur Gear)", False)
