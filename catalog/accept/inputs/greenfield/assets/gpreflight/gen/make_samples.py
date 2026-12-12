"""Write Ines's shop/ folder (samples/shop/...) and the check-only inputs (check_inputs/).

python3 -I gen/make_samples.py --out .      (run from the assets dir; stdlib only, deterministic)

Everything is fictional: the shop is unnamed, job numbers and customers are made up. Machine model names
(Haas VF-2/VF-4/ST-20, Doosan DNM 4500 / Puma 2600 with Fanuc 0i, DMG MORI DMC 635 V with Sinumerik 828D,
a LinuxCNC Bridgeport retrofit) are the shop's real-world tools; the travel and rate figures are the shop's own
profile values, not vendor data sheets.
"""
import argparse
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post import Post, fmt  # noqa: E402

FILES = {}


def put(rel, text, crlf=False):
    if crlf:
        text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    FILES[rel] = text


# =============================================================================================== profiles
MACHINES_README = """Machine profiles - how to read them (Ines, March 2026)

One TOML file per machine, named after the machine and its shop number (M03 = bay 1 VF-2, etc.).

Coordinates
- [travel] is in MACHINE coordinates of the spindle gauge line (mills) or the turret reference (lathes), in
  the machine's own units. Home is the top of each range unless [home] says otherwise (Haas and Fanuc mills:
  X0 Y0 Z0 at home, travel goes negative).
- Work offsets (G54..G59) on the setup sheet are the machine position of part zero with a zero-length tool,
  so with G43 Hn active:  machine Z (gauge line) = program Z + G54 Z + measured length of Hn.
  Without G43 (or after G49) the length is not added. Sinumerik: D1 on the DMG does what G43 does.
- Mill tool lengths are positive numbers, gauge line to tip, as the setter measures them.
- Lathes: X is programmed as a DIAMETER, the travel is a radius from the spindle centreline; tool offsets are
  in the turret, so the lathe check is on the tool tip.

Rates and times (for the cycle-time estimate; no acceleration, the shop's numbers)
- Rapids: each axis moves at its own [rapid] rate, the move takes as long as the slowest axis needs.
- Feeds: programmed F along the path (arcs by their length, helix included), never above [feed] max_cut.
- Tool change: [toolchanger] change_s per M6 (lathe: index_s per turret index).
- Peck cycles: G83 goes back to R after every peck and rapids down to g83_clearance above the last depth;
  G73 backs off g73_retract after every peck. Dwell P is in seconds or milliseconds as [cycles] dwell_p says
  (a P with a decimal point is always seconds).

Numbers
- integer_input = "units": X2 means 2 inches / 2 mm.  "least-increment": a number without a decimal point is
  counted in least_increment steps (the Doosans: X25000 = 25.000 mm). F, S, T, H, N, L, K are always plain.
- Arc radius tolerance: start and end radius (or the R and the chord) may disagree by [tolerance] arc_radius.
"""

VF2 = """# Haas VF-2 (2019, NGC control) - shop machine M03, bay 1. Unattended second shift from April 2026.
name = "Haas VF-2"
id = "M03"
kind = "mill"
dialect = "haas-ngc"
units = "inch"

[travel]          # machine coordinates, gauge line, home = 0
x = [-30.0, 0.0]
y = [-16.0, 0.0]
z = [-20.0, 0.0]

[spindle]
max_rpm = 8100

[feed]
max_cut = 650.0   # in/min

[rapid]           # in/min per axis
x = 1000.0
y = 1000.0
z = 1000.0

[toolchanger]
pockets = 20
change_s = 4.2

[coolant]
through_spindle = false

[cycles]
repeat_word = "L"
g73_retract = 0.05
g83_clearance = 0.02
dwell_p = "seconds"

[numbers]
integer_input = "units"

[tolerance]
arc_radius = 0.0005
"""

VF4 = """# Haas VF-4 (2021, NGC, 300 psi TSC) - shop machine M05, bay 2. Night shift.
name = "Haas VF-4"
id = "M05"
kind = "mill"
dialect = "haas-ngc"
units = "inch"

[travel]
x = [-50.0, 0.0]
y = [-20.0, 0.0]
z = [-25.0, 0.0]

[spindle]
max_rpm = 8100

[feed]
max_cut = 650.0

[rapid]
x = 1000.0
y = 1000.0
z = 1000.0

[toolchanger]
pockets = 24
change_s = 4.5

[coolant]
through_spindle = true

[cycles]
repeat_word = "L"
g73_retract = 0.05
g83_clearance = 0.02
dwell_p = "seconds"

[numbers]
integer_input = "units"

[tolerance]
arc_radius = 0.0005
"""

DNM = """# Doosan DNM 4500 (2016, Fanuc 0i-MF Plus) - shop machine M08, bought used 2023. Metric, TSC.
# Parameter 3401 bit 0 (DPI) is 0 on this control: a number without a decimal point is in 0.001 mm.
name = "Doosan DNM 4500"
id = "M08"
kind = "mill"
dialect = "fanuc-0i"
units = "mm"

[travel]
x = [-762.0, 0.0]
y = [-450.0, 0.0]
z = [-510.0, 0.0]

[spindle]
max_rpm = 8000

[feed]
max_cut = 10000.0   # mm/min

[rapid]
x = 36000.0
y = 36000.0
z = 30000.0

[toolchanger]
pockets = 30
change_s = 1.3

[coolant]
through_spindle = true

[cycles]
repeat_word = "K"
g73_retract = 1.0       # parameter 5114
g83_clearance = 1.0     # parameter 5115
dwell_p = "milliseconds"

[numbers]
integer_input = "least-increment"
least_increment = 0.001

[tolerance]
arc_radius = 0.01
"""

ST20 = """# Haas ST-20 (2018, NGC lathe), 8.3 in chuck - shop machine L01. Inch.
name = "Haas ST-20"
id = "L01"
kind = "lathe"
dialect = "haas-lathe"
units = "inch"

[travel]            # X is a radius from the spindle centreline (programs give diameters), Z from home
x = [-0.25, 6.0]
z = [-21.0, 0.0]

[spindle]
max_rpm = 4000
chuck_max_rpm = 3400   # 8.3 in 3-jaw, from the chuck's plate

[rapid]
x = 945.0
z = 945.0

[toolchanger]
pockets = 12
index_s = 0.5

[numbers]
integer_input = "units"

[tolerance]
arc_radius = 0.0005
"""

PUMA = """# Doosan Puma 2600 (2015, Fanuc 0i-TF, G-code system A) - shop machine L02. Metric, 10 in chuck.
name = "Doosan Puma 2600"
id = "L02"
kind = "lathe"
dialect = "fanuc-0i-t"
units = "mm"

[travel]
x = [-5.0, 260.0]
z = [-660.0, 0.0]

[spindle]
max_rpm = 3500
chuck_max_rpm = 3000

[rapid]
x = 30000.0
z = 30000.0

[toolchanger]
pockets = 12
index_s = 0.15

[numbers]
integer_input = "least-increment"
least_increment = 0.001

[tolerance]
arc_radius = 0.01
"""

DMG = """# DMG MORI DMC 635 V (2017, Siemens Sinumerik 828D) - shop machine M14, arrived used October 2026. Metric.
# Tools are called by name (T="EM_12"), D1 switches the length on. Notes in dmg/SINUMERIK_NOTES.txt.
name = "DMG MORI DMC 635 V"
id = "M14"
kind = "mill"
dialect = "sinumerik-828d"
units = "mm"

[travel]
x = [-635.0, 0.0]
y = [-510.0, 0.0]
z = [-460.0, 0.0]

[spindle]
max_rpm = 12000

[feed]
max_cut = 20000.0

[rapid]
x = 30000.0
y = 30000.0
z = 30000.0

[toolchanger]
pockets = 20
change_s = 2.6

[coolant]
through_spindle = false

[numbers]
integer_input = "units"

[tolerance]
arc_radius = 0.01
"""

TR1 = """# Bridgeport Series I, LinuxCNC 2.9 retrofit (toolroom TR1). Inch. Manual tool change (M6 pauses).
name = "Bridgeport TR1"
id = "TR1"
kind = "mill"
dialect = "linuxcnc"
units = "inch"

[travel]
x = [-18.0, 0.0]
y = [-11.5, 0.0]
z = [-5.0, 0.0]

[spindle]
max_rpm = 4200

[feed]
max_cut = 60.0

[rapid]
x = 120.0
y = 120.0
z = 60.0

[toolchanger]
pockets = 1
change_s = 45.0

[coolant]
through_spindle = false

[cycles]
repeat_word = "L"
g73_retract = 0.05
g83_clearance = 0.02
dwell_p = "seconds"
"""

BADCTL = VF2.replace('dialect = "haas-ngc"', 'dialect = "haas-classic"').replace("Haas VF-2 (2019", "Haas VF-2 copy (2019")

