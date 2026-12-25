import sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *

close_all(app, skip_save=True)
doc = new_part(app)
comp = doc.ComponentDefinition
doc.UnitsOfMeasure.LengthUnits = C.kMillimeterLengthUnits
set_material(comp, "Steel, Mild")

PARAMS = [
    # name, expression, unit-type
    ("Gear_Module", "2.5 mm", "mm"),
    ("Gear_Teeth", "14 ul", "ul"),
    ("Pressure_Angle", "20 deg", "deg"),
    ("Face_Width", "25 mm", "mm"),
    ("Shaft_Dia", "14 mm", "mm"),
    ("Axial_Clearance_Total", "0.2 mm", "mm"),
    ("Radial_Clearance_Dia", "0.4 mm", "mm"),
    ("Key_Width", "5 mm", "mm"),
    ("Key_Height", "5 mm", "mm"),
    ("Key_Shaft_Depth", "3 mm", "mm"),
    ("Key_Length", "25 mm", "mm"),
    ("Cover_Thickness", "10 mm", "mm"),
    ("Seal_Land", "6.3 mm", "mm"),
    ("ORing_CS", "2.65 mm", "mm"),
    ("ORing_ID_Nominal", "85 mm", "mm"),
    ("ORing_Groove_Width", "4 mm", "mm"),
    ("ORing_Groove_Depth", "2.1 mm", "mm"),
    ("Guard_Thickness", "2 mm", "mm"),
    ("Guard_Bend_Radius", "2 mm", "mm"),
    ("Base_Thickness", "10 mm", "mm"),
    ("Centerline_Height", "60 mm", "mm"),
    # derived, independent formulas
    ("Pitch_Dia", "Gear_Module * Gear_Teeth", "mm"),
    ("Tip_Dia", "Gear_Module * (Gear_Teeth + 2)", "mm"),
    ("Root_Dia", "Gear_Module * (Gear_Teeth - 2.5)", "mm"),
    ("Base_Dia", "Pitch_Dia * cos(Pressure_Angle)", "mm"),
    ("Center_Distance", "Gear_Module * Gear_Teeth", "mm"),
    ("Bore_Dia", "Tip_Dia + Radial_Clearance_Dia", "mm"),
    ("Body_Thickness", "Face_Width + Axial_Clearance_Total", "mm"),
    ("Cavity_Max_Radius", "Center_Distance / 2 + Bore_Dia / 2", "mm"),
    ("ORing_Groove_Mean_Dia", "2 * (Cavity_Max_Radius + Seal_Land)", "mm"),
    ("ORing_Groove_Outer_Dia", "ORing_Groove_Mean_Dia + ORing_Groove_Width", "mm"),
    ("Body_Half_Height", "ORing_Groove_Outer_Dia / 2 + 8 mm", "mm"),
    ("Body_Half_Width", "ORing_Groove_Outer_Dia / 2 + 16 mm", "mm"),
    ("Cover_Envelope_W", "2 * Body_Half_Width", "mm"),
    ("Cover_Envelope_H", "2 * Body_Half_Height", "mm"),
    ("Bolt_Column_X", "ORing_Groove_Outer_Dia / 2 + 6 mm", "mm"),
    ("Bolt_Row_Y", "Body_Half_Height - 22 mm", "mm"),
    ("Pump_Stack_Length", "Body_Thickness + 2 * Cover_Thickness", "mm"),
    ("Cover_Bolt_Required_Length", "Pump_Stack_Length + 2 * 1.6 mm + 5.2 mm", "mm"),
    ("Cover_Bolt_Length_Standard", "55 mm", "mm"),
    ("Guard_Length", "150 mm", "mm"),
    ("Guard_Width_Overall", "100 mm", "mm"),
    ("Guard_Height", "80 mm", "mm"),
    ("Guard_Web_Width", "76 mm", "mm"),
    ("Guard_Flange_Width", "10 mm", "mm"),
    ("Guard_Hole_Dia", "6.5 mm", "mm"),
    ("Guard_Slot_Length", "24 mm", "mm"),
    ("Guard_Slot_Width", "4 mm", "mm"),
]
for name, expr, unit in PARAMS:
    p = comp.Parameters.UserParameters.AddByExpression(name, expr, unit)
    try:
        p.Comment = "Gear pump shared design parameter"
    except Exception:
        pass
print("Added user params", comp.Parameters.UserParameters.Count)
for p in comp.Parameters.UserParameters:
    print(f"  {p.Name:28s} = {p.Expression:45s} value={p.Value:.4f} units={p.Units}")
set_iprops(doc, "GP-000", "Gear Pump Shared Design Parameters (master)", material="N/A", title="Gear Pump - Master Parameters")
save_doc(doc, PARAM_DOC)
print("saved", PARAM_DOC)
data = load_design()
for n, key in [("Pitch_Dia", "Pitch_Dia_mm"), ("Tip_Dia", "Tip_Dia_mm"), ("Bore_Dia", "Bore_Dia_mm"), ("Body_Thickness", "Body_Thickness_mm"),
               ("Center_Distance", "Center_Distance_mm"), ("ORing_Groove_Mean_Dia", "ORing_Groove_Mean_Dia_mm"), ("Cover_Envelope_W", "Cover_Envelope_W_mm"), ("Cover_Envelope_H", "H_Cover_mm")]:
    v = comp.Parameters.UserParameters.Item(n).Value
    print("CHECK", n, round(v * 10, 4), "vs", data["derived"][key], "diff_mm", round(v * 10 - data["derived"][key], 6))
