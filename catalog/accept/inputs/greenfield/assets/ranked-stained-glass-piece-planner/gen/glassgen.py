#!/usr/bin/env python3
"""Generator for leadline (ranked-stained-glass-piece-planner): Callum's glass/ folder + QA truth.

Stdlib only, deterministic (seeded random.Random). Usage (from the assets folder):
    python3 -I gen/glassgen.py --out samples --truth truth --check-inputs check_inputs
Panels are built by construction: a border rectangle split by full lead lines and then by T-junction seams inside
single pieces, so every piece is a known convex polygon and the truth (areas, centroids, lead lengths, cut sizes after
the came allowance) is exact. Coordinates: millimetres, origin at the panel's top-left, y downwards (SVG convention).
"""
import argparse, csv, io, json, math, random
from pathlib import Path

PX = 96 / 25.4          # Inkscape user units (px) per mm
SNAP = 0.1              # Callum: ends closer than 0.1 mm are meant to touch
CAME = {                # stroke width in the cartoon (mm) -> came type, glass inset from the lead-line centre (mm)
    12.0: ("U12", 3.0),     # perimeter U-came, glass sits in the channel
    9.0: ("H9", 1.0),       # 9 mm H-came, heart 2.0 mm
    6.0: ("H6", 0.8),       # 6 mm H-came, heart 1.6 mm
    1.5: ("FOIL", 0.5),     # copper foil seam
}
TYPE_INSET = {t: d for t, d in CAME.values()}
TYPE_WIDTH = {t: w for w, (t, d) in CAME.items()}


# ============================================================================================ geometry helpers
def area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2


def centroid(poly):
    a = area(poly); cx = cy = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        c = x1 * y2 - x2 * y1
        cx += (x1 + x2) * c; cy += (y1 + y2) * c
    return cx / (6 * a), cy / (6 * a)


def ccw(poly):
    return poly if area(poly) > 0 else poly[::-1]


def side(p, a, b):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def seg_inter(p, q, a, b):
    """intersection point of line pq with line ab (parametric t along pq)."""
    d = (q[0] - p[0]) * (b[1] - a[1]) - (q[1] - p[1]) * (b[0] - a[0])
    if abs(d) < 1e-12:
        return None
    t = ((a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0])) / d
    return t, (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))


class Face:
    """convex polygon (y-down coordinates) with a came type per edge (edge i = v[i] -> v[i+1])."""
    def __init__(self, v, t):
        self.v, self.t = v, t


def split_face(f, a, b, typ):
    """Split convex face f by line ab. Edge types: original edges keep theirs, the cut edge gets typ."""
    n = len(f.v)
    s = [side(p, a, b) for p in f.v]
    pts = []
    for i in range(n):
        p, q = f.v[i], f.v[(i + 1) % n]
        if (s[i] > 0 > s[(i + 1) % n]) or (s[i] < 0 < s[(i + 1) % n]):
            pts.append((i, seg_inter(p, q, a, b)[1]))
    if len(pts) != 2:
        return None
    (i, x), (j, y) = pts
    # face A: x, v[i+1..j], y ; face B: y, v[j+1..i], x
    A_v, A_t = [x], [f.t[i]]
    k = (i + 1) % n
    while True:
        A_v.append(f.v[k]); A_t.append(f.t[k])
        if k == j:
            break
        k = (k + 1) % n
    A_v.append(y); A_t[-1] = f.t[j]; A_t.append(typ)
    B_v, B_t = [y], [f.t[j]]
    k = (j + 1) % n
    while True:
        B_v.append(f.v[k]); B_t.append(f.t[k])
        if k == i:
            break
        k = (k + 1) % n
    B_v.append(x); B_t[-1] = f.t[i]; B_t.append(typ)
    return Face(A_v, A_t), Face(B_v, B_t), (x, y)


