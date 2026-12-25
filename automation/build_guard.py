import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

close_all(app, skip_save=True)
t = r'C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\en-US\Metric\Sheet Metal (mm).ipt'
doc = cast(app.Documents.Add(C.kPartDocumentObject, t, True), 'PartDocument')
comp = cast(doc.ComponentDefinition, 'SheetMetalComponentDefinition')
doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
smf = cast(comp.Features, 'SheetMetalFeatures')
# custom sheet-metal style
st = cast(comp.ActiveSheetMetalStyle.Copy('GP_Guard_2mm_R2'), 'SheetMetalStyle')
st.Thickness = '2 mm'; st.BendRadius = '2 mm'
for prop, val in [('BendReliefShape', getattr(C, 'kRoundBendReliefShape', None)), ('BendReliefWidth', '2 mm'), ('BendReliefDepth', '2 mm')]:
    try:
        if val is not None:
            setattr(st, prop, val)
    except Exception as e:
        print('style prop warn', prop, str(e)[:80])
st.Activate()
print('style', comp.ActiveSheetMetalStyle.Name, comp.ActiveSheetMetalStyle.Thickness, comp.ActiveSheetMetalStyle.BendRadius)

def bb():
    r = comp.RangeBox
    return [round(v * 10, 2) for v in (r.MinPoint.X, r.MaxPoint.X, r.MinPoint.Y, r.MaxPoint.Y, r.MinPoint.Z, r.MaxPoint.Z)]

def pick(pred):
    return [e for e in body_edges(comp) if pred(e)]

def add_flange(cands, angle, dist, sign, tag):
    fd = smf.FlangeFeatures.CreateDefinition(edge_collection(comp, cands), C.kReferencePlaneThroughSelectedEdge, angle, C.kOutwardDirection, dist)
    fd.SetDistanceHeightExtent(dist, C.kNegativeExtentDirection if sign < 0 else C.kPositiveExtentDirection, C.kHeightDatumOuter)
    fl = smf.FlangeFeatures.Add(fd); fl.Name = tag
    print('  ', tag, 'bbox', bb())
    return fl

# 1) base web 150 x 76, thickness +Z 2 mm (z 0..2)
sk = add_sketch(comp, 'XY', 'Base_Web_Sketch'); rect_mm(app, sk, 0, 0, 150, 76)
ffd = smf.FaceFeatures.CreateFaceFeatureDefinition(sk.Profiles.AddForSolid()); ffd.Direction = C.kPositiveExtentDirection
smf.FaceFeatures.Add(ffd).Name = 'Base_Web_150x76'
print('base web', bb())
# 2) side walls down 78 mm -> z min -76, y +-40
cA = pick(lambda e: abs(e.StartVertex.Point.Y*10-38)<0.05 and abs(e.StopVertex.Point.Y*10-38)<0.05 and abs(e.StartVertex.Point.Z*10-2)<0.05 and abs(e.StopVertex.Point.Z*10-2)<0.05)
cB = pick(lambda e: abs(e.StartVertex.Point.Y*10+38)<0.05 and abs(e.StopVertex.Point.Y*10+38)<0.05 and abs(e.StartVertex.Point.Z*10-2)<0.05 and abs(e.StopVertex.Point.Z*10-2)<0.05)
add_flange(cA, '90 deg', '78 mm', -1, 'Side_Wall_Front')
add_flange(cB, '90 deg', '78 mm', -1, 'Side_Wall_Rear')
# 3) bottom outward mounting flanges 12 mm -> overall width 100, bottom zmin -78 -> total height 80
r = comp.RangeBox; zmin = round(r.MinPoint.Z * 10, 2); ymax = round(r.MaxPoint.Y * 10, 2); ymin = round(r.MinPoint.Y * 10, 2)
cFA = pick(lambda e: abs(e.StartVertex.Point.Z*10 - zmin) < 0.2 and abs(e.StopVertex.Point.Z*10 - zmin) < 0.2 and abs(e.StartVertex.Point.Y*10 - ymax) < 0.15 and abs(e.StopVertex.Point.Y*10 - ymax) < 0.15 and abs(e.StartVertex.Point.X*10 - e.StopVertex.Point.X*10) > 100)
cFB = pick(lambda e: abs(e.StartVertex.Point.Z*10 - zmin) < 0.2 and abs(e.StopVertex.Point.Z*10 - zmin) < 0.2 and abs(e.StartVertex.Point.Y*10 - ymin) < 0.15 and abs(e.StopVertex.Point.Y*10 - ymin) < 0.15 and abs(e.StartVertex.Point.X*10 - e.StopVertex.Point.X*10) > 100)
add_flange(cFA, '90 deg', '12 mm', +1, 'Mount_Flange_Front')
add_flange(cFB, '90 deg', '12 mm', +1, 'Mount_Flange_Rear')
print('after flanges', bb())

# 4) mounting holes 8 x D6.5 in bottom flanges (through all symmetric from z=0)
sk = add_sketch(comp, 'XY', 'Mount_Holes_Sketch')
for xx in (-63.0, -27.0, 27.0, 63.0):
    for yy in (-45.0, 45.0):
        circle_mm(app, sk, xx, yy, 6.5)
