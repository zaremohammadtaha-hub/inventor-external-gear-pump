from inv_helpers import *
import os, time, sys
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *

close_all(app, skip_save=True)
a = cast(app.Documents.Open(os.path.join(ASSY, 'Main_Assy.iam'), True), 'AssemblyDocument')
ac = a.ComponentDefinition
groups = [
    ('Pump', ('Pump_Assy', 'Bolt_Pump', 'Washer_Top_Pump', 'Washer_Bottom_Pump', 'Nut_Pump'), (35.0, 135.0, 25.0)),
    ('Guard', ('Guard_Assy', 'Bolt_Guard', 'Washer_Top_Guard', 'Washer_Bottom_Guard', 'Nut_Guard'), (-25.0, 250.0, 0.0)),
    ('Coupling', ('Coupling_Assy',), (-70.0, 150.0, 0.0)),
    ('Motor', ('Motor_Assy', 'Bolt_Motor', 'Washer_Top_Motor', 'Washer_Bottom_Motor', 'Nut_Motor'), (-150.0, 105.0, 0.0)),
]
# explode (add offsets)
for gname, prefixes, (dx, dy, dz) in groups:
    for o in ac.Occurrences:
        if any(o.Name == p or o.Name.startswith(p + '_') for p in prefixes):
            m = o.Transformation
            m.SetTranslation(tg.CreateVector(dx / 10.0, dy / 10.0, dz / 10.0), False)
            o.Transformation = m
# set fixed camera on exploded state
try:
    iso_view(app, (-1.6, 1.3, 1.3), up=(0, 1, 0))
    save_view_image(app, os.path.join(PRES, 'Snapshots', 'Snapshot_01_Exploded.png'), 1920, 1080)
except Exception as e:
    print('snapshot1 err', str(e)[:100])
frames = os.path.join(WORK, 'frames'); os.makedirs(frames, exist_ok=True)
for f in os.listdir(frames): os.remove(os.path.join(frames, f))
N = 72
# frame 0 (exploded)
for f in range(0, N + 1):
    if f > 0:
        for gname, prefixes, (dx, dy, dz) in groups:
            vx, vy, vz = -dx / N / 10.0, -dy / N / 10.0, -dz / N / 10.0
            for o in ac.Occurrences:
                if any(o.Name == p or o.Name.startswith(p + '_') for p in prefixes):
                    m = o.Transformation
                    m.SetTranslation(tg.CreateVector(vx, vy, vz), False)
                    o.Transformation = m
        app.ActiveView.Update()
    p = os.path.join(frames, f'f_{f:03d}.png')
    save_view_image(app, p, 1920, 1080)
    if f % 12 == 0: print('frame', f)
# final assembled snapshot (camera as set)
try:
    save_view_image(app, os.path.join(PRES, 'Snapshots', 'Snapshot_02_Assembled.png'), 1920, 1080)
except Exception as e:
    print('snapshot2 err', str(e)[:100])
a.Close(True)
print('FRAMES DONE', len(os.listdir(frames)))
