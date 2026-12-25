from inv_helpers import *
import json, os

close_all(app, skip_save=True)
OUT = r'<REPO_ROOT>'
report = {}
for name in ["Pump_Assy", "Coupling_Assy", "Motor_Assy", "Main_Assy"]:
    path = os.path.join(OUT, "03_Assemblies", name + ".iam")
    a = cast(app.Documents.Open(path, True), "AssemblyDocument")
    ac = a.ComponentDefinition
    col = app.TransientObjects.CreateObjectCollection()
    for i in range(1, ac.Occurrences.Count + 1):
        col.Add(ac.Occurrences.Item(i))
    items = []
    try:
        res = ac.AnalyzeInterference(col, None)
        print(f"=== {name}: interference count {res.Count}")
        for i in range(1, res.Count + 1):
            r = res.Item(i)
            try:
                n1 = r.OccurrenceOne.Name; n2 = r.OccurrenceTwo.Name
            except Exception as e:
                n1 = n2 = "?"
            vol = getattr(r, 'Volume', None)
            try:
                vol_mm3 = vol * 1000.0
            except Exception:
                vol_mm3 = None
            print("  ", i, n1, "<->", n2, "vol_cm3", vol, "vol_mm3", None if vol_mm3 is None else round(vol_mm3, 3))
            items.append({"one": n1, "two": n2, "volume_cm3": vol, "volume_mm3": None if vol_mm3 is None else round(vol_mm3, 3)})
    except Exception as e:
        print(f"=== {name}: ERR {repr(e)[:200]}")
        items.append({"error": repr(e)[:200]})
    report[name] = {"count": len(items), "items": items}
    a.Close(True)
with open(os.path.join(OUT, "06_Analysis", "interference_raw.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("DONE")
