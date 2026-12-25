"""Pure-Python design basis for the external gear pump project.
All dimensions mm / deg / N / MPa. No Inventor needed.
"""
import json, math, os

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "output", "gear_pump")
DESIGN_JSON = os.path.abspath(os.path.join(OUT, "01_Design", "design_calc.json"))

D = dict(
    Gear_Module_mm=2.5, Gear_Teeth=14, Pressure_Angle_deg=20.0, Face_Width_mm=25.0,
    Shaft_Dia_mm=14.0, Axial_Clearance_Total_mm=0.2, Radial_Clearance_Dia_mm=0.4,
    Key_Width_mm=5.0, Key_Height_mm=5.0, Key_Shaft_Depth_mm=3.0, Key_Length_mm=25.0,
    Cover_Thickness_mm=10.0, Seal_Land_mm=6.3, Groove_Width_mm=4.0, Groove_Depth_mm=2.1,
    Guard_Thickness_mm=2.0, Guard_Bend_Radius_mm=2.0,
    Base_Thickness_mm=10.0, Centerline_Height_above_BaseTop_mm=60.0,
    Pump_Speed_rpm=1450.0, Pressure_MPa=1.0,
)


def derive(d=None):
    p = dict(D if d is None else d)
    m, z, al, b, s = p["Gear_Module_mm"], p["Gear_Teeth"], p["Pressure_Angle_deg"], p["Face_Width_mm"], p["Shaft_Dia_mm"]
    r = {}
    r["Pitch_Dia_mm"] = m * z
    r["Tip_Dia_mm"] = m * (z + 2)
    r["Root_Dia_mm"] = m * (z - 2.5)
    r["Base_Dia_mm"] = r["Pitch_Dia_mm"] * math.cos(math.radians(al))
    r["Circular_Pitch_mm"] = math.pi * m
    r["Base_Pitch_mm"] = math.pi * m * math.cos(math.radians(al))
    r["Tooth_Thickness_mm"] = math.pi * m / 2
    r["Addendum_mm"] = m
    r["Dedendum_mm"] = 1.25 * m
    r["Whole_Depth_mm"] = 2.25 * m
    r["Tip_Radius_mm"] = r["Tip_Dia_mm"] / 2
    r["Base_Radius_mm"] = r["Base_Dia_mm"] / 2
    r["Center_Distance_mm"] = m * (z + z) / 2
    r["Contact_Ratio"] = (2 * math.sqrt(r["Tip_Radius_mm"] ** 2 - r["Base_Radius_mm"] ** 2) - r["Center_Distance_mm"] * math.sin(math.radians(al))) / r["Base_Pitch_mm"]
    r["Bore_Dia_mm"] = r["Tip_Dia_mm"] + p["Radial_Clearance_Dia_mm"]
    r["Radial_Clearance_per_Side_mm"] = (r["Bore_Dia_mm"] - r["Tip_Dia_mm"]) / 4
    r["Body_Thickness_mm"] = b + p["Axial_Clearance_Total_mm"]
    r["Axial_Clearance_per_Side_mm"] = p["Axial_Clearance_Total_mm"] / 2
    # Housing / cover envelope formulas (parameter-driven)
    r["Cavity_Max_Radius_from_Origin_mm"] = r["Center_Distance_mm"] / 2 + r["Bore_Dia_mm"] / 2
    r["ORing_Groove_Mean_Dia_mm"] = 2 * (r["Cavity_Max_Radius_from_Origin_mm"] + p["Seal_Land_mm"])
    r["ORing_Groove_Inner_Dia_mm"] = r["ORing_Groove_Mean_Dia_mm"] - p["Groove_Width_mm"]
    r["ORing_Groove_Outer_Dia_mm"] = r["ORing_Groove_Mean_Dia_mm"] + p["Groove_Width_mm"]
    r["Body_Half_Height_mm"] = r["ORing_Groove_Outer_Dia_mm"] / 2 + 8.0
    r["Body_Half_Width_mm"] = r["ORing_Groove_Outer_Dia_mm"] / 2 + 16.0
    r["Cover_Envelope_W_mm"] = 2 * r["Body_Half_Width_mm"]
    r["H_Cover_mm"] = 2 * r["Body_Half_Height_mm"]
    r["Bolt_Column_X_mm"] = r["ORing_Groove_Outer_Dia_mm"] / 2 + 6.0
    r["Bolt_Row_Y_mm"] = r["Body_Half_Height_mm"] - 22.0
    # pump longitudinal stack (axial, Z)
    r["Pump_Stack_Length_mm"] = r["Body_Thickness_mm"] + 2 * p["Cover_Thickness_mm"]
    r["Cover_Bolt_Length_Calculated_mm"] = r["Pump_Stack_Length_mm"] + 2 * 1.6 + 5.2
    r["Cover_Bolt_Length_Standard_mm"] = 55.0
    # Volumetric displacement and theoretical flow
    r["Displacement_mm3_per_rev"] = 2 * math.pi * m * m * z * b
    r["Displacement_cm3_per_rev"] = r["Displacement_mm3_per_rev"] / 1000.0
    r["Flow_Theoretical_mm3_per_min"] = r["Displacement_mm3_per_rev"] * p["Pump_Speed_rpm"]
    r["Flow_Theoretical_L_per_min"] = r["Flow_Theoretical_mm3_per_min"] / 1e6
    r["Flow_Theoretical_m3_per_s"] = r["Flow_Theoretical_mm3_per_min"] / 1e9 / 60.0
    return r


def calc_all():
    p = dict(D)
    r = derive(p)
    return {"inputs": p, "derived": r}


if __name__ == "__main__":
    data = calc_all()
    os.makedirs(os.path.dirname(DESIGN_JSON), exist_ok=True)
    with open(DESIGN_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    for k, v in data["derived"].items():
        print(f"{k:40s} {v:.5f}")
