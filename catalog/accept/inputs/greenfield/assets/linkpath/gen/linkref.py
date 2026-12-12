"""QA-side reference implementation for linkpath (stdlib only). Truth for every check comes from here.

Conventions (the persona states them in her asks; see the idea file):
- HGT: 1201x1201 big-endian int16, row 0 = north edge, col 0 = west edge, -32768 = void. Tile name = SW corner.
- Elevation at a point: bilinear interpolation of the four surrounding posts (posts are on the 3" grid, edges shared).
- s1 geometry: spherical earth R = 6371.0 km (haversine distance, initial bearing, great-circle intermediate points).
- s7 geometry: WGS84 ellipsoid (Vincenty inverse/direct); NAD83 treated as WGS84 (difference < 2 m here).
- Profile: N = ceil(D / step) + 1 equally spaced samples including both ends (default step 30 m).
- Earth bulge h = d1*d2 / (2*k*R), R = 6371 km. F1 = sqrt(lambda*d1*d2/D), lambda = c/f.
- Clearance at an interior sample = LOS height (straight line between antenna centrelines) - (ground + bulge + clutter).
  The two end samples are not obstacles. Worst point = minimum clearance/F1.
"""
import array, gzip, math
from pathlib import Path

R_SPH = 6371000.0
C = 299792458.0
WGS_A = 6378137.0
WGS_F = 1 / 298.257223563
VOID = -32768
N_POSTS = 1201


# ---------------------------------------------------------------- tiles
def tile_name(lat, lon):
    la, lo = math.floor(lat), math.floor(lon)
    return f"{'N' if la >= 0 else 'S'}{abs(la):02d}{'E' if lo >= 0 else 'W'}{abs(lo):03d}"


def read_hgt(path):
    data = Path(path).read_bytes()
    if str(path).endswith(".gz"):
        data = gzip.decompress(data)
    a = array.array("h"); a.frombytes(data); a.byteswap()
    assert len(a) == N_POSTS * N_POSTS, path
    return a


class Terrain:
    """Tiles from a folder; void handling: fill='none' (voids stay VOID) or 'idw' (QA fill: inverse-distance of the
    nearest valid post in each of the 4 grid directions, used only to judge plausibility)."""

    def __init__(self, folder=None, tiles=None, fill="idw", max_void_posts=8):
        self.tiles = dict(tiles or {})
        self.folder = Path(folder) if folder else None
        self.fill = fill
        self.max_void_posts = max_void_posts

    def tile(self, name):
        if name not in self.tiles:
            p = self.folder / f"{name}.hgt" if self.folder else None
            if not p or not p.exists():
                raise FileNotFoundError(f"missing tile {name}.hgt")
            self.tiles[name] = read_hgt(p)
        return self.tiles[name]

    def post(self, name, r, c):
        return self.tile(name)[r * N_POSTS + c]

    def post_filled(self, name, r, c):
        v = self.post(name, r, c)
        if v != VOID or self.fill == "none":
            return v, 0
        t = self.tile(name)
        acc = wsum = 0.0
        run = 0
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc, k = r, c, 0
            while 0 <= rr < N_POSTS and 0 <= cc < N_POSTS and t[rr * N_POSTS + cc] == VOID:
                rr += dr; cc += dc; k += 1
            if 0 <= rr < N_POSTS and 0 <= cc < N_POSTS:
                acc += t[rr * N_POSTS + cc] / k; wsum += 1 / k
            run = max(run, k)
        return (acc / wsum if wsum else VOID), 1

    def elev(self, lat, lon):
        """bilinear; returns (elevation, touched_void_posts)"""
        name = tile_name(lat, lon)
        la0, lo0 = math.floor(lat), math.floor(lon)
        y = (la0 + 1 - lat) * (N_POSTS - 1)
        x = (lon - lo0) * (N_POSTS - 1)
        r0, c0 = min(int(y), N_POSTS - 2), min(int(x), N_POSTS - 2)
        fy, fx = y - r0, x - c0
        vs = []; voids = 0
        for dr, dc in ((0, 0), (0, 1), (1, 0), (1, 1)):
            v, isv = self.post_filled(name, r0 + dr, c0 + dc)
            vs.append(v); voids += isv
        z = (vs[0] * (1 - fx) * (1 - fy) + vs[1] * fx * (1 - fy) + vs[2] * (1 - fx) * fy + vs[3] * fx * fy)
        return z, voids


