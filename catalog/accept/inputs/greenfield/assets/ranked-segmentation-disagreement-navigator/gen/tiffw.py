"""Minimal little-endian TIFF writer (stdlib): single-strip grayscale images and tiled deflate images."""
import struct, zlib

TYPES = {"B": (1, 1), "A": (2, 1), "H": (3, 2), "I": (4, 4), "R": (5, 8)}


def _ifd(entries, data_start):
    """entries: list of (tag, type, values). Returns (ifd bytes, extra bytes) laid out at data_start."""
    entries = sorted(entries)
    n = len(entries)
    ifd_len = 2 + 12 * n + 4
    extra = bytearray()
    out = bytearray(struct.pack("<H", n))
    for tag, typ, vals in entries:
        code, size = TYPES[typ]
        if typ == "A":
            raw = vals.encode("utf-8") + b"\0"
            count = len(raw)
        elif typ == "R":
            raw = b"".join(struct.pack("<II", a, b) for a, b in vals)
            count = len(vals)
        else:
            raw = b"".join(struct.pack("<" + typ, v) for v in vals)
            count = len(vals)
        if len(raw) <= 4:
            out += struct.pack("<HHI", tag, code, count) + raw.ljust(4, b"\0")
        else:
            off = data_start + ifd_len + len(extra)
            out += struct.pack("<HHII", tag, code, count, off)
            extra += raw
            if len(extra) % 2:
                extra += b"\0"
    out += struct.pack("<I", 0)
    return bytes(out), bytes(extra)


def write_strip(path, width, height, bits, pixels, description=None, res=None):
    """pixels: bytes of width*height samples, little endian, unsigned."""
    hdr = b"II*\0" + struct.pack("<I", 8 + len(pixels))
    entries = [(256, "I", [width]), (257, "I", [height]), (258, "H", [bits]), (259, "H", [1]), (262, "H", [1]),
               (273, "I", [8]), (277, "H", [1]), (278, "I", [height]), (279, "I", [len(pixels)]), (339, "H", [1])]
    if description:
        entries.append((270, "A", description))
    if res:
        entries += [(282, "R", [res]), (283, "R", [res]), (296, "H", [1])]
    ifd, extra = _ifd(entries, 8 + len(pixels))
    with open(path, "wb") as f:
        f.write(hdr + pixels + ifd + extra)


def write_tiled(path, width, height, bits, tile, tiles, description=None, res=None):
    """tiles: list (row-major) of already-deflated tile byte strings."""
    body = bytearray()
    offs, counts = [], []
    for t in tiles:
        offs.append(8 + len(body))
        counts.append(len(t))
        body += t
        if len(body) % 2:
            body += b"\0"
    hdr = b"II*\0" + struct.pack("<I", 8 + len(body))
    entries = [(256, "I", [width]), (257, "I", [height]), (258, "H", [bits]), (259, "H", [8]), (262, "H", [1]),
               (277, "H", [1]), (322, "H", [tile]), (323, "H", [tile]), (324, "I", offs), (325, "I", counts), (339, "H", [1])]
    if description:
        entries.append((270, "A", description))
    if res:
        entries += [(282, "R", [res]), (283, "R", [res]), (296, "H", [1])]
    ifd, extra = _ifd(entries, 8 + len(body))
    with open(path, "wb") as f:
        f.write(hdr)
        f.write(body)
        f.write(ifd + extra)
