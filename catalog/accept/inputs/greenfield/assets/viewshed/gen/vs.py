"""viewshed reference model: procedural terrain, DEM tiles, the documented line-of-sight rule, and every output.

Everything follows samples/docs/visibility.txt literally (same formula order, IEEE float64), so the outputs are the
truth for the checks. numpy is used for speed; only + - * / floor sqrt are applied to floats, so results do not
depend on array shapes or SIMD paths.
"""
import os

import numpy as np

CELL = 10.0
RANGE = 15000.0
K_REFR = 0.13
R_EARTH = 6371000.0
C_CURV = (1.0 - K_REFR) / (2.0 * R_EARTH)
SEA = -32768
VOID = -32767

M64 = np.uint64(0xFFFFFFFFFFFFFFFF)


# ------------------------------------------------------------------ terrain

def _hash(ix, iy, s):
    with np.errstate(over="ignore"):
        h = (ix.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)) ^ (iy.astype(np.uint64) * np.uint64(0xC2B2AE3D27D4EB4F)) \
            ^ np.uint64((s * 0x165667B19E3779F9) & 0xFFFFFFFFFFFFFFFF)
        h ^= h >> np.uint64(31)
        h *= np.uint64(0xBF58476D1CE4E5B9)
        h ^= h >> np.uint64(27)
        h *= np.uint64(0x94D049BB133111EB)
        h ^= h >> np.uint64(31)
    return (h >> np.uint64(11)).astype(np.float64) * (1.0 / 9007199254740992.0)


def _axis(c, scale):
    g = c / scale
    i0 = np.floor(g)
    f = g - i0
    u = f * f * (3.0 - 2.0 * f)
    return i0.astype(np.int64), u


def _vn(rows, cols, scale, s, grid):
    """value noise; grid=True: rows/cols are 1-D axes and the result is the outer grid; else pointwise arrays"""
    iy, v = _axis(rows.astype(np.float64), scale)
    ix, u = _axis(cols.astype(np.float64), scale)
    if grid:
        iy, v = iy[:, None], v[:, None]
        ix, u = ix[None, :], u[None, :]
    l00 = _hash(ix, iy, s)
    l10 = _hash(ix + 1, iy, s)
    l01 = _hash(ix, iy + 1, s)
    l11 = _hash(ix + 1, iy + 1, s)
    a = l00 + (l10 - l00) * u
    b = l01 + (l11 - l01) * u
    return a + (b - a) * v


OCT = ((1800.0, 0.50), (700.0, 0.25), (220.0, 0.13), (60.0, 0.08), (15.0, 0.04))


def terrain_dm(rows, cols, seed, coast=None, grid=False):
    """elevation in decimetres (int16 values as int64) at global (row, col); coast = (base_col, swing) or None"""
    n = None
    for k, (sc, amp) in enumerate(OCT):
        t = amp * _vn(rows, cols, sc, seed * 16 + k, grid)
        n = t if n is None else n + t
    m = np.maximum(n - 0.34, 0.0)
    h = 4.0 + 30.0 * n + 2600.0 * m * m
    if coast is not None:
        base, swing = coast
        r = rows.astype(np.float64)
        cc = base + swing * (_vn(r, np.zeros_like(r), 3000.0, seed * 16 + 9, False) - 0.5)
        if grid:
            cc = cc[:, None]
            cf = cols.astype(np.float64)[None, :]
        else:
            cf = cols.astype(np.float64)
        dist = cc - cf
        ramp = np.clip(dist / 900.0, 0.0, 1.0)
        h = h * ramp + 1.5
        dm = np.floor(h * 10.0 + 0.5).astype(np.int64)
        dm = np.where(dist < 0.0, SEA, dm)
    else:
        dm = np.floor(h * 10.0 + 0.5).astype(np.int64)
    if grid:
        dm = np.broadcast_to(dm, (len(rows), len(cols)))
    return dm


# ------------------------------------------------------------------ DEMs

