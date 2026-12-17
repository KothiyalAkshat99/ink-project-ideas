"""Boards and schematics as KiCad 7 writes them, invented. Seeded; standard library only."""
import math
import random
import uuid

LAYERS = """  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (44 "Edge.Cuts" user)
    (49 "F.Fab" user)
  )
"""


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Uid:
    def __init__(u, seed):
        u.r = random.Random(f"uid {seed}")

    def __call__(u):
        h = "%032x" % u.r.getrandbits(128)
        return f"{h[:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:]}"


# name: (library, size of the courtyard, [(pad, x, y, w, h)], through hole)
def two(pitch, w, h):
    return [("1", -pitch / 2, 0, w, h), ("2", pitch / 2, 0, w, h)]


def rows(n, pitch, gap, w, h):
    m = n // 2
    return [(str(i + 1), -gap / 2, (i - (m - 1) / 2) * pitch, w, h) for i in range(m)] + [(str(m + i + 1), gap / 2, ((m - 1) / 2 - i) * pitch, w, h) for i in range(m)]


def line(n, pitch, d):
    return [(str(i + 1), 0, i * pitch, d, d) for i in range(n)]


SHAPE = {
    "R": ("Resistor_SMD:R_0805_2012Metric", two(1.825, 1.025, 1.4), False),
    "R6": ("Resistor_SMD:R_0603_1608Metric", two(1.65, .8, .95), False),
    "C": ("Capacitor_SMD:C_0805_2012Metric", two(1.9, 1, 1.45), False),
    "CP": ("Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", two(3.5, 1.6, 1.6), True),
    "D": ("Diode_SMD:D_SMA", two(4, 2.5, 1.8), False),
    "LED": ("LED_SMD:LED_0805_2012Metric", two(1.875, .975, 1.4), False),
    "Q": ("Package_TO_SOT_SMD:SOT-23", [("1", -.94, -.95, 1.3, .6), ("2", -.94, .95, 1.3, .6), ("3", .94, 0, 1.3, .6)], False),
    "U8": ("Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", rows(8, 1.27, 4.95, 1.95, .6), False),
    "U16": ("Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", rows(16, 1.27, 4.95, 1.95, .6), False),
    "J2": ("TerminalBlock:TerminalBlock_bornier-2_P5.08mm", line(2, 5.08, 3), True),
    "J4": ("Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", line(4, 2.54, 1.7), True),
    "L": ("Inductor_SMD:L_12x12mm_H8mm", two(10, 3, 5.4), False),
}


