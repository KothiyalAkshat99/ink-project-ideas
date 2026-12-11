"""Geodesy (EPSG:4326 <-> EPSG:27700 with the 7-parameter Helmert proj4 uses) and a small baseline JPEG encoder.

Stdlib only. Imported by build.py (same folder). Both are reference implementations:
- the coordinate transform is the one Priya tells the product to use (proj4 string with +towgs84, no OSTN15 grid):
  geodetic -> geocentric -> 7-parameter position-vector Helmert (proj4js geocentricToWgs84 / geocentricFromWgs84)
  -> geodetic on Airy 1830 -> Transverse Mercator (Ordnance Survey series formulas);
- the JPEG encoder writes baseline JFIF, YCbCr 4:2:0, standard Annex K Huffman tables, so any decoder (jpeg-js,
  libjpeg, browsers' image libraries) reads it. Fully deterministic (pure integer/float arithmetic, fixed tables).
"""
import math
import struct

# ------------------------------------------------------------------------------------------------ geodesy
WGS84 = (6378137.0, 6356752.314245179)
AIRY = (6377563.396, 6356256.910)
TOWGS84 = (446.448, -125.157, 542.06, 0.15, 0.247, 0.842, -20.489)
F0, LAT0, LON0, E0, N0 = 0.9996012717, math.radians(49.0), math.radians(-2.0), 400000.0, -100000.0
PROJ4_27700 = ("+proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 +x_0=400000 +y_0=-100000 +ellps=airy "
               "+towgs84=446.448,-125.157,542.06,0.15,0.247,0.842,-20.489 +units=m +no_defs")


def _to_ecef(lat, lon, ell, h=0.0):
    a, b = ell
    e2 = 1 - b * b / (a * a)
    nu = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    return ((nu + h) * math.cos(lat) * math.cos(lon), (nu + h) * math.cos(lat) * math.sin(lon),
            ((1 - e2) * nu + h) * math.sin(lat))


def _from_ecef(x, y, z, ell):
    a, b = ell
    e2 = 1 - b * b / (a * a)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(12):
        nu = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        lat = math.atan2(z + e2 * nu * math.sin(lat), p)
    return lat, math.atan2(y, x)


def _helmert_params():
    dx, dy, dz, rx, ry, rz, s = TOWGS84
    k = math.pi / 648000.0
    return dx, dy, dz, rx * k, ry * k, rz * k, 1 + s / 1e6


def _osgb_to_wgs_ecef(x, y, z):
    dx, dy, dz, rx, ry, rz, m = _helmert_params()
    return (m * (x - rz * y + ry * z) + dx, m * (rz * x + y - rx * z) + dy, m * (-ry * x + rx * y + z) + dz)


def _wgs_to_osgb_ecef(x, y, z):
    dx, dy, dz, rx, ry, rz, m = _helmert_params()
    xt, yt, zt = (x - dx) / m, (y - dy) / m, (z - dz) / m
    return (xt + rz * yt - ry * zt, -rz * xt + yt + rx * zt, ry * xt - rx * yt + zt)


def _meridional(phi):
    a, b = AIRY
    n = (a - b) / (a + b)
    return b * F0 * ((1 + n + 1.25 * n * n + 1.25 * n ** 3) * (phi - LAT0)
                     - (3 * n + 3 * n * n + 2.625 * n ** 3) * math.sin(phi - LAT0) * math.cos(phi + LAT0)
                     + (1.875 * n * n + 1.875 * n ** 3) * math.sin(2 * (phi - LAT0)) * math.cos(2 * (phi + LAT0))
                     - (35 / 24) * n ** 3 * math.sin(3 * (phi - LAT0)) * math.cos(3 * (phi + LAT0)))


def tm_forward(phi, lam):
    a, b = AIRY
    e2 = 1 - b * b / (a * a)
    s, c, t = math.sin(phi), math.cos(phi), math.tan(phi)
    nu = a * F0 / math.sqrt(1 - e2 * s * s)
    rho = a * F0 * (1 - e2) / (1 - e2 * s * s) ** 1.5
    eta2 = nu / rho - 1
    M = _meridional(phi)
    I = M + N0
    II = nu / 2 * s * c
    III = nu / 24 * s * c ** 3 * (5 - t * t + 9 * eta2)
    IIIA = nu / 720 * s * c ** 5 * (61 - 58 * t * t + t ** 4)
    IV = nu * c
    V = nu / 6 * c ** 3 * (nu / rho - t * t)
    VI = nu / 120 * c ** 5 * (5 - 18 * t * t + t ** 4 + 14 * eta2 - 58 * t * t * eta2)
    d = lam - LON0
    return (E0 + IV * d + V * d ** 3 + VI * d ** 5, I + II * d * d + III * d ** 4 + IIIA * d ** 6)