# =============================================================================================== tool crib
TOOLS = [
    # tool, description, type, dia, dia_unit, flutes, max_rpm, tsc_required, pitch, pitch_unit
    (1, "1/2 3FL FEM carbide ALU", "endmill", "0.5", "in", 3, 12000, "no", "", ""),
    (2, "1/2 90DEG CHAMFER MILL", "chamfer", "0.5", "in", 4, 10000, "no", "", ""),
    (3, "1/8 2FL FEM carbide", "endmill", "0.125", "in", 2, 15000, "no", "", ""),
    (4, "3/8 3FL FEM carbide", "endmill", "0.375", "in", 3, 12000, "no", "", ""),
    (5, "#7 JOBBER DRILL HSS (1/4-20 tap drill)", "drill", "0.201", "in", 2, 6000, "no", "", ""),
    (6, "1/4-20 SPIRAL POINT TAP", "tap", "0.25", "in", 3, 1500, "no", "0.05", "in"),
    (7, "1/2 FEM LONG REACH 6IN", "endmill", "0.5", "in", 3, 8000, "no", "", ""),
    (8, "1/2 90DEG NC SPOT DRILL", "spotdrill", "0.5", "in", 2, 6000, "no", "", ""),
    (9, "8.5MM CARBIDE DRILL COOLANT THRU", "drill", "8.5", "mm", 2, 8000, "yes", "", ""),
    (10, "M10X1.5 SPIRAL FLUTE TAP", "tap", "10", "mm", 3, 1200, "no", "1.5", "mm"),
    (11, "50MM FACE MILL 5 INSERT", "facemill", "50", "mm", 5, 6000, "no", "", ""),
    (12, "10MM 4FL FEM carbide", "endmill", "10", "mm", 4, 12000, "no", "", ""),
    (13, "1/4 BALL MILL 2FL", "ballmill", "0.25", "in", 2, 15000, "no", "", ""),
    (14, "3/4 ROUGHER 4FL CORNCOB", "endmill", "0.75", "in", 4, 8000, "no", "", ""),
    (15, "OMP40 PROBE", "probe", "0.236", "in", 0, 0, "no", "", ""),
    (16, "5/16-18 SPIRAL POINT TAP", "tap", "0.3125", "in", 3, 1200, "no", "0.0555556", "in"),
    (17, "6.8MM CARBIDE DRILL (M8 tap drill)", "drill", "6.8", "mm", 2, 9000, "no", "", ""),
    (18, "M8X1.25 SPIRAL POINT TAP", "tap", "8", "mm", 3, 1500, "no", "1.25", "mm"),
    (19, "1/2 JOBBER DRILL", "drill", "0.5", "in", 2, 4000, "no", "", ""),
    (20, "60DEG ENGRAVER .010 TIP", "engraver", "0.125", "in", 1, 12000, "no", "", ""),
    (22, "1 IN SHELL MILL", "facemill", "1.0", "in", 4, 8000, "no", "", ""),
    (23, "12MM 3FL FEM carbide ALU", "endmill", "12", "mm", 3, 15000, "no", "", ""),
    (24, "12MM 90DEG NC SPOT DRILL", "spotdrill", "12", "mm", 2, 8000, "no", "", ""),
]


def tools_csv():
    out = ["tool,description,type,dia,dia_unit,flutes,max_rpm,tsc_required,pitch,pitch_unit"]
    for t in TOOLS:
        out.append(",".join(str(x) for x in t))
    return "\n".join(out) + "\n"


RULES = """# Shop rules for posted MILL programs (Haas NGC and Fanuc 0i mills). Ines, April 2026.
# Every rule has an id the check report should print, so the setters can look it up on the wall sheet.
[mill]
# SR-1: a line before the first move must carry all of these (the safe-start line)
safe_start = [17, 40, 49, 80, 90]
# SR-2: M6 only with Z at machine home (G53 G0 Z0. or G91 G28 Z0. first)
# SR-3: G28 only in G91 - "G90 G28 Z0." rapids to the part's Z0 before it goes home
# SR-4: coolant on before the first cut of every tool, except these tool types (warning only)
coolant_exempt_types = ["probe", "engraver"]
# SR-5: the program ends with M30
# SR-6: night shift (unattended): no M0, and the whole cycle under night_max_min minutes
night_max_min = 240.0
"""


# =============================================================================================== setups
def tnum(v):
    s = ("%.4f" % v).rstrip("0")
    if s.endswith("."):
        s += "0"
    if s == "-0.0":
        s = "0.0"
    return s


def setup_toml(job, op, machine, units, setter, date, offsets, tools, stock=None, notes="", clamps=None,
               clearance=None, through_ok=None, named=False):
    L = ["# Setup sheet %s op %d - machine %s - set by %s, %s" % (job, op, machine, setter, date)]
    if notes:
        for n in notes.split("\n"):
            L.append("# " + n)
    L += ['job = "%s"' % job, "op = %d" % op, 'machine = "%s"' % machine, 'units = "%s"' % units, ""]
    L.append("[offsets]")
    for k, v in offsets.items():
        L.append("%s = [%s]" % (k, ", ".join(tnum(x) for x in v)))
    L += ["", "[tools]          # measured length (gauge line to tip) and the H number it is stored under"]
    for k, v in tools.items():
        if named:
            L.append('"%s" = { t = %d, length = %s }' % (k, v[0], tnum(v[1])))
        else:
            L.append("T%d = { h = %d, length = %s }" % (k, v[0], tnum(v[1])))
    if stock:
        L += ["", "[stock]          # work coordinates of the blank"]
        L.append("min = [%s]" % ", ".join(tnum(x) for x in stock[0]))
        L.append("max = [%s]" % ", ".join(tnum(x) for x in stock[1]))
        if through_ok is not None:
            L.append("through_ok = %s   # part sits on parallels, drills may break through" % ("true" if through_ok else "false"))
    if clamps:
        L += ["", "[clamps]", "clearance = %s     # shop rule: never closer than this to a clamp" % tnum(clearance)]
        for name, mn, mx in clamps:
            L += ["", "[[clamp]]", 'name = "%s"' % name, "min = [%s]" % ", ".join(tnum(x) for x in mn),
                  "max = [%s]" % ", ".join(tnum(x) for x in mx)]
    return "\n".join(L) + "\n"


# =============================================================================================== program helpers
def haas_header(p, num, title, tools):
    p.raw("%")
    p.raw("O%05d (%s)" % (num, title))
    for t in tools:
        p.raw("(%s)" % t)
    p.b("G90 G94 G17 G40 G49 G80")
    p.b("G20" if p.units == "inch" else "G21")
    p.b("G53 G0 Z0.")


def haas_tool(p, t, s, op, x, y, clear, h=None, coolant="M8", wcs="G54"):
    p.raw("")
    p.raw("(%s)" % op)
    p.b("T%d M6" % t)
    p.b("S%d M3" % s)
    p.b(wcs)
    if coolant:
        p.b(coolant)
    p.b("G0 " + p.xy(x, y))
    p.b("G43 Z%s H%d" % (p.f(clear), h if h is not None else t))


def haas_end_tool(p, clear):
    p.b("G0 Z%s" % p.f(clear))
    p.b("M9")
    p.b("G53 G0 Z0.")


def haas_footer(p):
    p.b("M5")
    p.b("G53 G0 Z0.")
    p.b("G53 G0 Y0.")
    p.b("M30")
    p.raw("%")


def fanuc_header(p, num, title, tools):
    p.raw("%")
    p.raw("O%04d (%s)" % (num, title))
    for t in tools:
        p.raw("(%s)" % t)
    p.b("G90 G94 G17 G49 G40 G80")
    p.b("G21" if p.units == "mm" else "G20")
    p.b("G28 G91 Z0.")
    p.b("G90")


def fanuc_tool(p, t, s, op, x, y, clear, coolant="M8", wcs="G54"):
    p.raw("")
    p.raw("(%s)" % op)
    p.b("T%d M6" % t)
    p.b("S%d M3" % s)
    p.b("%s G0 %s" % (wcs, p.xy(x, y)))
    p.b("G43 Z%s H%d %s" % (p.f(clear), t, coolant))


def fanuc_end_tool(p, clear):
    p.b("G0 Z%s" % p.f(clear))
    p.b("M9")
    p.b("G28 G91 Z0.")
    p.b("G90")


def fanuc_footer(p):
    p.b("M5")
    p.b("G28 G91 Y0.")
    p.b("G90")
    p.b("M30")
    p.raw("%")


def helix_pocket(p, cx, cy, r_helix, z_top, z_bot, pitch, rings, feed_ramp, feed):
    """Helical ramp (full IJK circles with Z) then concentric full circles out to the last ring radius."""
    p.b("G0 " + p.xy(cx + r_helix, cy))
    p.b("G0 Z%s" % p.f(z_top + 0.1 if p.units == "inch" else z_top + 2.0))
    p.b("G1 Z%s F%s" % (p.f(z_top), fmt(feed_ramp, 1)))
    z = z_top
    while z > z_bot + 1e-9:
        z = max(z_bot, z - pitch)
        p.b("G3 %s I%s J0." % (p.xy(cx + r_helix, cy, z), p.f(-r_helix)))
    p.b("G3 %s I%s J0. F%s" % (p.xy(cx + r_helix, cy), p.f(-r_helix), fmt(feed, 1)))
    for r in rings:
        p.b("G1 " + p.xy(cx + r, cy))
        p.b("G3 %s I%s J0." % (p.xy(cx + r, cy), p.f(-r)))


