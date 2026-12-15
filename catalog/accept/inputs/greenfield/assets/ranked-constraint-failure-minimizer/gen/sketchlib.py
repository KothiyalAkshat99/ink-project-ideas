"""sketchlib -- QA-side reference model for the sketchmin card (FreeCAD Sketcher subset).

Own work (CC0). Used only by the generators to write the customer-style .FCStd files and the truth the hidden
checks compare against; never shipped to the persona. Needs numpy (2.x; built with the system numpy 2.3.5).

Geometry (GeoId = 0-based index in the sketch's Geometry list, as in Document.xml):
  line   vars x1 y1 x2 y2        pos 1 = start, 2 = end
  circle vars cx cy r            pos 3 = centre
  arc    vars cx cy r a0 a1      pos 1 = start (angle a0), 2 = end (a1), 3 = centre   (counter-clockwise a0 -> a1)
  point  vars x y                pos 1
External GeoIds: -1 = H_Axis (pos 1 = root point), -2 = V_Axis. -2000 = GeoUndef.
Constraint type codes are Sketcher::ConstraintType (1 Coincident ... 18 Diameter).
"""
import io
import math
import zipfile

import numpy as np

UNDEF = -2000
T = dict(Coincident=1, Horizontal=2, Vertical=3, Parallel=4, Tangent=5, Distance=6, DistanceX=7, DistanceY=8,
         Angle=9, Perpendicular=10, Radius=11, Equal=12, PointOnObject=13, Symmetric=14, Diameter=18)
TNAME = {v: k for k, v in T.items()}
NVARS = dict(line=4, circle=3, arc=5, point=2)