def inset(face):
    """Shrink by the per-edge came allowance: offset every edge line inwards, intersect neighbours (mitre)."""
    v, t = face.v, face.t
    n = len(v)
    a = area(v)
    sgn = 1 if a > 0 else -1            # y-down: positive shoelace = clockwise on screen
    lines = []
    for i in range(n):
        p, q = v[i], v[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * sgn, dx / L * sgn     # inward normal
        d = TYPE_INSET[t[i]]
        lines.append(((p[0] + nx * d, p[1] + ny * d), (q[0] + nx * d, q[1] + ny * d)))
    out = []
    for i in range(n):
        l1, l2 = lines[i - 1], lines[i]
        r = seg_inter(l1[0], l1[1], l2[0], l2[1])
        out.append(r[1])
    return out


def r2(x, nd=2):
    return float(f"{x:.{nd}f}")


# ============================================================================================ panel construction
def build_panel(seed, W, H, n_full, n_faces, foil=0):
    rng = random.Random(seed)
    faces = [Face([(0, 0), (W, 0), (W, H), (0, H)], ["U12"] * 4)]
    seams = [dict(type="U12", a=(0, 0), b=(W, 0)), dict(type="U12", a=(W, 0), b=(W, H)),
             dict(type="U12", a=(W, H), b=(0, H)), dict(type="U12", a=(0, H), b=(0, 0))]
    # full lead lines, border to border
    for k in range(n_full):
        while True:
            if k % 2 == 0:   # roughly vertical
                a = (rng.uniform(0.15, 0.85) * W, 0.0); b = (rng.uniform(0.15, 0.85) * W, float(H))
            else:
                a = (0.0, rng.uniform(0.15, 0.85) * H); b = (float(W), rng.uniform(0.15, 0.85) * H)
            a = (round(a[0], 1), round(a[1], 1)); b = (round(b[0], 1), round(b[1], 1))
            new, ok = [], True
            for f in faces:
                r = split_face(f, a, b, "H9")
                if r is None:
                    new.append(f)
                else:
                    if min(abs(area(r[0].v)), abs(area(r[1].v))) < 4000 or min_edge(r[0]) < 20 or min_edge(r[1]) < 20:
                        ok = False
                    new += [r[0], r[1]]
            if ok:
                faces = new; seams.append(dict(type="H9", a=a, b=b)); break
    # T-seams inside single pieces until n_faces
    tries = 0
    while len(faces) < n_faces:
        tries += 1
        faces.sort(key=lambda f: -abs(area(f.v)))
        f = faces[rng.randrange(min(4, len(faces)))]
        n = len(f.v)
        i, j = rng.sample(range(n), 2)
        pa = lerp(f.v[i], f.v[(i + 1) % n], rng.uniform(0.3, 0.7))
        pb = lerp(f.v[j], f.v[(j + 1) % n], rng.uniform(0.3, 0.7))
        pa = (round(pa[0], 1), round(pa[1], 1)); pb = (round(pb[0], 1), round(pb[1], 1))
        typ = "FOIL" if foil and rng.random() < 0.15 else "H6"
        r = split_face(f, pa, pb, typ)
        if r is None:
            continue
        A, B, (x, y) = r
        if min(abs(area(A.v)), abs(area(B.v))) < 3000 or min_edge(A) < 25 or min_edge(B) < 25 or min_angle(A) < 25 or min_angle(B) < 25:
            continue
        faces.remove(f); faces += [A, B]
        seams.append(dict(type=typ, a=x, b=y))
    return faces, seams


def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def min_edge(f):
    n = len(f.v)
    return min(math.dist(f.v[i], f.v[(i + 1) % n]) for i in range(n))


def min_angle(f):
    n = len(f.v); best = 180
    for i in range(n):
        p, q, r = f.v[i - 1], f.v[i], f.v[(i + 1) % n]
        a1 = math.atan2(p[1] - q[1], p[0] - q[0]); a2 = math.atan2(r[1] - q[1], r[0] - q[0])
        d = abs(math.degrees(a1 - a2)) % 360
        d = min(d, 360 - d)
        if d > 1e-6 and abs(d - 180) > 1e-6:
            best = min(best, d)
    return best


def graph_counts(seams):
    """node all seams: nodes = endpoints + crossings; edges between consecutive nodes on a seam."""
    segs = [(s["a"], s["b"]) for s in seams]
    pts_on = [[0.0, 1.0] for _ in segs]
    nodes = []
    def node_of(p):
        for k, q in enumerate(nodes):
            if math.dist(p, q) < 1e-3:
                return k
        nodes.append(p); return len(nodes) - 1
    for i, (p, q) in enumerate(segs):
        for j, (a, b) in enumerate(segs):
            if i == j:
                continue
            r = seg_inter(p, q, a, b)
            if r is None:
                continue
            t, x = r
            # x must lie on segment ab too
            u = seg_inter(a, b, p, q)[0]
            if -1e-7 <= t <= 1 + 1e-7 and -1e-7 <= u <= 1 + 1e-7:
                pts_on[i].append(min(1.0, max(0.0, t)))
    edges = set(); deg = {}
    for i, (p, q) in enumerate(segs):
        ts = sorted(set(round(t, 9) for t in pts_on[i]))
        ks = [node_of(lerp(p, q, t)) for t in ts]
        for a, b in zip(ks, ks[1:]):
            if a != b and (min(a, b), max(a, b)) not in edges:
                edges.add((min(a, b), max(a, b)))
                deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
    return dict(nodes=len(nodes), edges=len(edges), junctions=sum(1 for d in deg.values() if d >= 3),
                faces=len(edges) - len(nodes) + 1)


def lead_lengths(seams, scale=1.0):
    out = {}
    for s in seams:
        out[s["type"]] = out.get(s["type"], 0.0) + math.dist(s["a"], s["b"]) * scale
    return {k: round(v / 1000, 3) for k, v in sorted(out.items())}


# ============================================================================================ SVG writers
def svg_head(w_mm, h_mm, px=True, title=""):
    vb = f"0 0 {w_mm * PX:.4f} {h_mm * PX:.4f}" if px else f"0 0 {w_mm} {h_mm}"
    return [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        f'<!-- {title} -->' if title else '<!-- -->',
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"'
        ' xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"',
        f'   width="{w_mm}mm" height="{h_mm}mm" viewBox="{vb}" version="1.1" inkscape:version="1.3.2 (091e20e, 2023-11-25)">',
        '  <sodipodi:namedview id="namedview1" inkscape:document-units="mm" />',
    ]


def P(p, px=True, off=(0, 0)):
    k = PX if px else 1
    return f"{(p[0] - off[0]) * k:.4f},{(p[1] - off[1]) * k:.4f}"


def stroke_style(typ, px=True):
    w = TYPE_WIDTH[typ] * (PX if px else 1)
    return f"fill:none;stroke:#000000;stroke-width:{w:.4f};stroke-linecap:butt;stroke-linejoin:miter"


def lead_layer(seams, px=True, groups=None, dup=None, extra=None):
    """groups: {seam index: (dx, dy)} drawn inside a translated group; dup: seam index drawn twice."""
    L = ['  <g inkscape:groupmode="layer" id="layer-lead" inkscape:label="Lead">']
    gid = 0
    for i, s in enumerate(seams):
        if groups and i in groups:
            dx, dy = groups[i]
            k = PX if px else 1
            L.append(f'    <g id="g{100 + gid}" transform="translate({dx * k:.4f},{dy * k:.4f})">')
            L.append(f'      <path id="lead{i + 1}" style="{stroke_style(s["type"], px)}" d="M {P(s["a"], px, (dx, dy))} L {P(s["b"], px, (dx, dy))}" />')
            L.append('    </g>'); gid += 1
        else:
            L.append(f'    <path id="lead{i + 1}" style="{stroke_style(s["type"], px)}" d="M {P(s["a"], px)} L {P(s["b"], px)}" />')
        if dup is not None and i == dup:
            L.append(f'    <path id="lead{i + 1}-copy" style="{stroke_style(s["type"], px)}" d="M {P(s["b"], px)} L {P(s["a"], px)}" />')
    for e in extra or []:
        L.append(e)
    L.append('  </g>')
    return L


def notes_layer(W, H, px=True, text=""):
    k = PX if px else 1
    y = H + 30
    return ['  <g inkscape:groupmode="layer" id="layer-notes" inkscape:label="Notes">',
            f'    <path id="scalebar" style="fill:none;stroke:#cc0000;stroke-width:{1 * k:.4f}" d="M {0:.4f},{y * k:.4f} L {100 * k:.4f},{y * k:.4f}" />',
            f'    <text id="scaletext" x="0" y="{(y + 8) * k:.4f}" style="font-size:{6 * k:.4f}px;fill:#cc0000">100 mm</text>',
            f'    <text id="note" x="0" y="{(y + 20) * k:.4f}" style="font-size:{6 * k:.4f}px;fill:#cc0000">{text}</text>',
            '  </g>']


def colour_layer(faces, fills, px=True, style_every=3):
    """fills: list of (face index list, hex as written). A polygon shrunk 10 % toward the piece centroid; a fill
    spanning two pieces is drawn as the union's bounding polygon of both shrunk pieces' centroids."""
    k = PX if px else 1
    L = ['  <g inkscape:groupmode="layer" id="layer-colour" inkscape:label="Colour" style="opacity:0.85">']
    for n, (idx, hexv) in enumerate(fills):
        if len(idx) == 1:
            f = faces[idx[0]]; c = centroid(f.v)
            pts = [(c[0] + 0.9 * (x - c[0]), c[1] + 0.9 * (y - c[1])) for x, y in f.v]
        else:   # painted across a lead: a quad through both centroids, wide enough to cover both
            c1, c2 = centroid(faces[idx[0]].v), centroid(faces[idx[1]].v)
            dx, dy = c2[0] - c1[0], c2[1] - c1[1]; L0 = math.hypot(dx, dy); nx, ny = -dy / L0 * 12, dx / L0 * 12
            pts = [(c1[0] - nx, c1[1] - ny), (c2[0] - nx, c2[1] - ny), (c2[0] + nx, c2[1] + ny), (c1[0] + nx, c1[1] + ny)]
        d = "M " + " L ".join(f"{x * k:.4f},{y * k:.4f}" for x, y in pts) + " Z"
        if n % style_every == 0:
            L.append(f'    <path id="fill{n + 1}" fill="{hexv}" stroke="none" d="{d}" />')
        else:
            L.append(f'    <path id="fill{n + 1}" style="fill:{hexv};fill-opacity:1;stroke:none" d="{d}" />')
    L.append('  </g>')
    return L


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def csv_text(rows, header):
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n"); w.writerow(header); w.writerows(rows)
    return b.getvalue()


def piece_rows(faces, scale=1.0, cut=False):
    rows = []
    for f in faces:
        v = [(x * scale, y * scale) for x, y in f.v]
        c = centroid(v)
        a = abs(area(inset(Face(v, f.t)) if cut else v)) / 100
        rows.append([f"{c[0]:.1f}", f"{c[1]:.1f}", f"{a:.2f}"])
    rows.sort(key=lambda r: (float(r[1]), float(r[0])))
    return rows


# ============================================================================================ glass codes / colours
GLASS = [  # studio code, description, hex used by the designers, streaky
    ("GLS-R04", "ruby, mouth-blown, streaky", "#A33B2F", True),
    ("GLS-A11", "amber, mouth-blown, light seed", "#D99A2B", False),
    ("GLS-B07", "cobalt blue, mouth-blown, streaky", "#1F4E99", True),
    ("GLS-G02", "sage green, cathedral", "#7C9A5A", False),
    ("GLS-C01", "clear restoration, light reamy", "#E8EEF0", False),
    ("GLS-P03", "pale straw, cathedral", "#EFE2A8", False),
    ("GLS-V05", "violet, mouth-blown", "#5E3C7A", False),
]
HEX2CODE = {h.lower(): c for c, d, h, s in GLASS}
STREAKY = {c for c, d, h, s in GLASS if s}


def assign_colours(faces, palette, rng):
    return [palette[rng.randrange(len(palette))] for _ in faces]


def colour_by_centroid(faces, fills_geom):
    """fills_geom: list of (polygon, hex). Piece colour = last fill whose polygon contains the piece centroid."""
    out = []
    for f in faces:
        c = centroid(f.v); code = None
        for poly, hexv in fills_geom:
            if inside(c, poly):
                code = HEX2CODE.get(hexv.lower(), "UNKNOWN:" + hexv.upper())
        out.append(code)
    return out


def inside(p, poly):
    x, y = p; ins = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def fills_geometry(faces, fills):
    g = []
    for idx, hexv in fills:
        if len(idx) == 1:
            f = faces[idx[0]]; c = centroid(f.v)
            pts = [(c[0] + 0.9 * (x - c[0]), c[1] + 0.9 * (y - c[1])) for x, y in f.v]
        else:
            c1, c2 = centroid(faces[idx[0]].v), centroid(faces[idx[1]].v)
            dx, dy = c2[0] - c1[0], c2[1] - c1[1]; L0 = math.hypot(dx, dy); nx, ny = -dy / L0 * 12, dx / L0 * 12
            # extend 5 mm past both centroids so both lie strictly inside
            ex, ey = dx / L0 * 5, dy / L0 * 5
            pts = [(c1[0] - nx - ex, c1[1] - ny - ey), (c2[0] - nx + ex, c2[1] - ny + ey),
                   (c2[0] + nx + ex, c2[1] + ny + ey), (c1[0] + nx - ex, c1[1] + ny - ey)]
        g.append((pts, hexv))
    return g


def glass_order(faces, codes, scale=1.0):
    agg = {}
    for f, c in zip(faces, codes):
        v = [(x * scale, y * scale) for x, y in f.v]
        a = abs(area(inset(Face(v, f.t)))) / 100
        n, s = agg.get(c, (0, 0.0)); agg[c] = (n + 1, s + a)
    return [[c, str(n), f"{s:.1f}"] for c, (n, s) in sorted(agg.items(), key=lambda kv: str(kv[0]))]


def came_order(seams, scale=1.0):
    out = []
    for t, m in lead_lengths(seams, scale).items():
        lengths = math.ceil(m * 1.10 / 2.0)
        out.append([t, f"{m:.2f}", str(lengths)])
    return out


# ============================================================================================ tracery test panel (s3)
def arc_pts(c, r, a0, a1, n=2000):
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * k / n), c[1] + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def arc3(p0, pm, p1, n=2000):
    """circular arc through three points -> (points, radius, svg arc params)."""
    ax, ay = p0; bx, by = pm; cx, cy = p1
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    r = math.dist((ux, uy), p0)
    a0 = math.atan2(ay - uy, ax - ux); a1 = math.atan2(cy - uy, cx - ux); am = math.atan2(by - uy, bx - ux)
    # choose direction through am
    def norm(a):
        return a % (2 * math.pi)
    span = norm(a1 - a0); mid = norm(am - a0)
    if mid > span:
        span = span - 2 * math.pi
    pts = [(ux + r * math.cos(a0 + span * k / n), uy + r * math.sin(a0 + span * k / n)) for k in range(n + 1)]
    sweep = 1 if span > 0 else 0
    return pts, r, sweep


