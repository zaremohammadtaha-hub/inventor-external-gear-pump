from inv_helpers import *
import os, sys, time, math, json
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *

close_all(app, skip_save=True)
a = cast(app.Documents.Open(os.path.join(ASSY, 'Main_Assy.iam'), True), 'AssemblyDocument')
ac = a.ComponentDefinition
FPS = 15; T_TOTAL = 16.0; NF = int(round(FPS * T_TOTAL))
frames_dir = os.path.join(WORK, 'frames_v2'); os.makedirs(frames_dir, exist_ok=True)
for f in os.listdir(frames_dir):
    try: os.remove(os.path.join(frames_dir, f))
    except Exception: pass

# category definitions: name, occurrence prefixes, group offset, group window (t0,t1), hardware extra Y, hardware lowering window (t0,t1)
CATS = [
    ('pump', ('Pump_Assy',), (35.0, 135.0, 25.0), (0.5, 4.5), 0.0, None),
    ('pump_hw', ('Bolt_Pump', 'Washer_Top_Pump', 'Washer_Bottom_Pump', 'Nut_Pump'), (35.0, 135.0, 25.0), (0.5, 4.5), 60.0, (11.4, 13.2)),
    ('coupling', ('Coupling_Assy',), (-70.0, 150.0, 0.0), (4.0, 7.0), 0.0, None),
    ('motor', ('Motor_Assy',), (-150.0, 105.0, 0.0), (6.2, 9.8), 0.0, None),
    ('motor_hw', ('Bolt_Motor', 'Washer_Top_Motor', 'Washer_Bottom_Motor', 'Nut_Motor'), (-150.0, 105.0, 0.0), (6.2, 9.8), 60.0, (11.8, 13.6)),
    ('guard', ('Guard_Assy',), (-25.0, 250.0, 0.0), (9.0, 12.8), 0.0, None),
    ('guard_hw', ('Bolt_Guard', 'Washer_Top_Guard', 'Washer_Bottom_Guard', 'Nut_Guard'), (-25.0, 250.0, 0.0), (9.0, 12.8), 60.0, (12.8, 14.6)),
]


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def ease(t, w):
    if w is None:
        return 1.0
    return smooth((t - w[0]) / (w[1] - w[0]))


def target_offset(cat, t):
    name, prefixes, goff, gw, extraY, hw = cat
    e1 = ease(t, gw)
    ox = goff[0] * (1.0 - e1); oy = goff[1] * (1.0 - e1); oz = goff[2] * (1.0 - e1)
    if extraY:
        e2 = ease(t, hw)
        oy += extraY * (1.0 - e2)
    return (ox, oy, oz)

# collect occurrences per category
occ_map = {}
for cat in CATS:
    name, prefixes, *_ = cat
    lst = []
    for o in ac.Occurrences:
        if any(o.Name == p or o.Name.startswith(p + '_') for p in prefixes):
            lst.append(o)
    occ_map[name] = lst
    print('category', name, 'occurrences', len(lst))
applied = {name: (0.0, 0.0, 0.0) for name in occ_map}


def apply_targets(t):
    for cat in CATS:
        name = cat[0]
        if not occ_map[name]:
            continue
        tx, ty, tz = target_offset(cat, t)
        cx, cy, cz = applied[name]
        dx, dy, dz = tx - cx, ty - cy, tz - cz
        if abs(dx) + abs(dy) + abs(dz) > 1e-9:
            for o in occ_map[name]:
                m = o.Transformation
                m.SetTranslation(tg.CreateVector(dx / 10.0, dy / 10.0, dz / 10.0), False)
                o.Transformation = m
            applied[name] = (tx, ty, tz)


def set_iso_cam():
    rb = ac.RangeBox; mn, mx = rb.MinPoint, rb.MaxPoint
    cx, cy, cz = (mn.X + mx.X) / 2.0, (mn.Y + mx.Y) / 2.0, (mn.Z + mx.Z) / 2.0
    diag = math.sqrt((mx.X - mn.X) ** 2 + (mx.Y - mn.Y) ** 2 + (mx.Z - mn.Z) ** 2)
    cam = app.ActiveView.Camera
    dx, dy, dz = -1.6, 1.25, 1.15; n = math.sqrt(dx * dx + dy * dy + dz * dz)
    cam.Perspective = False
    cam.Target = tg.CreatePoint(cx, cy, cz)
    cam.Eye = tg.CreatePoint(cx + dx / n * diag * 2.15, cy + dy / n * diag * 2.15, cz + dz / n * diag * 2.15)
    cam.UpVector = tg.CreateUnitVector(0, 1, 0)
    cam.ApplyWithoutTransition()
    app.ActiveView.Fit()
    app.ActiveView.Update()


# apply t=0 and set camera
apply_targets(0.0)
set_iso_cam()
t0 = time.time()
for f in range(NF):
    t = f / FPS
    apply_targets(t)
    set_iso_cam()
    save_view_image(app, os.path.join(frames_dir, f'f_{f:04d}.png'), 1920, 1080)
    if f % 30 == 0:
        print('frame', f, '/', NF, 't', round(t, 2), 'elapsed', round(time.time() - t0, 1))
json.dump({'fps': FPS, 'frames': NF, 'duration_s': T_TOTAL, 'categories': [(c[0], c[2], c[3], c[4], c[5]) for c in CATS]}, open(os.path.join(WORK, 'anim_v2_plan.json'), 'w'), indent=2)
a.Close(True)
print('FRAMES V2 DONE', NF, 'in', round(time.time() - t0, 1), 's')