class Sketch:
    def __init__(self, label, version="1.0"):
        self.label = label
        self.version = version          # "0.21" or "1.0" (ProgramVersion written to Document.xml)
        self.geo = []                   # dicts: type, v (list of floats), construction
        self.cons = []                  # dicts: type, first, firstpos, second, secondpos, third, thirdpos, value, name, driving, active

    # ---- geometry -------------------------------------------------------------------------------------------
    def line(self, x1, y1, x2, y2, construction=False):
        self.geo.append(dict(type="line", v=[x1, y1, x2, y2], construction=construction))
        return len(self.geo) - 1

    def circle(self, cx, cy, r, construction=False):
        self.geo.append(dict(type="circle", v=[cx, cy, r], construction=construction))
        return len(self.geo) - 1

    def arc(self, cx, cy, r, a0, a1, construction=False):
        self.geo.append(dict(type="arc", v=[cx, cy, r, a0, a1], construction=construction))
        return len(self.geo) - 1

    def point(self, x, y):
        self.geo.append(dict(type="point", v=[x, y], construction=False))
        return len(self.geo) - 1

    def polyline(self, pts, closed=True):
        ids = []
        n = len(pts)
        for i in range(n if closed else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            ids.append(self.line(a[0], a[1], b[0], b[1]))
        for i in range(len(ids) - (0 if closed else 1)):
            self.c("Coincident", ids[i], 2, ids[(i + 1) % len(ids)], 1)
        return ids

    # ---- constraints ----------------------------------------------------------------------------------------
    def c(self, typ, first, firstpos=0, second=UNDEF, secondpos=0, third=UNDEF, thirdpos=0, value=0.0, name="",
          driving=True, active=True):
        self.cons.append(dict(type=T[typ], first=first, firstpos=firstpos, second=second, secondpos=secondpos,
                              third=third, thirdpos=thirdpos, value=float(value), name=name, driving=driving,
                              active=active))
        return len(self.cons) - 1

    def copy(self):
        s = Sketch(self.label, self.version)
        s.geo = [dict(g, v=list(g["v"])) for g in self.geo]
        s.cons = [dict(c) for c in self.cons]
        return s

    # ---- naming as the FreeCAD GUI shows it ------------------------------------------------------------------
    def cname(self, i):
        n = self.cons[i]["name"]
        return n if n else "Constraint%d" % (i + 1)

    # ---- variables --------------------------------------------------------------------------------------------
    def offsets(self):
        off, k = [], 0
        for g in self.geo:
            off.append(k)
            k += NVARS[g["type"]]
        return off, k

    def x0(self):
        return np.array([v for g in self.geo for v in g["v"]], dtype=float)

    def set_x(self, x):
        off, _ = self.offsets()
        for gi, g in enumerate(self.geo):
            n = NVARS[g["type"]]
            g["v"] = [float(t) for t in x[off[gi]:off[gi] + n]]


# ------------------------------------------------------------------------------------------------------------
# residuals
def _pt(sk, off, x, gid, pos):
    if gid == -1:
        return 0.0, 0.0
    g = sk.geo[gid]
    o = off[gid]
    t = g["type"]
    if t == "line":
        return (x[o], x[o + 1]) if pos == 1 else (x[o + 2], x[o + 3])
    if t == "point":
        return x[o], x[o + 1]
    if t in ("circle", "arc"):
        if pos == 3 or t == "circle":
            return x[o], x[o + 1]
        a = x[o + 3] if pos == 1 else x[o + 4]
        return x[o] + x[o + 2] * math.cos(a), x[o + 1] + x[o + 2] * math.sin(a)
    raise ValueError(t)


def _line(sk, off, x, gid):
    if gid == -1:
        return 0.0, 0.0, 1.0, 0.0
    if gid == -2:
        return 0.0, 0.0, 0.0, 1.0
    o = off[gid]
    return x[o], x[o + 1], x[o + 2], x[o + 3]


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def _dist_pt_line(px, py, l):
    x1, y1, x2, y2 = l
    dx, dy = x2 - x1, y2 - y1
    return ((px - x1) * dy - (py - y1) * dx) / math.hypot(dx, dy)


def residuals_of(sk, off, x, c):
    t, f, fp, s, sp, th, tp, v = (c["type"], c["first"], c["firstpos"], c["second"], c["secondpos"], c["third"],
                                  c["thirdpos"], c["value"])
    G = sk.geo
    if t == 1:  # Coincident
        a, b = _pt(sk, off, x, f, fp), _pt(sk, off, x, s, sp)
        return [a[0] - b[0], a[1] - b[1]]
    if t in (2, 3):
        if s == UNDEF:
            x1, y1, x2, y2 = _line(sk, off, x, f)
            return [y2 - y1] if t == 2 else [x2 - x1]
        a, b = _pt(sk, off, x, f, fp), _pt(sk, off, x, s, sp)
        return [b[1] - a[1]] if t == 2 else [b[0] - a[0]]
    if t in (4, 10):
        x1, y1, x2, y2 = _line(sk, off, x, f)
        u1, v1, u2, v2 = _line(sk, off, x, s)
        d1, d2 = (x2 - x1, y2 - y1), (u2 - u1, v2 - v1)
        n = math.hypot(*d1) * math.hypot(*d2)
        if t == 4:
            return [(d1[0] * d2[1] - d1[1] * d2[0]) / n]
        return [(d1[0] * d2[0] + d1[1] * d2[1]) / n]
    if t == 5 and fp and sp:  # endpoint-to-endpoint tangency (what the slot tool writes): coincident + radius ⟂ line
        lg, lp, ag, ap = (f, fp, s, sp) if G[f]["type"] == "line" else (s, sp, f, fp)
        a, b = _pt(sk, off, x, lg, lp), _pt(sk, off, x, ag, ap)
        x1, y1, x2, y2 = _line(sk, off, x, lg)
        o = off[ag]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy)
        return [a[0] - b[0], a[1] - b[1], ((b[0] - x[o]) * dx + (b[1] - x[o + 1]) * dy) / (n * x[o + 2])]
    if t == 5:  # tangent edge-edge: line + circle/arc
        lg, cg = (f, s) if (f < 0 or G[f]["type"] == "line") else (s, f)
        o = off[cg]
        return [abs(_dist_pt_line(x[o], x[o + 1], _line(sk, off, x, lg))) - x[o + 2]]
    if t == 6:
        if s == UNDEF:
            x1, y1, x2, y2 = _line(sk, off, x, f)
            return [math.hypot(x2 - x1, y2 - y1) - v]
        a = _pt(sk, off, x, f, fp)
        if sp == 0:
            return [abs(_dist_pt_line(a[0], a[1], _line(sk, off, x, s))) - v]
        b = _pt(sk, off, x, s, sp)
        return [math.hypot(b[0] - a[0], b[1] - a[1]) - v]
    if t in (7, 8):
        k = 0 if t == 7 else 1
        if s == UNDEF:
            if fp == 0:
                x1, y1, x2, y2 = _line(sk, off, x, f)
                return [((x2 - x1) if k == 0 else (y2 - y1)) - v]
            a = _pt(sk, off, x, f, fp)
            return [a[k] - v]
        a, b = _pt(sk, off, x, f, fp), _pt(sk, off, x, s, sp)
        return [b[k] - a[k] - v]
    if t == 9:
        x1, y1, x2, y2 = _line(sk, off, x, f)
        a1 = math.atan2(y2 - y1, x2 - x1)
        if s == UNDEF:
            return [_wrap(a1 - v)]
        u1, v1, u2, v2 = _line(sk, off, x, s)
        a2 = math.atan2(v2 - v1, u2 - u1)
        return [_wrap(a2 - a1 - v)]
    if t == 11:
        return [x[off[f] + 2] - v]
    if t == 18:
        return [2 * x[off[f] + 2] - v]
    if t == 12:
        if G[f]["type"] == "line":
            x1, y1, x2, y2 = _line(sk, off, x, f)
            u1, v1, u2, v2 = _line(sk, off, x, s)
            return [math.hypot(x2 - x1, y2 - y1) - math.hypot(u2 - u1, v2 - v1)]
        return [x[off[f] + 2] - x[off[s] + 2]]
    if t == 13:
        a = _pt(sk, off, x, f, fp)
        if s == -1:
            return [a[1]]
        if s == -2:
            return [a[0]]
        if G[s]["type"] == "line":
            return [_dist_pt_line(a[0], a[1], _line(sk, off, x, s))]
        o = off[s]
        return [math.hypot(a[0] - x[o], a[1] - x[o + 1]) - x[o + 2]]
    if t == 14:
        a, b = _pt(sk, off, x, f, fp), _pt(sk, off, x, s, sp)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if tp == 0:
            l = _line(sk, off, x, th)
            dx, dy = l[2] - l[0], l[3] - l[1]
            n = math.hypot(dx, dy)
            return [_dist_pt_line(mx, my, l), ((b[0] - a[0]) * dx + (b[1] - a[1]) * dy) / n]
        p = _pt(sk, off, x, th, tp)
        return [mx - p[0], my - p[1]]
    raise ValueError("unsupported constraint type %d" % t)