def tracery():
    """400 x 400 mm test panel in mm user units. Returns faces (flattened polygons), svg paths, truth flags."""
    paths = []   # (type, d)
    faces = {}
    paths.append(("U12", "M 0,0 L 400,0 L 400,400 L 0,400 Z"))
    paths.append(("H9", "M 200,0 L 200,400"))
    paths.append(("H9", "M 0,200 L 400,200"))
    # TL: arc r=40 about (200,200) from (200,160) to (160,200)
    tl = arc_pts((200, 200), 40, -math.pi / 2, -math.pi)
    paths.append(("H6", "M 200,160 A 40,40 0 0 0 160,200"))
    faces["TL_disc"] = [(200, 200)] + tl
    faces["TL_rest"] = [(0, 0), (200, 0)] + tl + [(0, 200)]
    # TR: arc r=10 about (200,200) from (200,190) to (210,200)
    tr = arc_pts((200, 200), 10, -math.pi / 2, 0)
    paths.append(("H6", "M 200,190 A 10,10 0 0 1 210,200"))
    faces["TR_disc"] = [(200, 200)] + tr[::-1] + [(200, 200)][:0]
    faces["TR_disc"] = [(200, 200), (210, 200)] + tr[::-1][1:]
    faces["TR_rest"] = [(200, 0), (400, 0), (400, 200)] + tr[::-1] + [(200, 0)][:0]
    faces["TR_rest"] = [(200, 0), (400, 0), (400, 200), (210, 200)] + tr[::-1][1:-1] + [(200, 190)]
    radii = {}
    # BL / BR necks
    for name, x0, top_mid, bot_mid in (("BL", 0, 297, 303), ("BR", 200, 295, 305)):
        a_pts, ra, sa = arc3((x0, 260), (x0 + 100, top_mid), (x0 + 200, 260))
        b_pts, rb, sb = arc3((x0, 340), (x0 + 100, bot_mid), (x0 + 200, 340))
        paths.append(("H6", f"M {x0},260 A {ra:.4f},{ra:.4f} 0 0 {sa} {x0 + 200},260"))
        paths.append(("H6", f"M {x0},340 A {rb:.4f},{rb:.4f} 0 0 {sb} {x0 + 200},340"))
        faces[name + "_top"] = [(x0, 200), (x0 + 200, 200)] + a_pts[::-1]
        faces[name + "_mid"] = a_pts + b_pts[::-1]
        faces[name + "_bot"] = b_pts + [(x0 + 200, 400), (x0, 400)]
        radii[name] = (ra, rb)
    rows = []
    for k, v in faces.items():
        c = centroid(v); a = abs(area(v)) / 100
        rows.append(dict(name=k, x=round(c[0], 1), y=round(c[1], 1), area_cm2=round(a, 2)))
    flags = {"TR_rest": ["inside curve radius 10 mm < 12"], "TR_disc": ["piece 0.79 cm2 < 4"],
             "BL_mid": ["neck 6 mm < 8"]}
    return faces, paths, rows, flags, radii