def tm_inverse(E, N):
    a, b = AIRY
    e2 = 1 - b * b / (a * a)
    phi = (N - N0) / (a * F0) + LAT0
    for _ in range(20):
        M = _meridional(phi)
        if abs(N - N0 - M) < 1e-6:
            break
        phi += (N - N0 - M) / (a * F0)
    s, c, t = math.sin(phi), math.cos(phi), math.tan(phi)
    nu = a * F0 / math.sqrt(1 - e2 * s * s)
    rho = a * F0 * (1 - e2) / (1 - e2 * s * s) ** 1.5
    eta2 = nu / rho - 1
    VII = t / (2 * rho * nu)
    VIII = t / (24 * rho * nu ** 3) * (5 + 3 * t * t + eta2 - 9 * t * t * eta2)
    IX = t / (720 * rho * nu ** 5) * (61 + 90 * t * t + 45 * t ** 4)
    X = 1 / (c * nu)
    XI = 1 / (c * 6 * nu ** 3) * (nu / rho + 2 * t * t)
    XII = 1 / (c * 120 * nu ** 5) * (5 + 28 * t * t + 24 * t ** 4)
    XIIA = 1 / (c * 5040 * nu ** 7) * (61 + 662 * t * t + 1320 * t ** 4 + 720 * t ** 6)
    d = E - E0
    return (phi - VII * d * d + VIII * d ** 4 - IX * d ** 6,
            LON0 + X * d - XI * d ** 3 + XII * d ** 5 - XIIA * d ** 7)


def wgs84_to_bng(lon, lat):
    x, y, z = _to_ecef(math.radians(lat), math.radians(lon), WGS84)
    phi, lam = _from_ecef(*_wgs_to_osgb_ecef(x, y, z), AIRY)
    return tm_forward(phi, lam)


def bng_to_wgs84(E, N):
    phi, lam = tm_inverse(E, N)
    x, y, z = _to_ecef(phi, lam, AIRY)
    lat, lon = _from_ecef(*_osgb_to_wgs_ecef(x, y, z), WGS84)
    return math.degrees(lon), math.degrees(lat)


def grid_ref(E, N, digits=10):
    """OS grid reference, e.g. 'TQ 35123 73456' (10 figures = 1 m)."""
    e100k, n100k = int(E // 100000), int(N // 100000)
    l1 = (19 - n100k) - (19 - n100k) % 5 + (e100k + 10) // 5
    l2 = (19 - n100k) * 5 % 25 + e100k % 5
    letters = "ABCDEFGHJKLMNOPQRSTUVWXYZ"
    half = digits // 2
    e = str(int(E % 100000)).zfill(5)[:half]
    n = str(int(N % 100000)).zfill(5)[:half]
    return f"{letters[l1]}{letters[l2]} {e} {n}"


# ------------------------------------------------------------------------------------------------ JPEG
ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14,
      21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60,
      61, 54, 47, 55, 62, 63]
QL = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29,
      51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121,
      120, 101, 72, 92, 95, 98, 112, 100, 103, 99]
QC = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99, 47, 66, 99, 99,
      99, 99, 99, 99] + [99] * 32
DC_L = ([0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0], list(range(12)))
DC_C = ([0, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0], list(range(12)))
AC_L = ([0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 0x7d], bytes.fromhex(
    "01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738"
    "393a434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5"
    "a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9fa"))
AC_C = ([0, 2, 1, 2, 4, 4, 3, 4, 7, 5, 4, 4, 0, 1, 2, 0x77], bytes.fromhex(
    "000102031104052131061241510761711322328108144291a1b1c109233352f0156272d10a162434e125f11718191a262728292a3536"
    "3738393a434445464748494a535455565758595a636465666768696a737475767778797a82838485868788898a92939495969798999a"
    "a2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae2e3e4e5e6e7e8e9eaf2f3f4f5f6f7f8f9fa"))


def _codes(spec):
    bits, vals = spec
    table, code, k = {}, 0, 0
    for length in range(1, 17):
        for _ in range(bits[length - 1]):
            table[vals[k]] = (code, length)
            code += 1
            k += 1
        code <<= 1
    return table


_COS = [[(math.sqrt(0.5) if u == 0 else 1.0) * math.cos((2 * x + 1) * u * math.pi / 16) / 2 for x in range(8)]
        for u in range(8)]


def _fdct(block):
    tmp = [0.0] * 64
    for y in range(8):
        row = block[y * 8:y * 8 + 8]
        for u in range(8):
            cu = _COS[u]
            tmp[y * 8 + u] = sum(cu[x] * row[x] for x in range(8))
    out = [0.0] * 64
    for u in range(8):
        col = [tmp[y * 8 + u] for y in range(8)]
        for v in range(8):
            cv = _COS[v]
            out[v * 8 + u] = sum(cv[y] * col[y] for y in range(8))
    return out


