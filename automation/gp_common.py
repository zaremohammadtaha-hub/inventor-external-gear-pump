"""Common helpers for Gear Pump build scripts (run through inventor_bridge.run)."""
import os, sys, json, math, time
from inv_helpers import *

ROOT = r"<WORKSPACE>"
OUT = os.path.join(ROOT, "output", "gear_pump")
PARTS = os.path.join(OUT, "02_Parts")
ASSY = os.path.join(OUT, "03_Assemblies")
PRES = os.path.join(OUT, "04_Presentation")
DRAW = os.path.join(OUT, "05_Drawings")
ANAL = os.path.join(OUT, "06_Analysis")
REPORT = os.path.join(OUT, "07_Report")
EXCH = os.path.join(OUT, "08_Exchange")
WORK = os.path.join(ROOT, "work", "gear_pump")
DESIGN = os.path.join(OUT, "01_Design")
PARAM_DOC = os.path.join(DESIGN, "Pump_Params.ipt")
for _d in (OUT, PARTS, ASSY, PRES, DRAW, ANAL, REPORT, EXCH, WORK, DESIGN):
    os.makedirs(_d, exist_ok=True)
for _sd in ("Renders", "Frames", "Snapshots"):
    os.makedirs(os.path.join(PRES, _sd), exist_ok=True)


def load_design():
    with open(os.path.join(DESIGN, "design_calc.json"), encoding="utf-8") as f:
        return json.load(f)


def set_material(comp_or_doc, name):
    doc = comp_or_doc if hasattr(comp_or_doc, "Materials") else comp_or_doc.Document
    for m in doc.Materials:
        if m.Name.lower() == name.lower():
            comp = doc.ComponentDefinition if hasattr(doc, "ComponentDefinition") else comp_or_doc
            comp.Material = m
            return m.Name
    # fallback substring
    for m in doc.Materials:
        if name.lower() in m.Name.lower():
            doc.ComponentDefinition.Material = m
            return m.Name
    raise KeyError("material not found: " + name)


def set_iprops(doc, partno, desc, designer="OpenCode AI CAD Engineer", material="", title=None, rev="A"):
    sets = {
        "Inventor Summary Information": {"Title": title or desc, "Author": designer, "Revision Number": rev, "Comments": "Gear Pump Project - Inventor 2027"},
        "Design Tracking Properties": {"Part Number": partno, "Description": desc, "Designer": designer, "Material": material, "Revision": rev},
    }
    for sn, pairs in sets.items():
        try:
            ps = doc.PropertySets.Item(sn)
            for k, v in pairs.items():
                try:
                    ps.Item(k).Value = v
                except Exception as e:
                    print("  iprop warn", sn, k, str(e)[:60])
        except Exception as e:
            print("  ipropset warn", sn, str(e)[:60])


def pbox(comp, unit=10.0):
    rb = comp.RangeBox
    return {"min": [round(rb.MinPoint.X * unit, 3), round(rb.MinPoint.Y * unit, 3), round(rb.MinPoint.Z * unit, 3)],
            "max": [round(rb.MaxPoint.X * unit, 3), round(rb.MaxPoint.Y * unit, 3), round(rb.MaxPoint.Z * unit, 3)]}


def add_rounded_rect(app, sk, cx, cy, w, h, r):
    """Closed rounded rectangle centred (cx,cy), width w, height h, radius r (mm).
    Built as a connected chain: line -> arc -> line -> ... sharing endpoints."""
    x0, x1 = cx - w / 2.0, cx + w / 2.0
    y0, y1 = cy - h / 2.0, cy + h / 2.0
    r = min(r, w / 2.0, h / 2.0)
    def P(x, y):
        return app.TransientGeometry.CreatePoint2d(mm(x), mm(y))
    lines, arcs = [], []
    # bottom line
    lines.append(sk.SketchLines.AddByTwoPoints(P(x0 + r, y0), P(x1 - r, y0)))
    # bottom-right arc
    a = sk.SketchArcs.AddByCenterStartEndPoint(P(x1 - r, y0 + r), lines[-1].EndSketchPoint, P(x1, y0 + r), False); arcs.append(a)
    # right line
    lines.append(sk.SketchLines.AddByTwoPoints(arcs[-1].EndSketchPoint, P(x1, y1 - r)))
    # top-right arc
    a = sk.SketchArcs.AddByCenterStartEndPoint(P(x1 - r, y1 - r), lines[-1].EndSketchPoint, P(x1 - r, y1), False); arcs.append(a)
    # top line
    lines.append(sk.SketchLines.AddByTwoPoints(arcs[-1].EndSketchPoint, P(x0 + r, y1)))
    # top-left arc
    a = sk.SketchArcs.AddByCenterStartEndPoint(P(x0 + r, y1 - r), lines[-1].EndSketchPoint, P(x0, y1 - r), False); arcs.append(a)
    # left line
    lines.append(sk.SketchLines.AddByTwoPoints(arcs[-1].EndSketchPoint, P(x0, y0 + r)))
    # bottom-left arc
    a = sk.SketchArcs.AddByCenterStartEndPoint(P(x0 + r, y0 + r), lines[-1].EndSketchPoint, P(x0 + r, y0), False); arcs.append(a)
    try:
        sk.GeometricConstraints.AddCoincident(arcs[-1].EndSketchPoint, lines[0].StartSketchPoint)
    except Exception as e:
        print("  rounded_rect close warn", str(e)[:80])
    return lines, arcs


def add_closed_slot(app, sk, cx, cy, length, width, horizontal=True):
    """Slot wrapping helper using inv_helpers.slot_mm."""
    return slot_mm(app, sk, cx, cy, length, width, horizontal)


def make_part_from_sketch(app, comp, sk, dist_mm, op="join", direction="positive", name=None):
    f = extrude_mm(comp, sk, dist_mm, op, direction)
    if name:
        try:
            f.Name = name
        except Exception:
            pass
    return f


def link_params(doc, path=None):
    """Shared parameters are kept in Pump_Params.ipt as the single source of truth.
    Geometry scripts read the derived JSON (generated from the same formulas) and build
    parts deterministically; no external derived-parameter link is embedded in every part
    (this keeps part files stand-alone and avoids stale-link prompts after re-saving the
    master parameter document)."""
    return True, []


def hide_work(comp):
    try:
        for i in range(1, comp.WorkPlanes.Count + 1):
            try:
                comp.WorkPlanes.Item(i).Visible = False
            except Exception:
                pass
    except Exception:
        pass
    try:
        for i in range(1, comp.Sketches.Count + 1):
            try:
                comp.Sketches.Item(i).Visible = False
            except Exception:
                pass
    except Exception:
        pass


def write_json(name, data):
    p = os.path.join(WORK, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return p


def info(tag, comp):
    b = pbox(comp)
    try:
        vol = comp.MassProperties.Volume
    except Exception:
        vol = None
    try:
        mass = comp.MassProperties.Mass
    except Exception:
        mass = None
    print(f"[{tag}] bodies={comp.SurfaceBodies.Count} vol_cm3={vol} mass_kg={mass} bbox_mm={b}")
    return {"bodies": comp.SurfaceBodies.Count, "volume_cm3": vol, "mass_kg": mass, "bbox_mm": b}