def obround_contour(p, c1, c2, cy, rad, z, feed, lead=0.25):
    """Climb-milled outside contour of an obround boss (centres c1 < c2 on y=cy), path radius rad."""
    xs = (c1 + c2) / 2
    yb, yt = cy - rad, cy + rad
    p.b("G0 " + p.xy(xs, yb - lead))
    p.b("G0 Z%s" % p.f(0.2 if p.units == "inch" else 5.0))
    p.b("G1 Z%s F%s" % (p.f(z), fmt(feed * 0.5, 1)))
    p.b("G1 Y%s F%s" % (p.f(yb), fmt(feed, 1)))
    p.b("G1 X%s" % p.f(c1))
    p.b("G2 %s I0. J%s" % (p.xy(c1, yt), p.f(rad)))
    p.b("G1 X%s" % p.f(c2))
    p.b("G2 %s I0. J%s" % (p.xy(c2, yb), p.f(-rad)))
    p.b("G1 X%s" % p.f(xs))
    p.b("G1 Y%s" % p.f(yb - lead))
    p.b("G0 Z%s" % p.f(0.6 if p.units == "inch" else 15.0))


# =============================================================================================== s1 programs
def prog_1042_op1():
    p = Post("inch")
    haas_header(p, 1042, "1042-17 MANIFOLD OP1", ["T1  D=0.5 CR=0. - ZMIN=-0.625 - FLAT END MILL",
                                                   "T2  D=0.5 CR=0. TAPER=45DEG - ZMIN=-0.05 - CHAMFER MILL"])
    haas_tool(p, 1, 7500, "POCKET1", 1.15, 1.5, 0.6)
    helix_pocket(p, 0.95, 1.5, 0.2, 0.0, -0.5, 0.1, [0.35, 0.5], 25.0, 45.0)
    p.b("G0 Z0.6")
    p.raw("")
    p.raw("(2D CONTOUR1)")
    for z in (-0.3125, -0.625):
        obround_contour(p, 2.75, 3.25, 1.5, 0.75, z, 45.0)
    haas_end_tool(p, 0.6)
    haas_tool(p, 2, 6000, "CHAMFER1", 3.0, 0.5, 0.6)
    obround_contour(p, 2.75, 3.25, 1.5, 0.59, -0.05, 30.0)
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_2210_op1():
    p = Post("mm")
    fanuc_header(p, 2210, "2210-03 BRACKET OP1", ["T11 D=50. - FACE MILL", "T12 D=10. - FLAT END MILL",
                                                   "T20 ENGRAVER - SETTER ADDED DEBURR PASS"])
    fanuc_tool(p, 11, 3000, "FACE1", -30.0, 10.0, 15.0)
    p.b("G0 Z5.")
    p.b("G1 Z0. F1000.")
    y = 10.0
    for k in range(4):
        x = 150.0 if k % 2 == 0 else -30.0
        p.b("G1 X%s F1200." % p.f(x))
        y += 30.0
        if k < 3:
            p.b("G1 Y%s" % p.f(y))
    fanuc_end_tool(p, 15.0)
    fanuc_tool(p, 12, 8000, "CONTOUR1", -10.0, -5.0, 15.0)
    for z in (-4.0, -8.0):
        p.b("G0 Z3.")
        p.b("G1 Z%s F400." % p.f(z))
        # bracket 120 x 80, corners R10 -> tool path corners R15 around (10,10),(110,10),(110,70),(10,70)
        p.b("G1 X110. Y-5. F900.")
        p.b("G3 X125. Y10. I0. J15.")
        p.b("G1 Y70.")
        p.b("G3 X110. Y85. I-15. J0.")
        p.b("G1 X10.")
        p.b("G3 X-5. Y70. I0. J-15.")
        p.b("G1 Y10.")
        p.b("G3 X10. Y-5. I15. J0.")
        p.b("G0 Z15.")
        p.b("G0 X-10. Y-5.")
    # slot with semicircular ends (inside), path radius 3 around (40,40)-(80,40)
    p.b("G0 X40. Y37.")
    p.b("G0 Z3.")
    p.b("G1 Z-6. F300.")
    p.b("G1 X80. F900.")
    p.b("G3 X80. Y43. I0. J3.")
    p.b("G1 X40.")
    p.b("G3 X40. Y37. I0. J-3.")
    p.b("G0 Z15.")
    fanuc_end_tool(p, 15.0)
    p.raw("")
    p.raw("(DEBURR BOTTOM EDGE - ADDED AT THE CONTROL 03/11 KP)")
    p.b("T20 M6")
    p.b("S8000 M3")
    p.b("G54 G0 X130. Y-6.")
    p.b("G43 Z15. H20 M8")
    p.b("G0 Z2.")
    p.b("G1 Z-0.3 F200.")
    p.b("G91 G1 X-40. F600.")
    p.b("Y-2.")
    p.b("X-40.")
    p.b("Y-2.")
    p.b("X-40.")
    p.b("G90 G0 Z15.")
    fanuc_end_tool(p, 15.0)
    fanuc_footer(p)
    return p.text()


def prog_0815_edited():
    L = ["%",
         "O00815 (FIXTURE PLATE REV C",
         "(EDITED AT CONTROL - DR 02/26)",
         "N10 G90 G94 G17 G40 G49 G80",
         "N15 G20",
         "N20 G53 G0 Z0.",
         "N25 T4 M6",
         "N30 S8000 M3",
         "N35 G54 M8",
         "N40 G0 X0.5 Y0.5",
         "N45 G43 Z0.6 H4",
         "N50 G0 Z0.1",
         "N55 G1 Z-0.25 F30.",
         "N60 G1 X1.5 Y0.5 F50.",
         "N140 G0 G1 X1.5 Y1.5",
         "N150 G1 X0.5 Y1.5",
         "N160 G1 X0.5 Y0.5",
         "N170 G0 Z0.1",
         "N180 G0 X2.0 Y1.0",
         "N190 G1 Z-0.25 F30.",
         "N200 G1 X2.25 Y1.0 F50.",
         "N210 G1 X2.25 Y",
         "N220 G1 X2.0 Y1.0",
         "N260 G1 X2..5 Y1.0",
         "N270 G1 X2.0 Y1.0",
         "N300 G2 X3.06 Y1.0 I0.5 J0.",
         "N310 G1 X3.06 Y0.75",
         "N330 G1 V0.25",
         "N340 G0 Z0.6",
         "(SECOND SLOT - DR)",
         "N350 G0 X1.0 Y2.5",
         "N360 G1 Z-0.125 F30.",
         "N370 G1 X3.0 F50.",
         "N380 G0 Z0.6",
         "N390 M9",
         "N400 G91 G28 Z0.",
         "N410 G90",
         "N420 M5",
         "N430 M30",
         "%"]
    return "\n".join(L) + "\n"


