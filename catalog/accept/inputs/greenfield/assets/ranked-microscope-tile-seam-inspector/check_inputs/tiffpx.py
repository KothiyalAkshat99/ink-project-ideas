#!/usr/bin/env python3
"""QA measurer: read a greyscale TIFF (8/16-bit, uncompressed, Deflate or PackBits; strips or tiles; first page) and
print its size and the values at the requested pixels.

usage: python3 tiffpx.py FILE x,y [x,y ...]
Output: 'size W H bits B' then one 'px x,y = v' per point."""
import struct
import sys
import zlib


def packbits(b):
    out, i = bytearray(), 0
    while i < len(b):
        n = b[i] if b[i] < 128 else b[i] - 256
        i += 1
        if n >= 0:
            out += b[i:i + n + 1]; i += n + 1
        elif n != -128:
            out += bytes([b[i]]) * (1 - n); i += 1
    return bytes(out)


def read(path):
    d = open(path, "rb").read()
    e = "<" if d[:2] == b"II" else ">"
    off = struct.unpack(e + "I", d[4:8])[0]
    n = struct.unpack(e + "H", d[off:off + 2])[0]
    tags = {}
    size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 16: 8}
    for k in range(n):
        tag, typ, cnt = struct.unpack(e + "HHI", d[off + 2 + 12 * k: off + 10 + 12 * k])
        raw = d[off + 10 + 12 * k: off + 14 + 12 * k]
        nb = size.get(typ, 1) * cnt
        if nb > 4:
            raw = d[struct.unpack(e + "I", raw)[0]:][:nb]
        fmt = {1: "B", 3: "H", 4: "I", 16: "Q"}.get(typ)
        tags[tag] = list(struct.unpack(e + fmt * cnt, raw[:size[typ] * cnt])) if fmt else raw
    w, h = tags[256][0], tags[257][0]
    bits = tags.get(258, [1])[0]
    comp = tags.get(259, [1])[0]
    pred = tags.get(317, [1])[0]
    bpp = bits // 8
    img = bytearray(w * h * bpp)
    def dec(b):
        if comp == 1:
            return b
        if comp in (8, 32946):
            return zlib.decompress(b)
        if comp == 32773:
            return packbits(b)
        raise SystemExit("unsupported compression %d" % comp)
    def unpred(buf, cw, ch):
        if pred != 2:
            return buf
        a = bytearray(buf)
        for r in range(ch):
            for c in range(1, cw):
                i, j = (r * cw + c) * bpp, (r * cw + c - 1) * bpp
                v = (int.from_bytes(a[i:i + bpp], "little" if e == "<" else "big") +
                     int.from_bytes(a[j:j + bpp], "little" if e == "<" else "big")) % (1 << bits)
                a[i:i + bpp] = v.to_bytes(bpp, "little" if e == "<" else "big")
        return bytes(a)
    if 322 in tags:   # tiles
        tw, th = tags[322][0], tags[323][0]
        offs, cnts = tags[324], tags[325]
        across = (w + tw - 1) // tw
        for k, (o, c) in enumerate(zip(offs, cnts)):
            buf = unpred(dec(d[o:o + c]), tw, th)
            ty, tx = divmod(k, across)
            for r in range(th):
                y = ty * th + r
                if y >= h:
                    break
                cw = min(tw, w - tx * tw)
                img[(y * w + tx * tw) * bpp:(y * w + tx * tw + cw) * bpp] = buf[r * tw * bpp:(r * tw + cw) * bpp]
    else:
        rps = tags.get(278, [h])[0]
        pos = 0
        for o, c in zip(tags[273], tags[279]):
            buf = dec(d[o:o + c])
            rows = min(rps, h - pos // (w * bpp))
            buf = unpred(buf[:rows * w * bpp], w, rows)
            img[pos:pos + len(buf)] = buf
            pos += len(buf)
    return w, h, bits, bytes(img), e


w, h, bits, img, e = read(sys.argv[1])
bpp = bits // 8
print("size %d %d bits %d" % (w, h, bits))
for p in sys.argv[2:]:
    x, y = (int(v) for v in p.split(","))
    if 0 <= x < w and 0 <= y < h:
        i = (y * w + x) * bpp
        print("px %d,%d = %d" % (x, y, int.from_bytes(img[i:i + bpp], "little" if e == "<" else "big")))
    else:
        print("px %d,%d = outside" % (x, y))