class Board:
    def __init__(b, seed, title):
        b.u, b.title, b.nets, b.parts, b.rest = Uid(seed), title, [""], [], []
        b.rev, b.extra = "3", ""

    def net(b, n):
        if n not in b.nets:
            b.nets.append(n)
        return b.nets.index(n)

    def part(b, ref, val, shape, x, y, a, nets, layer="F.Cu"):
        for n in nets:
            b.net(n)
        b.parts.append(dict(ref=ref, val=val, shape=shape, x=x, y=y, a=a, nets=nets, layer=layer, id=b.u(), ids=[b.u() for _ in range(8 + len(nets))]))

    def pad_at(b, ref, pad):
        p = next(p for p in b.parts if p["ref"] == ref)
        q = next(q for q in SHAPE[p["shape"]][1] if q[0] == pad)
        t = math.radians(p["a"])
        return round(p["x"] + q[1] * math.cos(t) + q[2] * math.sin(t), 4), round(p["y"] - q[1] * math.sin(t) + q[2] * math.cos(t), 4)

    def track(b, net, *pts, w=.25, layer="F.Cu"):
        for p, q in zip(pts, pts[1:]):
            p, q = (b.pad_at(*z) if isinstance(z[0], str) else z for z in (p, q))
            if p != q:
                b.rest.append(("segment", net, p, q, w, layer, b.u()))

    def via(b, net, x, y):
        b.rest.append(("via", net, (x, y), b.u()))

    def foot(b, p):
        lib, pads, tht = SHAPE[p["shape"]]
        at = f"{num(p['x'])} {num(p['y'])}" + (f" {num(p['a'])}" if p["a"] else "")
        an = f" {num(p['a'])}" if p["a"] else ""
        side = p["layer"][0]
        m = -1 if side == "B" else 1
        s = f'  (footprint "{lib}" (layer "{p["layer"]}")\n    (tstamp {p["id"]})\n    (at {at})\n'
        s += f'    (property "Sheetfile" "sunbox.kicad_sch")\n    (property "Sheetname" "")\n    (path "/{p["ids"][0]}")\n    (attr {"through_hole" if tht else "smd"})\n'
        for i, (k, v, y, l) in enumerate((("reference", p["ref"], p.get("ry", -2.4), "SilkS"), ("value", p["val"], 2.4, "Fab"))):
            s += f'    (fp_text {k} "{v}" (at 0 {num(m * y)}{an}) (layer "{side}.{l}")\n        (effects (font (size 1 1) (thickness 0.15)){" (justify mirror)" if side == "B" else ""})\n      (tstamp {p["ids"][1 + i]})\n    )\n'
        for i, (x1, x2) in enumerate(((-1.2, 1.2),)):
            s += f'    (fp_line (start {num(x1)} {num(-1.3 * m)}) (end {num(x2)} {num(-1.3 * m)})\n      (stroke (width 0.12) (type solid)) (layer "{side}.SilkS") (tstamp {p["ids"][3]}))\n'
        for i, (q, n) in enumerate(zip(pads, p["nets"])):
            kind = "thru_hole circle" if tht else "smd roundrect"
            lay = '"*.Cu" "*.Mask"' if tht else f'"{side}.Cu" "{side}.Paste" "{side}.Mask"'
            s += f'    (pad "{q[0]}" {kind} (at {num(q[1])} {num(m * q[2])}{an}) (size {num(q[3])} {num(q[4])})' + (f" (drill {num(q[3] / 2)})" if tht else "") + f" (layers {lay})" + ("" if tht else " (roundrect_rratio 0.25)")
            s += f'\n      (net {b.nets.index(n)} "{n}") (pintype "passive") (tstamp {p["ids"][8 + i]}))\n' if n else f'\n      (tstamp {p["ids"][8 + i]}))\n'
        return s + "  )\n\n"

    def text(b):
        s = f'(kicad_pcb (version 20221018) (generator pcbnew)\n\n  (general\n    (thickness 1.6)\n  )\n\n  (paper "A4")\n  (title_block\n    (title "{b.title}")\n    (rev "{b.rev}")\n    (company "Harmattan Circuits")\n  )\n\n' + LAYERS
        s += "\n  (setup\n    (pad_to_mask_clearance 0.05)\n    (pcbplotparams\n      (usegerberextensions false)\n      (outputdirectory \"gerber/\")\n    )\n  )\n\n" + "".join(f'  (net {i} "{n}")\n' for i, n in enumerate(b.nets)) + "\n"
        s += "".join(b.foot(p) for p in b.parts)
        for i, (p, q) in enumerate(((((50, 40), (170, 40))), ((170, 40), (170, 120)), ((170, 120), (50, 120)), ((50, 120), (50, 40)))):
            s += f"  (gr_line (start {num(p[0])} {num(p[1])}) (end {num(q[0])} {num(q[1])})\n    (stroke (width 0.1) (type default)) (layer \"Edge.Cuts\") (tstamp {b.edge[i]}))\n"
        s += f'  (gr_text "{b.title}" (at 110 117) (layer "F.SilkS") (tstamp {b.edge[4]})\n    (effects (font (size 1.5 1.5) (thickness 0.2)) (justify left bottom))\n  )\n\n'
        for r in b.rest:
            if r[0] == "segment":
                _, n, p, q, w, l, u = r
                s += f'  (segment (start {num(p[0])} {num(p[1])}) (end {num(q[0])} {num(q[1])}) (width {num(w)}) (layer "{l}") (net {b.nets.index(n)}) (tstamp {u}))\n'
            else:
                _, n, p, u = r
                s += f'  (via (at {num(p[0])} {num(p[1])}) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net {b.nets.index(n)}) (tstamp {u}))\n'
        g = b.nets.index("GND")
        s += f'\n  (zone (net {g}) (net_name "GND") (layer "B.Cu") (tstamp {b.edge[5]}) (hatch edge 0.5)\n    (connect_pads (clearance 0.5))\n    (min_thickness 0.25) (filled_areas_thickness no)\n    (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))\n    (polygon\n      (pts\n        (xy 50.5 40.5)\n        (xy 169.5 40.5)\n        (xy 169.5 119.5)\n        (xy 50.5 119.5)\n      )\n    )\n  )\n)\n'
        return s