def _deps(sk, off, c):
    ids = set()
    for k in ("first", "second", "third"):
        g = c[k]
        if g >= 0:
            ids.add(g)
    out = []
    for g in sorted(ids):
        out += list(range(off[g], off[g] + NVARS[sk.geo[g]["type"]]))
    return out


def active(sk, idx=None):
    """indices of constraints the solver uses: driving and active (reference dims and deactivated ones are ignored)."""
    idx = range(len(sk.cons)) if idx is None else idx
    return [i for i in idx if sk.cons[i]["driving"] and sk.cons[i]["active"]]


def system(sk, idx, x):
    off, n = sk.offsets()
    rows, J = [], []
    for i in idx:
        c = sk.cons[i]
        r = residuals_of(sk, off, x, c)
        deps = _deps(sk, off, c)
        jr = np.zeros((len(r), n))
        for j in deps:
            h = 1e-7 * max(1.0, abs(x[j]))
            xp = x.copy(); xp[j] += h
            xm = x.copy(); xm[j] -= h
            rp = residuals_of(sk, off, xp, c)
            rm = residuals_of(sk, off, xm, c)
            for k in range(len(r)):
                jr[k, j] = (rp[k] - rm[k]) / (2 * h)
        rows += [(i, k) for k in range(len(r))]
        J.append(jr)
    rv = np.array([v for i in idx for v in residuals_of(sk, off, x, sk.cons[i])], dtype=float)
    Jm = np.vstack(J) if J else np.zeros((0, n))
    return rv, Jm, rows