# ============================================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "glass", Path(o.truth), Path(o.check_inputs)
    T.mkdir(parents=True, exist_ok=True)
    tw = lambda n, obj: (T / n).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")

    # ------------------------------------------------------------------ s1: east lancet cartoon (traps)
    W1, H1 = 600, 900
    faces1, seams1 = build_panel(1101, W1, H1, n_full=2, n_faces=18)
    rng = random.Random(1102)
    # open seam: an extra T-seam in the biggest piece that stops 0.8 mm short of its far edge (does not split)
    big = max(faces1, key=lambda f: abs(area(f.v)))
    n = len(big.v)
    pa = lerp(big.v[0], big.v[1 % n], 0.5); pb = lerp(big.v[2 % n], big.v[3 % n], 0.5)
    d = math.dist(pa, pb); pb_short = (pb[0] - (pb[0] - pa[0]) / d * 0.8, pb[1] - (pb[1] - pa[1]) / d * 0.8)
    open_seam = dict(type="H6", a=pa, b=pb_short)
    # hairline: a T-seam (index of the last seam) drawn 0.05 mm short; it still splits (truth unchanged)
    hl = seams1[-1]
    d = math.dist(hl["a"], hl["b"])
    hl_draw = dict(hl, b=(hl["b"][0] - (hl["b"][0] - hl["a"][0]) / d * 0.05, hl["b"][1] - (hl["b"][1] - hl["a"][1]) / d * 0.05))
    draw1 = seams1[:-1] + [hl_draw, open_seam]
    groups = {len(seams1) - 3: (40.0, 25.0), len(seams1) - 4: (40.0, 25.0)}
    svg = svg_head(W1, H1, True, "Dalmore Parish Church, east lancet, cartoon v3 - lead lines only")
    svg += lead_layer(draw1, True, groups=groups, dup=4)
    svg += notes_layer(W1, H1, True, "Lead lines at sight size. Cartoon by MK, checked CR.")
    svg.append("</svg>")
    write(S / "cartoons/east_lancet_cartoon_v3.svg", "\n".join(svg) + "\n")
    write(S / "cartoons/designer_note_east_lancet.txt", DESIGNER_NOTE)
    gc1 = graph_counts(seams1)
    assert gc1["faces"] == len(faces1), (gc1, len(faces1))
    rows1 = piece_rows(faces1)
    (T / "s1_pieces.csv").write_text(csv_text(rows1, ["x_mm", "y_mm", "area_cm2"]))
    total1 = sum(abs(area(f.v)) for f in faces1) / 100
    tw("s1_cartoon.json", dict(pieces=len(faces1), total_area_cm2=round(total1, 2),
                               open_seam=dict(from_mm=[round(pa[0], 1), round(pa[1], 1)], to_mm=[round(pb_short[0], 1), round(pb_short[1], 1)], gap_mm=0.8),
                               hairline_gap_mm=0.05, duplicated_seam=4 + 1, largest_cm2=max(float(r[2]) for r in rows1),
                               smallest_cm2=min(float(r[2]) for r in rows1)))
    # check-time: units trap variant (mm user units, same geometry) -> same answer
    svgm = svg_head(W1, H1, False, "same cartoon saved with mm user units")
    svgm += lead_layer(seams1, False)
    svgm.append("</svg>")
    write(C / "east_lancet_mm_units.svg", "\n".join(svgm) + "\n")

    # ------------------------------------------------------------------ s2: the 40-piece commission (used to s10)
    W2, H2 = 600, 900
    faces2, seams2 = build_panel(2207, W2, H2, n_full=3, n_faces=40, foil=1)
    gc2 = graph_counts(seams2)
    assert gc2["faces"] == len(faces2), (gc2, len(faces2))
    svg = svg_head(W2, H2, True, "Kelvin Road Medical Centre, waiting room screen, cartoon v1")
    svg += lead_layer(seams2, True)
    svg += notes_layer(W2, H2, True, "Abstract river panel. Lead weights as drawn: 12 border, 9 main leads, 6 secondary, thin = foil.")
    svg.append("</svg>")
    panel2_lead = svg
    write(S / "cartoons/river_screen_v1.svg", "\n".join(svg) + "\n")
    rows2 = piece_rows(faces2)
    (T / "s2_pieces.csv").write_text(csv_text(rows2, ["x_mm", "y_mm", "area_cm2"]))
    tw("s2_graph.json", dict(pieces=len(faces2), lead_edges=gc2["edges"], nodes=gc2["nodes"],
                             junctions=gc2["junctions"], lead_m=lead_lengths(seams2),
                             interior_lead_m=round(sum(v for k, v in lead_lengths(seams2).items() if k != "U12"), 3),
                             border_m=lead_lengths(seams2)["U12"]))

    # ------------------------------------------------------------------ s3: tracery test panel + cutting limits
    tf, tpaths, trows, tflags, radii = tracery()
    L = svg_head(400, 400, False, "North aisle tracery light, test cartoon (mm user units)")
    L.append('  <g inkscape:groupmode="layer" id="layer-lead" inkscape:label="Lead">')
    for i, (typ, d) in enumerate(tpaths):
        L.append(f'    <path id="t{i + 1}" style="{stroke_style(typ, False)}" d="{d}" />')
    L.append("  </g>"); L.append("</svg>")
    write(S / "cartoons/north_aisle_tracery_test.svg", "\n".join(L) + "\n")
    write(S / "studio/cutting_limits.txt", CUTTING_LIMITS)
    flag_rows = []
    for r in trows:
        for reason in tflags.get(r["name"], []):
            flag_rows.append([f"{r['x']:.1f}", f"{r['y']:.1f}", reason.split()[0]])
    vals = {"TR_rest": ("radius", 10.0), "TR_disc": ("size", 0.79), "BL_mid": ("neck", 6.0)}
    (T / "s3_flags.csv").write_text(csv_text([[f"{r['x']:.1f}", f"{r['y']:.1f}", vals[r['name']][0], f"{vals[r['name']][1]}"]
                                              for r in trows if r["name"] in vals], ["x_mm", "y_mm", "kind", "value"]))
    tw("s3_tracery.json", dict(pieces=[{k: v for k, v in r.items()} for r in trows], flags=tflags,
                               flagged_xy={k: [r["x"], r["y"]] for r in trows for k in [r["name"]] if k in tflags},
                               clean=[r["name"] for r in trows if r["name"] not in tflags],
                               arc_radii={k: [round(a, 1), round(b, 1)] for k, (a, b) in radii.items()}))
    (T / "s3_tracery_pieces.csv").write_text(csv_text([[f"{r['x']:.1f}", f"{r['y']:.1f}", f"{r['area_cm2']:.2f}"] for r in trows],
                                                      ["x_mm", "y_mm", "area_cm2"]))
    s2_flags = [r for r in rows2 if float(r[2]) < 4]

    # ------------------------------------------------------------------ s4: came allowance
    write(S / "studio/came.yaml", CAME_YAML)
    sj = svg_head(200, 100, False, "straight joint test, 200 x 100, one 6 mm H-came joint")
    sj += lead_layer([dict(type="U12", a=(0, 0), b=(200, 0)), dict(type="U12", a=(200, 0), b=(200, 100)),
                      dict(type="U12", a=(200, 100), b=(0, 100)), dict(type="U12", a=(0, 100), b=(0, 0)),
                      dict(type="H6", a=(100, 0), b=(100, 100))], False)
    sj.append("</svg>")
    write(S / "tests/straight_joint_200x100.svg", "\n".join(sj) + "\n")
    sjf = [Face([(0, 0), (100, 0), (100, 100), (0, 100)], ["U12", "H6", "U12", "U12"]),
           Face([(100, 0), (200, 0), (200, 100), (100, 100)], ["U12", "U12", "U12", "H6"])]
    sj_cut = [round(abs(area(inset(f))) / 100, 3) for f in sjf]
    cut2 = piece_rows(faces2, cut=True)
    (T / "s4_cut_pieces.csv").write_text(csv_text(cut2, ["x_mm", "y_mm", "cut_area_cm2"]))
    total_cut2 = sum(abs(area(inset(f))) for f in faces2) / 100
    total_cut2_flat = sum(abs(area(inset(Face(f.v, ["H6"] * len(f.v))))) for f in faces2) / 100
    tw("s4_came.json", dict(straight_joint_cut_cm2=sj_cut, panel_total_face_cm2=round(sum(abs(area(f.v)) for f in faces2) / 100, 2),
                            panel_total_cut_cm2=round(total_cut2, 2), if_everything_0_8mm_cm2=round(total_cut2_flat, 2)))

    # ------------------------------------------------------------------ s5: colourways
    crng = random.Random(5150)
    palA = [g[2] for g in GLASS[:6]]
    palB = [g[2] for g in GLASS[1:]]
    def fills_for(faces, pal, variant):
        hexes = [pal[crng.randrange(len(pal))] for _ in faces]
        fills = []
        skip = set()
        if variant == "B":
            # painted across a lead: one fill spans pieces 3 and 4's centroids (pick two neighbours)
            i, j = neighbours(faces)
            fills.append(([i, j], hexes[i])); skip |= {i, j}
            hexes[j] = hexes[i]
        for k, h in enumerate(hexes):
            if k in skip:
                continue
            written = h.lower() if k % 4 == 1 else h
            fills.append(([k], written))
        if variant == "A":
            # one placeholder grey the designer forgot to replace
            k = 7
            fills = [f for f in fills if f[0] != [k]] + [([k], "#7F7F7F")]
        return fills
    fillsA = fills_for(faces2, palA, "A")
    fillsB = fills_for(faces2, palB, "B")
    for name, fills, note in (("river_screen_v1_colourway_A.svg", fillsA, "colourway A (warm)"),
                              ("river_screen_v1_colourway_B.svg", fillsB, "colourway B (cool)")):
        svg = svg_head(W2, H2, True, f"Kelvin Road Medical Centre, waiting room screen, {note}")
        svg += lead_layer(seams2, True)
        svg += colour_layer(faces2, fills, True)
        svg += notes_layer(W2, H2, True, note)
        svg.append("</svg>")
        write(S / "colourways" / name, "\n".join(svg) + "\n")
    write(S / "studio/glass_codes.csv", csv_text([[c, d, h, "yes" if s else "no"] for c, d, h, s in GLASS],
                                                ["studio_code", "description", "designer_hex", "streaky"]))
    codesA = colour_by_centroid(faces2, fills_geometry(faces2, fillsA))
    codesB = colour_by_centroid(faces2, fills_geometry(faces2, fillsB))
    goA = glass_order(faces2, codesA); goB = glass_order(faces2, codesB)
    (T / "s5_order_A.csv").write_text(csv_text([r for r in goA if not str(r[0]).startswith("UNKNOWN")], ["code", "pieces", "cut_area_cm2"]))
    (T / "s5_order_B.csv").write_text(csv_text(goB, ["code", "pieces", "cut_area_cm2"]))
    unknown = [r for r in goA if str(r[0]).startswith("UNKNOWN")]
    tw("s5_colour.json", dict(unknown_in_A=[r[0].split(":")[1] for r in unknown], unknown_piece_xy=[
        [round(centroid(faces2[7].v)[0], 1), round(centroid(faces2[7].v)[1], 1)]],
        A_codes=sorted({c for c in codesA if c and not c.startswith("UNKNOWN")}),
        B_codes=sorted({c for c in codesB if c}), spanning_fill_B=[list(map(lambda v: round(v, 1), centroid(faces2[i].v))) for i in neighbours(faces2)],
        pieces_without_colour_A=sum(1 for c in codesA if c is None), pieces_without_colour_B=sum(1 for c in codesB if c is None)))

    # ------------------------------------------------------------------ s6: export
    write(S / "studio/waterjet_sample_R12.dxf", DXF_SAMPLE)
    write(S / "studio/print_setup.txt", PRINT_SETUP)
    cols = math.ceil((W2 - 10) / 267); rows_t = math.ceil((H2 - 10) / 390)
    tw("s6_export.json", dict(tiles=cols * rows_t, tile_cols=cols, tile_rows=rows_t, a3_points=[841.89, 1190.55],
                              check_square_pt=283.46, dxf_entities=len(faces2), dxf_version="AC1009", insunits=4))

    # ------------------------------------------------------------------ s7: scale presets
    write(S / "studio/presets.yaml", PRESETS)
    sc = 1.5
    tot900 = sum(abs(area(inset(Face([(x * sc, y * sc) for x, y in f.v], f.t)))) for f in faces2) / 100
    tot900_scaled_came = sum(abs(area([(x * sc, y * sc) for x, y in inset(f)])) for f in faces2) / 100
    tw("s7_presets.json", dict(cut_total_600_cm2=round(total_cut2, 2), cut_total_900_cm2=round(tot900, 2),
                               wrong_if_allowance_scaled_cm2=round(tot900_scaled_came, 2),
                               lead_m_600=lead_lengths(seams2), lead_m_900=lead_lengths(seams2, sc),
                               came_order_900=came_order(seams2, sc)))
    (T / "s7_cut_900.csv").write_text(csv_text(piece_rows(faces2, scale=sc, cut=True), ["x_mm", "y_mm", "cut_area_cm2"]))

    # ------------------------------------------------------------------ s8: nesting
    # ruby gets the biggest piece in colourway A; ruby stock is two offcuts smaller than it
    big_i = max(range(len(faces2)), key=lambda i: abs(area(faces2[i].v)))
    big_cut = abs(area(inset(faces2[big_i]))) / 100
    stock = [
        ["GLS-R04", "offcut", "OC-07", "see offcuts.svg", "1"],
        ["GLS-R04", "offcut", "OC-11", "see offcuts.svg", "1"],
        ["GLS-A11", "sheet", "", "610 x 910", "3"],
        ["GLS-B07", "sheet", "", "610 x 910", "2"],
        ["GLS-G02", "sheet", "", "610 x 910", "2"],
        ["GLS-C01", "sheet", "", "610 x 910", "4"],
        ["GLS-P03", "sheet", "", "610 x 910", "2"],
        ["GLS-V05", "sheet", "", "610 x 910", "1"],
    ]
    write(S / "stock/stock.csv", csv_text(stock, ["studio_code", "kind", "offcut_id", "size_mm", "count"]))
    # offcuts: OC-07 200 x 110 with a broken corner (triangle 60 x 45 missing top right), OC-11 150 x 120
    oc7 = [(0, 0), (140, 0), (200, 45), (200, 110), (0, 110)]
    oc11 = [(0, 0), (150, 0), (150, 120), (0, 120)]
    off = svg_head(500, 200, False, "ruby offcuts on the rack, traced 2026-11-28 (mm)")
    off.append('  <g inkscape:groupmode="layer" id="layer-stock" inkscape:label="stock">')
    off.append(f'    <path id="OC-07" inkscape:label="OC-07 GLS-R04" style="fill:none;stroke:#a33b2f;stroke-width:0.5" d="M {" L ".join(f"{x + 10},{y + 20}" for x, y in oc7)} Z" />')
    off.append(f'    <path id="OC-11" inkscape:label="OC-11 GLS-R04" style="fill:none;stroke:#a33b2f;stroke-width:0.5" d="M {" L ".join(f"{x + 260},{y + 20}" for x, y in oc11)} Z" />')
    off.append("  </g>"); off.append("</svg>")
    write(S / "stock/offcuts.svg", "\n".join(off) + "\n")
    write(S / "stock/nest_svg_convention.txt", NEST_CONVENTION)
    # colourway A with the biggest piece recoloured ruby: the s8 fixture colourway
    fillsN = [(ix, "#E8EEF0" if h == "#7F7F7F" else h) for ix, h in fillsA if ix != [big_i]] + [([big_i], "#A33B2F")]
    svg = svg_head(W2, H2, True, "Kelvin Road Medical Centre, waiting room screen, colourway A (approved for cutting, ruby centre)")
    svg += lead_layer(seams2, True)
    svg += colour_layer(faces2, fillsN, True)
    svg.append("</svg>")
    write(S / "colourways/river_screen_v1_colourway_A2.svg", "\n".join(svg) + "\n")
    codesN = colour_by_centroid(faces2, fills_geometry(faces2, fillsN))
    goN = glass_order(faces2, codesN)
    bc = centroid(faces2[big_i].v)
    tw("s8_nest.json", dict(unplaceable_piece_xy=[round(bc[0], 1), round(bc[1], 1)], unplaceable_cut_cm2=round(big_cut, 2),
                            ruby_stock_cm2=[round(abs(area(oc7)) / 100, 1), round(abs(area(oc11)) / 100, 1)],
                            order=goN, handedit_problems={"overlap": ["P12", "P17"], "outside_stock": ["P23"],
                                                          "grain": ["P31"]}, handedit_clean=["P05", "P06", "P40"]))
    # check-time hand-edited nest on OC-07 + a cobalt sheet
    write(C / "nest_handedit_2026-12-02.svg", HANDEDIT)

    # ------------------------------------------------------------------ s9: revision v2
    # move the end of one T-seam (the last H6 seam) 30 mm along its edge: two pieces change; recolour one piece
    k = max(i for i, s in enumerate(seams2) if s["type"] == "H6")
    faces_v2, seams_v2 = rebuild_with_move(faces2, seams2, k, 30.0)
    changed = geometry_diff(faces2, faces_v2)
    recol = next(i for i in range(len(faces2)) if i not in changed["old_idx"] and codesN[i] == "GLS-A11")
    fillsV2 = [(ix, h) for ix, h in fillsN if ix != [recol]] + [([recol], "#1F4E99")]
    # map fills by piece centroid onto v2 faces
    fv2 = []
    for ix, h in fillsV2:
        c = centroid(faces2[ix[0]].v)
        j = next((m for m, f in enumerate(faces_v2) if inside(c, f.v)), None)
        if j is not None:
            fv2.append(([j], h))
    svg = svg_head(W2, H2, True, "Kelvin Road Medical Centre, waiting room screen, v2 (seam moved, one recolour)")
    svg += lead_layer(seams_v2, True)
    svg += colour_layer(faces_v2, fv2, True)
    svg.append("</svg>")
    write(S / "cartoons/river_screen_v2.svg", "\n".join(svg) + "\n")
    codesV2 = colour_by_centroid(faces_v2, fills_geometry(faces_v2, fv2))
    rc = centroid(faces2[recol].v)
    tw("s9_revision.json", dict(geometry_changed_new=[dict(x=round(centroid(faces_v2[j].v)[0], 1), y=round(centroid(faces_v2[j].v)[1], 1),
                                                          area_cm2=round(abs(area(faces_v2[j].v)) / 100, 2)) for j in changed["new_idx"]],
                                geometry_changed_old=[dict(x=round(centroid(faces2[j].v)[0], 1), y=round(centroid(faces2[j].v)[1], 1),
                                                           area_cm2=round(abs(area(faces2[j].v)) / 100, 2)) for j in changed["old_idx"]],
                                recoloured=dict(x=round(rc[0], 1), y=round(rc[1], 1), old="GLS-A11", new="GLS-B07"),
                                unchanged=len(faces_v2) - len(changed["new_idx"]) - 1))

    # ------------------------------------------------------------------ s10: workshop pack (v2 approved)
    goV2 = glass_order(faces_v2, codesV2)
    (T / "s10_glass_order.csv").write_text(csv_text(goV2, ["code", "pieces", "cut_area_cm2"]))
    (T / "s10_came_order.csv").write_text(csv_text(came_order(seams_v2), ["came", "metres", "lengths_2m"]))
    tw("s10_pack.json", dict(pieces=len(faces_v2), codes=sorted(set(codesV2)), came=came_order(seams_v2),
                             tiles=cols * rows_t))
    print("s1 pieces", len(faces1), gc1, "s2 pieces", len(faces2), gc2, "s2 tiny", len(s2_flags),
          "sj", sj_cut, "orderA", goA, "big", round(big_cut, 1), "changed", changed)