# ---------------------------------------------------------------- geodesy
def hav_dist(lat1, lon1, lat2, lon2, R=R_SPH):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def sph_bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def sph_intermediate(lat1, lon1, lat2, lon2, f):
    p1, l1, p2, l2 = map(math.radians, (lat1, lon1, lat2, lon2))
    d = hav_dist(lat1, lon1, lat2, lon2) / R_SPH
    if d == 0:
        return lat1, lon1
    a = math.sin((1 - f) * d) / math.sin(d); b = math.sin(f * d) / math.sin(d)
    x = a * math.cos(p1) * math.cos(l1) + b * math.cos(p2) * math.cos(l2)
    y = a * math.cos(p1) * math.sin(l1) + b * math.cos(p2) * math.sin(l2)
    z = a * math.sin(p1) + b * math.sin(p2)
    return math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x))


def vincenty_inverse(lat1, lon1, lat2, lon2, a=WGS_A, f=WGS_F):
    """returns (distance m, initial azimuth deg, final azimuth deg)"""
    b = a * (1 - f)
    L = math.radians(lon2 - lon1)
    U1 = math.atan((1 - f) * math.tan(math.radians(lat1)))
    U2 = math.atan((1 - f) * math.tan(math.radians(lat2)))
    sU1, cU1, sU2, cU2 = math.sin(U1), math.cos(U1), math.sin(U2), math.cos(U2)
    lam = L
    for _ in range(200):
        sl, cl = math.sin(lam), math.cos(lam)
        ss = math.hypot(cU2 * sl, cU1 * sU2 - sU1 * cU2 * cl)
        if ss == 0:
            return 0.0, 0.0, 0.0
        cs = sU1 * sU2 + cU1 * cU2 * cl
        sig = math.atan2(ss, cs)
        sa = cU1 * cU2 * sl / ss
        c2a = 1 - sa * sa
        c2sm = cs - 2 * sU1 * sU2 / c2a if c2a else 0.0
        Cc = f / 16 * c2a * (4 + f * (4 - 3 * c2a))
        lp = lam
        lam = L + (1 - Cc) * f * sa * (sig + Cc * ss * (c2sm + Cc * cs * (-1 + 2 * c2sm * c2sm)))
        if abs(lam - lp) < 1e-13:
            break
    u2 = c2a * (a * a - b * b) / (b * b)
    A = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    ds = B * ss * (c2sm + B / 4 * (cs * (-1 + 2 * c2sm * c2sm) - B / 6 * c2sm * (-3 + 4 * ss * ss) * (-3 + 4 * c2sm * c2sm)))
    s = b * A * (sig - ds)
    a1 = math.degrees(math.atan2(cU2 * math.sin(lam), cU1 * sU2 - sU1 * cU2 * math.cos(lam)))
    a2 = math.degrees(math.atan2(cU1 * math.sin(lam), -sU1 * cU2 + cU1 * sU2 * math.cos(lam)))
    return s, (a1 + 360) % 360, (a2 + 360) % 360


def vincenty_direct(lat1, lon1, az1, s, a=WGS_A, f=WGS_F):
    b = a * (1 - f)
    al1 = math.radians(az1)
    sa1, ca1 = math.sin(al1), math.cos(al1)
    tU1 = (1 - f) * math.tan(math.radians(lat1))
    cU1 = 1 / math.sqrt(1 + tU1 * tU1); sU1 = tU1 * cU1
    sig1 = math.atan2(tU1, ca1)
    sa = cU1 * sa1
    c2a = 1 - sa * sa
    u2 = c2a * (a * a - b * b) / (b * b)
    A = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    sig = s / (b * A)
    for _ in range(200):
        c2sm = math.cos(2 * sig1 + sig)
        ss, cs = math.sin(sig), math.cos(sig)
        ds = B * ss * (c2sm + B / 4 * (cs * (-1 + 2 * c2sm * c2sm) - B / 6 * c2sm * (-3 + 4 * ss * ss) * (-3 + 4 * c2sm * c2sm)))
        sp = sig
        sig = s / (b * A) + ds
        if abs(sig - sp) < 1e-13:
            break
    ss, cs = math.sin(sig), math.cos(sig)
    c2sm = math.cos(2 * sig1 + sig)
    tmp = sU1 * ss - cU1 * cs * ca1
    lat2 = math.atan2(sU1 * cs + cU1 * ss * ca1, (1 - f) * math.hypot(sa, tmp))
    lam = math.atan2(ss * sa1, cU1 * cs - sU1 * ss * ca1)
    Cc = f / 16 * c2a * (4 + f * (4 - 3 * c2a))
    L = lam - (1 - Cc) * f * sa * (sig + Cc * ss * (c2sm + Cc * cs * (-1 + 2 * c2sm * c2sm)))
    return math.degrees(lat2), lon1 + math.degrees(L)


