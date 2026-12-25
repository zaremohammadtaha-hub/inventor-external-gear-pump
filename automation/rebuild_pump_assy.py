"""Rebuild only Pump_Assy.iam using build_pump_assy from build_assemblies.py (without rebuilding other assemblies)."""
import os, sys
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *
src = open(r"<WORKSPACE>\scripts\gear_pump\build_assemblies.py", encoding="utf-8").read()
marker = "close_all(app, skip_save=True)\na = build_pump_assy()"
prefix = src[:src.index(marker)]
ns = dict(globals())
exec(compile(prefix, "build_assemblies_defs", "exec"), ns)
out = os.path.join(ASSY, "Pump_Assy.iam")
if os.path.exists(out): os.remove(out)
a = ns["build_pump_assy"]()
a.Close(True)
print("PUMP ASSY REBUILT", os.path.getsize(out))
