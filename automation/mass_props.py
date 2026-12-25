from inv_helpers import *
import os, json, csv
from collections import defaultdict

ROOT = r'<REPO_ROOT>'
close_all(app, skip_save=True)
a = cast(app.Documents.Open(os.path.join(ROOT, '03_Assemblies', 'Main_Assy.iam'), True), 'AssemblyDocument')
ac = a.ComponentDefinition

# map part file path -> dict
parts = {}
def walk(occ_list, prefix=''):
    for i in range(1, occ_list.Count + 1):
        o = occ_list.Item(i)
        try:
            path = o.ReferencedDocumentDescriptor.FullDocumentName
        except Exception:
            path = ''
        try:
            subs = o.SubOccurrences
        except Exception:
            subs = None
        if subs is not None and subs.Count > 0:
            walk(subs, prefix + o.Name + '/')
        else:
            name = os.path.splitext(os.path.basename(path))[0]
            d = parts.setdefault(path, {'file': path, 'name': name, 'count': 0, 'unit_mass': None, 'material': '', 'partno': '', 'desc': ''})
            d['count'] += 1
            if d['unit_mass'] is None:
                try:
                    d['unit_mass'] = float(o.MassProperties.Mass)
                except Exception:
                    try:
                        doc = cast(app.Documents.Open(path, False), 'PartDocument'); d['unit_mass'] = float(doc.ComponentDefinition.MassProperties.Mass); doc.Close(True)
                    except Exception as e:
                        d['unit_mass'] = 0.0
                try:
                    doc = cast(app.Documents.Open(path, False), 'PartDocument'); comp = doc.ComponentDefinition
                    d['material'] = comp.Material.Name
                    ps = doc.PropertySets.Item('Design Tracking Properties')
                    d['partno'] = ps.Item('Part Number').Value; d['desc'] = ps.Item('Description').Value
                    doc.Close(True)
                except Exception as e:
                    pass

walk(ac.Occurrences)
rows = []
for p, d in sorted(parts.items(), key=lambda kv: kv[1]['name']):
    rows.append({'name': d['name'], 'qty': d['count'], 'unit_mass_kg': round(d['unit_mass'] or 0, 6), 'total_mass_kg': round((d['unit_mass'] or 0) * d['count'], 6),
                 'material': d['material'], 'partno': d['partno'], 'description': d['desc']})
total = round(float(ac.MassProperties.Mass), 6)
com = ac.MassProperties.CenterOfMass
data = {'assembly_mass_kg': total, 'assembly_volume_cm3': round(float(ac.MassProperties.Volume), 3),
        'center_of_mass_cm': [round(com.X, 3), round(com.Y, 3), round(com.Z, 3)],
        'sum_of_rows_kg': round(sum(r['total_mass_kg'] for r in rows), 6), 'unique_parts': len(rows), 'rows': rows}
os.makedirs(os.path.join(ROOT, '06_Analysis'), exist_ok=True)
with open(os.path.join(ROOT, '06_Analysis', 'mass_properties.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
with open(os.path.join(ROOT, '06_Analysis', 'mass_properties.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['name', 'qty', 'unit_mass_kg', 'total_mass_kg', 'material', 'partno', 'description']); w.writeheader(); w.writerows(rows)
print('MASS total', total, 'sum rows', data['sum_of_rows_kg'], 'unique', len(rows))
for r in rows:
    print(f"  {r['name']:24s} qty {r['qty']:2d} unit {r['unit_mass_kg']:.5f} total {r['total_mass_kg']:.5f} {r['material']}")
try:
    iso_view(app, (-1.5, 1.0, 1.1), up=(0, 1, 0)); save_view_image(app, r'<WORKSPACE>\work\gear_pump\Main_Assy.png', 1600, 1000)
    print('image saved')
except Exception as e:
    print('preview err', str(e)[:120])