def ell_intermediate(lat1, lon1, lat2, lon2, f):
    s, az, _ = vincenty_inverse(lat1, lon1, lat2, lon2)
    return vincenty_direct(lat1, lon1, az, s * f)


def dms(v, pos, neg, sec_dp=1):
    h = pos if v >= 0 else neg
    v = abs(v)
    d = int(v); m = int((v - d) * 60); s = (v - d - m / 60) * 3600
    s = round(s, sec_dp)
    if s >= 60:
        s -= 60; m += 1
    if m >= 60:
        m -= 60; d += 1
    return d, m, s, h


def parse_dms(d, m, s, h):
    v = float(d) + float(m or 0) / 60 + float(s or 0) / 3600
    return -v if h in ("S", "W") else v


# ---------------------------------------------------------------- profile + clearance
def profile(terr, a, b, step=30.0, geo="sphere"):
    """a, b = (lat, lon). returns dict with D, samples [(d_m, lat, lon, z, void_posts)]"""
    if geo == "sphere":
        D = hav_dist(*a, *b)
        inter = lambda f: sph_intermediate(*a, *b, f)
    else:
        D = vincenty_inverse(*a, *b)[0]
        inter = lambda f: ell_intermediate(*a, *b, f)
    n = math.ceil(D / step) + 1
    out = []
    for i in range(n):
        f = i / (n - 1)
        la, lo = inter(f)
        z, v = terr.elev(la, lo)
        out.append((f * D, la, lo, z, v))
    return {"D": D, "samples": out}


def clearance(prof, gA, gB, hA, hB, f_ghz, k=4 / 3, clutter=0.0):
    D = prof["D"]; lam = C / (f_ghz * 1e9)
    zA, zB = gA + hA, gB + hB
    rows = []
    s = prof["samples"]
    for i in range(1, len(s) - 1):
        d1 = s[i][0]; d2 = D - d1
        los = zA + (zB - zA) * d1 / D
        bulge = d1 * d2 / (2 * k * R_SPH)
        f1 = math.sqrt(lam * d1 * d2 / D)
        obst = s[i][3] + bulge + clutter
        cl = los - obst
        rows.append({"d_m": d1, "ground": s[i][3], "bulge": bulge, "f1": f1, "los": los, "clear": cl, "ratio": cl / f1})
    worst = min(rows, key=lambda r: r["ratio"])
    return {"rows": rows, "worst": worst}


def min_heights(prof, gA, gB, f_ghz, criteria, clutter=0.0, mode="equal", fixed=None, bounds=None):
    """criteria: list of (k, frac). Each interior sample gives (1-t)*hA + t*hB >= need.
    mode equal -> h; fixA -> hB given hA=fixed; fixB -> hA given hB=fixed; minsum -> (hA, hB) within bounds."""
    D = prof["D"]; lam = C / (f_ghz * 1e9)
    cons = []
    s = prof["samples"]
    for i in range(1, len(s) - 1):
        d1 = s[i][0]; d2 = D - d1; t = d1 / D
        f1 = math.sqrt(lam * d1 * d2 / D)
        for k, frac in criteria:
            req = s[i][3] + d1 * d2 / (2 * k * R_SPH) + clutter + frac * f1
            cons.append((1 - t, t, req - (1 - t) * gA - t * gB))
    if mode == "equal":
        return max(c for _, _, c in cons)
    if mode == "fixA":
        return max((c - a * fixed) / b for a, b, c in cons)
    if mode == "fixB":
        return max((c - b * fixed) / a for a, b, c in cons)
    (loA, hiA), (loB, hiB) = bounds
    # LP: min hA+hB s.t. a*hA + b*hB >= c, bounds. Feasible set is convex; for each hA the min hB is
    # max_i (c - a hA)/b, a convex piecewise-linear function; minimise hA + that over [loA, hiA] by ternary + vertices.
    def hb(hA):
        return max(loB, max((c - a * hA) / b for a, b, c in cons))
    lo, hi = loA, hiA
    for _ in range(200):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if m1 + hb(m1) <= m2 + hb(m2):
            hi = m2
        else:
            lo = m1
    hA = (lo + hi) / 2
    hB = hb(hA)
    return hA, hB, hB <= hiB + 1e-9


