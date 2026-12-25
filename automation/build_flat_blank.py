from inv_helpers import *
import sys, os
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *

close_all(app, skip_save=True)
g = cast(app.Documents.Open(os.path.join(PARTS, 'Guard_SheetMetal.ipt'), True), 'PartDocument')
comp = cast(g.ComponentDefinition, 'SheetMetalComponentDefinition')
fp = comp.FlatPattern
try:
    fb = fp.Body
    rb = fb.RangeBox
    print('flat body bbox mm', [round(v * 10, 2) for v in (rb.MinPoint.X, rb.MaxPoint.X, rb.MinPoint.Y, rb.MaxPoint.Y, rb.MinPoint.Z, rb.MaxPoint.Z)])
except Exception as e:
    print('flat body err', repr(e)[:120])
    comp.Unfold(); fp = comp.FlatPattern; fb = fp.Body
nd = new_part(app); nc = nd.ComponentDefinition
nd.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
try:
    m = tg.CreateMatrix()
    nf = nc.Features.NonParametricBaseFeatures.Add(fb, m)
    print('base feature added', nf.Name, 'bodies', nc.SurfaceBodies.Count, 'vol', nc.MassProperties.Volume)
    rb = nc.RangeBox
    print('new bbox mm', [round(v * 10, 2) for v in (rb.MinPoint.X, rb.MaxPoint.X, rb.MinPoint.Y, rb.MaxPoint.Y, rb.MinPoint.Z, rb.MaxPoint.Z)])
    set_material(nc, 'Steel, Mild')
    set_iprops(nd, 'GP-121', 'Guard Flat Blank (derived from Sheet Metal Flat Pattern) 250.1 x 150 x 2', material='Steel, Mild', title='Guard Flat Blank')
    out = os.path.join(PARTS, 'Guard_FlatBlank.ipt')
    if os.path.exists(out): os.remove(out)
    save_doc(nd, out)
    print('saved', out)
except Exception as e:
    import traceback; traceback.print_exc()
