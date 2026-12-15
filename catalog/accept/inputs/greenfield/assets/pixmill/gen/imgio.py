"""Hand-written PNG / TIFF / ICC writers for the pixmill asset set.

Pillow cannot force PNG filter types, write Adam7, write TIFF LZW with predictor 2 in big-endian 16-bit, or control
strip layout, so the odd containers are written here byte by byte. numpy only.
"""
import struct
import zlib

import numpy as np


# ---------------------------------------------------------------- PNG
def _chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = np.abs(p - a), np.abs(p - b), np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def _filter_rows(raw, bpp, filters):
    """raw: (h, rowbytes) uint8. filters: list of filter types cycled per row."""
    h, n = raw.shape
    out = bytearray()
    prev = np.zeros(n, dtype=np.int32)
    for y in range(h):
        cur = raw[y].astype(np.int32)
        left = np.concatenate([np.zeros(bpp, np.int32), cur[:-bpp]])
        upleft = np.concatenate([np.zeros(bpp, np.int32), prev[:-bpp]])
        ft = filters[y % len(filters)]
        if ft == 0:
            f = cur
        elif ft == 1:
            f = cur - left
        elif ft == 2:
            f = cur - prev
        elif ft == 3:
            f = cur - ((left + prev) >> 1)
        else:
            f = cur - _paeth(left, prev, upleft)
        out.append(ft)
        out += (f & 0xFF).astype(np.uint8).tobytes()
        prev = cur
    return bytes(out)


def _to_rows(arr, bitdepth):
    """arr (h, w, c) -> (h, rowbytes) big-endian sample bytes."""
    h, w, c = arr.shape
    if bitdepth == 16:
        b = arr.astype(">u2").tobytes()
        return np.frombuffer(b, np.uint8).reshape(h, w * c * 2)
    if bitdepth == 8:
        return arr.astype(np.uint8).reshape(h, w * c)
    # sub-byte (palette / gray 1,2,4)
    per = 8 // bitdepth
    rows = []
    for y in range(h):
        v = arr[y, :, 0].astype(np.uint8)
        pad = (-len(v)) % per
        v = np.concatenate([v, np.zeros(pad, np.uint8)]).reshape(-1, per)
        byte = np.zeros(v.shape[0], np.uint16)
        for i in range(per):
            byte = (byte << bitdepth) | v[:, i]
        rows.append(byte.astype(np.uint8))
    return np.stack(rows)


ADAM7 = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]