class _Bits:
    def __init__(self):
        self.out = bytearray()
        self.acc = 0
        self.n = 0

    def put(self, code, length):
        self.acc = (self.acc << length) | code
        self.n += length
        while self.n >= 8:
            self.n -= 8
            b = (self.acc >> self.n) & 0xFF
            self.out.append(b)
            if b == 0xFF:
                self.out.append(0)
        self.acc &= (1 << self.n) - 1

    def flush(self):
        if self.n:
            self.put((1 << (8 - self.n)) - 1, 8 - self.n)


def _scaled(q, quality):
    s = 5000 // quality if quality < 50 else 200 - quality * 2
    return [min(255, max(1, (v * s + 50) // 100)) for v in q]


def jpeg_encode(w, h, rgb, quality=88):
    """rgb: bytes/bytearray of w*h*3. Returns baseline JFIF bytes (4:2:0)."""
    ql, qc = _scaled(QL, quality), _scaled(QC, quality)
    Y = [0.0] * (w * h)
    Cb = [0.0] * (w * h)
    Cr = [0.0] * (w * h)
    for i in range(w * h):
        r, g, b = rgb[3 * i], rgb[3 * i + 1], rgb[3 * i + 2]
        Y[i] = 0.299 * r + 0.587 * g + 0.114 * b - 128
        Cb[i] = -0.168736 * r - 0.331264 * g + 0.5 * b
        Cr[i] = 0.5 * r - 0.418688 * g - 0.081312 * b
    tabs = {0: (_codes(DC_L), _codes(AC_L), ql), 1: (_codes(DC_C), _codes(AC_C), qc)}
    bw = _Bits()
    pred = [0, 0, 0]

    def px(plane, x, y):
        return plane[min(h - 1, y) * w + min(w - 1, x)]

    def enc_block(block, comp, kind):
        dct, act, q = tabs[kind]
        coef = _fdct(block)
        zz = [int(round(coef[ZZ[k]] / q[ZZ[k]])) for k in range(64)]
        diff = zz[0] - pred[comp]
        pred[comp] = zz[0]
        _emit(bw, dct, diff, 0)
        run = 0
        for k in range(1, 64):
            v = zz[k]
            if v == 0:
                run += 1
                continue
            while run > 15:
                c, ln = act[0xF0]
                bw.put(c, ln)
                run -= 16
            _emit(bw, act, v, run)
            run = 0
        if run:
            c, ln = act[0x00]
            bw.put(c, ln)

    for my in range(0, h, 16):
        for mx in range(0, w, 16):
            for by in (0, 8):
                for bx in (0, 8):
                    enc_block([px(Y, mx + bx + x, my + by + y) for y in range(8) for x in range(8)], 0, 0)
            for comp, plane in ((1, Cb), (2, Cr)):
                blk = []
                for y in range(8):
                    for x in range(8):
                        sx, sy = mx + 2 * x, my + 2 * y
                        blk.append((px(plane, sx, sy) + px(plane, sx + 1, sy) + px(plane, sx, sy + 1)
                                    + px(plane, sx + 1, sy + 1)) / 4)
                enc_block(blk, comp, 1)
    bw.flush()

    def seg(marker, payload):
        return struct.pack(">BBH", 0xFF, marker, len(payload) + 2) + payload

    out = bytearray(b"\xff\xd8")
    out += seg(0xE0, b"JFIF\x00\x01\x01\x00\x00\x48\x00\x48\x00\x00")
    out += seg(0xDB, bytes([0]) + bytes(ql[ZZ[k]] for k in range(64)) + bytes([1]) + bytes(qc[ZZ[k]] for k in range(64)))
    out += seg(0xC0, struct.pack(">BHHB", 8, h, w, 3) + bytes([1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1]))
    for cls_id, spec in ((0x00, DC_L), (0x10, AC_L), (0x01, DC_C), (0x11, AC_C)):
        out += seg(0xC4, bytes([cls_id]) + bytes(spec[0]) + bytes(spec[1]))
    out += seg(0xDA, bytes([3, 1, 0x00, 2, 0x11, 3, 0x11, 0, 63, 0]))
    out += bw.out + b"\xff\xd9"
    return bytes(out)


def _emit(bw, table, v, run):
    a = abs(v)
    size = a.bit_length()
    c, ln = table[(run << 4) | size]
    bw.put(c, ln)
    if size:
        bw.put(v if v > 0 else v + (1 << size) - 1, size)
