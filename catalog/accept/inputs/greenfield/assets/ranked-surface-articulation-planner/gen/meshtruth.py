"""QA-side mesh measurements and an LSCM reference (numpy) for flatpanel truth. Never shipped to the project."""
import math
import numpy as np
from geom import tri_area, dist


def tris(panel):
    out = []
    for f in panel["faces"]:
        for k in range(1, len(f) - 1):
            out.append((f[0], f[k], f[k + 1]))
    return out


def area3d(panel):
    V = panel["verts"]
    return sum(tri_area(V[a], V[b], V[c]) for a, b, c in tris(panel))


def boundary_edges(panel):
    cnt = {}
    for t in tris(panel):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            key = (min(a, b), max(a, b))
            cnt[key] = cnt.get(key, 0) + 1
    return [e for e, c in cnt.items() if c == 1]


def perimeter(panel):
    V = panel["verts"]
    return sum(dist(V[a], V[b]) for a, b in boundary_edges(panel))


def seams(panels):
    """Pairs of panels sharing boundary edges with identical end coordinates -> 3-D seam length."""
    owner = {}
    for p in panels:
        V = p["verts"]
        for a, b in boundary_edges(p):
            key = frozenset([V[a], V[b]])
            owner.setdefault(key, []).append(p["name"])
    out = {}
    for key, names in owner.items():
        if len(names) == 2:
            a, b = sorted(names)
            pa, pb = list(key)
            out[(a, b)] = out.get((a, b), 0.0) + dist(pa, pb)
    return out


def angle_defect_max(panel):
    """Largest |2*pi - sum of angles| (degrees) over interior vertices."""
    V = panel["verts"]
    bverts = {i for e in boundary_edges(panel) for i in e}
    s = {}
    for a, b, c in tris(panel):
        for p, q, r in ((a, b, c), (b, c, a), (c, a, b)):
            u = np.subtract(V[q], V[p]); v = np.subtract(V[r], V[p])
            cosang = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))
            s[p] = s.get(p, 0.0) + math.acos(max(-1.0, min(1.0, cosang)))
    d = [abs(2 * math.pi - s[i]) for i in s if i not in bverts]
    return math.degrees(max(d)) if d else 0.0


def lscm(panel):
    """Least-squares conformal map, pinned at the two farthest boundary vertices, then scaled so the 2-D area equals
    the 3-D area. LSCM is pin-independent up to similarity, so after the area scaling the shape is unique up to a
    rigid motion: edge lengths and seam lengths are well defined."""
    V = np.array(panel["verts"], dtype=float)
    T = tris(panel)
    n = len(V)
    rows = []
    for a, b, c in T:
        p0, p1, p2 = V[a], V[b], V[c]
        e1 = p1 - p0; e2 = p2 - p0
        x1 = np.linalg.norm(e1); ex = e1 / x1
        nrm = np.cross(e1, e2); ey = np.cross(nrm / np.linalg.norm(nrm), ex)
        q = [complex(0, 0), complex(x1, 0), complex(np.dot(e2, ex), np.dot(e2, ey))]
        dT = math.sqrt(abs((q[1] * q[2].conjugate()).imag))
        W = [(q[2] - q[1]) / dT, (q[0] - q[2]) / dT, (q[1] - q[0]) / dT]
        rows.append(((a, b, c), W))
    bverts = sorted({i for e in boundary_edges(panel) for i in e})
    best = (0, None)
    for i in range(len(bverts)):
        for j in range(i + 1, len(bverts)):
            d = np.linalg.norm(V[bverts[i]] - V[bverts[j]])
            if d > best[0]:
                best = (d, (bverts[i], bverts[j]))
    p1, p2 = best[1]
    pinned = {p1: (0.0, 0.0), p2: (best[0], 0.0)}
    free = [i for i in range(n) if i not in pinned]
    col = {v: k for k, v in enumerate(free)}
    nf = len(free)
    A = np.zeros((2 * len(rows), 2 * nf)); bvec = np.zeros(2 * len(rows))
    for r, (vs, W) in enumerate(rows):
        for v, w in zip(vs, W):
            # (wr + i wi)(u + i v) -> real: wr u - wi v ; imag: wi u + wr v
            if v in pinned:
                u0, v0 = pinned[v]
                bvec[2 * r] -= w.real * u0 - w.imag * v0
                bvec[2 * r + 1] -= w.imag * u0 + w.real * v0
            else:
                k = col[v]
                A[2 * r, 2 * k] += w.real; A[2 * r, 2 * k + 1] -= w.imag
                A[2 * r + 1, 2 * k] += w.imag; A[2 * r + 1, 2 * k + 1] += w.real
    sol, *_ = np.linalg.lstsq(A, bvec, rcond=None)
    UV = np.zeros((n, 2))
    for v, (u0, v0) in pinned.items():
        UV[v] = (u0, v0)
    for v, k in col.items():
        UV[v] = (sol[2 * k], sol[2 * k + 1])
    a2 = sum(0.5 * abs(np.cross(UV[b] - UV[a], UV[c] - UV[a])) for a, b, c in T)
    UV *= math.sqrt(area3d(panel) / a2)
    return UV


def edge_strains(panel, UV):
    V = panel["verts"]; seen = set(); out = []
    for t in tris(panel):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            key = (min(a, b), max(a, b))
            if key in seen:
                continue
            seen.add(key)
            l3 = dist(V[a], V[b]); l2 = float(np.linalg.norm(UV[a] - UV[b]))
            out.append(l2 / l3 - 1.0)
    return out


def seam_len_2d(panel, UV, other):
    """2-D length on `panel` of the seam it shares with panel `other` (edges with the same 3-D ends)."""
    oV = other["verts"]
    okeys = {frozenset([oV[a], oV[b]]) for a, b in boundary_edges(other)}
    V = panel["verts"]
    return sum(float(np.linalg.norm(UV[a] - UV[b])) for a, b in boundary_edges(panel)
               if frozenset([V[a], V[b]]) in okeys)


def seam_chain(panel, other):
    """Ordered vertex chain of the seam shared with `other` (by 3-D coordinates)."""
    oV = other["verts"]
    okeys = {frozenset([oV[a], oV[b]]) for a, b in boundary_edges(other)}
    V = panel["verts"]
    es = [(a, b) for a, b in boundary_edges(panel) if frozenset([V[a], V[b]]) in okeys]
    adj = {}
    for a, b in es:
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    ends = [v for v, l in adj.items() if len(l) == 1]
    if not ends:
        return []
    chain = [ends[0]]
    while True:
        nxt = [w for w in adj[chain[-1]] if w not in chain]
        if not nxt:
            break
        chain.append(nxt[0])
    return chain