def prog_1187_op1():
    p = Post("inch")
    haas_header(p, 1187, "1187-02 COVER OP1", ["T1  D=0.5 - FLAT END MILL", "T4  D=0.375 - FLAT END MILL",
                                                "T13 D=0.25 CR=0.125 - BALL END MILL"])
    haas_tool(p, 1, 7000, "FACE1", -0.4, 0.25, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z0. F40.")
    y = 0.25
    for k in range(7):
        x = 5.4 if k % 2 == 0 else -0.4
        p.b("G1 X%s F80." % p.f(x))
        if k < 6:
            y += 0.4
            p.b("G1 Y%s" % p.f(y))
    haas_end_tool(p, 0.6)
    haas_tool(p, 4, 8000, "2D CONTOUR1", -0.3, -0.1875, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z-0.25 F25.")
    p.b("G1 X5.1875 F40.")
    p.b("G1 Y3.1875")
    p.b("G1 X-0.1875")
    p.b("G1 Y-0.3")
    haas_end_tool(p, 0.6)
    haas_tool(p, 13, 8000, "GROOVE1 - BALL - ARCS IN XZ", 2.125, 0.5, 0.6)
    p.b("G0 Z0.1")
    yy = 0.5
    for k in range(9):
        p.b("G1 Z0. F30.")
        p.b("G18 G2 X2.875 Z0. I0.375 K0. F40.")
        p.b("G17 G0 Z0.1")
        if k < 8:
            yy += 0.25
            p.b("G0 X2.125 Y%s" % p.f(yy))
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


# =============================================================================================== s2 programs
def prog_3318_op1():
    p = Post("inch")
    haas_header(p, 3318, "3318-01 FRAME OP1 - POSTED FOR VF-4", ["T14 D=0.75 - ROUGHER", "T1  D=0.5 - FLAT END MILL"])
    haas_tool(p, 14, 6000, "OUTSIDE ROUGH", -0.6, -0.5, 0.6)
    for z in (-0.25, -0.5):
        p.b("G0 Z0.2")
        p.b("G1 Z%s F30." % p.f(z))
        p.b("G1 X12.375 Y-0.375 F120.")
        p.b("G1 Y17.875")
        p.b("G1 X-0.375")
        p.b("G1 Y-0.375")
        p.b("G0 Z0.6")
        p.b("G0 X-0.6 Y-0.5")
    haas_end_tool(p, 0.6)
    haas_tool(p, 1, 7500, "WINDOW", 6.0, 8.75, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z-0.5 F20.")
    p.b("G1 X2.25 F60.")
    p.b("G1 Y2.25")
    p.b("G1 X9.75")
    p.b("G1 Y15.25")
    p.b("G1 X2.25")
    p.b("G1 Y8.75")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_4471_op1():
    p = Post("inch")
    haas_header(p, 4471, "4471-01 RISER OP1 - TALL FIXTURE", ["T1  D=0.5 - FLAT END MILL", "T7  D=0.5 - LONG REACH 6IN"])
    haas_tool(p, 1, 7500, "FACE", -0.4, 0.25, 2.0)
    p.b("G0 Z0.2")
    p.b("G1 Z0. F40.")
    p.b("G1 X4.4 F80.")
    p.b("G1 Y0.65")
    p.b("G1 X-0.4")
    haas_end_tool(p, 2.0)
    haas_tool(p, 7, 6000, "DEEP POCKET - LONG REACH", 2.0, 1.0, 2.0)
    p.b("G0 Z0.2")
    for z in (-0.75, -1.5, -2.25, -3.0):
        p.b("G1 Z%s F15." % p.f(z))
        p.b("G1 X3.0 F40.")
        p.b("G1 Y1.5")
        p.b("G1 X2.0")
        p.b("G1 Y1.0")
    p.b("G0 Z2.")
    p.b("G0 X1.0 Y2.0")
    p.b("G0 Z0.2")
    p.b("G1 Z-1.0 F15.")
    p.b("G1 X1.5 F40.")
    haas_end_tool(p, 2.0)
    haas_footer(p)
    return p.text()


def prog_4475_op1():
    p = Post("inch")
    haas_header(p, 4475, "4475-02 SPACER OP1 - TWO PARTS G54 G55", ["T4  D=0.375 - FLAT END MILL"])
    for wcs in ("G54", "G55"):
        if wcs == "G54":
            haas_tool(p, 4, 8000, "CONTOUR %s" % wcs, -0.3, -0.2, 0.6, wcs=wcs)
        else:
            p.raw("")
            p.raw("(CONTOUR G55)")
            p.b("G55")
            p.b("G0 X-0.3 Y-0.2")
            p.b("G0 Z0.6")
        p.b("G0 Z0.2")
        p.b("G1 Z-0.375 F25.")
        p.b("G1 X2.1875 F45.")
        p.b("G1 Y2.1875")
        p.b("G1 X-0.1875")
        p.b("G1 Y-0.2")
        p.b("G0 Z0.6")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_5560_op1():
    p = Post("mm")
    haas_header(p, 5560, "5560-01 PLATE OP1 - METRIC CUSTOMER", ["T12 D=10. - FLAT END MILL"])
    haas_tool(p, 12, 8000, "OUTSIDE CONTOUR", -80.0, -10.0, 15.0)
    for z in (-3.0, -6.0):
        p.b("G0 Z3.")
        p.b("G1 Z%s F300." % p.f(z))
        p.b("G1 X205. F900.")
        p.b("G1 Y105.")
        p.b("G1 X-5.")
        p.b("G1 Y-5.")
        p.b("G0 Z15.")
        p.b("G0 X-80. Y-10.")
    haas_end_tool(p, 15.0)
    haas_footer(p)
    return p.text()


# =============================================================================================== s3 library (R arcs, old posts)
def lib_o1207():
    L = ["%", "O1207 (PUMP COVER - MC9 POST 2017)", "(MATL 6061 - T1 1/2 FEM - T13 1/4 BALL)",
         "G0G17G40G49G80G90", "G20", "T1M6", "G0G90G54X1.6Y.8S7000M3", "G43H1Z.6M8", "Z.1",
         "G1Z-.2F25.", "Y1.2F45.",
         "G2X1.6Y1.8R-.5",                # > 180 deg arc (keyhole), centre (1.2,1.5)
         "G1Y2.2",
         "G1X2.2",
         "G2X2.6Y1.8R.4",                 # quarter arc
         "G1Y1.2",
         "G2X2.2Y.8R.4",
         "G1X1.6",
         "G0Z.1",
         "X3.Y1.5",
         "G1Z0.F25.",
         "G3X3.Y2.5Z-.05R.5F40.",         # helical half turn, through X3.5
         "G3X3.Y1.5Z-.1R.5",              # helical half turn back, through X2.5
         "G3X3.Y2.5Z-.15R.5",
         "G3X3.Y1.5Z-.2R.5",
         "G1X3.25",
         "G0Z.6",
         "M9", "G91G28Z0.", "G90",
         "T13M6", "G0G90G54X1.Y2.8S8000M3", "G43H13Z.6M8", "Z.1",
         "G0X1.Y2.8",
         "G1Z-.05F20.",
         "G2X1.8Y2.8R-.6F35.",            # R<0, chord 0.8 < 1.2, the long way round (bulges to Y3.847)
         "G1X1.",
         "G0Z.6",
         "M9", "G91G28Z0.", "G90", "M30", "%"]
    return "\r\n".join(L) + "\r\n"


def lib_o2231():
    L = ["%", "O2231 (CAM PLATE - MC9 POST 2019)",
         "G0G17G40G49G80G90", "G20", "T13M6", "G0G90G54X1.Y.5S8000M3", "G43H13Z.6M8", "Z.1",
         "G1Z0.F20.",
         "G19G3Y1.1Z0.R.5F30.",           # chord 0.6, R0.5: dips to Z-.1 (YZ plane, standard orientation)
         "G1Y1.5",
         "G19G3Y2.1Z0.R.5",
         "G17G0Z.1",
         "X2.Y1.",
         "G1Z-.1F20.",
         "G2X2.75004Y1.R.375F35.",        # chord 0.75004 vs 2R 0.75 - post rounding, within tolerance
         "G2X2.Y1.R.375",                 # second half: full circle as two halves
         "G1X2.1",
         "G0Z.1",
         "X3.Y.5",
         "G1Z-.08F20.",
         "G18G2X3.75Z-.08I.375K0.F30.",   # XZ semicircle, goes down to Z-.455
         "G17G0Z.6",
         "M9", "G91G28Z0.", "G90", "M30", "%"]
    return "\r\n".join(L) + "\r\n"


def lib_o3050():
    # Fanuc 0i-MF, metric, mixed decimal / decimal-less words (least increment 0.001 mm)
    L = ["%", "O3050(BASE PLATE - DOOSAN 2018 - HAND EDITS)",
         "G0G17G40G49G80G90",
         "G21",
         "T12M6",
         "G0G90G54X15000Y-15000S6000M3",
         "G43H12Z50000M8",
         "Z2.",
         "G1Z-5.F250",
         "X165000F900",
         "G3X180000Y0R15000",
         "G1Y92500",
         "G3X165000Y107500R15.",
         "G1X15000",
         "G3X0Y92500R15000",
         "G1Y0",
         "G3X15000Y-15000R15.",
         "G0Z50.",
         "G0X60000Y40000",
         "G1Z-3500F250",
         "G2X60000Y40000I12500J0F600",      # full circle by IJK (decimal-less I)
         "G0Z50.",
         "M9", "G91G28Z0", "G90", "M30", "%"]
    return "\n".join(L) + "\n"


def lib_o4410():
    L = ["%", "O4410 (BOSS - OLD LIBRARY)",
         "G0G17G40G49G80G90", "G20", "T1M6", "G0G90G54X1.5Y1.S7000M3", "G43H1Z.6M8", "Z.1",
         "G1Z-.1F25.",
         "G2X1.5Y1.R.5F40.",              # full circle written with R - controls refuse it
         "G1X2.",
         "G3X3.Y1.R.4",                   # chord 1.0 > 2 x 0.4
         "G1X3.5",
         "G2X3.5Y1.I-.5J0.",              # the same full circle by IJK is fine
         "G0Z.6",
         "M9", "G91G28Z0.", "G90", "M30", "%"]
    return "\n".join(L) + "\n"


LIBRARY_NOTES = """Old program library - notes (Ines, May 2026)

These come off the old shop PC (D:\\NCPROGS) and the Doosan's memory card. Repeat jobs are coming back
(pump covers, cam plates, the base plates for the conveyor customer) and the setters want to run them
without me re-posting everything.

- Written by the old Mastercam 9 post (2016-2020) and edited at the controls. Compact blocks, no spaces,
  numbers like .5 and -.05, CRLF line ends. Arcs are R-format: positive R = 180 deg or less, negative
  R = more than 180 deg. Sometimes the post rounded the end point so the chord is a hair longer than 2R.
- O3050 and the other Doosan files: the Doosan treats a number without a decimal point as thousandths of a
  mm (see machines/doosan_dnm4500_m08.toml). X180000 is 180 mm there. Hand edits mix both styles.
- A few were edited to cut "a full circle with R" - our Haas alarms on that, it is not a valid arc.
- Some cam plates use G18/G19 arcs (profiles in XZ / YZ).
"""


# =============================================================================================== s4 programs
def prog_6120_op1():
    p = Post("inch")
    haas_header(p, 6120, "6120-01 HOUSING OP1", ["T1  D=0.5 - FLAT END MILL", "T3  D=0.125 - FLAT END MILL",
                                                 "T4  D=0.375 - FLAT END MILL", "T9  D=8.5MM - COOLANT THRU DRILL",
                                                 "T21 D=0.75 - INSERT DRILL"])
    haas_tool(p, 1, 7500, "ADAPTIVE1", -0.4, 0.5, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z-0.2 F30.")
    p.b("G1 X4.4 F800.")         # high-feed link the CAM wrote as a G1 - over the VF-2 max cutting feed
    p.b("G1 Y1.0 F120.")
    p.b("G1 X-0.4")
    haas_end_tool(p, 0.6)
    haas_tool(p, 3, 10000, "ENGRAVE SLOT - SMALL CUTTER", 1.0, 1.75, 0.6)
    p.b("G0 Z0.1")
    p.b("G1 Z-0.05 F10.")
    p.b("G1 X3.0 F30.")
    haas_end_tool(p, 0.6)
    haas_tool(p, 4, 8000, "BORE CONTOUR", 2.0, 1.25, 0.6, h=5)
    p.b("G0 Z0.1")
    p.b("G1 Z-0.3 F25.")
    p.b("G2 X2.0 Y1.25 I0.25 J0. F40.")
    haas_end_tool(p, 0.6)
    haas_tool(p, 9, 3000, "DRILL 8.5MM COOLANT THRU", 0.75, 0.75, 0.6, coolant="M88")
    p.b("G0 Z0.1")
    p.b("G1 Z-0.6 F12.")
    p.b("G0 Z0.1")
    p.b("G0 X3.25")
    p.b("G1 Z-0.6 F12.")
    p.b("G0 Z0.6")
    p.b("M89")
    p.b("G53 G0 Z0.")
    haas_tool(p, 21, 2500, "INSERT DRILL 3/4", 2.0, 2.25, 0.6)
    p.b("G0 Z0.1")
    p.b("G1 Z-0.5 F6.")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_7002_op1():
    p = Post("inch")
    haas_header(p, 7002, "7002-01 MOLD BASE OP1 - FULL ROUGH", ["T14 D=0.75 - ROUGHER", "T1  D=0.5 - FLAT END MILL"])
    haas_tool(p, 14, 3000, "POCKET ROUGH - SLOW (TOUGH MATL)", 1.0, 1.0, 0.6)
    p.b("G0 Z0.2")
    z = 0.0
    while z > -2.4 + 1e-9:
        z -= 0.2
        p.b("G1 Z%s F4." % p.f(z))
        y = 1.0
        while y < 9.0 + 1e-9:
            p.b("G1 X15.0 Y%s F9." % p.f(y))
            y += 0.6
            p.b("G1 Y%s" % p.f(min(y, 9.3)))
            p.b("G1 X1.0")
            y += 0.6
            p.b("G1 Y%s" % p.f(min(y, 9.3)))
        p.b("G0 Z%s" % p.f(z + 0.1))
        p.b("G0 X1.0 Y1.0")
    p.b("M0 (CLEAR CHIPS FROM THE POCKET)")
    haas_end_tool(p, 0.6)
    haas_tool(p, 1, 7000, "FINISH WALLS", 0.75, 0.75, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z-2.5 F20.")
    p.b("G1 X15.25 F60.")
    p.b("G1 Y9.55")
    p.b("G1 X0.75")
    p.b("G1 Y0.75")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_0816_edited():
    L = ["%",
         "O00816 (GUSSET - EDITED AT CONTROL)",
         "N10 G90 G17 G20",
         "N20 G53 G0 Z0.",
         "N30 T1 M6",
         "N40 S7000 M3",
         "N50 G54 G0 X-0.4 Y0.25",
         "N60 G43 Z0.6 H1",
         "N70 G0 Z0.1",
         "N80 G1 Z-0.1 F30.",
         "N90 G1 X3.4 F60.",
         "N100 G1 Y0.75",
         "N110 G1 X-0.4",
         "N120 G0 Z0.6",
         "N130 T4 M6",
         "N140 S8000 M3",
         "N150 G0 X1.0 Y1.5",
         "N160 G43 Z0.6 H4",
         "N170 G0 Z0.1",
         "N180 G1 Z-0.25 F25.",
         "N190 G1 X2.5 F40.",
         "N200 G0 Z0.6",
         "N210 M9",
         "N220 G90 G28 Z0.",
         "N230 M5",
         "%"]
    return "\n".join(L) + "\n"


NIGHT_MEMO = """Night shift - what goes on the unattended machines (from the April meeting)

Second shift runs M03 (VF-2) and M05 (VF-4) with nobody on the floor from 18:00 to 22:00, the guard does a
walk-through at 22:00. Rules:
- A program sent for nights must finish inside 4 hours (night_max_min in rules/shop_rules.toml).
- No M0 / optional stops that need a person.
- Everything else as the day rules.
If gpreflight says no, it does not go on the night list. - I.
"""


# =============================================================================================== s5 cycles
def prog_1042_op2():
    p = Post("inch")
    haas_header(p, 1043, "1042-17 MANIFOLD OP2 - HOLES", ["T8  D=0.5 - SPOT DRILL", "T5  D=0.201 - DRILL",
                                                          "T6  1/4-20 - TAP"])
    haas_tool(p, 8, 4500, "SPOT", 0.5, 0.5, 0.6)
    p.b("G0 Z0.2")
    p.b("G98 G82 X0.5 Y0.5 Z-0.11 R0.1 P0.3 F15.")
    p.b("X3.5")
    p.b("Y2.5")
    p.b("X0.5")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_tool(p, 5, 4000, "DRILL - PECK", 0.5, 0.5, 0.6)
    p.b("G0 Z0.2")
    p.b("G98 G83 X0.5 Y0.5 Z-0.85 R0.1 Q0.1 F12.")
    p.b("X3.5")
    p.b("Y2.5")
    p.b("X0.5")
    p.b("G80")
    p.b("G0 X1.25 Y0.375")
    p.b("G99 G83 X1.25 Y0.375 Z-0.6 R0.1 Q0.15 F12.")
    p.b("G91 X0.375 L4")
    p.b("G90 G80")
    p.b("G0 Z0.6")
    haas_end_tool(p, 0.6)
    haas_tool(p, 6, 600, "TAP 1/4-20", 0.5, 0.5, 0.6)
    p.b("G0 Z0.3")
    p.b("G98 G84 X0.5 Y0.5 Z-0.6 R0.3 F30.")
    p.b("X3.5")
    p.b("Y2.5")
    p.b("X0.5")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def prog_2210_op2():
    p = Post("mm")
    fanuc_header(p, 2211, "2210-03 BRACKET OP2 - HOLES - DNM", ["T17 D=6.8 - DRILL", "T18 M8X1.25 - TAP",
                                                                 "T9  D=8.5 - COOLANT THRU DRILL"])
    fanuc_tool(p, 17, 3500, "DRILL M8 HOLES - CHIP BREAK", 20.0, 20.0, 30.0)
    p.b("G0 Z10.")
    p.b("G99 G73 X20. Y20. Z-18. R2. Q3. F420.")
    p.b("G91 X25. K3")
    p.b("G90 G80")
    p.b("G0 Z30.")
    fanuc_end_tool(p, 30.0)
    fanuc_tool(p, 18, 500, "TAP M8", 20.0, 20.0, 30.0)
    p.b("G0 Z10.")
    p.b("G99 G84 X20. Y20. Z-15. R5. F625.")
    p.b("G91 X25. K3")
    p.b("G90 G80")
    fanuc_end_tool(p, 30.0)
    fanuc_tool(p, 9, 3000, "DRILL 8.5 THRU COOLANT", 20.0, 60.0, 30.0, coolant="M88")
    p.b("G0 Z10.")
    p.b("G98 G83 X20. Y60. Z-25. R2. Q5. F300.")
    p.b("X100.")
    p.b("G80")
    fanuc_end_tool(p, 30.0)
    fanuc_footer(p)
    return p.text()


def prog_6120_op2():
    p = Post("inch")
    haas_header(p, 6121, "6120-01 HOUSING OP2 - TAPPED HOLES", ["T19 D=0.5 - DRILL", "T5  D=0.201 - DRILL",
                                                                "T16 5/16-18 - TAP"])
    haas_tool(p, 5, 4000, "DRILL 5/16-18 TAP DRILL (F DRILL ON ORDER - USING #7 FOR TRYOUT)", 1.0, 1.0, 0.6)
    p.b("G0 Z0.2")
    p.b("G98 G81 X1.0 Y1.0 Z-0.75 R0.1 F14.")
    p.b("X3.0")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_tool(p, 16, 500, "TAP 5/16-18", 1.0, 1.0, 0.6)
    p.b("G0 Z0.3")
    p.b("G98 G84 X1.0 Y1.0 Z-0.6 R0.3 F25.")
    p.b("X3.0")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


# =============================================================================================== s6 lathe
def lathe_8801():
    p = Post("inch")
    p.raw("%")
    p.raw("O08801 (8801-04 BUSHING OP1)")
    p.raw("(T1 OD ROUGH CNMG 432 - T2 OD FINISH VNMG 331)")
    p.b("G18 G20 G40 G80 G99")
    p.b("G28 U0.")
    p.b("G28 W0.")
    p.raw("")
    p.raw("(FACE AND ROUGH OD)")
    p.b("T101")
    p.b("G50 S3000")
    p.b("G96 S650 M3")
    p.b("G54 M8")
    p.b("G0 X3.2 Z0.1")
    p.b("G1 Z0. F0.01")
    p.b("X-0.0625 F0.006")
    p.b("G0 Z0.1")
    p.b("X3.1")
    p.b("G90 X2.85 Z-1.25 F0.012")
    p.b("X2.7")
    p.b("X2.55")
    p.b("G0 X3.1 Z0.1")
    p.b("M9")
    p.b("G28 U0. W0.")
    p.raw("")
    p.raw("(FINISH OD)")
    p.b("T202")
    p.b("G50 S3000")
    p.b("G96 S800 M3")
    p.b("M8")
    p.b("G0 X2.0 Z0.1")
    p.b("G1 Z0. F0.005")
    p.b("X2.25 Z-0.125")
    p.b("W-0.625")
    p.b("G3 X2.5 Z-0.875 R0.125")
    p.b("G1 W-0.375")
    p.b("U0.3")
    p.b("G0 X3.2 Z0.1")
    p.b("M9")
    p.b("G28 U0. W0.")
    p.b("M5")
    p.b("M30")
    p.raw("%")
    return p.text()


def lathe_8803():
    p = Post("inch")
    p.raw("%")
    p.raw("O08803 (8803-02 FLANGE OP1 - POSTED FOR PUMA)")
    p.b("G18 G20 G40 G80 G99")
    p.b("G28 U0.")
    p.b("G28 W0.")
    p.b("T101")
    p.b("G50 S1500")
    p.b("G96 S500 M3")
    p.b("G54 M8")
    p.b("G0 X13.0 Z0.1")
    p.b("G1 Z0. F0.01")
    p.b("X4.0 F0.008")
    p.b("G0 Z0.1")
    p.b("X12.9")
    p.b("G90 X12.6 Z-0.75 F0.012")
    p.b("X12.3")
    p.b("G0 X13.0 Z0.1")
    p.b("M9")
    p.b("G28 U0. W0.")
    p.b("M5")
    p.b("M30")
    p.raw("%")
    return p.text()


def lathe_8802():
    p = Post("mm")
    p.raw("%")
    p.raw("O8802 (8802-01 PIN OP1 - PUMA)")
    p.b("G18 G21 G40 G80 G99")
    p.b("G28 U0. W0.")
    p.b("T0101")
    p.b("G96 S180 M3")
    p.b("G0 X42. Z2. M8")
    p.b("G1 Z0. F0.2")
    p.b("X-1.6 F0.15")
    p.b("G0 Z2.")
    p.b("X40.")
    p.b("G90 X36. Z-40. F0.25")
    p.b("X32.")
    p.b("G0 X42. Z2.")
    p.b("G28 U0. W0.")
    p.b("T0303")
    p.b("G97 S4000 M3")
    p.b("G0 X0. Z5.")
    p.b("G1 Z-12. F0.08")
    p.b("G0 Z5.")
    p.b("G28 U0. W0.")
    p.b("M5")
    p.b("M30")
    p.raw("%")
    return p.text()


def lathe_o0301():
    L = ["%", "O0301 (SHAFT - HAND WRITTEN AT THE PUMA - G71)",
         "G18G21G40G99",
         "G28U0W0",
         "T0101",
         "G50S2500",
         "G96S200M3",
         "G0X52.Z2.M8",
         "G71U2.R0.5",
         "G71P100Q200U0.4W0.1F0.25",
         "N100G0X20.",
         "G1Z-15.F0.15",
         "X30.Z-25.",
         "Z-50.",
         "N200X52.",
         "G70P100Q200",
         "G0X100.Z100.",
         "M30", "%"]
    return "\n".join(L) + "\n"


LATHE_NOTES = """Lathe programs - what is different from the mills (Ines, July 2026)

- L01 Haas ST-20 (inch) and L02 Doosan Puma 2600 (Fanuc 0i-TF, metric, G-code system A).
- X is a DIAMETER in the program. I on an arc is a radius (incremental, like the mills), K is Z.
- U and W are incremental X (diameter) and Z. There is no G91 on these.
- G90 on a lathe is NOT absolute mode: it is the OD/ID turning cycle (rapid to X, feed to Z, feed back up to
  the start diameter, rapid back to the start Z). Following lines with only X are more passes.
- G99 = feed per revolution (in/rev, mm/rev), G98 = feed per minute.
- G96 S = constant surface speed (SFM on the Haas, m/min on the Puma); the RPM goes up as the diameter
  goes down and is capped by G50 S. Shop rule: never a G96 before a G50 clamp. G97 S = plain RPM.
- Chucks: the ST-20's 8.3 in chuck is rated 3400 rpm, the Puma's 10 in 3000 rpm (also in the profiles).
- T0101 / T101 = turret station 1 with offset 1, no M6.
- The setters write some programs at the Puma with G71/G70 roughing cycles. I do not expect gpreflight to
  simulate those, but it must say so loudly with the line, never just skip them.
- Report X as a diameter - that is how everybody here reads a lathe.
"""


# =============================================================================================== s7 Sinumerik
def sin_9104_op1():
    p = Post("mm", start=10, inc=10, sin=True)
    p.c("9104-01 HOUSING OP1 - DMC 635 V - 828D - posted 2026-10-21")
    p.c('T="FACE_50" D50 / T="EM_12" D12 / T="NCSPOT_12" / T="DRILL_6_8"')
    p.b("G17 G90 G71 G94 G40")
    p.b("G0 SUPA Z0 D0")
    p.b('T="FACE_50" M6')
    p.b("D1")
    p.b("S2800 M3 M8")
    p.b("G54")
    p.b("G0 X-30 Y12")
    p.b("G0 Z15")
    p.b("G0 Z2")
    p.b("G1 Z0 F800")
    p.b("G1 X150 F1500")
    p.b("G1 Y52")
    p.b("G1 X-30")
    p.b("G0 Z15")
    p.b("G0 SUPA Z0 D0")
    p.b('T="EM_12" M6')
    p.b("D1")
    p.b("S9000 M3 M8")
    p.b("G0 X-10 Y-6")
    p.b("G0 Z15")
    p.b("G0 Z2")
    p.b("G1 Z-6 F600")
    p.b("G1 X100 F1800")
    p.b("G3 X126 Y20 CR=26")
    p.b("G1 Y44")
    p.b("G3 X100 Y70 CR=26")
    p.b("G1 X20")
    p.b("G3 X-6 Y44 CR=26")
    p.b("G1 Y-6")
    p.b("G1 X-10")
    p.b("G0 Z15")
    p.b("G0 X60 Y38")
    p.b("G0 Z2")
    p.b("G1 Z-4 F600")
    p.b("G2 X60 Y38 I10 J0 F1500")
    p.b("G0 Z15")
    p.b("G0 SUPA Z0 D0")
    p.b('T="NCSPOT_12" M6')
    p.b("D1")
    p.b("S4000 M3 M8")
    p.b("G0 X20 Y15")
    p.b("G0 Z15")
    p.b("F300")
    p.b("MCALL CYCLE81(15,0,2,-2.5,)")
    for (x, y) in ((20, 15), (100, 15), (100, 55), (20, 55)):
        p.b("X%d Y%d" % (x, y))
    p.b("MCALL")
    p.b("G0 SUPA Z0 D0")
    p.b('T="DRILL_6_8" M6')
    p.b("D1")
    p.b("S4500 M3 M8")
    p.b("G0 X20 Y15")
    p.b("G0 Z15")
    p.b("F450")
    p.b("MCALL CYCLE82(15,0,2,-18,,0.5)")
    for (x, y) in ((20, 15), (100, 15), (100, 55), (20, 55)):
        p.b("X%d Y%d" % (x, y))
    p.b("MCALL")
    p.b("G0 X60 Y38")
    p.b("CYCLE81(15,0,2,,12)")
    p.b("G0 SUPA Z0 D0")
    p.b("M5 M9")
    p.b("M30")
    return p.text()


SIN_NOTES = """Sinumerik 828D on the DMG (M14) - what I have seen in its programs (Ines, October 2026)

From the DMG's programming manual and our Sinumerik post. Only what we actually use:
- Comments start with ;  (not parentheses). Files are .MPF, N numbers in steps of 10.
- G71 = METRIC, G70 = inch (on the Fanucs G71 is a lathe roughing cycle - do not mix them up).
- G500 = no work offset, G54..G57 as usual.
- Tools by name: T="EM_12" M6, then D1 switches the tool length on (no G43). D0 switches it off.
  The setup sheet maps each name to our crib number and the measured length.
- G0 SUPA Z0 D0 = go to machine Z0 with the length off (like G53 G0 Z0.).
- Arcs: G2/G3 with I J K (incremental centre) or CR= radius; CR negative = more than 180 deg, like R.
- Drilling cycles are calls, not G-codes:
    CYCLE81(RTP, RFP, SDIS, DP, DPR)        drill: rapid to RFP+SDIS, feed to DP (or RFP-DPR if DP is
                                            empty), rapid to RTP. All absolute except DPR.
    CYCLE82(RTP, RFP, SDIS, DP, DPR, DTB)   same with a dwell of DTB seconds at the bottom.
  A cycle on its own line runs once at the current position. MCALL CYCLE81(...) makes it modal: it runs
  after every following positioning line until a bare MCALL. Between holes the tool stays at RTP.
  There is no G98/G99 - the retract plane is RTP.
- Feeds are mm/min (G94), F can sit on its own line.
"""


def linuxcnc_tr1():
    L = ["%", "(TR1 - SOFT JAW BORE - LINUXCNC)", "G20 G17 G90 G40 G49 G80", "T3 M6", "G43 H3", "S3000 M3",
         "G0 X1.0 Y1.0 Z0.25", "G1 Z-0.1 F8", "G2 X1.0 Y1.0 I0.5 J0 F12", "G0 Z1.0", "M5", "M2", "%"]
    return "\n".join(L) + "\n"


# =============================================================================================== s8 clamps
def prog_5120(g98):
    p = Post("mm")
    fanuc_header(p, 5120, "5120-02 VALVE BODY OP1 - DNM%s" % (" - REV2 G98" if g98 else ""),
                 ["T17 D=6.8 - DRILL", "T12 D=10. - FLAT END MILL"])
    fanuc_tool(p, 12, 8000, "FACE SPOT", 10.0, 25.0, 30.0)
    p.b("G0 Z3.")
    p.b("G1 Z-1. F400.")
    p.b("G1 X60. F1200.")
    p.b("G0 Z30.")
    fanuc_end_tool(p, 30.0)
    fanuc_tool(p, 17, 3500, "DRILL ROW - CHIP BREAK", 20.0, 40.0, 30.0)
    p.b("G%d G73 X20. Y40. Z-18. R2. Q3. F420." % (98 if g98 else 99))
    p.b("G91 X25. K4")
    p.b("G90 G80")
    p.b("G0 Z30.")
    fanuc_end_tool(p, 30.0)
    fanuc_footer(p)
    return p.text()


def prog_5121():
    p = Post("inch")
    haas_header(p, 5121, "5121-01 YOKE OP1", ["T1  D=0.5 - FLAT END MILL", "T4  D=0.375 - FLAT END MILL"])
    haas_tool(p, 1, 7500, "FINISH WALLS", -0.5, -0.25, 0.6)
    p.b("G0 Z0.1")
    p.b("G1 Z-0.35 F25.")
    p.b("G1 X4.5 F45.")          # along the fixed jaw, inside the clearance
    p.b("G1 Y2.75")
    p.b("G1 X-0.25")
    p.b("G1 Y-0.25")
    p.b("G0 Z0.6")
    haas_end_tool(p, 0.6)
    haas_tool(p, 4, 8000, "POCKETS", 1.0, 1.0, 0.6)
    p.b("G0 Z0.2")
    p.b("G1 Z-0.2 F25.")
    p.b("G1 X1.5 F40.")
    p.b("G0 Z0.2")
    p.b("G0 X3.75 Y1.25")          # stay-down link across the strap clamp
    p.b("G1 Z-0.2 F25.")
    p.b("G1 X3.25 F40.")
    p.b("G0 Z0.6")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


def sin_9104_op2():
    p = Post("mm", start=10, inc=10, sin=True)
    p.c("9104-02 HOUSING OP2 - DMC 635 V - flipped, clamped on the bosses")
    p.b("G17 G90 G71 G94 G40")
    p.b("G0 SUPA Z0 D0")
    p.b('T="DRILL_6_8" M6')
    p.b("D1")
    p.b("S4500 M3 M8")
    p.b("G54")
    p.b("G0 X15 Y35")
    p.b("G0 Z30")
    p.b("F450")
    p.b("MCALL CYCLE81(12,0,2,-14,)")
    for x in (15, 45, 75, 105):
        p.b("X%d Y35" % x)
    p.b("MCALL")
    p.b("G0 Z30")
    p.b("G0 SUPA Z0 D0")
    p.b("M5 M9")
    p.b("M30")
    return p.text()


NEAR_MISS = """Near miss - M08 Doosan - job 5120-02 valve body op1 - 2026-11-03, 2nd shift
Reported by: setter (TK). Witness: second-shift lead.

The 6.8 drill went from hole 3 to hole 4 of the top row at the R plane (2 mm above the part) and the flutes
touched the toe clamp TOE-2, which sits between those holes on the flange. Scratched clamp, no crash, the
operator hit feed hold. The program uses G99 (back to R between holes). It ran fine in September when the
part was clamped on the ends.

Action (Ines): from now on the setters draw the clamps and vise jaws on the setup sheet as boxes in the part's
work coordinates, top Z included, and gpreflight checks every move against them with the shop clearance
(0.100 in / 2.5 mm). Retract planes of drilling cycles included.
"""


# =============================================================================================== s9 through holes
def prog_6120_op3():
    p = Post("inch")
    haas_header(p, 6122, "6120-01 HOUSING OP3 - THRU HOLES", ["T8 D=0.5 - SPOT", "T19 D=0.5 - DRILL"])
    haas_tool(p, 8, 4500, "SPOT", 1.0, 0.75, 0.6)
    p.b("G0 Z0.2")
    p.b("G98 G81 X1.0 Y0.75 Z-0.1 R0.1 F15.")
    p.b("X3.0")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_tool(p, 19, 1800, "DRILL THRU", 1.0, 0.75, 0.6)
    p.b("G0 Z0.2")
    p.b("G98 G83 X1.0 Y0.75 Z-1.4 R0.1 Q0.25 F9.")
    p.b("X3.0")
    p.b("G80")
    haas_end_tool(p, 0.6)
    haas_footer(p)
    return p.text()


# =============================================================================================== write all
def build(out):
    S = "samples/shop/"
    put(S + "machines/README.txt", MACHINES_README)
    put(S + "machines/haas_vf2_m03.toml", VF2)
    put(S + "machines/haas_vf4_m05.toml", VF4)
    put(S + "machines/doosan_dnm4500_m08.toml", DNM)
    put(S + "machines/haas_st20_l01.toml", ST20)
    put(S + "machines/doosan_puma2600_l02.toml", PUMA)
    put(S + "machines/dmg_dmc635v_m14.toml", DMG)
    put(S + "machines/bridgeport_tr1_linuxcnc.toml", TR1)
    put("check_inputs/haas_vf2_badctl.toml", BADCTL)
    put(S + "tools/tool_library.csv", tools_csv())
    put(S + "rules/shop_rules.toml", RULES)
    put(S + "rules/NIGHT_SHIFT.txt", NIGHT_MEMO)
    # s1
    put(S + "posts/1042-17_manifold_op1.nc", prog_1042_op1())
    put(S + "posts/2210-03_bracket_op1.nc", prog_2210_op1())
    put(S + "posts/1187-02_cover_op1.nc", prog_1187_op1())
    put(S + "posts/edited_at_control/O0815_FIXTURE_PLATE.nc", prog_0815_edited())
    put(S + "posts/README_posting.txt", POSTING_README)
    # s2
    put(S + "posts/3318-01_frame_op1.nc", prog_3318_op1())
    put(S + "posts/4471-01_riser_op1.nc", prog_4471_op1())
    put(S + "posts/4475-02_spacer_op1.nc", prog_4475_op1())
    put(S + "posts/5560-01_plate_op1.nc", prog_5560_op1())
    put(S + "setups/1042-17_op1_M03.setup.toml", setup_toml(
        "1042-17", 1, "M03", "inch", "DR", "2026-03-09", {"G54": [-15.25, -8.4, -14.125]},
        {1: (1, 3.8125), 2: (2, 3.5)}, stock=((0.0, 0.0, -1.5), (4.0, 3.0, 0.0))))
    put(S + "setups/3318-01_op1_M05.setup.toml", setup_toml(
        "3318-01", 1, "M05", "inch", "KP", "2026-03-30", {"G54": [-30.0, -18.9, -16.5]},
        {14: (14, 4.25), 1: (1, 3.8125)}, stock=((0.0, 0.0, -0.75), (12.0, 17.5, 0.0))))
    put(S + "setups/3318-01_op1_M03.setup.toml", setup_toml(
        "3318-01", 1, "M03", "inch", "TK", "2026-04-07", {"G54": [-17.0, -15.45, -14.25]},
        {14: (14, 4.25), 1: (1, 3.8125)}, stock=((0.0, 0.0, -0.75), (12.0, 17.5, 0.0)),
        notes="VF-4 busy - moved to the VF-2 for second shift (TK)"))
    put(S + "setups/4471-01_op1_M03.setup.toml", setup_toml(
        "4471-01", 1, "M03", "inch", "DR", "2026-04-08", {"G54": [-14.0, -8.0, -8.9]},
        {1: (1, 3.8125), 7: (7, 7.25)}, stock=((0.0, 0.0, -4.0), (4.0, 2.5, 0.0)),
        notes="Riser on the 6 in tall fixture plate + 1-2-3 blocks. Long reach T7 for the deep pocket."))
    put(S + "setups/4475-02_op1_M03.setup.toml", setup_toml(
        "4475-02", 1, "M03", "inch", "DR", "2026-04-09", {"G54": [-20.0, -10.0, -14.5]},
        {4: (4, 3.125)}, stock=((0.0, 0.0, -0.5), (2.0, 2.0, 0.0)),
        notes="Two vises on the table, same jaws, same height"))
    put(S + "setups/5560-01_op1_M03.setup.toml", setup_toml(
        "5560-01", 1, "M03", "inch", "KP", "2026-04-10", {"G54": [-27.5, -12.0, -14.0]},
        {12: (12, 3.6875)}, stock=((0.0, 0.0, -0.3937), (7.874, 3.937, 0.0)),
        notes="Metric customer job, program is G21, offsets in inches as always"))
    put(S + "setups/2210-03_op1_M08.setup.toml", setup_toml(
        "2210-03", 1, "M08", "mm", "TK", "2026-03-11", {"G54": [-420.0, -260.0, -365.0]},
        {11: (11, 98.5), 12: (12, 92.0), 20: (20, 88.25)}, stock=((-2.0, -2.0, -12.0), (122.0, 82.0, 0.5))))
    # s3
    put(S + "library/O1207_PUMP_COVER.NC", lib_o1207())
    put(S + "library/O2231_CAM_PLATE.NC", lib_o2231())
    put(S + "library/O3050_DOOSAN_BASE.NC", lib_o3050())
    put(S + "library/O4410_BOSS.NC", lib_o4410())
    put(S + "library/LIBRARY_NOTES.txt", LIBRARY_NOTES)
    put(S + "setups/3050_base_M08.setup.toml", setup_toml(
        "3050", 1, "M08", "mm", "TK", "2026-05-12", {"G54": [-400.0, -300.0, -360.0]},
        {12: (12, 92.0)}, stock=((-2.0, -16.0, -10.0), (182.0, 112.0, 0.0))))
    # s4
    put(S + "posts/6120-01_housing_op1.nc", prog_6120_op1())
    put(S + "posts/7002-01_mold_base_op1.nc", prog_7002_op1())
    put(S + "posts/edited_at_control/O0816_GUSSET.nc", prog_0816_edited())
    put(S + "setups/6120-01_op1_M03.setup.toml", setup_toml(
        "6120-01", 1, "M03", "inch", "DR", "2026-04-20", {"G54": [-16.0, -9.0, -14.0]},
        {1: (1, 3.8125), 3: (3, 2.75), 4: (4, 3.125), 5: (5, 4.4375), 9: (9, 4.875), 21: (21, 5.5)},
        stock=((0.0, 0.0, -1.25), (4.0, 2.5, 0.0))))
    put(S + "setups/7002-01_op1_M05.setup.toml", setup_toml(
        "7002-01", 1, "M05", "inch", "KP", "2026-04-21", {"G54": [-30.0, -14.0, -17.0]},
        {14: (14, 4.25), 1: (1, 3.8125)}, stock=((0.0, 0.0, -3.0), (16.0, 10.3, 0.0))))
    put(S + "setups/O0816_gusset_M03.setup.toml", setup_toml(
        "0816", 1, "M03", "inch", "DR", "2026-04-22", {"G54": [-15.0, -8.0, -14.0]},
        {1: (1, 3.8125), 4: (4, 3.125)}))
    # s5
    put(S + "posts/1042-17_manifold_op2.nc", prog_1042_op2())
    put(S + "posts/2210-03_bracket_op2_DNM.nc", prog_2210_op2())
    put(S + "posts/6120-01_housing_op2.nc", prog_6120_op2())
    put(S + "setups/1042-17_op2_M03.setup.toml", setup_toml(
        "1042-17", 2, "M03", "inch", "DR", "2026-03-10", {"G54": [-15.25, -8.4, -14.125]},
        {8: (8, 3.375), 5: (5, 4.4375), 6: (6, 4.125)}, stock=((0.0, 0.0, -1.5), (4.0, 3.0, 0.0))))
    put(S + "setups/2210-03_op2_M08.setup.toml", setup_toml(
        "2210-03", 2, "M08", "mm", "TK", "2026-03-12", {"G54": [-420.0, -260.0, -365.0]},
        {17: (17, 101.5), 18: (18, 96.0), 9: (9, 118.0)}, stock=((0.0, 0.0, -12.0), (120.0, 80.0, 0.0))))
    put(S + "setups/6120-01_op2_M03.setup.toml", setup_toml(
        "6120-01", 2, "M03", "inch", "DR", "2026-04-23", {"G54": [-16.0, -9.0, -14.0]},
        {5: (5, 4.4375), 16: (16, 4.0), 19: (19, 5.125)}, stock=((0.0, 0.0, -1.25), (4.0, 2.5, 0.0))))
    # s6
    put(S + "lathe/8801-04_bushing_op1.nc", lathe_8801())
    put(S + "lathe/8803-02_flange_op1.nc", lathe_8803())
    put(S + "lathe/8802-01_pin_op1.nc", lathe_8802())
    put(S + "lathe/O0301_SHAFT_G71.NC", lathe_o0301())
    put(S + "lathe/LATHE_NOTES.txt", LATHE_NOTES)
    put(S + "setups/8801-04_op1_L01.setup.toml", setup_toml(
        "8801-04", 1, "L01", "inch", "MS", "2026-07-14", {"G54": [0.0, 0.0, -12.375]}, {}))
    put(S + "setups/8803-02_op1_L01.setup.toml", setup_toml(
        "8803-02", 1, "L01", "inch", "MS", "2026-07-15", {"G54": [0.0, 0.0, -11.0]}, {},
        notes="Puma was down - tried it on the ST-20"))
    put(S + "setups/8802-01_op1_L02.setup.toml", setup_toml(
        "8802-01", 1, "L02", "mm", "MS", "2026-07-16", {"G54": [0.0, 0.0, -420.0]}, {}))
    # s7
    put(S + "dmg/9104-01_HOUSING_OP1.MPF", sin_9104_op1())
    put(S + "dmg/SINUMERIK_NOTES.txt", SIN_NOTES)
    put(S + "setups/9104-01_op1_M14.setup.toml", setup_toml(
        "9104-01", 1, "M14", "mm", "TK", "2026-10-22", {"G54": [-320.0, -260.0, -330.0]},
        {"FACE_50": (11, 96.0), "EM_12": (23, 88.5), "NCSPOT_12": (24, 82.0), "DRILL_6_8": (17, 101.5)},
        stock=((-2.0, -2.0, -25.0), (122.0, 66.0, 0.5)), named=True))
    put(S + "toolroom/TR1_SOFT_JAW_BORE.ngc", linuxcnc_tr1())
    # s8
    put(S + "posts/5120-02_valve_body_op1_DNM.nc", prog_5120(False))
    put(S + "posts/5120-02_valve_body_op1_DNM_rev2.nc", prog_5120(True))
    put(S + "posts/5121-01_yoke_op1.nc", prog_5121())
    put(S + "dmg/9104-02_HOUSING_OP2.MPF", sin_9104_op2())
    put(S + "setups/NEAR_MISS_5120-02.txt", NEAR_MISS)
    put(S + "setups/5120-02_op1_M08.setup.toml", setup_toml(
        "5120-02", 1, "M08", "mm", "TK", "2026-11-04", {"G54": [-430.0, -250.0, -370.0]},
        {12: (12, 92.0), 17: (17, 101.5)}, stock=((0.0, 0.0, -30.0), (150.0, 60.0, 0.0)),
        clamps=[("TOE-1", (-30.0, 30.0, 0.0), (-5.0, 50.0, 22.0)), ("TOE-2", (80.0, 33.0, 0.0), (86.0, 58.0, 22.0)),
                ("TOE-3", (155.0, 30.0, 0.0), (180.0, 50.0, 22.0))], clearance=2.5,
        notes="Clamped on the flange between holes 3 and 4 (see NEAR_MISS_5120-02.txt)"))
    put(S + "setups/5121-01_op1_M03.setup.toml", setup_toml(
        "5121-01", 1, "M03", "inch", "DR", "2026-11-05", {"G54": [-16.0, -9.0, -14.0]},
        {1: (1, 3.8125), 4: (4, 3.125)}, stock=((0.0, 0.0, -1.0), (4.25, 2.5, 0.0)),
        clamps=[("VISE-FIXED", (-1.0, -0.6, -1.5), (5.25, 0.0, -0.25)),
                ("VISE-MOVING", (-1.0, 2.5, -1.5), (5.25, 3.1, -0.25)),
                ("STRAP-1", (2.0, 1.0, -0.25), (2.75, 1.5, 0.6))], clearance=0.1,
        notes="6 in Kurt vise, part 0.25 above the jaws; strap clamp over the rib for the second op"))
    put(S + "setups/9104-02_op2_M14.setup.toml", setup_toml(
        "9104-02", 2, "M14", "mm", "TK", "2026-11-06", {"G54": [-320.0, -260.0, -330.0]},
        {"DRILL_6_8": (17, 101.5)}, stock=((0.0, 0.0, -24.0), (120.0, 64.0, 0.0)),
        clamps=[("TOE-A", (55.0, 25.0, 0.0), (65.0, 50.0, 18.0)), ("TOE-B", (125.0, 20.0, 0.0), (150.0, 45.0, 18.0))],
        clearance=2.5, named=True))
    # s10 (the program itself is generated by gen/make_big.py)
    put(S + "setups/7710-01_op1_M05.setup.toml", setup_toml(
        "7710-01", 1, "M05", "inch", "KP", "2026-12-01", {"G54": [-28.0, -14.0, -17.5]},
        {13: (13, 3.25)}, stock=((0.0, 0.0, -1.0), (6.0, 4.0, 0.0)),
        notes="Mould insert core, 3D finish with the 1/4 ball, about 6 hours"))
    # s9
    put(S + "posts/6120-01_housing_op3.nc", prog_6120_op3())
    put(S + "setups/6120-01_op3_M03.setup.toml", setup_toml(
        "6120-01", 3, "M03", "inch", "DR", "2026-11-18", {"G54": [-16.0, -9.0, -14.0]},
        {8: (8, 3.375), 19: (19, 5.125)}, stock=((0.0, 0.0, -1.25), (4.0, 1.5, 0.0))))
    put(S + "setups/6120-01_op3_parallels_M03.setup.toml", setup_toml(
        "6120-01", 3, "M03", "inch", "DR", "2026-11-19", {"G54": [-16.0, -9.0, -14.0]},
        {8: (8, 3.375), 19: (19, 5.125)}, stock=((0.0, 0.0, -1.25), (4.0, 1.5, 0.0)), through_ok=True,
        notes="On 1/2 parallels spread apart, holes clear the parallels"))
    for rel, text in FILES.items():
        path = os.path.join(out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    return sorted(FILES)


POSTING_README = """How posts land here (Ines)

Fusion 360 posts go to posts/ as <job>-<rev>_<part>_op<N>.nc. Haas post (NGC) for M03/M05, Fanuc post for the
Doosan (M08). Programs the setters changed at the control come back by USB into posts/edited_at_control/.
Every program says G20 or G21 near the top. Line numbers in reports: count lines in the file (the % line is
line 1), and give the N number too when the block has one - the setters search for N, I search for lines.
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    random.seed(2017)
    for r in build(a.out):
        pass
    print("wrote %d files" % len(FILES))