def write_png(path, arr, colortype, bitdepth=8, filters=(0, 1, 2, 3, 4), interlace=False, palette=None, trns=None,
              extra_chunks=(), idat_split=None, level=6):
    """arr: (h, w, c) numpy. colortype 0 gray, 2 rgb, 3 palette (arr holds indices), 4 gray+alpha, 6 rgba."""
    h, w = arr.shape[:2]
    if arr.ndim == 2:
        arr = arr[:, :, None]
    c = arr.shape[2]
    bpp = max(1, c * bitdepth // 8)
    ihdr = struct.pack(">IIBBBBB", w, h, bitdepth, colortype, 0, 0, 1 if interlace else 0)
    if interlace:
        raw = b""
        for (x0, y0, dx, dy) in ADAM7:
            sub = arr[y0::dy, x0::dx]
            if sub.size == 0:
                continue
            raw += _filter_rows(_to_rows(sub, bitdepth), bpp, filters)
    else:
        raw = _filter_rows(_to_rows(arr, bitdepth), bpp, filters)
    comp = zlib.compress(raw, level)
    out = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
    for tag, data in extra_chunks:
        out += _chunk(tag, data)
    if palette is not None:
        out += _chunk(b"PLTE", bytes(np.asarray(palette, np.uint8).reshape(-1)))
    if trns is not None:
        out += _chunk(b"tRNS", bytes(trns))
    if idat_split:
        for i in range(0, len(comp), idat_split):
            out += _chunk(b"IDAT", comp[i:i + idat_split])
    else:
        out += _chunk(b"IDAT", comp)
    out += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(out)


# ---------------------------------------------------------------- TIFF
def lzw_encode(data):
    """TIFF LZW (MSB-first, early change), ClearCode 256, EOI 257."""
    out = bytearray()
    acc = 0
    nacc = 0

    def emit(code, width):
        nonlocal acc, nacc
        acc = (acc << width) | code
        nacc += width
        while nacc >= 8:
            nacc -= 8
            out.append((acc >> nacc) & 0xFF)
        acc &= (1 << nacc) - 1 if nacc else 0

    width = 9
    table = {bytes([i]): i for i in range(256)}
    nxt = 258  # libtiff's free_ent; the encoder widens one entry after the (early-change) decoder

    def grow():
        nonlocal nxt, width, table
        if nxt == 4094:
            emit(256, width)
            table = {bytes([i]): i for i in range(256)}
            nxt = 258
            width = 9
            return False
        nxt += 1
        if nxt > (1 << width) - 1:
            width += 1
        return True

    emit(256, width)
    w = b""
    for byte in data:
        wc = w + bytes([byte])
        if wc in table:
            w = wc
            continue
        emit(table[w], width)
        if nxt < 4094:
            table[wc] = nxt
        grow()
        w = bytes([byte])
    if w:
        emit(table[w], width)
        grow()
    emit(257, width)
    if nacc:
        out.append((acc << (8 - nacc)) & 0xFF)
    return bytes(out)


def packbits_encode(data):
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        j = i
        while j + 1 < n and data[j + 1] == data[i] and j - i < 127:
            j += 1
        if j > i:
            out.append((257 - (j - i + 1)) & 0xFF)
            out.append(data[i])
            i = j + 1
        else:
            j = i
            while j < n and j - i < 128 and not (j + 2 < n and data[j] == data[j + 1] == data[j + 2]):
                j += 1
            out.append(j - i - 1)
            out += data[i:j]
            i = j
    return bytes(out)


def write_tiff(path, arr, bits=8, order="II", compression=1, predictor=1, rows_per_strip=None, extra_alpha=None,
               photometric=None, icc=None, orientation=None, dpi=None, description=None, software=None,
               datetime=None, planar=1):
    """arr: (h, w, c). compression 1 none, 5 LZW, 32773 PackBits. predictor 2 = horizontal differencing."""
    if arr.ndim == 2:
        arr = arr[:, :, None]
    h, w, c = arr.shape
    E = "<" if order == "II" else ">"
    dt = np.dtype(E + ("u2" if bits == 16 else "u1"))
    rps = rows_per_strip or h
    if photometric is None:
        photometric = 2 if c >= 3 else 1
    strips = []
    for y0 in range(0, h, rps):
        blk = arr[y0:y0 + rps].astype(np.int64)
        if predictor == 2:
            d = blk.copy()
            d[:, 1:, :] = blk[:, 1:, :] - blk[:, :-1, :]
            d &= (1 << bits) - 1
            blk = d
        raw = blk.astype(dt).tobytes()
        if compression == 5:
            raw = lzw_encode(raw)
        elif compression == 32773:
            # PackBits per row
            rb = w * c * dt.itemsize
            raw = b"".join(packbits_encode(raw[i:i + rb]) for i in range(0, len(raw), rb))
        strips.append(raw)
    entries = []  # (tag, type, count, value-bytes)

    def add(tag, typ, vals):
        fmt = {3: "H", 4: "I", 5: "II", 2: "s", 7: "s"}[typ]
        if typ in (2, 7):
            data = vals if isinstance(vals, bytes) else vals.encode("latin-1") + b"\x00"
            entries.append((tag, typ, len(data), data))
            return
        if typ == 5:
            data = b"".join(struct.pack(E + "II", *v) for v in vals)
            entries.append((tag, typ, len(vals), data))
            return
        data = b"".join(struct.pack(E + fmt, v) for v in vals)
        entries.append((tag, typ, len(vals), data))

    add(256, 4, [w])
    add(257, 4, [h])
    add(258, 3, [bits] * c)
    add(259, 3, [compression])
    add(262, 3, [photometric])
    if description:
        add(270, 2, description)
    add(273, 4, [0] * len(strips))  # patched later
    if orientation:
        add(274, 3, [orientation])
    add(277, 3, [c])
    add(278, 4, [rps])
    add(279, 4, [len(s) for s in strips])
    if dpi:
        add(282, 5, [(dpi, 1)])
        add(283, 5, [(dpi, 1)])
    add(284, 3, [planar])
    if dpi:
        add(296, 3, [2])
    if software:
        add(305, 2, software)
    if datetime:
        add(306, 2, datetime)
    if predictor != 1:
        add(317, 3, [predictor])
    if extra_alpha is not None:
        add(338, 3, [extra_alpha])
    if icc:
        add(34675, 7, icc)
    entries.sort(key=lambda e: e[0])
    hdr = (b"II*\x00" if order == "II" else b"MM\x00*") + struct.pack(E + "I", 8)
    ifd_size = 2 + 12 * len(entries) + 4
    data_off = 8 + ifd_size
    blobs = bytearray()
    placed = {}
    for e in entries:
        if len(e[3]) > 4:
            if (data_off + len(blobs)) % 2:
                blobs.append(0)
            placed[e[0]] = data_off + len(blobs)
            blobs += e[3]
    strip_off = data_off + len(blobs)
    offs = []
    pos = strip_off
    for s in strips:
        offs.append(pos)
        pos += len(s) + (len(s) % 2)
    # patch strip offsets
    so = b"".join(struct.pack(E + "I", o) for o in offs)
    for i, e in enumerate(entries):
        if e[0] == 273:
            entries[i] = (273, 4, len(offs), so)
            if len(so) > 4:
                blobs[placed[273] - data_off:placed[273] - data_off + len(so)] = so
    ifd = struct.pack(E + "H", len(entries))
    for tag, typ, cnt, data in entries:
        if len(data) > 4:
            ifd += struct.pack(E + "HHII", tag, typ, cnt, placed[tag])
        else:
            ifd += struct.pack(E + "HHI", tag, typ, cnt) + data.ljust(4, b"\x00")
    ifd += struct.pack(E + "I", 0)
    with open(path, "wb") as f:
        f.write(hdr + ifd + bytes(blobs))
        for s in strips:
            f.write(s)
            if len(s) % 2:
                f.write(b"\x00")


# ---------------------------------------------------------------- ICC v2 matrix/TRC profile
def _s15(v):
    return struct.pack(">i", int(round(v * 65536)))


def _xyz(x, y, z):
    return b"XYZ " + b"\x00" * 4 + _s15(x) + _s15(y) + _s15(z)


def _desc(text):
    t = text.encode("ascii") + b"\x00"
    return b"desc" + b"\x00" * 4 + struct.pack(">I", len(t)) + t + b"\x00" * 4 + b"\x00" * 4 + b"\x00" * 2 + b"\x00" + b"\x00" * 67


def _text(text):
    return b"text" + b"\x00" * 4 + text.encode("ascii") + b"\x00"


def _curv(gamma):
    return b"curv" + b"\x00" * 4 + struct.pack(">I", 1) + struct.pack(">H", int(round(gamma * 256)))


def icc_matrix_profile(desc, rxyz, gxyz, bxyz, gamma, wtpt=(0.9642, 1.0, 0.8249)):
    tags = [(b"desc", _desc(desc)), (b"cprt", _text("No copyright, use freely")), (b"wtpt", _xyz(*wtpt)),
            (b"rXYZ", _xyz(*rxyz)), (b"gXYZ", _xyz(*gxyz)), (b"bXYZ", _xyz(*bxyz)),
            (b"rTRC", _curv(gamma)), (b"gTRC", _curv(gamma)), (b"bTRC", _curv(gamma))]
    n = len(tags)
    off = 128 + 4 + 12 * n
    table = struct.pack(">I", n)
    body = b""
    for sig, data in tags:
        while (off + len(body)) % 4:
            body += b"\x00"
        table += sig + struct.pack(">II", off + len(body), len(data))
        body += data
    size = 128 + len(table) + len(body)
    header = struct.pack(">I", size) + b"none" + bytes([2, 0x10, 0, 0]) + b"mntrRGB XYZ " + \
        struct.pack(">HHHHHH", 2024, 1, 1, 0, 0, 0) + b"acsp" + b"\x00" * 4 + struct.pack(">I", 0) + b"\x00" * 8 + \
        b"\x00" * 8 + struct.pack(">I", 0) + _s15(0.9642) + _s15(1.0) + _s15(0.8249) + b"\x00" * 4 + b"\x00" * 16 + \
        b"\x00" * 28
    assert len(header) == 128, len(header)
    return header + table + body


ADOBE_RGB = dict(rxyz=(0.60974, 0.31111, 0.01947), gxyz=(0.20528, 0.62567, 0.06087),
                 bxyz=(0.14919, 0.06322, 0.74457), gamma=563 / 256)
PROPHOTO = dict(rxyz=(0.7977, 0.2880, 0.0), gxyz=(0.1352, 0.7119, 0.0), bxyz=(0.0313, 0.0001, 0.8249), gamma=1.8)
