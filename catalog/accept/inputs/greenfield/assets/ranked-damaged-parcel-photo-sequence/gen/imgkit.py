"""Tiny stdlib raster + baseline JPEG (4:2:0) + EXIF writer for dockproof's generated handheld photos.

Pure Python so the bytes are identical on every machine (no libjpeg / Pillow / FreeType version drift).
"""
import math, struct

# ------------------------------------------------------------------ 5x7 bitmap font (rows top->bottom, 5 bits)
_F = {
    "0": "0E 11 13 15 19 11 0E", "1": "04 0C 04 04 04 04 0E", "2": "0E 11 01 02 04 08 1F", "3": "1F 02 04 02 01 11 0E",
    "4": "02 06 0A 12 1F 02 02", "5": "1F 10 1E 01 01 11 0E", "6": "06 08 10 1E 11 11 0E", "7": "1F 01 02 04 08 08 08",
    "8": "0E 11 11 0E 11 11 0E", "9": "0E 11 11 0F 01 02 0C", "A": "0E 11 11 1F 11 11 11", "B": "1E 11 11 1E 11 11 1E",
    "C": "0E 11 10 10 10 11 0E", "D": "1C 12 11 11 11 12 1C", "E": "1F 10 10 1E 10 10 1F", "F": "1F 10 10 1E 10 10 10",
    "G": "0E 11 10 17 11 11 0F", "H": "11 11 11 1F 11 11 11", "I": "0E 04 04 04 04 04 0E", "J": "07 02 02 02 02 12 0C",
    "K": "11 12 14 18 14 12 11", "L": "10 10 10 10 10 10 1F", "M": "11 1B 15 15 11 11 11", "N": "11 11 19 15 13 11 11",
    "O": "0E 11 11 11 11 11 0E", "P": "1E 11 11 1E 10 10 10", "Q": "0E 11 11 11 15 12 0D", "R": "1E 11 11 1E 14 12 11",
    "S": "0F 10 10 0E 01 01 1E", "T": "1F 04 04 04 04 04 04", "U": "11 11 11 11 11 11 0E", "V": "11 11 11 11 11 0A 04",
    "W": "11 11 11 15 15 15 0A", "X": "11 11 0A 04 0A 11 11", "Y": "11 11 11 0A 04 04 04", "Z": "1F 01 02 04 08 10 1F",
    "(": "02 04 08 08 08 04 02", ")": "08 04 02 02 02 04 08", "-": "00 00 00 1F 00 00 00", ".": "00 00 00 00 00 0C 0C",
    ",": "00 00 00 00 0C 04 08", ":": "00 0C 0C 00 0C 0C 00", "/": "01 01 02 04 08 10 10", " ": "00 00 00 00 00 00 00",
    "#": "0A 0A 1F 0A 1F 0A 0A", "+": "00 04 04 1F 04 04 00",
}
FONT = {k: [int(x, 16) for x in v.split()] for k, v in _F.items()}