f = extrude_mm(comp, sk, 0, 'cut', 'symmetric', through_all=True); f.Name = 'Mount_Holes_8xD6_5'
print('after mount holes', bb())

# 5) top ventilation slots: master rectangular slot cut 24 x 4 at (-48,-14), then Rectangular Pattern 4 cols x 2 rows (32, 28)
sk = add_sketch(comp, 'XY', 'Top_Vent_Master_Sketch'); rect_mm(app, sk, -48.0, -14.0, 24.0, 4.0)
f = extrude_mm(comp, sk, 0, 'cut', 'positive', through_all=True); f.Name = 'Top_Vent_Slot_Master'
print('master vent cut bbox', bb())
# direction entities: origin work planes (1=YZ normal X, 2=XZ normal Y, 3=XY normal Z)
wpX = comp.WorkPlanes.Item(1); wpY = comp.WorkPlanes.Item(2); wpZ = comp.WorkPlanes.Item(3)
rpf = comp.Features.RectangularPatternFeatures
try:
    oc = app.TransientObjects.CreateObjectCollection(); oc.Add(f)
    pd = rpf.CreateDefinition(oc, wpX, True, '4 ul', '32 mm', C.kDefault)
    pd.YCount = 2; pd.YDirectionEntity = wpY; pd.NaturalYDirection = True; pd.YSpacing = '28 mm'; pd.YDirectionSpacingType = C.kDefault
    pat = rpf.AddByDefinition(pd); pat.Name = 'Top_Vent_Pattern_4x2'
    print('top vent pattern OK', pat.Name)
except Exception as e:
    print('top vent pattern ERR', repr(e)[:250])
info('after top vents', comp)

# 6) side ventilation slots: master slot 24 x 4 on side wall plane y=38, cut symmetric through both walls; rectangular pattern 4x2
wp = offset_workplane(comp, 'XZ', 38.0, 'WP_Side_Vent')
sk = add_sketch(comp, wp, 'Side_Vent_Master_Sketch')
# XZ sketch: x->-X, y->Z; slot 24 along local x, 4 along local y; center X=-48 (local x=+48), Z=-24 (local y=-24)
rect_mm(app, sk, 48.0, -24.0, 24.0, 4.0)
f2 = extrude_mm(comp, sk, 0, 'cut', 'symmetric', through_all=True); f2.Name = 'Side_Vent_Slot_Master'
print('side master cut bbox', bb())
try:
    oc2 = app.TransientObjects.CreateObjectCollection(); oc2.Add(f2)
    pd2 = rpf.CreateDefinition(oc2, wpX, True, '4 ul', '32 mm', C.kDefault)
    pd2.YCount = 2; pd2.YDirectionEntity = wpZ; pd2.NaturalYDirection = False; pd2.YSpacing = '30 mm'; pd2.YDirectionSpacingType = C.kDefault
    pat2 = rpf.AddByDefinition(pd2); pat2.Name = 'Side_Vent_Pattern_4x2'
    print('side vent pattern OK', pat2.Name)
except Exception as e:
    print('side vent pattern ERR', repr(e)[:250])
info('after side vents', comp)
# hide work features
hide_work(comp)
# unfold / flat pattern
try:
    comp.Unfold()
    fp = comp.FlatPattern
    print('flat pattern exists', comp.HasFlatPattern, 'length', fp.Length, 'width', fp.Width)
    try:
        rb = fp.Body.RangeBox
        print('flat bbox mm', [round(v*10, 2) for v in (rb.MinPoint.X, rb.MaxPoint.X, rb.MinPoint.Y, rb.MaxPoint.Y, rb.MinPoint.Z, rb.MaxPoint.Z)])
    except Exception as e:
        print('flat bbox err', str(e)[:100])
    # leave the flat-pattern edit environment before saving
    try:
        fp.ExitEdit(); print('exit flat edit OK')
    except Exception as e:
        print('exit edit warn', str(e)[:100])
except Exception as e:
    print('unfold ERR', repr(e)[:250])

# material & properties
set_material(comp, 'Steel, Mild')
set_iprops(doc, 'GP-120', 'Coupling Guard - Sheet Metal U 150x100x80, t=2, R=2, custom style GP_Guard_2mm_R2', material='Steel, Mild', title='Coupling Guard')
save_doc(doc, os.path.join(PARTS, 'Guard_SheetMetal.ipt'))
export_file(app, doc, os.path.join(EXCH, 'Guard_SheetMetal.step'))
rec = {'part': 'Guard_SheetMetal', 'file': doc.FullFileName, 'material': comp.Material.Name, 'style': comp.ActiveSheetMetalStyle.Name,
       'has_flat': bool(comp.HasFlatPattern), 'features': [(comp.Features.Item(i).Name, comp.Features.Item(i).Type) for i in range(1, comp.Features.Count + 1)],
       'bbox_mm': bb(), **info('FINAL Guard', comp)}
write_json('info_Guard_SheetMetal.json', rec)
try:
    iso_view(app, (1.2, -1.2, 1.0)); save_view_image(app, os.path.join(WORK, 'Guard_SheetMetal.png'), 1500, 950)
except Exception as e:
    print('preview warn', str(e)[:100])
print('GUARD DONE')