class Dem:
    """ncols x nrows grid, row 0 north; arr int16 (or None for a procedural DEM)"""

    def __init__(self, ncols, nrows, xll, yll, tile, arr=None, seed=None, coast=None, row0=0, col0=0):
        self.ncols, self.nrows, self.xll, self.yll, self.tile = ncols, nrows, float(xll), float(yll), tile
        self.ytop = self.yll + nrows * CELL
        self.arr, self.seed, self.coast, self.row0, self.col0 = arr, seed, coast, row0, col0

    @classmethod
    def generate(cls, ncols, nrows, xll, yll, tile, seed, coast=None, row0=0, col0=0):
        arr = np.empty((nrows, ncols), np.int16)
        for r in range(0, nrows, 250):
            for c in range(0, ncols, 1000):
                rr = np.arange(row0 + r, row0 + min(r + 250, nrows))
                cc = np.arange(col0 + c, col0 + min(c + 1000, ncols))
                arr[r:r + len(rr), c:c + len(cc)] = terrain_dm(rr, cc, seed, coast, grid=True)
        return cls(ncols, nrows, xll, yll, tile, arr, seed, coast, row0, col0)

    def raw(self, rows, cols):
        if self.arr is not None:
            return self.arr[rows, cols].astype(np.int64)
        return terrain_dm(rows + self.row0, cols + self.col0, self.seed, self.coast)

    def cell(self, x, y):
        c = np.floor((x - self.xll) / CELL).astype(np.int64)
        r = np.floor((self.ytop - y) / CELL).astype(np.int64)
        return r, c

    def index_text(self):
        return (f"ncols {self.ncols}\nnrows {self.nrows}\nxllcorner {self.xll:.1f}\nyllcorner {self.yll:.1f}\n"
                f"cellsize 10\ntile_size {self.tile}\n")

    def write(self, d, skip=()):
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.txt"), "w", newline="\n") as fh:
            fh.write(self.index_text())
        for tr in range(self.nrows // self.tile):
            for tc in range(self.ncols // self.tile):
                if (tr, tc) in skip:
                    continue
                a = self.arr[tr * self.tile:(tr + 1) * self.tile, tc * self.tile:(tc + 1) * self.tile]
                with open(os.path.join(d, f"r{tr:03d}_c{tc:03d}.bil"), "wb") as fh:
                    fh.write(a.astype("<i2").tobytes())


def heights(dem, rows, cols):
    v = dem.raw(rows, cols)
    h = np.where(v == SEA, 0, v).astype(np.float64) / 10.0
    return h, v == VOID, v == SEA


# ------------------------------------------------------------------ line of sight

def los(dem, ox, oy, oeye, tx, ty, th, stats=False, budget=400_000):
    """arrays of pairs -> dict(inrange, status 0 visible / 1 blocked / 2 unknown, margin, naive, early, est)"""
    ox, oy, oeye, tx, ty, th = (np.asarray(a, dtype=np.float64) for a in (ox, oy, oeye, tx, ty, th))
    P = len(ox)
    dx = tx - ox
    dy = ty - oy
    D = np.sqrt(dx * dx + dy * dy)
    inr = ~(D > RANGE)
    n = np.floor(D / CELL).astype(np.int64)
    ro, co = dem.cell(ox, oy)
    rt, ct = dem.cell(tx, ty)
    ho, vo, _ = heights(dem, ro, co)
    ht, vt, _ = heights(dem, rt, ct)
    zo = ho + oeye
    zt = (ht + th) - D * D * C_CURV
    status = np.zeros(P, np.int64)
    margin = np.full(P, -np.inf)
    fmin = np.full(P, np.inf)
    naive = np.zeros(P, np.int64)
    early = np.zeros(P, np.int64)
    est = np.zeros(P, np.int64)
    idx = np.nonzero(inr)[0]
    # group by sample count to keep the 2-D blocks dense
    idx = idx[np.argsort(-n[idx], kind="stable")]   # longest first: the first of each block bounds its width
    start = 0
    while start < len(idx):
        mx = max(int(n[idx[min(len(idx) - 1, start)]]), 2)
        cnt = max(1, budget // mx)
        sel = idx[start:start + cnt]
        start += cnt
        mx = max(int(n[sel].max()), 2)
        k = np.arange(1, mx, dtype=np.int64)[None, :]
        nn = n[sel][:, None]
        valid = k < nn
        f = k.astype(np.float64) / np.maximum(nn, 1).astype(np.float64)
        x = ox[sel][:, None] + dx[sel][:, None] * f
        y = oy[sel][:, None] + dy[sel][:, None] * f
        d = D[sel][:, None] * f
        r, c = dem.cell(x, y)
        r = np.where(valid, r, 0)
        c = np.where(valid, c, 0)
        # boundary guard: sample coordinates must not sit (almost) on a cell edge
        gx = (x - dem.xll) / CELL
        gy = (dem.ytop - y) / CELL
        e = np.minimum(np.abs(gx - np.round(gx)), np.abs(gy - np.round(gy)))
        fmin[sel] = np.where(valid & (e > 0.0), e, np.inf).min(axis=1)   # exact edges are exact in any order
        h, vd, _ = heights(dem, r, c)
        h = h - d * d * C_CURV
        z = zo[sel][:, None] + (zt[sel] - zo[sel])[:, None] * f
        diff = h - z
        good = valid & ~vd
        blk = good & (diff > 0.0)
        anyblk = blk.any(axis=1)
        anyvoid = (valid & vd).any(axis=1) | vo[sel] | vt[sel]
        status[sel] = np.where(anyblk, 1, np.where(anyvoid, 2, 0))
        margin[sel] = np.where(good, diff, -np.inf).max(axis=1)
        naive[sel] = np.maximum(nn[:, 0] - 1, 0)
        first = np.where(anyblk, blk.argmax(axis=1) + 1, nn[:, 0] - 1)
        early[sel] = np.maximum(first, 0)
        if stats:
            est[sel] = _chunk_estimate(dem, sel, k, nn, valid, r, c, d, z, blk, anyblk, first)
    return {"inrange": inr, "status": status, "margin": margin, "naive": naive, "early": early, "est": est,
            "edge": fmin, "D": D}


BLOCK = 16
CHUNK = 16


def block_max(dem):
    if getattr(dem, "_bm", None) is None:
        a = dem.arr.astype(np.int64)
        a = np.where(a == SEA, 0, a)
        nb_r, nb_c = dem.nrows // BLOCK, dem.ncols // BLOCK
        dem._bm = a[:nb_r * BLOCK, :nb_c * BLOCK].reshape(nb_r, BLOCK, nb_c, BLOCK).max(axis=(1, 3)).astype(np.float64) / 10.0
    return dem._bm


def _chunk_estimate(dem, sel, k, nn, valid, r, c, d, z, blk, anyblk, first):
    """terrain tests of a simple two-level walk: per chunk of 16 samples one test against the block maxima of the
    bounding box of its first and last sample; fine samples only in chunks that cannot be skipped; stop at the
    first blocking sample."""
    bm = block_max(dem)
    P, M = k.shape[0] if k.shape[0] > 1 else len(sel), k.shape[1]
    P = len(sel)
    nch = (M + CHUNK - 1) // CHUNK
    pad = nch * CHUNK - M

    def padc(a, fill):
        return np.concatenate([a, np.full((P, pad), fill, a.dtype)], axis=1) if pad else a
    rr, cc, dd, zz, vv = padc(r, 0), padc(c, 0), padc(d, 0.0), padc(z, np.inf), padc(valid, False)
    rr = rr.reshape(P, nch, CHUNK)
    cc = cc.reshape(P, nch, CHUNK)
    dd = dd.reshape(P, nch, CHUNK)
    zz = zz.reshape(P, nch, CHUNK)
    vv = vv.reshape(P, nch, CHUNK)
    last = np.maximum(vv.sum(axis=2) - 1, 0)
    has = vv.any(axis=2)
    ia = np.zeros((P, nch), np.int64)
    ra, ca = rr[:, :, 0] // BLOCK, cc[:, :, 0] // BLOCK
    rb = np.take_along_axis(rr, last[:, :, None], 2)[:, :, 0] // BLOCK
    cb = np.take_along_axis(cc, last[:, :, None], 2)[:, :, 0] // BLOCK
    rb, cb = np.minimum(rb, bm.shape[0] - 1), np.minimum(cb, bm.shape[1] - 1)
    ra, ca = np.minimum(ra, bm.shape[0] - 1), np.minimum(ca, bm.shape[1] - 1)
    up = np.maximum(np.maximum(bm[ra, ca], bm[ra, cb]), np.maximum(bm[rb, ca], bm[rb, cb]))
    da = dd[:, :, 0]
    up = up - da * da * C_CURV
    za = zz[:, :, 0]
    zb = np.take_along_axis(zz, last[:, :, None], 2)[:, :, 0]
    skip = up <= np.minimum(za, zb)
    del ia
    # chunk of the first blocking sample (or the last chunk)
    stopc = (np.maximum(first, 1) - 1) // CHUNK
    ci = np.arange(nch)[None, :]
    upto = has & (ci <= stopc[:, None])
    chunk_tests = upto.sum(axis=1)
    kk = np.arange(1, nch * CHUNK + 1)[None, :]
    fine = (vv.reshape(P, -1)) & np.repeat(~skip, CHUNK, axis=1) & (kk <= first[:, None])
    return chunk_tests + fine.sum(axis=1)


# ------------------------------------------------------------------ outputs

def pairs_status(dem, recs, turbs, types, target="tip", stats=False):
    """matrix status[receptor][turbine] (-1 out of range) + per-pair stats"""
    R, T = len(recs), len(turbs)
    ox = np.repeat([r["x"] for r in recs], T)
    oy = np.repeat([r["y"] for r in recs], T)
    oe = np.repeat([r["eye"] for r in recs], T)
    tx = np.tile([t["x"] for t in turbs], R)
    ty = np.tile([t["y"] for t in turbs], R)
    th = np.tile([height(types[t["model"]], target) for t in turbs], R)
    res = los(dem, ox, oy, oe, tx, ty, th, stats=stats)
    st = np.where(res["inrange"], res["status"], -1).reshape(R, T)
    return st, res


def height(tp, target):
    hub, rotor = tp
    return hub if target == "hub" else hub + rotor / 2.0


def visibility_csv(recs, turbs, st):
    out = ["receptor,visible,turbines"]
    order = sorted(range(len(recs)), key=lambda i: recs[i]["id"])
    tids = [t["id"] for t in turbs]
    for i in order:
        vis = sorted(tids[j] for j in range(len(turbs)) if st[i, j] == 0)
        out.append(f"{recs[i]['id']},{len(vis)},{';'.join(vis)}")
    return "\n".join(out) + "\n"


def unknown_lines(recs, turbs, st):
    out = []
    for i in sorted(range(len(recs)), key=lambda i: recs[i]["id"]):
        for j in sorted(range(len(turbs)), key=lambda j: turbs[j]["id"]):
            if st[i, j] == 2:
                out.append(f"unknown {recs[i]['id']} {turbs[j]['id']}")
    return out


def visible_sets(recs, turbs, st):
    return {recs[i]["id"]: {turbs[j]["id"] for j in range(len(turbs)) if st[i, j] == 0} for i in range(len(recs))}


def diff_csv(recs, sa, sb):
    out = ["receptor,before,after,gained,lost"]
    for rid in sorted(sa):
        a, b = sa[rid], sb[rid]
        if a != b:
            out.append(f"{rid},{len(a)},{len(b)},{';'.join(sorted(b - a))},{';'.join(sorted(a - b))}")
    return "\n".join(out) + "\n"


def score_csv(recs, sets, weights):
    out = ["receptor,score"]
    tot = 0
    for r in sorted(recs, key=lambda r: r["id"]):
        s = len(sets[r["id"]]) * weights[r["kind"]]
        tot += s
        out.append(f"{r['id']},{s}")
    out.append(f"total,{tot}")
    return "\n".join(out) + "\n"


def turbines_csv(recs, turbs, st):
    out = ["turbine,receptors,heritage"]
    for j in sorted(range(len(turbs)), key=lambda j: turbs[j]["id"]):
        seen = [i for i in range(len(recs)) if st[i, j] == 0]
        her = sum(1 for i in seen if recs[i]["kind"] == "heritage")
        out.append(f"{turbs[j]['id']},{len(seen)},{her}")
    return "\n".join(out) + "\n"


def zvi_points(dem, spacing):
    nc = int(dem.ncols * CELL // spacing)
    nr = int(dem.nrows * CELL // spacing)
    xs = dem.xll + spacing / 2.0 + spacing * np.arange(nc)
    ys = dem.ytop - spacing / 2.0 - spacing * np.arange(nr)
    X, Y = np.meshgrid(xs, ys)
    return nr, nc, X.ravel(), Y.ravel()


def zvi(dem, turbs, types, spacing, eye=1.6, target="tip"):
    """counts grid (nr, nc), -1 on sea/void points; plus status matrix points x turbines"""
    nr, nc, X, Y = zvi_points(dem, spacing)
    r, c = dem.cell(X, Y)
    _, vd, sea = heights(dem, r, c)
    nod = vd | sea
    cnt = np.zeros(len(X), np.int64)
    sts = []
    for t in turbs:
        res = los(dem, X, Y, np.full(len(X), eye), np.full(len(X), t["x"]), np.full(len(X), t["y"]),
                  np.full(len(X), height(types[t["model"]], target)))
        st = np.where(res["inrange"], res["status"], -1)
        guard(res, f"zvi {t['id']}")
        sts.append(st)
        cnt += (st == 0)
    cnt = np.where(nod, -1, cnt)
    return cnt.reshape(nr, nc), np.array(sts).T


def asc(dem, grid, spacing):
    nr, nc = grid.shape
    head = (f"ncols {nc}\nnrows {nr}\nxllcorner {dem.xll:.1f}\nyllcorner {dem.yll:.1f}\ncellsize {spacing:g}\n"
            f"NODATA_value -1\n")
    return head + "\n".join(" ".join(str(int(v)) for v in row) for row in grid) + "\n"


def guard(res, what, eps=1e-6, edge=1e-7):
    m = res["margin"][res["inrange"]]
    bad = np.abs(m) < eps
    if bad.any():
        raise SystemExit(f"{what}: {int(bad.sum())} near-tie pairs (|max clearance| < {eps})")
    e = res["edge"][res["inrange"]]
    if (e < edge).any():
        raise SystemExit(f"{what}: {int((e < edge).sum())} pairs sample within {edge} cells of a cell edge")
