from inv_helpers import *
import os, sys, time, math
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *

close_all(app, skip_save=True)
src = os.path.join(ASSY, 'Exploded_Display.iam')
a = cast(app.Documents.Open(src, True), 'AssemblyDocument')
try:
    iso_view(app, (-1.6, 1.15, 1.15), up=(0, 1, 0)); a.Save()
except Exception as e:
    print('cam warn', str(e)[:100])
print('model open; creating presentation...')
t0 = time.time()
app.CommandManager.ControlDefinitions.Item('AssemblyCreatePresentationCmd').Execute()
print('create cmd returned after', round(time.time() - t0, 1), 's docs', app.Documents.Count)
pd = None
for i in range(1, app.Documents.Count + 1):
    d = app.Documents.Item(i)
    try:
        if d.DocumentType == 12293 and d.DisplayName.lower().startswith('exploded'):
            pd = cast(d, 'PresentationDocument')
        elif d.DocumentType == 12293:
            pd = cast(d, 'PresentationDocument')
    except Exception:
        pass
if pd is None:
    pd = cast(app.ActiveDocument, 'PresentationDocument')
pd.Activate(); time.sleep(2.0)
sc = pd.ActiveScene
print('presentation', pd.DisplayName, 'scene', sc.Name, 'snapshots', sc.SnapshotViews.Count, 'exploded views', pd.PresentationExplodedViews.Count)
os.makedirs(os.path.join(PRES, 'Snapshots'), exist_ok=True)
try:
    app.ActiveView.Fit(); time.sleep(1.0)
    app.ActiveView.SaveAsBitmap(os.path.join(PRES, 'Snapshots', 'IPN_Exploded_View.png'), 1920, 1080)
    print('saved base view PNG')
except Exception as e:
    print('view png warn', str(e)[:120])
# snapshot 1
for k in range(2):
    try:
        if k == 1:
            # second camera angle: orbit the current camera around target
            cam = app.ActiveView.Camera
            tgt = cam.Target; eye = cam.Eye
            dx, dy, dz = eye.X - tgt.X, eye.Y - tgt.Y, eye.Z - tgt.Z
            ang = math.radians(-35.0)
            nx = dx * math.cos(ang) - dz * math.sin(ang)
            nz = dx * math.sin(ang) + dz * math.cos(ang)
            cam.Eye = tg.CreatePoint(tgt.X + nx, tgt.Y + dy * 0.92, tgt.Z + nz)
            cam.ApplyWithoutTransition(); time.sleep(0.8)
        n0 = sc.SnapshotViews.Count
        app.CommandManager.ControlDefinitions.Item('PublisherCreateViewCmd').Execute()
        time.sleep(2.0)
        print('after PublisherCreateViewCmd', k + 1, 'snapshots', sc.SnapshotViews.Count, 'before', n0)
        try:
            app.ActiveView.SaveAsBitmap(os.path.join(PRES, 'Snapshots', f'IPN_Snapshot_{k+1:02d}.png'), 1920, 1080)
        except Exception as e:
            print('snap png warn', str(e)[:100])
    except Exception as e:
        print('snapshot cmd err', k + 1, repr(e)[:180])
# try storyboard
try:
    app.CommandManager.ControlDefinitions.Item('PublisherNewStoryboardCmd').Execute()
    time.sleep(1.5)
    print('storyboard cmd executed')
except Exception as e:
    print('storyboard cmd err', repr(e)[:160])
try:
    print('storyboard name', pd.StoryboardName)
except Exception as e:
    print('storyboard name err', str(e)[:100])
out = os.path.join(PRES, 'GearPump_Presentation.ipn')
if os.path.exists(out): os.remove(out)
try:
    pd.SaveAs(out, False); print('saved ipn', out, os.path.getsize(out))
except Exception as e:
    print('save ipn err', repr(e)[:160])
    try:
        tmp = os.path.join(PRES, 'GearPump_Presentation_tmp.ipn'); pd.SaveAs(tmp, False); pd.SaveAs(out, False); print('saved via tmp', os.path.getsize(out))
    except Exception as e2:
        print('save ipn tmp err', repr(e2)[:160])
print('PRESENTATION DONE')
