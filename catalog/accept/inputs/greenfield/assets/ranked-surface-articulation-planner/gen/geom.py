"""Shared geometry for the flatpanel asset generator (stdlib only).

Surfaces are built the way the loft's Rhino models are: a spray hood is an oblique cone (linear radius and centre
height between the aft and fore cross-sections), meshed along its rulings so every quad is planar and the cone panels
are exactly developable; the back panel is planar. Doubly curved panels (dome crown, bimini, cockpit cover) are
paraboloid patches. Every mesh is a list of panels: {name, verts: [(x,y,z)], faces: [[i,j,k(,l)]]} in mm.
"""
import math, random

FMT = "%.4f"


def rnd(p):
    return tuple(float(FMT % c) for c in p)


# ---------------------------------------------------------------- spray hood (oblique cone)
class Hood:
    def __init__(self, L=1250.0, h0=980.0, h1=520.0, r0=900.0, r1=760.0):
        self.L, self.h0, self.h1, self.r0, self.r1 = L, h0, h1, r0, r1

    def r(self, x):
        return self.r0 + (self.r1 - self.r0) * x / self.L

    def zc(self, x):
        h = self.h0 + (self.h1 - self.h0) * x / self.L
        return h - self.r(x)

    def P(self, x, th):
        t = math.radians(th)
        return (x, self.r(x) * math.sin(t), self.zc(x) + self.r(x) * math.cos(t))

    def theta_max(self, x):
        return math.degrees(math.acos(-self.zc(x) / self.r(x)))

    def x_end(self, th):
        """x where ruling th meets the coaming plane z=0 (capped at L)."""
        c = math.cos(math.radians(th))
        # zc(x) + r(x) c = 0, both linear in x
        a0 = self.zc(0) + self.r(0) * c
        a1 = self.zc(self.L) + self.r(self.L) * c
        if a1 >= 0:
            return self.L
        return a0 / (a0 - a1) * self.L


def hood_panels(hood, top_half=35.0, nx=14, step=5.0, dome=0.0, split_top=False):
    """Return panels for the hood: SIDE_P, TOP, SIDE_S (cone strips) and BACK (planar)."""
    tm0, tm1 = hood.theta_max(0), hood.theta_max(hood.L)

    def rulings(a, b):
        out = [a]
        k = math.floor(a / step) + 1
        while k * step < b - 1e-9:
            v = k * step
            if abs(v - a) > 1.0 and abs(v - b) > 1.0:
                out.append(v)
            k += 1
        for extra in (tm1, -tm1):
            if a < extra < b and all(abs(extra - o) > 1.0 for o in out):
                out.append(extra)
        out.append(b)
        return sorted(out)

    cache = {}

    def pt(th, s):
        key = (round(th, 6), round(s, 6))
        if key not in cache:
            xe = hood.x_end(abs(th))
            cache[key] = rnd(hood.P(xe * s, th))
        return cache[key]

    def strip_panel(name, ths, bump=0.0):
        verts, idx, faces = [], {}, []
        def vid(p):
            if p not in idx:
                idx[p] = len(verts); verts.append(p)
            return idx[p]
        grid = [[pt(th, j / nx) for j in range(nx + 1)] for th in ths]
        if bump:
            # crown: lift interior vertices of the TOP panel (boundary untouched so the seams still match)
            nth = len(ths)
            for a in range(1, nth - 1):
                for j in range(1, nx):
                    u = (ths[a] - ths[0]) / (ths[-1] - ths[0]); v = j / nx
                    x, y, z = grid[a][j]
                    grid[a][j] = rnd((x, y, z + bump * math.sin(math.pi * u) * math.sin(math.pi * v)))
        for a in range(len(ths) - 1):
            for j in range(nx):
                q = [grid[a][j], grid[a][j + 1], grid[a + 1][j + 1], grid[a + 1][j]]
                ids = [vid(p) for p in q]
                if bump and len(set(ids)) == 4:
                    # doubly curved: written as triangles, diagonals mirrored about the centre ruling
                    if a < (len(ths) - 1) / 2:
                        faces += [[ids[0], ids[1], ids[2]], [ids[0], ids[2], ids[3]]]
                    else:
                        faces += [[ids[1], ids[2], ids[3]], [ids[1], ids[3], ids[0]]]
                elif len(set(ids)) == 4:
                    faces.append(ids)
                else:
                    faces.append([i for k, i in enumerate(ids) if i not in ids[:k]])
        return {"name": name, "verts": verts, "faces": faces}

    top = rulings(-top_half, top_half)
    side_s = rulings(top_half, tm0)
    side_p = [-t for t in reversed(side_s)]
    panels = []
    panels.append(strip_panel("SIDE_P", side_p))
    if split_top:
        mid = [t for t in top if t <= 0.0 + 1e-9]
        if mid[-1] != 0.0:
            mid.append(0.0)
        panels.append(strip_panel("TOP_P", mid, bump=dome))
        panels.append(strip_panel("TOP_S", [0.0] + [t for t in top if t > 0.0], bump=dome))
    else:
        panels.append(strip_panel("TOP", top, bump=dome))
    panels.append(strip_panel("SIDE_S", side_s))
    # BACK: planar, x = 0, bounded by the aft arc and the coaming line; fan from the coaming midpoint
    arc = [pt(th, 0.0) for th in side_p + top[1:-1] + side_s]
    arc = [p for k, p in enumerate(arc) if p not in arc[:k]]
    verts = [rnd((0.0, 0.0, 0.0))] + arc
    faces = [[0, i + 1, i] for i in range(1, len(arc))]
    panels.append({"name": "BACK", "verts": verts, "faces": faces})
    return panels