def neighbours(faces):
    """first pair of pieces sharing an edge segment (deterministic)."""
    for i in range(len(faces)):
        for j in range(i + 1, len(faces)):
            if shared(faces[i], faces[j]) > 30:
                return i, j
    raise RuntimeError


def shared(f, g):
    tot = 0.0
    for a in range(len(f.v)):
        p, q = f.v[a], f.v[(a + 1) % len(f.v)]
        for b in range(len(g.v)):
            r, s = g.v[b], g.v[(b + 1) % len(g.v)]
            if abs(side(r, p, q)) < 1e-6 and abs(side(s, p, q)) < 1e-6:
                # overlap length along pq
                L = math.dist(p, q); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
                t = sorted([(r[0] - p[0]) * ux + (r[1] - p[1]) * uy, (s[0] - p[0]) * ux + (s[1] - p[1]) * uy])
                tot += max(0.0, min(L, t[1]) - max(0.0, t[0]))
    return tot


def rebuild_with_move(faces, seams, k, shift):
    """Rebuild the panel with seam k's end b moved `shift` mm along the edge it lands on."""
    s = seams[k]
    # find the piece pair produced by seam k: the two faces with an H6/FOIL edge on segment ab
    pair = [i for i, f in enumerate(faces) if any(on_seg(f.v[m], s["a"], s["b"]) and on_seg(f.v[(m + 1) % len(f.v)], s["a"], s["b"])
                                                  for m in range(len(f.v)))]
    assert len(pair) == 2, pair
    A, B = faces[pair[0]], faces[pair[1]]
    # merge A and B back into one convex polygon: their union = convex hull of their vertices
    merged_v = hull(A.v + B.v)
    # edge types from A/B edges (excluding the seam)
    def typ_of(p, q):
        for f in (A, B):
            for m in range(len(f.v)):
                u, w = f.v[m], f.v[(m + 1) % len(f.v)]
                if on_seg(p, u, w) and on_seg(q, u, w) or (on_line(p, u, w) and on_line(q, u, w) and not on_seg_k(u, w, s)):
                    return f.t[m]
        return "H6"
    t = [typ_of(merged_v[m], merged_v[(m + 1) % len(merged_v)]) for m in range(len(merged_v))]
    M = Face(merged_v, t)
    # new end: move b along the merged polygon edge that contains it
    b = s["b"]
    for m in range(len(merged_v)):
        u, w = merged_v[m], merged_v[(m + 1) % len(merged_v)]
        if on_seg(b, u, w):
            L = math.dist(u, w)
            nb = (b[0] + (w[0] - u[0]) / L * shift, b[1] + (w[1] - u[1]) / L * shift)
            break
    nb = (round(nb[0], 1), round(nb[1], 1))
    r = split_face(M, s["a"], nb, s["type"])
    newA, newB, (x, y) = r
    out = [f for i, f in enumerate(faces) if i not in pair] + [newA, newB]
    # keep the original order for unchanged faces, new ones at the end
    seams2 = [dict(t) for t in seams]
    seams2[k] = dict(s, a=x, b=y)
    return out, seams2


