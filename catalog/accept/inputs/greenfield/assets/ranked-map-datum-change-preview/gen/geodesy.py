"""QA reference geodesy for datumshift (stdlib only). GRS80, GDA94 -> GDA2020 7-parameter conformal transformation
(EPSG:8048, coordinate frame rotation, parameters from the ICSM GDA2020 Technical Manual), Transverse Mercator by the
Krueger n-series to n^8 (Karney 2011), MGA zones, NTv2 grid reading + bilinear interpolation. Cross-checked against
PROJ 9.8 (pyproj 3.8) on 2026-12-11: see ASSETS.md."""
import math
import struct

A = 6378137.0
F = 1 / 298.257222101
E2 = F * (2 - F)

# EPSG:8048 GDA94 to GDA2020 (1): tX, tY, tZ (m); rX, rY, rZ (arc-seconds); dS (ppm); coordinate frame rotation
HELMERT = dict(tx=0.06155, ty=-0.01087, tz=-0.04019, rx=-0.0394924, ry=-0.0327221, rz=-0.0328979, ds=-0.009994)


def geod_to_ecef(lat, lon, h):
    p, l = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(p) ** 2)
    return ((n + h) * math.cos(p) * math.cos(l), (n + h) * math.cos(p) * math.sin(l), (n * (1 - E2) + h) * math.sin(p))


