#!/usr/bin/env python3
"""dxf2assets asset generator: Siobhan's drawing archive (DXF sheets in five drawing conventions, the conventions
notes, reviewer status files, corrected sheets, the 4,000-sheet decade set) plus the reference conversion and
topology that produce truth/.

Python 3 stdlib only, deterministic (random.Random seeded per region). The generator first builds the network as
assets (mains, valves, governors, syphons, end caps) in British National Grid metres, then writes each sheet in its
convention exactly as the CAD of that decade would have (R12 LINE/POLYLINE, R2000 LWPOLYLINE, blocks with ATTRIBs,
text labels, mirrored inserts). Truth is computed from the asset list with the rules in ideas/dxf2assets.md.

usage: python3 -I gen/dxfgen.py --out samples --truth truth --check-inputs check_inputs   [--only-bulk]
"""
import argparse
import csv
import io
import json
import math
import random
import tarfile
from pathlib import Path

SHEET = 500.0
SNAP = 0.10
GAP = 2.0
INCH = {3: 75, 4: 100, 6: 150, 8: 200, 12: 300}


# --------------------------------------------------------------------------------------------- assets
class A:
    """One asset: kind main|valve|governor|syphon|endcap; pts = polyline (main) or [insert point]."""

    def __init__(self, kind, pts, **kw):
        self.kind, self.pts = kind, [(round(x, 3), round(y, 3)) for x, y in pts]
        self.mat = kw.get("mat", "")
        self.dia = kw.get("dia", 0)
        self.press = kw.get("press", "")
        self.year = kw.get("year", "")
        self.ref = kw.get("ref", "")
        self.rot = kw.get("rot", 0.0)
        self.mirror = kw.get("mirror", "")  # "" | "scale" | "extrusion"
        self.sheet = kw.get("sheet", "")
        self.label_off = kw.get("label_off", (0.0, 2.0))
        self.missing = kw.get("missing", "")  # attribute deliberately missing (review list)
        self.layer_override = kw.get("layer_override")

    def length(self):
        return sum(math.dist(self.pts[i], self.pts[i + 1]) for i in range(len(self.pts) - 1))

    def conn_points(self):
        x, y = self.pts[0]
        local = {"valve": [(-0.5, 0.0), (0.5, 0.0)], "governor": [(-1.2, 0.0), (1.2, 0.0)],
                 "syphon": [(0.8, 0.0)], "endcap": [(0.0, 0.0)]}[self.kind]
        out = []
        for lx, ly in local:
            if self.mirror:
                lx = -lx
            c, s = math.cos(math.radians(self.rot)), math.sin(math.radians(self.rot))
            if self.mirror == "extrusion":  # OCS with extrusion (0,0,-1): rotation runs clockwise in WCS
                s = -s
            out.append((round(x + lx * c - ly * s, 3), round(y + lx * s + ly * c, 3)))
        return out


