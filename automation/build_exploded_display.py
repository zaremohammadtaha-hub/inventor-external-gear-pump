from inv_helpers import *
import os, sys
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *
from collections import defaultdict

close_all(app, skip_save=True)
src = os.path.join(ASSY, 'Main_Assy.iam')
dst = os.path.join(ASSY, 'Exploded_Display.iam')
if os.path.exists(dst): os.remove(dst)
a = cast(app.Documents.Open(src, True), 'AssemblyDocument')
ac = a.ComponentDefinition
try:
    a.SaveAs(dst, False); print('saved copy', dst)
except Exception as e:
    print('saveas err', str(e)[:120])

groups = [
    ('Pump', ('Pump_Assy', 'Bolt_Pump', 'Washer_Top_Pump', 'Washer_Bottom_Pump', 'Nut_Pump'), (35.0, 135.0, 25.0)),
    ('Guard', ('Guard_Assy', 'Bolt_Guard', 'Washer_Top_Guard', 'Washer_Bottom_Guard', 'Nut_Guard'), (-25.0, 250.0, 0.0)),
    ('Coupling', ('Coupling_Assy',), (-70.0, 150.0, 0.0)),
    ('Motor', ('Motor_Assy', 'Bolt_Motor', 'Washer_Top_Motor', 'Washer_Bottom_Motor', 'Nut_Motor'), (-150.0, 105.0, 0.0)),
]
for gname, prefixes, (dx, dy, dz) in groups:
    n = 0
    for o in ac.Occurrences:
        if any(o.Name == p or o.Name.startswith(p + '_') for p in prefixes):
            m = o.Transformation
            try:
                m.SetTranslation(tg.CreateVector(dx / 10.0, dy / 10.0, dz / 10.0), False)
                o.Transformation = m
            except Exception as e:
                print(' shift err', o.Name, str(e)[:100])
            n += 1
    print(gname, 'shifted', n)
# print group origins to verify
for o in ac.Occurrences:
    if o.Name in ('Base_Plate', 'Pump_Assy', 'Guard_Assy', 'Coupling_Assy', 'Motor_Assy'):
        t = o.Transformation.Translation
        print(' ', o.Name, round(t.X * 10, 1), round(t.Y * 10, 1), round(t.Z * 10, 1))
out = os.path.join(ASSY, 'Exploded_Display.iam')
try:
    a.SaveAs(out, False)
    print('saved final', out, os.path.getsize(out))
except Exception as e:
    print('final save err', str(e)[:120])
try:
    iso_view(app, (-1.5, 1.2, 1.2), up=(0, 1, 0)); save_view_image(app, os.path.join(WORK, 'Exploded_Display.png'), 1600, 1000)
    print('image ok')
except Exception as e:
    print('img err', str(e)[:100])