def sunbox():
    """charge controller for the fridge of a clinic"""
    b = Board("sunbox", "sunbox")
    b.edge = [b.u() for _ in range(6)]
    b.part("J1", "PV 18V", "J2", 56, 50, 0, ["PV+", "GND"])
    b.part("J2", "BAT 12V", "J2", 56, 70, 0, ["VBAT", "GND"])
    b.part("J3", "FRIDGE", "J2", 160, 60, 180, ["LOAD", "GND"])
    b.part("J4", "SERIAL", "J4", 160, 90, 0, ["VCC", "TX", "RX", "GND"])
    b.part("D1", "SS54", "D", 68, 50, 0, ["PV+", "N$1"])
    b.part("Q1", "IRLML6344", "Q", 80, 50, 0, ["GATE", "N$1", "SW"])
    b.part("L1", "47u", "L", 95, 50, 0, ["SW", "VBAT"])
    b.part("D2", "SS54", "D", 85, 60, 90, ["SW", "GND"])
    b.part("C1", "470u 35V", "CP", 72, 60, 0, ["N$1", "GND"])
    b.part("C2", "470u 25V", "CP", 108, 58, 0, ["VBAT", "GND"])
    b.part("U1", "PIC16F1826", "U16", 115, 80, 0, ["VCC", "VSENSE", "ISENSE", "TX", "RX", "GATE", "LOADEN", "GND", "LED1", "LED2", "NTC", "", "", "", "", "MCLR"])
    b.part("U2", "MCP1702-5002", "Q", 92, 82, 0, ["GND", "VCC", "VBAT"])
    b.part("U3", "INA180", "U8", 130, 60, 0, ["ISENSE", "GND", "SHUNT+", "SHUNT-", "VCC", "", "", ""])
    b.part("Q2", "IRLML6344", "Q", 148, 62, 0, ["LOADEN", "GND", "SHUNT-"])
    b.part("R1", "10k", "R", 100, 70, 0, ["VBAT", "VSENSE"])
    b.part("R2", "3.3k", "R", 104, 74, 90, ["VSENSE", "GND"])
    b.part("R3", "10m 1W", "R", 138, 60, 90, ["SHUNT+", "SHUNT-"])
    b.part("R4", "100", "R", 84, 70, 0, ["GATE", "GND"])
    b.part("R5", "10k", "R", 122, 96, 0, ["VCC", "MCLR"])
    b.part("R6", "1k", "R", 130, 88, 0, ["LED1", "N$6"])
    b.part("R7", "1k", "R", 130, 92, 0, ["LED2", "N$7"])
    b.part("R8", "10k", "R", 100, 92, 0, ["VCC", "NTC"])
    b.part("D3", "green", "LED", 138, 88, 0, ["GND", "N$6"])
    b.part("D4", "red", "LED", 138, 92, 0, ["GND", "N$7"])
    b.part("C3", "100n", "C", 106, 84, 90, ["VCC", "GND"])
    b.part("C4", "1u", "C", 88, 88, 0, ["VBAT", "GND"])
    b.part("C5", "1u", "C", 96, 88, 0, ["VCC", "GND"])
    b.part("TH1", "NTC 10k", "J2", 56, 92, 0, ["NTC", "GND"])
    t = b.track
    t("PV+", ("J1", "1"), ("D1", "1"), w=1.5)
    t("N$1", ("D1", "2"), (76, 50), (76, 50.95), ("Q1", "2"), w=1.5)
    t("SW", ("Q1", "3"), ("L1", "1"), w=1.5)
    t("VBAT", ("L1", "2"), (106.25, 50), ("C2", "1"), w=1.5)
    t("VBAT", ("J2", "1"), (66, 70), (66, 78), (96, 78), (96, 70), ("R1", "1"), w=.8)
    t("VSENSE", ("R1", "2"), (104, 70), ("R2", "2"))
    t("VSENSE", (104, 70), (110, 70), (110, 76.8), ("U1", "2"))
    t("GATE", ("Q1", "1"), (77, 49.05), (77, 66), ("R4", "1"))
    t("GATE", ("R4", "1"), (80, 70), (80, 81.9), ("U1", "6"))
    t("VCC", ("U2", "2"), (90, 82.95), (90, 85), ("C5", "1"), w=.5)
    t("VCC", (90, 85), (106, 85), (106, 75.555), ("U1", "1"), w=.5)
    t("TX", ("U1", "4"), (108, 79.365), (108, 100), (150, 100), (150, 92.54), ("J4", "2"))
    t("RX", ("U1", "5"), (109, 80.635), (109, 101), (152, 101), (152, 95.08), ("J4", "3"))
    t("LED1", ("U1", "9"), (126, 84.445), (126, 88), ("R6", "1"))
    t("LED2", ("U1", "10"), (125, 83.175), (125, 92), ("R7", "1"))
    t("N$6", ("R6", "2"), ("D3", "2"))
    t("N$7", ("R7", "2"), ("D4", "2"))
    t("ISENSE", ("U3", "1"), (124, 58.095), (124, 72), (111, 72), (111, 78.095), ("U1", "3"))
    t("SHUNT-", ("R3", "1"), (143, 60.9125), (143, 62), ("Q2", "3"), w=1.5)
    t("LOADEN", ("U1", "7"), (112, 83.175), (112, 104), (145, 104), (145, 61.05), ("Q2", "1"), layer="B.Cu")
    for x, y in ((60, 57), (90, 66), (104, 78), (120, 90), (142, 92), (150, 66), (70, 100), (130, 110)):
        b.via("GND", x, y)
    b.via("LOADEN", *b.pad_at("U1", "7"))
    b.via("LOADEN", *b.pad_at("Q2", "1"))
    return b