def solve(sk, idx=None, x=None, iters=60, tol=1e-10):
    """Gauss-Newton with minimum-norm steps (lstsq) and step halving. Returns (x, max|r|, iterations)."""
    idx = active(sk) if idx is None else idx
    x = sk.x0() if x is None else x.copy()
    if not idx:
        return x, 0.0, 0
    r, J, _ = system(sk, idx, x)
    f = float(r @ r)
    it = 0
    for it in range(1, iters + 1):
        if np.max(np.abs(r)) < tol:
            break
        dx = np.linalg.lstsq(J, -r, rcond=1e-12)[0]
        step = 1.0
        improved = False
        while step > 1e-6:
            xn = x + step * dx
            rn = np.array([v for i in idx for v in residuals_of(sk, sk.offsets()[0], xn, sk.cons[i])])
            fn = float(rn @ rn)
            if fn < f:
                improved = True
                break
            step /= 2
        if not improved:
            break
        x = xn
        r, J, _ = system(sk, idx, x)
        if f - fn < 1e-30 and fn > 0:
            f = fn
            break
        f = fn
    return x, float(np.max(np.abs(r))) if len(r) else 0.0, it


def solves(sk, idx, tol=1e-8, tries=3):
    """solvable from the stored geometry? A start on a symmetric saddle (e.g. a free line lying exactly horizontal
    while its length must shrink in x) stalls Gauss-Newton, so a failure is retried from seeded perturbations
    (0.01 mm / 0.001 rad) before the set is called conflicting."""
    _, m, _ = solve(sk, idx)
    if m < tol:
        return True
    import random
    x0 = sk.x0()
    for k in range(tries):
        rnd = random.Random(1000 + k)
        xp = x0 + np.array([rnd.uniform(-1e-2, 1e-2) for _ in range(len(x0))])
        _, m, _ = solve(sk, idx, x=xp)
        if m < tol:
            return True
    return False