# ---------------------------------------------------------------- ULS
def emission_bw_mhz(code):
    """'40M0D7W' -> 40.0, '30M0D7W' -> 30.0, '3K75F3E' -> 0.00375"""
    code = code.strip()[:4]
    for ch, mult in (("H", 1e-6), ("K", 1e-3), ("M", 1.0), ("G", 1e3)):
        if ch in code:
            i = code.index(ch)
            return float((code[:i] or "0") + "." + code[i + 1:]) * mult
    return None


def read_dat(folder, t):
    p = Path(folder) / f"{t}.dat"
    if not p.exists():
        return []
    text = p.read_bytes().decode("latin-1")
    return [l.split("|") for l in text.split("\r\n") if l]


def load_uls(folder):
    """returns dict usi -> licence {cs, status, service, locs{n:(lat,lon,ground,cls)}, ants{(loc,ant):{...}},
    freqs[(loc, ant, f, seq)], ems{(loc,ant,f,seq): designator}, paths[...]}"""
    L = {}
    for r in read_dat(folder, "HD"):
        L[r[1]] = {"usi": r[1], "cs": r[4], "status": r[5], "service": r[6], "grant": r[7], "expire": r[8],
                   "locs": {}, "ants": {}, "freqs": [], "ems": {}, "paths": [], "raw": {}}
    for t in ("LO", "AN", "FR", "PA", "EM"):
        for r in read_dat(folder, t):
            if r[1] in L:
                L[r[1]]["raw"].setdefault(t, []).append(r)
    for r in read_dat(folder, "LO"):
        if r[1] in L:
            la, lo = parse_dms(r[19], r[20], r[21], r[22]), parse_dms(r[23], r[24], r[25], r[26])
            L[r[1]]["locs"][r[8]] = {"lat": la, "lon": lo, "ground": float(r[18]) if r[18] else None, "cls": r[7]}
    for r in read_dat(folder, "AN"):
        if r[1] in L:
            def fl(x):
                try:
                    return float(x)
                except ValueError:
                    return None
            L[r[1]]["ants"][(r[7], r[6])] = {"type": r[9], "h": fl(r[11]), "bw": fl(r[16]), "gain": fl(r[17]),
                                             "az": fl(r[18]), "path": r[32]}
    for r in read_dat(folder, "FR"):
        if r[1] in L:
            try:
                f = float(r[10])
            except ValueError:
                continue
            L[r[1]]["freqs"].append({"loc": r[6], "ant": r[7], "f": f, "eirp": float(r[20]) if r[20] else None,
                                     "seq": r[26]})
    for r in read_dat(folder, "EM"):
        if r[1] in L:
            try:
                f = float(r[7])
            except ValueError:
                continue
            L[r[1]]["ems"].setdefault((r[5], r[6], round(f, 6)), []).append(r[9])
    for r in read_dat(folder, "PA"):
        if r[1] in L:
            L[r[1]]["paths"].append({"n": r[6], "tx_loc": r[7], "tx_ant": r[8], "rx_loc": r[9], "rx_ant": r[10],
                                     "rx_cs": r[16]})
    return L


def uls_paths(L, only_active=True):
    """flatten into path records with geometry and channels"""
    out = []
    for lic in L.values():
        if only_active and lic["status"] != "A":
            continue
        for p in lic["paths"]:
            tx = lic["locs"].get(p["tx_loc"]); rx = lic["locs"].get(p["rx_loc"])
            if not tx or not rx:
                continue
            chans = []
            for fr in lic["freqs"]:
                if fr["loc"] == p["tx_loc"] and fr["ant"] == p["tx_ant"]:
                    em = lic["ems"].get((fr["loc"], fr["ant"], round(fr["f"], 6)), [])
                    bws = [emission_bw_mhz(e) for e in em if emission_bw_mhz(e)]
                    chans.append((fr["f"], max(bws) if bws else None, sorted(set(em)), fr["eirp"]))
            rxant = lic["ants"].get((p["rx_loc"], p["rx_ant"]), {})
            txant = lic["ants"].get((p["tx_loc"], p["tx_ant"]), {})
            out.append({"cs": lic["cs"], "usi": lic["usi"], "path": p["n"], "tx": (tx["lat"], tx["lon"]),
                        "rx": (rx["lat"], rx["lon"]), "chans": sorted(set((c[0], c[1]) for c in chans)),
                        "eirp": max([c[3] for c in chans if c[3] is not None], default=None),
                        "rx_bw": rxant.get("bw"), "tx_bw": txant.get("bw"), "rx_gain": rxant.get("gain"),
                        "tx_ant_h": txant.get("h"), "rx_ant_h": rxant.get("h")})
    return out
