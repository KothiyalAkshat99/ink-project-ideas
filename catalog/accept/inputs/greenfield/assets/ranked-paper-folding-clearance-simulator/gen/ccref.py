"""Reference folding model for creasecheck: the rules of samples/rules/FOLDING_RULES.md (numpy only).

Flat dieline in mm on z = 0; the board occupies z in [0, t] (t = caliper in mm); the inside face is z = t.
A hinge angle is a dihedral turn in degrees. Positive = valley: the child panel turns up (+z) about the hinge line
lifted to the inside face (z = t). Negative = mountain: it turns down (-z) about the hinge line on the outside face
(z = 0). On a reverse crease (layer CREASE_REV) the sheet's angle is applied with the opposite sign.
Panel transforms chain from the base panel through the hinge tree. Angles in a sequence are targets, not increments.
"""
import math

import numpy as np

CLASH_MM = 0.01


def rot(axis, ang):
    u = axis / np.linalg.norm(axis)
    c, s = math.cos(ang), math.sin(ang)
    x, y, z = u
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


class Model:
    def __init__(self, panels, hinges, base):
        """panels: name -> list of (x, y) CCW; hinges: name -> (a, b, pA, pB, reverse)"""
        self.panels, self.hinges, self.base = panels, hinges, base
        self.parent = {base: None}
        order = [base]
        while len(order) < len(panels):
            grew = False
            for h, (a, b, p, q, rev) in sorted(hinges.items()):
                for x, y in ((p, q), (q, p)):
                    if x in self.parent and y not in self.parent:
                        self.parent[y] = (x, h)
                        order.append(y)
                        grew = True
            if not grew:
                raise ValueError("panels not connected")
        self.order = order

    def transforms(self, angles, t):
        T = {self.base: (np.eye(3), np.zeros(3))}
        for p in self.order[1:]:
            par, h = self.parent[p]
            a, b, _, _, rev = self.hinges[h]
            ang = math.radians(angles.get(h, 0.0)) * (-1 if rev else 1)
            a3, b3 = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
            u = b3 - a3
            c = np.array(list(np.mean(self.panels[p], axis=0)) + [0.0])
            if np.cross(u, c - a3)[2] < 0:
                u = -u
            piv = a3 + np.array([0, 0, t if ang >= 0 else 0.0])
            R = rot(u, ang)
            # local hinge map: x -> R (x - piv) + piv, then the parent's transform
            Rp, tp = T[par]
            T[p] = (Rp @ R, Rp @ (piv - R @ piv) + tp)
        return T

    def point(self, T, panel, xy, z):
        R, tr = T[panel]
        return R @ np.array([xy[0], xy[1], z]) + tr

    def solid(self, T, panel, t):
        poly = self.panels[panel]
        lo = [self.point(T, panel, v, 0.0) for v in poly]
        hi = [self.point(T, panel, v, t) for v in poly]
        return np.array(lo), np.array(hi)


def _axes(lo, hi):
    n = len(lo)
    edges = [lo[(i + 1) % n] - lo[i] for i in range(n)] + [hi[0] - lo[0]]
    cap = np.cross(edges[0], edges[1] if n > 2 else edges[-1])
    faces = [cap] + [np.cross(edges[i], edges[-1]) for i in range(n)]
    return faces, edges


def penetration(A, B):
    """SAT depth between two convex prisms (lo, hi); <= 0 when separated"""
    va, vb = np.vstack(A), np.vstack(B)
    fa, ea = _axes(*A)
    fb, eb = _axes(*B)
    axes = fa + fb + [np.cross(x, y) for x in ea for y in eb]
    depth = math.inf
    for ax in axes:
        nrm = np.linalg.norm(ax)
        if nrm < 1e-9:
            continue
        ax = ax / nrm
        pa, pb = va @ ax, vb @ ax
        ov = min(pa.max(), pb.max()) - max(pa.min(), pb.min())
        if ov < depth:
            depth = ov
            if depth <= 0:
                return depth
    return depth


def clashes(m, angles, t):
    T = m.transforms(angles, t)
    S = {p: m.solid(T, p, t) for p in m.panels}
    adj = {frozenset((v[2], v[3])) for v in m.hinges.values()}
    out = []
    names = sorted(m.panels)
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            if frozenset((p, q)) in adj:
                continue
            d = penetration(S[p], S[q])
            if d > CLASH_MM:
                out.append((p, q, d))
    return out


def run_sequence(m, steps, t, sample_deg=1.0):
    """steps: [(hinge, target)]. Each step turns one hinge from its current angle to the target, checked every
    sample_deg and at the target. Returns per step: (hinge, from, to, pairs, onset) where onset is the first angle (to
    0.01 deg, by bisection) at which the first new pair clashes."""
    ang = {}
    out = []
    for h, target in steps:
        a0 = ang.get(h, 0.0)
        n = max(1, int(math.ceil(abs(target - a0) / sample_deg)))
        before = {(p, q) for p, q, _ in clashes(m, ang, t)}
        pairs, onset = set(), None
        prev = a0
        for k in range(1, n + 1):
            a = a0 + (target - a0) * k / n
            now = {(p, q) for p, q, _ in clashes(m, {**ang, h: a}, t)} - before
            if now and onset is None:
                lo, hi = prev, a
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if {(p, q) for p, q, _ in clashes(m, {**ang, h: mid}, t)} - before:
                        hi = mid
                    else:
                        lo = mid
                onset = hi
            pairs |= now
            prev = a
        ang[h] = target
        out.append((h, a0, target, sorted(pairs), onset))
    return out, ang