def sheet_of(x, y, origin):
    ox, oy = origin
    return int((x - ox) // SHEET), int((y - oy) // SHEET)


# --------------------------------------------------------------------------------------------- network
def split_at_sheets(pts, origin):
    """Split a straight 2-point main at sheet boundaries."""
    (x1, y1), (x2, y2) = pts
    ts = [0.0, 1.0]
    ox, oy = origin
    for k in range(-50, 50):
        bx = ox + k * SHEET
        if min(x1, x2) < bx < max(x1, x2):
            ts.append((bx - x1) / (x2 - x1))
        by = oy + k * SHEET
        if min(y1, y2) < by < max(y1, y2):
            ts.append((by - y1) / (y2 - y1))
    ts = sorted(set(ts))
    return [[(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)]
            for a, b in zip(ts, ts[1:])]


def build_region(name, origin, cols, rows, era, seed, plant=True, small=False):
    """Street grid of LP mains (100 m blocks), an MP spine 1.5 m beside one street, governors, valves, end caps."""
    rng = random.Random(seed)
    ox, oy = origin
    W, H = cols * SHEET, rows * SHEET
    xs = [ox + 50 + 100 * k for k in range(int(W // 100))]
    ys = [oy + 50 + 100 * k for k in range(int(H // 100))]
    assets = []
    yr0, yr1, mats, dias = era

    def attrs():
        m = rng.choice(mats)
        return dict(mat=m, dia=rng.choice(dias[m]), year=rng.randrange(yr0, yr1 + 1), press="LP")

    segs = []
    for x in xs:
        for a, b in zip(ys, ys[1:]):
            segs.append(((x, a), (x, b), 90.0))
    for y in ys:
        for a, b in zip(xs, xs[1:]):
            segs.append(((a, y), (b, y), 0.0))
    # dead-end stubs at the region edge with end caps
    for x in xs[1::2]:
        segs.append(((x, ys[0]), (x, ys[0] - 35), 270.0))
    gaps = []
    for k, (p, q, rot) in enumerate(segs):
        at = attrs()
        q2 = q
        if plant and k % 23 == 7:  # a true gap: the main stops short of the junction
            d = 0.6 + (k % 5) * 0.25
            L = math.dist(p, q)
            q2 = (q[0] + (p[0] - q[0]) * d / L, q[1] + (p[1] - q[1]) * d / L)
            gaps.append((q2, d))
        for piece in split_at_sheets([p, q2], origin):
            sx, sy = sheet_of((piece[0][0] + piece[1][0]) / 2, (piece[0][1] + piece[1][1]) / 2, origin)
            assets.append(A("main", piece, sheet=f"{name}{sx}{sy}", **at))
        if rot == 270.0:
            assets.append(A("endcap", [q], rot=rot, sheet=f"{name}{sheet_of(q[0], q[1] + 0.01, origin)[0]}"
                                                         f"{sheet_of(q[0], q[1] + 0.01, origin)[1]}"))
        # a valve 6 m from the start of every third segment
        if k % 3 == 0 and math.dist(p, q2) > 20:
            L = math.dist(p, q2)
            vx, vy = p[0] + (q2[0] - p[0]) * 6 / L, p[1] + (q2[1] - p[1]) * 6 / L
            sx, sy = sheet_of(vx, vy, origin)
            assets.append(A("valve", [(vx, vy)], rot=rot % 180, ref=f"V{seed % 1000:03d}{k:03d}", sheet=f"{name}{sx}{sy}",
                            dia=at["dia"]))
    # MP spine along the second horizontal street, 2.4 m north of the LP main
    ysp = ys[1] + 2.4
    mp_pts = [(xs[0], ysp), (xs[-1], ysp)]
    for piece in split_at_sheets(mp_pts, origin):
        sx, sy = sheet_of((piece[0][0] + piece[1][0]) / 2, ysp, origin)
        assets.append(A("main", piece, sheet=f"{name}{sx}{sy}", mat="ST" if era[0] < 1990 else "PE",
                        dia=180 if era[0] >= 1990 else 200, year=yr0, press="MP"))
    for (ex, ey), r in ((mp_pts[0], 180.0), (mp_pts[1], 0.0)):
        sx, sy = sheet_of(ex, ey, origin)
        assets.append(A("endcap", [(ex, ey)], rot=r, sheet=f"{name}{sx}{sy}"))
    # governors: inlet on the MP spine, outlet on the LP main 2.4 m below? -> place governor centred between
    for x in xs[1:-1:2]:
        # governor drawn vertical between the spine and the LP main: rot 270 puts local -1.2 (inlet) north on the MP
        gx, gy = x + 30.0, ys[1] + 1.2
        sx, sy = sheet_of(gx, gy, origin)
        assets.append(A("governor", [(gx, gy)], rot=270.0, ref=f"G{seed % 100:02d}{len(assets):03d}",
                        sheet=f"{name}{sx}{sy}"))
    # planted LP stubs north of the spine: capped at the far end, the near end stops 1.5 m short of the MP spine
    # with no cap symbol (the gap-closing trap)
    if plant:
        for x in xs[2:5]:
            p, q = (x + 55.0, ysp + 40.0), (x + 55.0, ysp + 1.5)
            at = attrs()
            sx, sy = sheet_of(p[0], p[1], origin)
            assets.append(A("main", [p, q], sheet=f"{name}{sx}{sy}", **at))
            assets.append(A("endcap", [p], rot=90.0, sheet=f"{name}{sx}{sy}"))
            gaps.append((q, 1.5))
    return assets, gaps


# --------------------------------------------------------------------------------------------- reference topology
def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def poly_dist(p, pts):
    return min(seg_dist(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


class Grid:
    def __init__(self, cell=25.0):
        self.cell, self.d = cell, {}

    def add(self, i, pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for cx in range(int(min(xs) // self.cell) - 1, int(max(xs) // self.cell) + 2):
            for cy in range(int(min(ys) // self.cell) - 1, int(max(ys) // self.cell) + 2):
                self.d.setdefault((cx, cy), []).append(i)

    def near(self, p):
        return self.d.get((int(p[0] // self.cell), int(p[1] // self.cell)), [])


def topology(assets, close_gaps=False):
    mains = [a for a in assets if a.kind == "main"]
    fits = [a for a in assets if a.kind != "main"]
    par = list(range(len(mains)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i

    def union(i, j):
        par[find(i)] = find(j)

    g = Grid()
    for i, m in enumerate(mains):
        g.add(i, m.pts)
    connected_end = set()
    for i, m in enumerate(mains):
        for e, p in enumerate((m.pts[0], m.pts[-1])):
            for j in g.near(p):
                if j != i and poly_dist(p, mains[j].pts) <= SNAP:
                    union(i, j)
                    connected_end.add((i, e))
    fit_cp = []
    unconnected_valves = []
    unconnected_fittings = []
    bad_governors = []
    for f in fits:
        cps = f.conn_points()
        hits = []
        for cp in cps:
            hit = [j for j in g.near(cp) if poly_dist(cp, mains[j].pts) <= SNAP]
            hits.append(hit)
            for i, m in enumerate(mains):
                pass
            for j in hit:
                for e, p in enumerate((mains[j].pts[0], mains[j].pts[-1])):
                    if math.dist(p, cp) <= SNAP:
                        connected_end.add((j, e))
        flat = [j for h in hits for j in h]
        for a, b in zip(flat, flat[1:]):
            union(a, b)
        if f.kind == "valve" and any(not h for h in hits):
            unconnected_valves.append(f)
        if f.kind != "endcap" and any(not h for h in hits):
            unconnected_fittings.append(f)
        if f.kind == "governor":
            inlet = {mains[j].press for j in hits[0]}
            outlet = {mains[j].press for j in hits[1]}
            if inlet != {"MP"} or outlet != {"LP"}:
                bad_governors.append(f)
        fit_cp.append((f, cps))
    dangles = [(i, e) for i in range(len(mains)) for e in (0, 1) if (i, e) not in connected_end]
    closed = []
    if close_gaps:
        for i, e in dangles:
            p = mains[i].pts[0 if e == 0 else -1]
            best = None
            for j in Grid_near(g, p, GAP):
                if j != i and find(j) is not None:
                    d = poly_dist(p, mains[j].pts)
                    if d <= GAP and (best is None or d < best[0]):
                        best = (d, j)
            if best:
                union(i, best[1])
                closed.append((i, e, best[1], best[0]))
    comps = len({find(i) for i in range(len(mains))})
    return dict(components=comps, dangles=dangles, unconnected_valves=unconnected_valves,
                bad_governors=bad_governors, closed=closed, mains=mains, unconnected_fittings=unconnected_fittings)


def Grid_near(g, p, r):
    out = set()
    c = g.cell
    for cx in range(int((p[0] - r) // c), int((p[0] + r) // c) + 1):
        for cy in range(int((p[1] - r) // c), int((p[1] + r) // c) + 1):
            out.update(g.d.get((cx, cy), []))
    return out


# --------------------------------------------------------------------------------------------- DXF writing
class Dxf:
    def __init__(self, ver):
        self.ver, self.o, self.h = ver, [], 0x100

    def g(self, code, val):
        self.o.append(f"{code:>3}\r\n{val}\r\n")

    def handle(self):
        if self.ver != "AC1009":
            self.h += 1
            self.g(5, f"{self.h:X}")

    def ent(self, typ, layer, sub=None):
        self.g(0, typ)
        self.handle()
        if self.ver != "AC1009":
            self.g(100, "AcDbEntity")
        self.g(8, layer)
        if sub and self.ver != "AC1009":
            self.g(100, sub)

    def text(self):
        return "".join(self.o)


def f3(v):
    return f"{v:.3f}"


def dxf_file(ver, layers, blocks, body, title):
    d = Dxf(ver)
    d.g(0, "SECTION"); d.g(2, "HEADER")
    d.g(9, "$ACADVER"); d.g(1, ver)
    if ver != "AC1009":
        d.g(9, "$INSUNITS"); d.g(70, 6)
    d.g(0, "ENDSEC")
    d.g(0, "SECTION"); d.g(2, "TABLES"); d.g(0, "TABLE"); d.g(2, "LAYER"); d.g(70, len(layers))
    for name, col in layers:
        d.g(0, "LAYER")
        if ver != "AC1009":
            d.handle(); d.g(100, "AcDbSymbolTableRecord"); d.g(100, "AcDbLayerTableRecord")
        d.g(2, name); d.g(70, 0); d.g(62, col); d.g(6, "CONTINUOUS")
    d.g(0, "ENDTAB"); d.g(0, "ENDSEC")
    d.g(0, "SECTION"); d.g(2, "BLOCKS")
    for bname, conn, attdefs in blocks:
        d.g(0, "BLOCK"); d.handle(); d.g(8, "0"); d.g(2, bname); d.g(70, 2 if attdefs else 0)
        d.g(10, f3(0)); d.g(20, f3(0)); d.g(30, f3(0)); d.g(3, bname)
        # outline: a short line through the connection points (what the symbol looks like is irrelevant here)
        for (x, y) in conn:
            d.ent("POINT", "CONN", "AcDbPoint"); d.g(10, f3(x)); d.g(20, f3(y)); d.g(30, f3(0))
        d.ent("LINE", "0", "AcDbLine")
        xs = [c[0] for c in conn] or [0.0]
        d.g(10, f3(min(xs + [-0.3]))); d.g(20, f3(-0.3)); d.g(30, f3(0))
        d.g(11, f3(max(xs + [0.3]))); d.g(21, f3(0.3)); d.g(31, f3(0))
        for tag in attdefs:
            d.ent("ATTDEF", "0", "AcDbText"); d.g(10, f3(0)); d.g(20, f3(0.6)); d.g(30, f3(0)); d.g(40, "0.5")
            d.g(1, ""); d.g(3, tag); d.g(2, tag); d.g(70, 0)
        d.g(0, "ENDBLK"); d.handle(); d.g(8, "0")
    d.g(0, "ENDSEC")
    d.g(0, "SECTION"); d.g(2, "ENTITIES")
    for item in title:
        item(d)
    for item in body:
        item(d)
    d.g(0, "ENDSEC"); d.g(0, "EOF")
    return d.text()


def e_line(layer, p, q):
    def w(d):
        d.ent("LINE", layer, "AcDbLine")
        d.g(10, f3(p[0])); d.g(20, f3(p[1])); d.g(30, f3(0)); d.g(11, f3(q[0])); d.g(21, f3(q[1])); d.g(31, f3(0))
    return w


def e_lwpoly(layer, pts, width=None):
    def w(d):
        d.ent("LWPOLYLINE", layer, "AcDbPolyline"); d.g(90, len(pts)); d.g(70, 0)
        if width is not None:
            d.g(43, f"{width:.2f}")
        for x, y in pts:
            d.g(10, f3(x)); d.g(20, f3(y))
    return w


def e_poly(layer, pts):
    def w(d):
        d.ent("POLYLINE", layer); d.g(66, 1); d.g(10, f3(0)); d.g(20, f3(0)); d.g(30, f3(0)); d.g(70, 0)
        for x, y in pts:
            d.ent("VERTEX", layer); d.g(10, f3(x)); d.g(20, f3(y)); d.g(30, f3(0))
        d.ent("SEQEND", layer)
    return w


def e_text(layer, p, s, h=1.0):
    def w(d):
        d.ent("TEXT", layer, "AcDbText"); d.g(10, f3(p[0])); d.g(20, f3(p[1])); d.g(30, f3(0)); d.g(40, f"{h:.1f}")
        d.g(1, s)
    return w


def e_insert(layer, block, p, rot=0.0, attribs=(), mirror=""):
    def w(d):
        d.ent("INSERT", layer, "AcDbBlockReference")
        if attribs:
            d.g(66, 1)
        d.g(2, block)
        x, y = p
        if mirror == "extrusion":  # OCS: X axis flipped, so the OCS x of the point is -X
            x = -x
        d.g(10, f3(x)); d.g(20, f3(y)); d.g(30, f3(0))
        if mirror == "scale":
            d.g(41, "-1.0"); d.g(42, "1.0"); d.g(43, "1.0")
        if rot:
            d.g(50, f"{rot:.1f}")
        if mirror == "extrusion":
            d.g(210, "0.0"); d.g(220, "0.0"); d.g(230, "-1.0")
        for k, (tag, val) in enumerate(attribs):
            d.ent("ATTRIB", layer, "AcDbText")
            d.g(10, f3(p[0] + 0.8)); d.g(20, f3(p[1] + 0.8 + 0.7 * k)); d.g(30, f3(0)); d.g(40, "0.5")
            d.g(1, val)
            if d.ver != "AC1009":
                d.g(100, "AcDbAttribute")
            d.g(2, tag); d.g(70, 0)
        if attribs:
            d.ent("SEQEND", layer)
    return w


def mid(pts):
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) / 2
    for i in range(len(pts) - 1):
        s = math.dist(pts[i], pts[i + 1])
        if L <= s:
            t = L / s if s else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
        L -= s
    return pts[-1]


# conventions -------------------------------------------------------------------------------------------------
BLK = {"valve": [(-0.5, 0.0), (0.5, 0.0)], "governor": [(-1.2, 0.0), (1.2, 0.0)], "syphon": [(0.8, 0.0)],
       "endcap": [(0.0, 0.0)]}


def write_c1(assets, sheet, frame, extra=()):
    """1990s house standard (AC1015): LWPOLYLINE mains on GM-<press>-<mat>, MAINTAG block (DIA, YR) at midpoint;
    blocks GV (VNO), GOV (GNO), SYPH, EC."""
    body, layers = [], {("FRAME", 7), ("TITLE", 7), ("GM-TAG", 3), ("GV", 1), ("GOV", 5), ("EC", 8), ("SYPH", 4)}
    for a in assets:
        if a.kind == "main":
            lay = a.layer_override or f"GM-{a.press}-{a.mat}"
            layers.add((lay, 2 if a.press == "LP" else 6))
            body.append(e_lwpoly(lay, a.pts))
            att = [("DIA", str(a.dia))] + ([] if a.missing == "year" else [("YR", str(a.year))])
            body.append(e_insert("GM-TAG", "MAINTAG", mid(a.pts), 0.0, att))
        elif a.kind == "valve":
            body.append(e_insert("GV", "GV", a.pts[0], a.rot, [("VNO", a.ref)], a.mirror))
        elif a.kind == "governor":
            body.append(e_insert("GOV", "GOV", a.pts[0], a.rot, [("GNO", a.ref)], a.mirror))
        elif a.kind == "syphon":
            body.append(e_insert("SYPH", "SYPH", a.pts[0], a.rot, (), a.mirror))
        else:
            body.append(e_insert("EC", "EC", a.pts[0], a.rot))
    for lay, item in extra:
        layers.add((lay, 7))
        body.append(item)
    blocks = [("MAINTAG", [], ["DIA", "YR"]), ("GV", BLK["valve"], ["VNO"]), ("GOV", BLK["governor"], ["GNO"]),
              ("SYPH", BLK["syphon"], []), ("EC", BLK["endcap"], [])]
    title = [e_lwpoly("FRAME", frame + [frame[0]]),
             e_text("TITLE", (frame[0][0] + 5, frame[0][1] + 5), f"NORTHERN GAS NETWORK RECORDS  SHEET {sheet}  "
                                                                    "DRAWING STANDARD DS-90")]
    return dxf_file("AC1015", sorted(layers), blocks, body, title)


def write_c2(assets, sheet, frame, surveyed):
    """1970s hand-digitised (R12, AC1009): mains as chains of LINEs on MAINS, a TEXT label per run ('6in CI LP')
    on MAINS-TEXT; valves block V, number as TEXT beside it; no attributes; SURVEYED year in the title block."""
    body = []
    for a in assets:
        if a.kind == "main":
            pts = a.pts
            # digitised as 20 m pieces
            n = max(1, int(a.length() // 20))
            (x1, y1), (x2, y2) = pts[0], pts[-1]
            cuts = [(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n) for k in range(n + 1)]
            for p, q in zip(cuts, cuts[1:]):
                body.append(e_line("MAINS", p, q))
            inch = {v: k for k, v in INCH.items()}[a.dia]
            mx, my = mid(pts)
            ang = math.atan2(y2 - y1, x2 - x1)
            side = 1.0 if a.press == "MP" else -1.0  # MP labels on the far side of the spine, LP labels south/east
            lx, ly = mx - side * 2.0 * math.sin(ang), my + side * 2.0 * math.cos(ang)
            body.append(e_text("MAINS-TEXT", (lx, ly), f"{inch}in {a.mat} {a.press}"))
        elif a.kind == "valve":
            body.append(e_insert("VALVES", "V", a.pts[0], a.rot))
            body.append(e_text("VALVES", (a.pts[0][0] + 1.5, a.pts[0][1] + 1.5), a.ref, 0.8))
        elif a.kind == "governor":
            body.append(e_insert("GOVS", "G", a.pts[0], a.rot))
            body.append(e_text("GOVS", (a.pts[0][0] + 2.0, a.pts[0][1] + 2.0), a.ref, 0.8))
        else:
            body.append(e_insert("MAINS", "CAP", a.pts[0], a.rot))
    blocks = [("V", BLK["valve"], []), ("G", BLK["governor"], []), ("CAP", BLK["endcap"], [])]
    title = [e_line("BORDER", frame[i], frame[(i + 1) % 4]) for i in range(4)] + [
        e_text("BORDER", (frame[0][0] + 5, frame[0][1] + 5), f"GAS MAINS RECORD {sheet}   SURVEYED {surveyed}")]
    layers = [("BORDER", 7), ("GOVS", 5), ("MAINS", 2), ("MAINS-TEXT", 3), ("VALVES", 1)]
    return dxf_file("AC1009", layers, blocks, body, title)


def write_c3(assets, sheet, frame):
    """1980s CAD (R12): POLYLINE mains on 80-MAIN-<press>, TAG80 block (SIZE in inches or mm, MATL, DATE);
    VALVE80 (REF), GOV80 (REF), SYPH80, CAP80."""
    body, layers = [], {("80-BORDER", 7), ("80-TAG", 3), ("80-VALVE", 1), ("80-GOV", 5), ("80-SYPH", 4)}
    for a in assets:
        if a.kind == "main":
            lay = f"80-MAIN-{a.press}"
            layers.add((lay, 2))
            body.append(e_poly(lay, a.pts))
            size = f'{ {v: k for k, v in INCH.items()}[a.dia]}"' if a.mat in ("CI", "ST") and a.dia in INCH.values() \
                else str(a.dia)
            body.append(e_insert("80-TAG", "TAG80", mid(a.pts), 0.0,
                                 [("SIZE", size), ("MATL", a.mat), ("DATE", str(a.year))]))
        elif a.kind == "valve":
            body.append(e_insert("80-VALVE", "VALVE80", a.pts[0], a.rot, [("REF", a.ref)], a.mirror))
        elif a.kind == "governor":
            body.append(e_insert("80-GOV", "GOV80", a.pts[0], a.rot, [("REF", a.ref)], a.mirror))
        elif a.kind == "syphon":
            body.append(e_insert("80-SYPH", "SYPH80", a.pts[0], a.rot, (), a.mirror))
        else:
            body.append(e_insert("80-MAIN-LP", "CAP80", a.pts[0], a.rot))
    blocks = [("TAG80", [], ["SIZE", "MATL", "DATE"]), ("VALVE80", BLK["valve"], ["REF"]),
              ("GOV80", BLK["governor"], ["REF"]), ("SYPH80", BLK["syphon"], []), ("CAP80", BLK["endcap"], [])]
    title = [e_poly("80-BORDER", frame + [frame[0]]),
             e_text("80-BORDER", (frame[0][0] + 5, frame[0][1] + 5), f"DISTRIBUTION RECORD {sheet}  CAD 1986")]
    return dxf_file("AC1009", sorted(layers), blocks, body, title)


def write_c4(assets, sheet, frame):
    """2000s contractor set (AC1018): LWPOLYLINE on UTIL_GAS_<dia>_<mat> with width 0.25, CTR_PIPE_TAG block
    (NOM_DIA, MATERIAL PE100/PE80/ST, PRESSURE, INST_DATE dd/mm/yyyy, ASSET_ID); CTR_VALVE (ASSET_ID, TYPE)."""
    body, layers = [], {("CTR_FRAME", 7), ("CTR_TAGS", 3), ("CTR_VALVES", 1), ("CTR_PRI", 5), ("CTR_CAPS", 8)}
    for a in assets:
        if a.kind == "main":
            m = {"PE": "PE100" if a.year >= 2003 else "PE80", "ST": "ST", "CI": "CI"}[a.mat]
            lay = f"UTIL_GAS_{a.dia}_{m}"
            layers.add((lay, 2))
            body.append(e_lwpoly(lay, a.pts, 0.25))
            body.append(e_insert("CTR_TAGS", "CTR_PIPE_TAG", mid(a.pts), 0.0,
                                 [("NOM_DIA", str(a.dia)), ("MATERIAL", m), ("PRESSURE", a.press),
                                  ("INST_DATE", f"{(a.year * 7) % 28 + 1:02d}/{(a.year * 5) % 12 + 1:02d}/{a.year}"),
                                  ("ASSET_ID", a.ref or "")]))
        elif a.kind == "valve":
            body.append(e_insert("CTR_VALVES", "CTR_VALVE", a.pts[0], a.rot, [("ASSET_ID", a.ref), ("TYPE", "GATE")]))
        elif a.kind == "governor":
            body.append(e_insert("CTR_PRI", "CTR_PRI", a.pts[0], a.rot, [("ASSET_ID", a.ref)]))
        else:
            body.append(e_insert("CTR_CAPS", "CTR_CAP", a.pts[0], a.rot))
    blocks = [("CTR_PIPE_TAG", [], ["NOM_DIA", "MATERIAL", "PRESSURE", "INST_DATE", "ASSET_ID"]),
              ("CTR_VALVE", BLK["valve"], ["ASSET_ID", "TYPE"]), ("CTR_PRI", BLK["governor"], ["ASSET_ID"]),
              ("CTR_CAP", BLK["endcap"], [])]
    title = [e_lwpoly("CTR_FRAME", frame + [frame[0]]),
             e_text("CTR_FRAME", (frame[0][0] + 5, frame[0][1] + 5), f"CONTRACT GN/2004/117  AS-LAID {sheet}")]
    return dxf_file("AC1018", sorted(layers), blocks, body, title)


def write_c5(assets, sheet, frame):
    """2026 survey contractor (AC1027): one layer per class (GAS-MAIN, GAS-VALVE, GAS-PRS, GAS-CAP); every attribute on
    the main's own tag block GM_DATA (SIZE_MM, MAT_CODE 1/2/3, OP_PRESS mbar, LAID yyyy) - see LAYER_SCHEDULE.txt."""
    code = {"PE": "1", "ST": "2", "CI": "3"}
    body = []
    for a in assets:
        if a.kind == "main":
            body.append(e_lwpoly("GAS-MAIN", a.pts))
            body.append(e_insert("GAS-MAIN", "GM_DATA", mid(a.pts), 0.0,
                                 [("SIZE_MM", str(a.dia)), ("MAT_CODE", code[a.mat]),
                                  ("OP_PRESS", "75" if a.press == "LP" else "2000"), ("LAID", str(a.year))]))
        elif a.kind == "valve":
            body.append(e_insert("GAS-VALVE", "VLV", a.pts[0], a.rot, [("TAG", a.ref)]))
        elif a.kind == "governor":
            body.append(e_insert("GAS-PRS", "PRS", a.pts[0], a.rot, [("TAG", a.ref)]))
        else:
            body.append(e_insert("GAS-CAP", "CAP", a.pts[0], a.rot))
    blocks = [("GM_DATA", [], ["SIZE_MM", "MAT_CODE", "OP_PRESS", "LAID"]), ("VLV", BLK["valve"], ["TAG"]),
              ("PRS", BLK["governor"], ["TAG"]), ("CAP", BLK["endcap"], [])]
    title = [e_lwpoly("SHEET", frame + [frame[0]]), e_text("SHEET", (frame[0][0] + 5, frame[0][1] + 5), f"SURVEY {sheet}")]
    layers = [("GAS-CAP", 8), ("GAS-MAIN", 2), ("GAS-PRS", 5), ("GAS-VALVE", 1), ("SHEET", 7)]
    return dxf_file("AC1027", layers, blocks, body, title)


WRITERS = {"c1": write_c1, "c3": write_c3, "c4": write_c4, "c5": write_c5}


def frame_of(origin, sx, sy):
    x0, y0 = origin[0] + sx * SHEET, origin[1] + sy * SHEET
    return [(x0, y0), (x0 + SHEET, y0), (x0 + SHEET, y0 + SHEET), (x0, y0 + SHEET)]


def sheet_name(prefix, sx, sy):
    return f"{prefix}{sx}{sy}"


# --------------------------------------------------------------------------------------------- truth helpers
def asset_rows(assets):
    rows = []
    for a in assets:
        cls = {"main": "main", "valve": "valve", "governor": "governor", "syphon": "syphon", "endcap": "endcap"}[a.kind]
        rows.append(dict(sheet=a.sheet, cls=cls, material=a.mat if a.kind == "main" else "",
                         diameter_mm=a.dia if a.kind == "main" else "", pressure=a.press if a.kind == "main" else "",
                         install_year="" if (a.kind != "main" or a.missing == "year") else a.year,
                         length_m=f"{a.length():.2f}" if a.kind == "main" else "", ref=a.ref if a.kind in ("valve", "governor") else ""))
    return rows


def summary_rows(assets):
    agg = {}
    for r in asset_rows(assets):
        if r["cls"] == "endcap":
            continue
        k = (r["sheet"], r["cls"], r["material"], str(r["diameter_mm"]), r["pressure"])
        c, L = agg.get(k, (0, 0.0))
        agg[k] = (c + 1, L + (float(r["length_m"]) if r["length_m"] else 0.0))
    return [dict(sheet=k[0], cls=k[1], material=k[2], diameter_mm=k[3], pressure=k[4], count=c,
                 length_m=f"{L:.1f}" if k[1] == "main" else "") for k, (c, L) in sorted(agg.items())]


def write_csv(path, rows, header):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in header})


SUM_HDR = ["sheet", "class", "material", "diameter_mm", "pressure", "count", "length_m"]


def sumrows(assets):
    return [dict(r, **{"class": r["cls"]}) for r in summary_rows(assets)]


def topo_metrics(assets, close=False):
    t = topology(assets, close)
    return dict(components=t["components"], dangles=len(t["dangles"]),
                unconnected_valves=len(t["unconnected_valves"]), bad_governors=len(t["bad_governors"]),
                unconnected_fittings=len(t["unconnected_fittings"]),
                closed=len(t["closed"]))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import dxfscen
    dxfscen.main()
