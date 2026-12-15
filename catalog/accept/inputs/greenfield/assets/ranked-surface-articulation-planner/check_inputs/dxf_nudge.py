#!/usr/bin/env python3
"""QA tamper tool: copy a DXF and move the first polyline vertex 4.0 mm in X (simulates a hand edit on the cutter
PC). Usage: python3 dxf_nudge.py IN.dxf OUT.dxf. Never staged in the project."""
import sys
lines = open(sys.argv[1], "rb").read().decode("latin-1").split("\n")
inpoly = False
for i in range(0, len(lines) - 1, 2):          # group code lines are the even lines
    code, val = lines[i].strip(), lines[i + 1].strip()
    if code == "0" and val in ("POLYLINE", "LWPOLYLINE"):
        inpoly = True
    elif inpoly and code == "10":
        end = "\r" if lines[i + 1].endswith("\r") else ""
        lines[i + 1] = ("%.3f" % (float(val) + 4.0)) + end
        break
open(sys.argv[2], "wb").write("\n".join(lines).encode("latin-1"))
print("moved one vertex by 4.0 mm in X")