def minimize(sk, idx=None, reverse=False, tol=1e-8):
    """deletion filter (ddmin-style chunks first, then one by one) -> one minimal conflicting subset."""
    cur = list(active(sk) if idx is None else idx)
    assert not solves(sk, cur, tol)
    order = list(reversed(cur)) if reverse else list(cur)
    chunk = max(1, len(order) // 2)
    while chunk >= 1:
        i = 0
        cand = [c for c in order if c in cur]
        while i < len(cand):
            block = cand[i:i + chunk]
            trial = [c for c in cur if c not in block]
            if trial and not solves(sk, trial, tol):
                cur = trial
            i += chunk
        if chunk == 1:
            break
        chunk //= 2
    return sorted(cur)


def is_minimal(sk, w, tol=1e-8):
    if solves(sk, w, tol):
        return False
    return all(solves(sk, [c for c in w if c != d], tol) for d in w)


def rank_info(sk, idx, x):
    r, J, rows = system(sk, idx, x)
    n = J.shape[1]
    if J.shape[0] == 0:
        return 0, n, np.eye(n), J
    U, S, Vt = np.linalg.svd(J)
    rank = int(np.sum(S > 1e-8 * max(1.0, S[0])))
    null = Vt[rank:].T
    return rank, n, null, J


def dof_report(sk, idx=None):
    """solve, then free DOF = vars - rank(J); movable = (GeoId, pos) whose point moves along the null space."""
    idx = active(sk) if idx is None else idx
    x, m, _ = solve(sk, idx)
    rank, n, null, J = rank_info(sk, idx, x)
    off, _ = sk.offsets()
    movable = []
    if null.shape[1]:
        for gi, g in enumerate(sk.geo):
            poss = {"line": [1, 2], "circle": [3], "arc": [1, 2, 3], "point": [1]}[g["type"]]
            for p in poss:
                base = np.array(_pt(sk, off, x, gi, p))
                mv = 0.0
                for k in range(null.shape[1]):
                    xp = x + 1e-6 * null[:, k]
                    mv = max(mv, float(np.hypot(*(np.array(_pt(sk, off, xp, gi, p)) - base))) / 1e-6)
                if mv > 1e-4:
                    movable.append((gi, p))
            if g["type"] in ("circle", "arc"):
                o = off[gi]
                if np.max(np.abs(null[o + 2, :])) > 1e-4:
                    movable.append((gi, "radius"))
    return dict(dof=n - rank, vars=n, rank=rank, maxres=m, movable=movable, x=x)


def redundant(sk, idx=None):
    """for a consistent sketch: constraints whose removal leaves the Jacobian rank unchanged (each is redundant
    with the others); empty when the system is independent."""
    idx = active(sk) if idx is None else idx
    x, m, _ = solve(sk, idx)
    rank, n, _, J = rank_info(sk, idx, x)
    neq = J.shape[0]
    if rank == neq:
        return []
    out = []
    for c in idx:
        rest = [i for i in idx if i != c]
        r2, _, _, J2 = rank_info(sk, rest, x)
        if r2 == rank:
            out.append(c)
    return out


# ------------------------------------------------------------------------------------------------------------
# FCStd writer
def _f(v):
    v = float(v)
    if v == 0:
        v = 0.0
    if v == int(v) and abs(v) < 1e15:
        return "%d" % int(v)
    return repr(v)


PROG = {"0.21": "0.21.2R33771 +2 (Git)", "1.0": "1.0.0R39109 (Git)"}


def _geo_xml(g, idx, ver):
    t = g["type"]
    v = g["v"]
    flags = "0" * 31 + ("1" if g["construction"] else "0")
    ext = ('                        <GeoExtensions count="1">\n'
           '                            <GeoExtension type="Sketcher::SketchGeometryExtension" id="%d" '
           'internalGeometryType="0" geometryModeFlags="%s" geometryLayer="0"/>\n'
           '                        </GeoExtensions>\n') % (idx + 1, flags)
    if t == "line":
        typ, body = "Part::GeomLineSegment", '<LineSegment StartX="%s" StartY="%s" StartZ="0" EndX="%s" EndY="%s" EndZ="0"/>' % tuple(_f(a) for a in v)
    elif t == "circle":
        typ, body = "Part::GeomCircle", '<Circle CenterX="%s" CenterY="%s" CenterZ="0" NormalX="0" NormalY="0" NormalZ="1" AngleXU="0" Radius="%s"/>' % tuple(_f(a) for a in v)
    elif t == "arc":
        typ, body = "Part::GeomArcOfCircle", ('<ArcOfCircle CenterX="%s" CenterY="%s" CenterZ="0" NormalX="0" NormalY="0" NormalZ="1" AngleXU="0" Radius="%s" StartAngle="%s" EndAngle="%s"/>' % tuple(_f(a) for a in v))
    else:
        typ, body = "Part::GeomPoint", '<GeomPoint X="%s" Y="%s" Z="0"/>' % tuple(_f(a) for a in v)
    out = '                    <Geometry type="%s" id="%d" migrated="1">\n' % (typ, idx + 1)
    out += ext
    out += "                        " + body + "\n"
    out += '                        <Construction value="%d"/>\n' % (1 if g["construction"] else 0)
    out += "                    </Geometry>\n"
    return out


def _con_xml(c, ver):
    extra = ' IsVisible="1"' if ver == "1.0" else ""
    return ('                    <Constrain Name="%s" Type="%d" Value="%s" First="%d" FirstPos="%d" Second="%d" '
            'SecondPos="%d" Third="%d" ThirdPos="%d" LabelDistance="10" LabelPosition="0" IsDriving="%d" '
            'IsInVirtualSpace="0"%s IsActive="%d" />\n') % (
        c["name"], c["type"], _f(c["value"]), c["first"], c["firstpos"], c["second"], c["secondpos"], c["third"],
        c["thirdpos"], 1 if c["driving"] else 0, extra, 1 if c["active"] else 0)


def document_xml(sk, filename, created="2025-03-11T09:14:27Z", modified="2025-03-11T10:02:51Z", body_name="Sketch",
                 uid="6f1c2a90-4b7e-4c55-9d3a-1a2b3c4d5e6f"):
    ver = sk.version
    geo = "".join(_geo_xml(g, i, ver) for i, g in enumerate(sk.geo))
    con = "".join(_con_xml(c, ver) for c in sk.cons)
    axes = ('                    <Geometry type="Part::GeomLineSegment" id="-1" migrated="1">\n'
            '                        <LineSegment StartX="0" StartY="0" StartZ="0" EndX="1" EndY="0" EndZ="0"/>\n'
            '                        <Construction value="0"/>\n'
            '                    </Geometry>\n'
            '                    <Geometry type="Part::GeomLineSegment" id="-2" migrated="1">\n'
            '                        <LineSegment StartX="0" StartY="0" StartZ="0" EndX="0" EndY="1" EndZ="0"/>\n'
            '                        <Construction value="0"/>\n'
            '                    </Geometry>\n')
    return ("<?xml version='1.0' encoding='utf-8'?>\n"
            "<!--\n FreeCAD Document, see https://www.freecad.org for more information...\n-->\n"
            '<Document SchemaVersion="4" ProgramVersion="%s" FileVersion="1"%s>\n'
            '    <Properties Count="4" TransientCount="0">\n'
            '        <Property name="CreationDate" type="App::PropertyString" status="1">\n'
            '            <String value="%s"/>\n        </Property>\n'
            '        <Property name="FileName" type="App::PropertyString" status="1">\n'
            '            <String value="%s"/>\n        </Property>\n'
            '        <Property name="Label" type="App::PropertyString" status="1">\n'
            '            <String value="%s"/>\n        </Property>\n'
            '        <Property name="LastModifiedDate" type="App::PropertyString" status="1">\n'
            '            <String value="%s"/>\n        </Property>\n'
            '        <Property name="Uid" type="App::PropertyUUID" status="1">\n'
            '            <Uuid value="%s"/>\n        </Property>\n'
            '    </Properties>\n'
            '    <Objects Count="1" Dependencies="1">\n'
            '        <ObjectDeps Name="%s" Count="0"/>\n'
            '        <Object type="Sketcher::SketchObject" name="%s" id="1" />\n'
            '    </Objects>\n'
            '    <ObjectData Count="1">\n'
            '        <Object name="%s">\n'
            '            <Properties Count="6" TransientCount="0">\n'
            '                <Property name="Constraints" type="Sketcher::PropertyConstraintList" status="8388608">\n'
            '                    <ConstraintList count="%d">\n%s'
            '                    </ConstraintList>\n'
            '                </Property>\n'
            '                <Property name="ExternalGeo" type="Part::PropertyGeometryList" status="8388608">\n'
            '                    <GeometryList count="2">\n%s'
            '                    </GeometryList>\n'
            '                </Property>\n'
            '                <Property name="Geometry" type="Part::PropertyGeometryList" status="8388608">\n'
            '                    <GeometryList count="%d">\n%s'
            '                    </GeometryList>\n'
            '                </Property>\n'
            '                <Property name="Label" type="App::PropertyString" status="134217728">\n'
            '                    <String value="%s"/>\n'
            '                </Property>\n'
            '                <Property name="MapMode" type="App::PropertyEnumeration" status="1">\n'
            '                    <Integer value="0"/>\n'
            '                </Property>\n'
            '                <Property name="Placement" type="App::PropertyPlacement" status="1">\n'
            '                    <PropertyPlacement Px="0" Py="0" Pz="0" Q0="0" Q1="0" Q2="0" Q3="1" A="0" Ox="0" Oy="0" Oz="1"/>\n'
            '                </Property>\n'
            '            </Properties>\n'
            '        </Object>\n'
            '    </ObjectData>\n'
            '</Document>\n') % (PROG[ver], ' StringHasher="1"' if ver == "1.0" else "", created, filename, sk.label, modified, uid, body_name, body_name, body_name,
                                len(sk.cons), con, axes, len(sk.geo), geo, body_name)


GUI_XML = ("<?xml version='1.0' encoding='utf-8'?>\n"
           '<Document SchemaVersion="1" HasExpansion="1">\n'
           '    <ViewProviderData Count="1">\n'
           '        <ViewProvider name="Sketch" expanded="0">\n'
           '            <Properties Count="1" TransientCount="0">\n'
           '                <Property name="Visibility" type="App::PropertyBool" status="9">\n'
           '                    <Bool value="true"/>\n'
           '                </Property>\n'
           '            </Properties>\n'
           '        </ViewProvider>\n'
           '    </ViewProviderData>\n'
           '    <Camera settings=""/>\n'
           '</Document>\n')


def write_fcstd(sk, path, **kw):
    """zip like FreeCAD saves it: Document.xml first (deflated), GuiDocument.xml; fixed timestamps for sha256."""
    name = path.rsplit("/", 1)[-1]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for fn, text in (("Document.xml", document_xml(sk, "C:/Users/klient/Documents/" + name, **kw)),
                         ("GuiDocument.xml", GUI_XML)):
            zi = zipfile.ZipInfo(fn, date_time=(2025, 3, 11, 10, 2, 50))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, text.encode("utf-8"))
    with open(path, "wb") as fh:
        fh.write(buf.getvalue())