class Canvas:
    def __init__(self, w, h, rgb=(128, 128, 128)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(rgb) * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return tuple(self.px[i:i + 3])

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                if (ya <= y < yb) or (yb <= y < ya):
                    xs.append(xa + (y - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.rect(round(a), y, round(b), y + 1, c)

    def shade_ellipse(self, cx, cy, rx, ry, k):
        """darken (k<1) or lighten (k>1) inside an ellipse, softly."""
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            for x in range(max(0, int(cx - rx)), min(self.w, int(cx + rx) + 1)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1:
                    f = 1 + (k - 1) * (1 - d)
                    r, g, b = self.get(x, y)
                    self.put(x, y, (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f))))

    def line(self, x0, y0, x1, y1, c, t=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * i / n
            self.rect(x - t / 2, y - t / 2, x + t / 2 + 1, y + t / 2 + 1, c)

    def text(self, x, y, s, c, scale=1):
        for ch in s.upper():
            g = FONT.get(ch, FONT[" "])
            for r, bits in enumerate(g):
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(x + col * scale, y + r * scale, x + (col + 1) * scale, y + (r + 1) * scale, c)
            x += 6 * scale


# ------------------------------------------------------------------ EXIF (TIFF, little endian)
def _ifd(entries, base, extra_after):
    """entries: list of (tag, type, count, payload bytes). Returns (ifd bytes, data bytes); offsets relative to the
    TIFF header; `base` = offset where this IFD starts."""
    n = len(entries)
    data_off = base + 2 + n * 12 + 4
    head, data = struct.pack("<H", n), b""
    for tag, typ, cnt, payload in sorted(entries):
        if len(payload) <= 4:
            head += struct.pack("<HHI", tag, typ, cnt) + payload.ljust(4, b"\0")
        else:
            head += struct.pack("<HHII", tag, typ, cnt, data_off + len(data))
            data += payload + (b"\0" if len(payload) % 2 else b"")
    head += struct.pack("<I", extra_after)
    return head, data


def _ascii(s):
    b = s.encode("ascii") + b"\0"
    return (2, len(b), b)


def _rat(vals):
    return (5, len(vals), b"".join(struct.pack("<II", a, b) for a, b in vals))


def exif_app1(make, model, software, dt_local, offset=None, gps=None, w=0, h=0):
    """dt_local 'YYYY:MM:DD HH:MM:SS'; offset '+01:00' or None; gps (lat, lon) degrees or None."""
    ifd0 = [(0x010F,) + _ascii(make), (0x0110,) + _ascii(model), (0x0112, 3, 1, struct.pack("<H", 1)),
            (0x0131,) + _ascii(software), (0x0132,) + _ascii(dt_local)]
    exif = [(0x9003,) + _ascii(dt_local), (0x9004,) + _ascii(dt_local),
            (0xA002, 4, 1, struct.pack("<I", w)), (0xA003, 4, 1, struct.pack("<I", h))]
    if offset:
        exif.append((0x9011,) + _ascii(offset))
    # layout: header(8) | IFD0 | IFD0 data | ExifIFD | data | GPS IFD | data
    n0 = len(ifd0) + 1 + (1 if gps else 0)
    def size(entries, n):
        h_, d_ = _ifd(entries, 0, 0)
        return 2 + n * 12 + 4 + len(d_)
    ifd0_full = ifd0 + [(0x8769, 4, 1, b"\0\0\0\0")] + ([(0x8825, 4, 1, b"\0\0\0\0")] if gps else [])
    s0 = size(ifd0_full, n0)
    exif_off = 8 + s0
    s1 = size(exif, len(exif))
    gps_off = exif_off + s1
    ifd0_full = ifd0 + [(0x8769, 4, 1, struct.pack("<I", exif_off))]
    if gps:
        ifd0_full.append((0x8825, 4, 1, struct.pack("<I", gps_off)))
    h0, d0 = _ifd(ifd0_full, 8, 0)
    h1, d1 = _ifd(exif, exif_off, 0)
    out = b"II*\0" + struct.pack("<I", 8) + h0 + d0 + h1 + d1
    if gps:
        def dms(v):
            v = abs(v); d = int(v); m = int((v - d) * 60); s = round(((v - d) * 60 - m) * 60 * 100)
            return [(d, 1), (m, 1), (s, 100)]
        lat, lon = gps
        g = [(0x0000, 1, 4, bytes([2, 3, 0, 0])), (0x0001,) + _ascii("N" if lat >= 0 else "S"),
             (0x0002,) + _rat(dms(lat)), (0x0003,) + _ascii("E" if lon >= 0 else "W"), (0x0004,) + _rat(dms(lon))]
        hg, dg = _ifd(g, gps_off, 0)
        out += hg + dg
    body = b"Exif\0\0" + out
    return b"\xff\xe1" + struct.pack(">H", len(body) + 2) + body


# ------------------------------------------------------------------ baseline JPEG encoder
ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21,
      28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61,
      54, 47, 55, 62, 63]
QL = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51,
      87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101,
      72, 92, 95, 98, 112, 100, 103, 99]
QC = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99, 47, 66, 99, 99, 99,
      99, 99, 99] + [99] * 32