def on_line(p, a, b):
    return abs(side(p, a, b)) < 1e-6 * max(1.0, math.dist(a, b))


def on_seg(p, a, b):
    if not on_line(p, a, b):
        return False
    return min(a[0], b[0]) - 1e-6 <= p[0] <= max(a[0], b[0]) + 1e-6 and min(a[1], b[1]) - 1e-6 <= p[1] <= max(a[1], b[1]) + 1e-6


def on_seg_k(u, w, s):
    return on_line(u, s["a"], s["b"]) and on_line(w, s["a"], s["b"])


def hull(pts):
    pts = sorted(set((round(x, 9), round(y, 9)) for x, y in pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-9:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-9:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def geometry_diff(old, new):
    key = lambda f: (round(centroid(f.v)[0], 2), round(centroid(f.v)[1], 2), round(abs(area(f.v)), 1))
    ko = {key(f): i for i, f in enumerate(old)}; kn = {key(f): i for i, f in enumerate(new)}
    return dict(old_idx=sorted(i for k, i in ko.items() if k not in kn), new_idx=sorted(i for k, i in kn.items() if k not in ko))


DESIGNER_NOTE = """East lancet - cartoon v3 (MK, 2026-11-20)

Callum - lead lines only on the "Lead" layer, Notes layer is just my scale bar and initials, ignore.
Drawn at sight size in Inkscape, document units mm. Border is the 12 mm U-came, the two long
leads are 9 mm, everything else 6 mm. I copied a couple of leads in from the old v2 file as a
group so they may carry a transform - sorry. Shout if anything doesn't close; I was in a hurry
with the last few leads.
"""

CUTTING_LIMITS = """Studio cutting limits (hand cutting, 3 mm mouth-blown and cathedral) - CR, rev 4, 2026-09

inside curve          minimum radius 12 mm (anything tighter breaks out; sharp inside corners are never cuttable)
neck                  minimum 8 mm wide where a piece narrows between two of its own edges
piece size            minimum 4 cm2 (smaller: combine with a neighbour or copper-foil it)
grinding allowance    none in the pattern; we grind to the line
Report each problem with the piece and where on it (mm from the top-left of the panel).
"""

CAME_YAML = """# Came and foil allowances (studio standard). The pattern line is the centre of the lead.
# Glass is cut short of the line by inset_mm on each edge, by what the edge is made of.
# The cartoon tells which by stroke width (mm), as the designers draw them.
types:
  U12:   {stroke_mm: 12.0, what: "12 mm U-came perimeter", inset_mm: 3.0}
  H9:    {stroke_mm: 9.0,  what: "9 mm H-came, heart 2.0 mm", inset_mm: 1.0}
  H6:    {stroke_mm: 6.0,  what: "6 mm H-came, heart 1.6 mm", inset_mm: 0.8}
  FOIL:  {stroke_mm: 1.5,  what: "7/32 in copper foil seam", inset_mm: 0.5}
stroke_tolerance_mm: 0.3
"""

PRINT_SETUP = """Pattern printing - A3 laser in the cutting room

A3 portrait only (297 x 420 mm). The printer cannot print within 10 mm of any edge.
Tiles overlap by 10 mm so we can tape them; number tiles row-column from the top left (A1, A2 ... B1 ...).
Every tile gets a 100 mm check square; we measure it before cutting anything.
Print at 100 % / "actual size", never "fit to page".
"""

PRESETS = """# Same commission, two openings (the client may take the larger screen for the second room)
presets:
  waiting_room:  {opening_mm: [600, 900]}
  corridor:      {opening_mm: [900, 1350]}
# The design scales with the opening. Lead and foil widths do NOT scale: a 6 mm came is 6 mm on both.
"""

NEST_CONVENTION = """How we keep nests (so I can fix them by hand in Inkscape) - CR

* One SVG per nest, document units mm, user units mm.
* Layer "stock": one closed path per sheet or offcut, inkscape:label = "<offcut id or SHEET-n> <studio code>".
* Layer "pieces": one closed path per cut piece (already shrunk for the came), inkscape:label =
  "<piece id> <studio code>". A piece may carry transform="rotate(deg cx cy)".
* Pieces must not overlap, must sit wholly inside a stock outline of their own code, and streaky
  glass keeps its grain: rotation 0 or 180 only (grain runs top to bottom of the panel).
* Waterjet kerf is 1.0 mm: pieces closer than that count as touching.
"""

DXF_SAMPLE = """  0
SECTION
  2
HEADER
  9
$ACADVER
  1
AC1009
  9
$INSUNITS
 70
4
  0
ENDSEC
  0
SECTION
  2
ENTITIES
  0
POLYLINE
  8
GLS-C01
 66
1
 70
1
  0
VERTEX
  8
GLS-C01
 10
0.0
 20
0.0
  0
VERTEX
  8
GLS-C01
 10
100.0
 20
0.0
  0
VERTEX
  8
GLS-C01
 10
100.0
 20
100.0
  0
VERTEX
  8
GLS-C01
 10
0.0
 20
100.0
  0
SEQEND
  0
ENDSEC
  0
EOF
"""

HANDEDIT = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!-- nest for Monday: ruby offcut OC-07 and one cobalt sheet, moved by hand 2026-12-02 -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   width="900mm" height="950mm" viewBox="0 0 900 950" version="1.1">
  <g inkscape:groupmode="layer" id="layer-stock" inkscape:label="stock">
    <path id="s1" inkscape:label="OC-07 GLS-R04" style="fill:none;stroke:#a33b2f;stroke-width:0.5" d="M 10,20 L 150,20 L 210,65 L 210,130 L 10,130 Z" />
    <path id="s2" inkscape:label="SHEET-1 GLS-B07" style="fill:none;stroke:#1f4e99;stroke-width:0.5" d="M 260,20 L 870,20 L 870,930 L 260,930 Z" />
  </g>
  <g inkscape:groupmode="layer" id="layer-pieces" inkscape:label="pieces">
    <path id="p05" inkscape:label="P05 GLS-R04" d="M 20,90 L 90,90 L 90,125 L 20,125 Z" />
    <path id="p06" inkscape:label="P06 GLS-R04" d="M 92,90 L 150,90 L 150,125 L 92,125 Z" />
    <path id="p23" inkscape:label="P23 GLS-R04" d="M 140,30 L 205,30 L 205,85 L 140,85 Z" />
    <path id="p12" inkscape:label="P12 GLS-B07" d="M 280,40 L 480,40 L 480,240 L 280,240 Z" />
    <path id="p17" inkscape:label="P17 GLS-B07" d="M 477,60 L 640,60 L 640,230 L 477,230 Z" />
    <path id="p31" inkscape:label="P31 GLS-B07" transform="rotate(90 600 500)" d="M 540,420 L 660,420 L 660,580 L 540,580 Z" />
    <path id="p40" inkscape:label="P40 GLS-B07" transform="rotate(180 400 750)" d="M 300,680 L 500,680 L 500,820 L 300,820 Z" />
  </g>
</svg>
"""

if __name__ == "__main__":
    main()