def read_fcstd(path):
    """reader for self-tests: returns a Sketch rebuilt from Document.xml."""
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("Document.xml"))
    sk = Sketch("?", "1.0")
    obj = root.find("ObjectData/Object")
    for p in obj.find("Properties"):
        if p.get("name") == "Geometry":
            for g in p.find("GeometryList"):
                cons = g.find("Construction").get("value") == "1"
                e = g.find("LineSegment")
                if e is not None:
                    sk.line(*[float(e.get(k)) for k in ("StartX", "StartY", "EndX", "EndY")], construction=cons)
                    continue
                e = g.find("ArcOfCircle")
                if e is not None:
                    sk.arc(*[float(e.get(k)) for k in ("CenterX", "CenterY", "Radius", "StartAngle", "EndAngle")], construction=cons)
                    continue
                e = g.find("Circle")
                if e is not None:
                    sk.circle(*[float(e.get(k)) for k in ("CenterX", "CenterY", "Radius")], construction=cons)
                    continue
                e = g.find("GeomPoint")
                sk.point(float(e.get("X")), float(e.get("Y")))
        if p.get("name") == "Constraints":
            for c in p.find("ConstraintList"):
                sk.cons.append(dict(type=int(c.get("Type")), first=int(c.get("First")), firstpos=int(c.get("FirstPos")),
                                    second=int(c.get("Second")), secondpos=int(c.get("SecondPos")),
                                    third=int(c.get("Third")), thirdpos=int(c.get("ThirdPos")),
                                    value=float(c.get("Value")), name=c.get("Name"),
                                    driving=c.get("IsDriving") == "1", active=c.get("IsActive", "1") == "1"))
    return sk