# ---------------------------------------------------------------- paraboloid covers (doubly curved)
def paraboloid_panels(names_and_cuts, xlen, ywid, H, ax, ay, nx_per_m=12, ny=16, x0=0.0):
    """z = H - ax*(x-xc)^2 - ay*y^2 over [x0, x0+xlen] x [-ywid/2, ywid/2], split at x cuts into named panels."""
    xc = x0 + xlen / 2
    def P(x, y):
        return rnd((x, y, H - ax * (x - xc) ** 2 - ay * y * y))
    panels = []
    for name, (xa, xb) in names_and_cuts:
        nx = max(4, round((xb - xa) / 1000 * nx_per_m))
        verts, idx, faces = [], {}, []
        def vid(p):
            if p not in idx:
                idx[p] = len(verts); verts.append(p)
            return idx[p]
        g = [[P(xa + (xb - xa) * i / nx, -ywid / 2 + ywid * j / ny) for j in range(ny + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(ny):
                a, b, c, d = vid(g[i][j]), vid(g[i][j + 1]), vid(g[i + 1][j + 1]), vid(g[i + 1][j])
                faces.append([a, b, c]); faces.append([a, c, d])
        panels.append({"name": name, "verts": verts, "faces": faces})
    return panels


def cap_panels(R=260.0, cap_deg=55.0, n_seg=4, nr=8, na=6):
    """Spherical winch cover: cap split into n_seg gores (doubly curved)."""
    panels = []
    for s in range(n_seg):
        verts, idx, faces = [], {}, []
        def vid(p):
            if p not in idx:
                idx[p] = len(verts); verts.append(p)
            return idx[p]
        def P(i, j):
            if i == 0:
                return rnd((0.0, 0.0, R))
            ph = math.radians(cap_deg) * i / nr
            th = 2 * math.pi * (s + j / na) / n_seg
            return rnd((R * math.sin(ph) * math.cos(th), R * math.sin(ph) * math.sin(th), R * math.cos(ph)))
        for i in range(nr):
            for j in range(na):
                a, b, c, d = P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)
                if i == 0:
                    faces.append([vid(a), vid(d), vid(c)])
                else:
                    faces.append([vid(a), vid(d), vid(c), vid(b)])
        panels.append({"name": "GORE_%d" % (s + 1), "verts": verts, "faces": faces})
    return panels


# ---------------------------------------------------------------- OBJ writing (Rhino-style)
def normal(vs):
    (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = vs[0], vs[1], vs[2]
    ux, uy, uz = x2 - x1, y2 - y1, z2 - z1
    vx, vy, vz = x3 - x1, y3 - y1, z3 - z1
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    m = math.sqrt(sum(c * c for c in n)) or 1.0
    return tuple(c / m for c in n)


def write_obj(path, panels, *, header="# Rhino", group_kw="o", normals=True, shuffle_seed=None, flip=(),
              extra_lines=(), mtl=True, raw_faces=None):
    """Rhino exports every object with its own vertex block; indices are global and 1-based."""
    rng = random.Random(shuffle_seed) if shuffle_seed is not None else None
    out = [header, ""]
    if mtl:
        out += ["mtllib %s" % path.rsplit("/", 1)[-1].replace(".obj", ".mtl"), ""]
    base = 1
    for p in panels:
        verts = list(p["verts"]); faces = [list(f) for f in p["faces"]]
        if rng:
            perm = list(range(len(verts))); rng.shuffle(perm)
            inv = {old: new for new, old in enumerate(perm)}
            verts = [verts[o] for o in perm]
            faces = [[inv[i] for i in f] for f in faces]
            rng.shuffle(faces)
            faces = [f[k:] + f[:k] for f in faces for k in [rng.randrange(len(f))]]
        if p["name"] in flip:
            faces = [list(reversed(f)) for f in faces]
        out.append("%s %s" % (group_kw, p["name"]))
        for v in verts:
            out.append("v " + " ".join(FMT % c for c in v))
        if normals:
            vn = {}
            for f in faces:
                n = normal([verts[i] for i in f[:3]])
                for i in f:
                    a = vn.setdefault(i, [0.0, 0.0, 0.0])
                    for k in range(3):
                        a[k] += n[k]
            for i in range(len(verts)):
                a = vn.get(i, [0, 0, 1]); m = math.sqrt(sum(c * c for c in a)) or 1
                out.append("vn " + " ".join("%.6f" % (c / m) for c in a))
        if mtl:
            out.append("usemtl canvas")
        for f in faces:
            if normals:
                out.append("f " + " ".join("%d//%d" % (base + i, base + i) for i in f))
            else:
                out.append("f " + " ".join("%d" % (base + i) for i in f))
        base += len(verts)
    out += list(extra_lines)
    data = "\n".join(out) + "\n"
    with open(path, "w", newline="\r\n") as fh:   # Rhino on Windows writes CRLF
        fh.write(data)
    return data


def tri_area(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    return 0.5 * math.sqrt((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + (ux * vy - uy * vx) ** 2)


def dist(a, b):
    return math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(len(a))))