class Sheet:
    """the schematic of a board: every part a symbol, every net with a label"""

    def __init__(s, b, seed):
        s.b, s.u = b, Uid(f"sheet {seed}")
        s.root, s.wires, s.where, s.more = s.u(), [], {}, {}

    def ids(s, p):
        if p["id"] not in s.more:
            r = random.Random("sym " + p["id"])
            s.more[p["id"]] = [str(uuid.UUID(int=r.getrandbits(128), version=4)) for _ in range(20)]
        return s.more[p["id"]]

    def place(s, p):
        i = s.b.parts.index(p)
        return s.where.get(p["id"], (30.48 + (i % 7) * 33.02, 30.48 + (i // 7) * 27.94, 0))

    def text(s):
        b = s.b
        o = f'(kicad_sch (version 20230121) (generator eeschema)\n\n  (uuid {s.root})\n\n  (paper "A4")\n\n  (title_block\n    (title "{b.title}")\n    (rev "{b.rev}")\n    (company "Harmattan Circuits")\n  )\n\n  (lib_symbols\n'
        kinds = {}
        for p in b.parts:
            kinds.setdefault(LIB[p["shape"]], p)
        for k in sorted(kinds):
            n = len(kinds[k]["nets"])
            o += f'    (symbol "{k}" (pin_names (offset 0)) (in_bom yes) (on_board yes)\n      (property "Reference" "{k.split(":")[1][0]}" (at 2.54 0 0)\n        (effects (font (size 1.27 1.27)))\n      )\n      (symbol "{k.split(":")[1]}_1_1"\n'
            o += "".join(f'        (pin passive line (at -5.08 {num(-2.54 * i)} 0) (length 2.54)\n          (name "~" (effects (font (size 1.27 1.27))))\n          (number "{i + 1}" (effects (font (size 1.27 1.27))))\n        )\n' for i in range(n)) + "      )\n    )\n"
        o += "  )\n\n"
        for p in b.parts:
            x, y, _ = s.place(p)
            ids = s.ids(p)
            for i, n in enumerate(p["nets"][:8]):
                if n:
                    yy = y - 2.54 * i
                    o += f'  (wire (pts (xy {num(x - 10.16)} {num(yy)}) (xy {num(x - 5.08)} {num(yy)}))\n    (stroke (width 0) (type default))\n    (uuid {uuid.uuid5(uuid.UUID(ids[0]), f"w{i}")})\n  )\n'
                    o += f'  (label "{n}" (at {num(x - 10.16)} {num(yy)} 0) (fields_autoplaced)\n    (effects (font (size 1.27 1.27)) (justify left bottom))\n    (uuid {uuid.uuid5(uuid.UUID(ids[0]), f"l{i}")})\n  )\n'
        o += "\n"
        for p in b.parts:
            x, y, a = s.place(p)
            ids = s.ids(p)
            o += f'  (symbol (lib_id "{LIB[p["shape"]]}") (at {num(x)} {num(y)} {num(a)}) (unit 1)\n    (in_bom yes) (on_board yes) (dnp no)\n    (uuid {p["ids"][0]})\n'
            for k, v, dy, h in (("Reference", p["ref"], -2.54, 0), ("Value", p["val"], 0, 0), ("Footprint", SHAPE[p["shape"]][0], 2.54, 1), ("Datasheet", "~", 0, 1)):
                o += f'    (property "{k}" "{v}" (at {num(x + 2.54)} {num(y + dy)} 0)\n      (effects (font (size 1.27 1.27)){" hide" if h else " (justify left)"})\n    )\n'
            o += "".join(f'    (pin "{i + 1}" (uuid {ids[2 + i]}))\n' for i in range(len(p["nets"])))
            o += f'    (instances\n      (project "{b.title}"\n        (path "/{s.root}"\n          (reference "{p["ref"]}") (unit 1)\n        )\n      )\n    )\n  )\n\n'
        return o + '  (sheet_instances\n    (path "/" (page "1"))\n  )\n)\n'


LIB = {"R": "Device:R", "R6": "Device:R", "C": "Device:C", "CP": "Device:C_Polarized", "D": "Device:D_Schottky", "LED": "Device:LED", "Q": "Device:Q_NMOS_GSD", "U8": "Amplifier_Current:INA180A1",
       "U16": "MCU_Microchip_PIC16:PIC16F1826-ISO", "J2": "Connector:Screw_Terminal_01x02", "J4": "Connector:Conn_01x04", "L": "Device:L"}


# ---- what two people do in a week ----
def part(b, r):
    return next(p for p in b.parts if p["ref"] == r)


def move(b, r, dx, dy, drag=True):
    p = part(b, r)
    p["x"], p["y"] = round(p["x"] + dx, 4), round(p["y"] + dy, 4)


def rename_net(b, a, n):
    b.nets[b.nets.index(a)] = n
    for p in b.parts:
        p["nets"] = [n if x == a else x for x in p["nets"]]
    b.rest = [tuple([r[0], n if r[1] == a else r[1], *r[2:]]) for r in b.rest]


def drop(b, r):
    b.parts.remove(part(b, r))


def widen(b, net, w):
    b.rest = [(*r[:4], w, *r[5:]) if r[0] == "segment" and r[1] == net else r for r in b.rest]