BITS_DC_L = [0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
VAL_DC = list(range(12))
BITS_DC_C = [0, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0]
BITS_AC_L = [0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 0x7d]
VAL_AC_L = bytes.fromhex(
    "01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a"
    "434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9"
    "aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9fa")
BITS_AC_C = [0, 2, 1, 2, 4, 4, 3, 4, 7, 5, 4, 4, 0, 1, 2, 0x77]
VAL_AC_C = bytes.fromhex(
    "000102031104052131061241510761711322328108144291a1b1c109233352f0156272d10a162434e125f11718191a262728292a35363738"
    "393a434445464748494a535455565758595a636465666768696a737475767778797a82838485868788898a92939495969798999aa2a3a4a5a6"
    "a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae2e3e4e5e6e7e8e9eaf2f3f4f5f6f7f8f9fa")


def _codes(bits, vals):
    code, k, out = 0, 0, {}
    for ln in range(1, 17):
        for _ in range(bits[ln - 1]):
            out[vals[k]] = (code, ln); code += 1; k += 1
        code <<= 1
    return out


HDC_L, HDC_C = _codes(BITS_DC_L, VAL_DC), _codes(BITS_DC_C, VAL_DC)
HAC_L, HAC_C = _codes(BITS_AC_L, VAL_AC_L), _codes(BITS_AC_C, VAL_AC_C)
_COS = [[(math.sqrt(0.5) if u == 0 else 1.0) * math.cos((2 * x + 1) * u * math.pi / 16) / 2 for x in range(8)]
        for u in range(8)]


def _scale_q(q, quality):
    s = 5000 / quality if quality < 50 else 200 - quality * 2
    return [min(255, max(1, (v * s + 50) // 100)) for v in q]


class _Bits:
    def __init__(self):
        self.out = bytearray(); self.acc = 0; self.n = 0

    def put(self, code, ln):
        self.acc = (self.acc << ln) | code; self.n += ln
        while self.n >= 8:
            b = (self.acc >> (self.n - 8)) & 0xFF
            self.out.append(b)
            if b == 0xFF:
                self.out.append(0)
            self.n -= 8
        self.acc &= (1 << self.n) - 1

    def flush(self):
        if self.n:
            self.put((1 << (8 - self.n)) - 1, 8 - self.n)


def _cat(v):
    a = abs(v); n = 0
    while a:
        a >>= 1; n += 1
    return n


def _block(bw, blk, q, prev, hdc, hac):
    tmp = [[sum(_COS[u][x] * blk[y * 8 + x] for x in range(8)) for u in range(8)] for y in range(8)]
    coef = [0] * 64
    for v in range(8):
        cv = _COS[v]
        for u in range(8):
            coef[v * 8 + u] = sum(cv[y] * tmp[y][u] for y in range(8))
    zz = [int(round(coef[ZZ[i]] / q[ZZ[i]])) for i in range(64)]
    d = zz[0] - prev
    n = _cat(d)
    bw.put(*hdc[n])
    if n:
        bw.put(d if d > 0 else d + (1 << n) - 1, n)
    run = 0
    for i in range(1, 64):
        c = zz[i]
        if c == 0:
            run += 1; continue
        while run > 15:
            bw.put(*hac[0xF0]); run -= 16
        n = _cat(c)
        bw.put(*hac[(run << 4) | n]); bw.put(c if c > 0 else c + (1 << n) - 1, n)
        run = 0
    if run:
        bw.put(*hac[0x00])
    return zz[0]


def jpeg(canvas, quality=80, app1=b""):
    w, h = canvas.w, canvas.h
    ql, qc = _scale_q(QL, quality), _scale_q(QC, quality)
    Y = [0.0] * (w * h); Cb = [0.0] * (w * h); Cr = [0.0] * (w * h)
    px = canvas.px
    for i in range(w * h):
        r, g, b = px[3 * i], px[3 * i + 1], px[3 * i + 2]
        Y[i] = 0.299 * r + 0.587 * g + 0.114 * b - 128
        Cb[i] = -0.168736 * r - 0.331264 * g + 0.5 * b
        Cr[i] = 0.5 * r - 0.418688 * g - 0.081312 * b
    def sub(P, x0, y0):   # 16x16 -> 8x8 average
        out = []
        for y in range(8):
            for x in range(8):
                s = 0.0
                for dy in (0, 1):
                    for dx in (0, 1):
                        xx, yy = min(w - 1, x0 + 2 * x + dx), min(h - 1, y0 + 2 * y + dy)
                        s += P[yy * w + xx]
                out.append(s / 4)
        return out
    def blk(P, x0, y0):
        return [P[min(h - 1, y0 + y) * w + min(w - 1, x0 + x)] for y in range(8) for x in range(8)]
    bw = _Bits(); py = pcb = pcr = 0
    for my in range(0, h, 16):
        for mx in range(0, w, 16):
            for oy in (0, 8):
                for ox in (0, 8):
                    py = _block(bw, blk(Y, mx + ox, my + oy), ql, py, HDC_L, HAC_L)
            pcb = _block(bw, sub(Cb, mx, my), qc, pcb, HDC_C, HAC_C)
            pcr = _block(bw, sub(Cr, mx, my), qc, pcr, HDC_C, HAC_C)
    bw.flush()
    o = bytearray(b"\xff\xd8") + app1
    for tid, q in ((0, ql), (1, qc)):
        o += b"\xff\xdb" + struct.pack(">HB", 67, tid) + bytes(q[ZZ[i]] for i in range(64))
    o += b"\xff\xc0" + struct.pack(">HBHHB", 17, 8, h, w, 3) + bytes([1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1])
    for cls_id, bits, vals in ((0x00, BITS_DC_L, VAL_DC), (0x10, BITS_AC_L, VAL_AC_L), (0x01, BITS_DC_C, VAL_DC),
                               (0x11, BITS_AC_C, VAL_AC_C)):
        o += b"\xff\xc4" + struct.pack(">HB", 3 + 16 + len(vals), cls_id) + bytes(bits) + bytes(vals)
    o += b"\xff\xda" + struct.pack(">HB", 12, 3) + bytes([1, 0x00, 2, 0x11, 3, 0x11, 0, 63, 0])
    o += bw.out + b"\xff\xd9"
    return bytes(o)
