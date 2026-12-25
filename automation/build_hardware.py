import sys, shutil, os
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

FAMS = {
    "ISO4017": "v3#6c8b8a70-07b3-4beb-895c-5db52ec59420#",
    "ISO7089": "v3#d26e20b7-f914-4cdd-ba3d-6bcc513c92c1#",
    "ISO4032": "v3#c90a7303-59ad-4b05-ae52-44d8c82d27b0#",
}


def rows_of(cid):
    f = app.ContentCenter.GetContentObject(cid, '')
    cols = f.TableColumns
    names = [cols.Item(i).InternalName for i in range(1, cols.Count + 1)]
    out = []
    for i in range(1, f.TableRows.Count + 1):
        r = f.TableRows.Item(i)
        d = {}
        for j, nm in enumerate(names, 1):
            try:
                v = r.Item(j)
                if hasattr(v, 'Value'): v = v.Value
                d[nm] = str(v)
            except Exception:
                d[nm] = ''
        out.append((i, r, d))
    return f, out


def find_member(fam, filters):
    f, rows = rows_of(FAMS[fam])
    for idx, row, d in rows:
        ok = True
        for k, v in filters.items():
            dv = d.get(k, '')
            try:
                if abs(float(dv) - float(v)) > 1e-6:
                    ok = False; break
            except Exception:
                if str(v).lower() not in dv.lower():
                    ok = False; break
        if ok:
            return f, idx, row, d
    raise KeyError(f"no row {fam} {filters}")


def make_member(tag, fam, filters, out_name):
    f, idx, row, d = find_member(fam, filters)
    res = f.CreateMember(row)
    src = res[0] if isinstance(res, (tuple, list)) else res
    print(tag, fam, "row", idx, "cid", row.ContentIdentifier, "designation", d.get('SIZE'), "file", src)
    dst = os.path.join(PARTS, out_name + ".ipt")
    if os.path.exists(src) and os.path.abspath(src).lower() != os.path.abspath(dst).lower():
        shutil.copyfile(src, dst)
    return dst, d


close_all(app, skip_save=True)
specs = [
    ("Bolt_M6x55", "ISO4017", {"NND": 6, "NLG": 55}, "GP-201"),
    ("Bolt_M8x30", "ISO4017", {"NND": 8, "NLG": 30}, "GP-202"),
    ("Bolt_M8x45", "ISO4017", {"NND": 8, "NLG": 45}, "GP-203"),
    ("Bolt_M5x25", "ISO4017", {"NND": 5, "NLG": 25}, "GP-204"),
    ("Washer_M6", "ISO7089", {"NND": 6}, "GP-205"),
    ("Washer_M8", "ISO7089", {"NND": 8}, "GP-206"),
    ("Washer_M5", "ISO7089", {"NND": 5}, "GP-207"),
    ("Nut_M6", "ISO4032", {"NND": 6}, "GP-208"),
    ("Nut_M8", "ISO4032", {"NND": 8}, "GP-209"),
    ("Nut_M5", "ISO4032", {"NND": 5}, "GP-210"),
]
meta = {}
for name, fam, filt, partno in specs:
    dst, d = make_member(name, fam, filt, name)
    # open and inspect geometry
    doc = cast(app.Documents.Open(dst, True), "PartDocument"); comp = doc.ComponentDefinition
    rb = comp.RangeBox
    bbox = [round(v * 10, 3) for v in (rb.MinPoint.X, rb.MaxPoint.X, rb.MinPoint.Y, rb.MaxPoint.Y, rb.MinPoint.Z, rb.MaxPoint.Z)]
    print("   bbox mm", bbox, "vol", round(comp.MassProperties.Volume, 4), "mass", round(comp.MassProperties.Mass, 5), "mat", comp.Material.Name)
    meta[name] = {"file": dst, "spec": fam, "filters": filt, "partno": partno, "designation": d.get('SIZE'), "bbox_mm": bbox, "material": comp.Material.Name}
    doc.Close(True)
write_json("hardware_meta.json", meta)
print("HARDWARE GENERATED")
