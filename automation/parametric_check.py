from inv_helpers import *
import os, sys, json
sys.path.insert(0, r'<WORKSPACE>\scripts\gear_pump')
from gp_common import *
import gp_design
close_all(app, skip_save=True)
d = cast(app.Documents.Open(PARAM_DOC, False), 'PartDocument')
up = d.ComponentDefinition.Parameters.UserParameters
def val(n): return up.Item(n).Value * 10.0
base = {k: val(k) for k in ['Pitch_Dia', 'Tip_Dia', 'Root_Dia', 'Base_Dia', 'Center_Distance', 'Bore_Dia', 'Body_Thickness', 'ORing_Groove_Mean_Dia', 'Cover_Envelope_W', 'Cover_Envelope_H', 'Cover_Bolt_Required_Length']}
up.Item('Gear_Module').Expression = '3.0 mm'; up.Item('Face_Width').Expression = '30 mm'
try:
    d.Rebuild(); d.Update()
except Exception:
    pass
changed = {k: val(k) for k in base}
# python reference
p = dict(gp_design.D); p['Gear_Module_mm'] = 3.0; p['Face_Width_mm'] = 30.0; ref = gp_design.derive(p)
refmap = {'Pitch_Dia': 'Pitch_Dia_mm', 'Tip_Dia': 'Tip_Dia_mm', 'Root_Dia': 'Root_Dia_mm', 'Base_Dia': 'Base_Dia_mm', 'Center_Distance': 'Center_Distance_mm', 'Bore_Dia': 'Bore_Dia_mm', 'Body_Thickness': 'Body_Thickness_mm', 'ORing_Groove_Mean_Dia': 'ORing_Groove_Mean_Dia_mm', 'Cover_Envelope_W': 'Cover_Envelope_W_mm', 'Cover_Envelope_H': 'H_Cover_mm'}
chk = {}
for k, rk in refmap.items():
    chk[k] = {'inventor_mm': round(changed[k], 4), 'python_ref_mm': round(ref[rk], 4), 'diff_mm': round(changed[k] - ref[rk], 6), 'ok': abs(changed[k] - ref[rk]) < 1e-4}
# restore
up.Item('Gear_Module').Expression = '2.5 mm'; up.Item('Face_Width').Expression = '25 mm'
try: d.Rebuild(); d.Update()
except Exception: pass
restored = {k: val(k) for k in base}
restore_ok = all(abs(restored[k] - base[k]) < 1e-4 for k in base)
res = {'test': 'Gear_Module 2.5->3.0 mm, Face_Width 25->30 mm', 'baseline_mm': {k: round(v, 4) for k, v in base.items()}, 'changed_mm': {k: round(v, 4) for k, v in changed.items()}, 'checks_vs_python': chk, 'all_ok': all(v['ok'] for v in chk.values()), 'restored_ok': restore_ok, 'note': 'Master parameter formulas verified live; part geometry is regenerated deterministically from the same formulas via scripts (parts are stand-alone; external derived-parameter links intentionally removed after Resolve-Link issues).'}
json.dump(res, open(os.path.join(OUT, '01_Design', 'parametric_check.json'), 'w', encoding='utf-8'), indent=2)
print('PARAM CHECK all_ok', res['all_ok'], 'restored', restore_ok)
for k, v in chk.items(): print(' ', k, v)
d.Close(True)