def ecef_to_geod(x, y, z):
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - E2))
    for _ in range(10):
        n = A / math.sqrt(1 - E2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - n
        lat = math.atan2(z, p * (1 - E2 * n / (n + h)))
    n = A / math.sqrt(1 - E2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - n
    return math.degrees(lat), math.degrees(lon), h


def helmert_gda94_to_gda2020(lat, lon, h=0.0):
    x, y, z = geod_to_ecef(lat, lon, h)
    s = 1 + HELMERT["ds"] * 1e-6
    rx, ry, rz = (math.radians(HELMERT[k] / 3600) for k in ("rx", "ry", "rz"))
    # coordinate frame rotation: X' = T + s * R * X with R = [[1, rz, -ry], [-rz, 1, rx], [ry, -rx, 1]]
    x2 = HELMERT["tx"] + s * (x + rz * y - ry * z)
    y2 = HELMERT["ty"] + s * (-rz * x + y + rx * z)
    z2 = HELMERT["tz"] + s * (ry * x - rx * y + z)
    return ecef_to_geod(x2, y2, z2)


# --------------------------------------------------------------------------------------------- Transverse Mercator
N_ = F / (2 - F)
_n = N_
A_RECT = A / (1 + _n) * (1 + _n ** 2 / 4 + _n ** 4 / 64 + _n ** 6 / 256 + 25 * _n ** 8 / 16384)
ALPHA = [
    _n / 2 - 2 * _n ** 2 / 3 + 5 * _n ** 3 / 16 + 41 * _n ** 4 / 180 - 127 * _n ** 5 / 288 + 7891 * _n ** 6 / 37800
    + 72161 * _n ** 7 / 387072 - 18975107 * _n ** 8 / 50803200,
    13 * _n ** 2 / 48 - 3 * _n ** 3 / 5 + 557 * _n ** 4 / 1440 + 281 * _n ** 5 / 630 - 1983433 * _n ** 6 / 1935360
    + 13769 * _n ** 7 / 28800 + 148003883 * _n ** 8 / 174182400,
    61 * _n ** 3 / 240 - 103 * _n ** 4 / 140 + 15061 * _n ** 5 / 26880 + 167603 * _n ** 6 / 181440
    - 67102379 * _n ** 7 / 29030400 + 79682431 * _n ** 8 / 79833600,
    49561 * _n ** 4 / 161280 - 179 * _n ** 5 / 168 + 6601661 * _n ** 6 / 7257600 + 97445 * _n ** 7 / 49896
    - 40176129013 * _n ** 8 / 7664025600,
    34729 * _n ** 5 / 80640 - 3418889 * _n ** 6 / 1995840 + 14644087 * _n ** 7 / 9123840
    + 2605413599 * _n ** 8 / 622702080,
    212378941 * _n ** 6 / 319334400 - 30705481 * _n ** 7 / 10378368 + 175214326799 * _n ** 8 / 58118860800,
    1522256789 * _n ** 7 / 1383782400 - 16759934899 * _n ** 8 / 3113510400,
    1424729850961 * _n ** 8 / 743921418240,
]
BETA = [
    _n / 2 - 2 * _n ** 2 / 3 + 37 * _n ** 3 / 96 - _n ** 4 / 360 - 81 * _n ** 5 / 512 + 96199 * _n ** 6 / 604800
    - 5406467 * _n ** 7 / 38707200 + 7944359 * _n ** 8 / 67737600,
    _n ** 2 / 48 + _n ** 3 / 15 - 437 * _n ** 4 / 1440 + 46 * _n ** 5 / 105 - 1118711 * _n ** 6 / 3870720
    + 51841 * _n ** 7 / 1209600 + 24749483 * _n ** 8 / 348364800,
    17 * _n ** 3 / 480 - 37 * _n ** 4 / 840 - 209 * _n ** 5 / 4480 + 5569 * _n ** 6 / 90720
    + 9261899 * _n ** 7 / 58060800 - 6457463 * _n ** 8 / 17740800,
    4397 * _n ** 4 / 161280 - 11 * _n ** 5 / 504 - 830251 * _n ** 6 / 7257600 + 466511 * _n ** 7 / 2494800
    + 324154477 * _n ** 8 / 7664025600,
    4583 * _n ** 5 / 161280 - 108847 * _n ** 6 / 3991680 - 8005831 * _n ** 7 / 63866880
    + 22894433 * _n ** 8 / 124540416,
    20648693 * _n ** 6 / 638668800 - 16363163 * _n ** 7 / 518918400 - 2204645983 * _n ** 8 / 12915302400,
    219941297 * _n ** 7 / 5535129600 - 497323811 * _n ** 8 / 12454041600,
    191773887257 * _n ** 8 / 3719607091200,
]
K0, FE, FN = 0.9996, 500000.0, 10000000.0
E = math.sqrt(E2)


def mga_zone_cm(zone):
    return zone * 6 - 183


def tm_forward(lat, lon, zone=56):
    p = math.radians(lat)
    dl = math.radians(lon - mga_zone_cm(zone))
    t = math.sinh(math.atanh(math.sin(p)) - E * math.atanh(E * math.sin(p)))
    xi_ = math.atan2(t, math.cos(dl))
    eta_ = math.asinh(math.sin(dl) / math.hypot(t, math.cos(dl)))
    xi, eta = xi_, eta_
    for j, a in enumerate(ALPHA, 1):
        xi += a * math.sin(2 * j * xi_) * math.cosh(2 * j * eta_)
        eta += a * math.cos(2 * j * xi_) * math.sinh(2 * j * eta_)
    return FE + K0 * A_RECT * eta, FN + K0 * A_RECT * xi


def tm_inverse(e, n, zone=56):
    xi = (n - FN) / (K0 * A_RECT)
    eta = (e - FE) / (K0 * A_RECT)
    xi_, eta_ = xi, eta
    for j, b in enumerate(BETA, 1):
        xi_ -= b * math.sin(2 * j * xi) * math.cosh(2 * j * eta)
        eta_ -= b * math.cos(2 * j * xi) * math.sinh(2 * j * eta)
    t_ = math.sin(xi_) / math.hypot(math.sinh(eta_), math.cos(xi_))
    t = t_
    for _ in range(15):
        s = math.sinh(E * math.atanh(E * t / math.sqrt(1 + t * t)))
        tt = t * math.sqrt(1 + s * s) - s * math.sqrt(1 + t * t)
        dt = (t_ - tt) / math.sqrt(1 + tt * tt) * (1 + (1 - E2) * t * t) / ((1 - E2) * math.sqrt(1 + t * t))
        t += dt
        if abs(dt) < 1e-14:
            break
    lat = math.degrees(math.atan(t))
    lon = mga_zone_cm(zone) + math.degrees(math.atan2(math.sinh(eta_), math.cos(xi_)))
    return lat, lon


# --------------------------------------------------------------------------------------------- NTv2
class NTv2:
    """Single- or multi-subgrid NTv2 reader (little-endian). Shifts in arc-seconds, longitude positive WEST."""

    def __init__(self, path):
        b = open(path, "rb").read()
        nfile = struct.unpack("<i", b[40:44])[0]
        off = 11 * 16
        self.grids = []
        for _ in range(nfile):
            h = {}
            for i in range(11):
                k = b[off + i * 16:off + i * 16 + 8].decode("ascii").strip()
                v = b[off + i * 16 + 8:off + i * 16 + 16]
                h[k] = v if k in ("SUB_NAME", "PARENT", "CREATED", "UPDATED") else (
                    struct.unpack("<i", v[:4])[0] if k == "GS_COUNT" else struct.unpack("<d", v)[0])
            cnt = h["GS_COUNT"]
            data = struct.unpack("<%df" % (cnt * 4), b[off + 176:off + 176 + cnt * 16])
            h["data"] = data
            h["ncol"] = int(round((h["W_LONG"] - h["E_LONG"]) / h["LONG_INC"])) + 1
            h["nrow"] = int(round((h["N_LAT"] - h["S_LAT"]) / h["LAT_INC"])) + 1
            self.grids.append(h)
            off += 176 + cnt * 16

    def shift(self, lat, lon):
        """Return (dlat_sec, dlon_sec_east) or None if outside every subgrid."""
        y, x = lat * 3600, -lon * 3600   # x: seconds, west positive
        for g in self.grids:
            if g["S_LAT"] <= y <= g["N_LAT"] and g["E_LONG"] <= x <= g["W_LONG"]:
                fy = (y - g["S_LAT"]) / g["LAT_INC"]
                fx = (x - g["E_LONG"]) / g["LONG_INC"]
                r, c = min(int(fy), g["nrow"] - 2), min(int(fx), g["ncol"] - 2)
                ty, tx = fy - r, fx - c
                d = g["data"]

                def node(rr, cc, k):
                    return d[(rr * g["ncol"] + cc) * 4 + k]
                out = []
                for k in (0, 1):
                    v = (node(r, c, k) * (1 - tx) * (1 - ty) + node(r, c + 1, k) * tx * (1 - ty)
                         + node(r + 1, c, k) * (1 - tx) * ty + node(r + 1, c + 1, k) * tx * ty)
                    out.append(v)
                return out[0], -out[1]
        return None

    def apply(self, lat, lon):
        s = self.shift(lat, lon)
        if s is None:
            return None
        return lat + s[0] / 3600, lon + s[1] / 3600


def mga94_to_mga2020_helmert(e, n, zone=56):
    lat, lon = tm_inverse(e, n, zone)
    lat2, lon2, _ = helmert_gda94_to_gda2020(lat, lon, 0.0)
    return tm_forward(lat2, lon2, zone)


def mga94_to_mga2020_grid(grid, e, n, zone=56):
    lat, lon = tm_inverse(e, n, zone)
    r = grid.apply(lat, lon)
    if r is None:
        return None
    return tm_forward(r[0], r[1], zone)


def ring_area(ring):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        s += x1 * y2 - x2 * y1
    return s / 2
