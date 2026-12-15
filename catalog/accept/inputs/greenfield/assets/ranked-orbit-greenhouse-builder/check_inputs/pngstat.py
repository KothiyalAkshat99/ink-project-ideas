#!/usr/bin/env python3
"""QA measurer: decode a PNG (8-bit grey, grey+alpha, RGB, RGBA, palette; non-interlaced) and print its size, how many
distinct grey levels it shows, whether any coloured (non-grey) drawing is on it, and how many distinct hues are
used (12 hue bins; a bin counts when at least 200 pixels with channel spread > 60 fall in it).

usage: python3 pngstat.py FILE
Output: 'size W H', 'grey_levels N', 'colour_pixels N', 'overlay yes|no' (yes when >= 50 pixels have channel spread > 100),
'hues N'."""
import struct
import sys
import zlib

d = open(sys.argv[1], "rb").read()
assert d[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
i, idat, pal = 8, b"", None
while i < len(d):
    n = struct.unpack(">I", d[i:i + 4])[0]
    t = d[i + 4:i + 8]
    body = d[i + 8:i + 8 + n]
    if t == b"IHDR":
        w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", body)
    elif t == b"PLTE":
        pal = [body[k:k + 3] for k in range(0, len(body), 3)]
    elif t == b"IDAT":
        idat += body
    i += 12 + n
assert bd == 8 and il == 0, "only 8-bit non-interlaced PNG"
ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
raw = zlib.decompress(idat)
stride = w * ch
prev = bytearray(stride)
greys, colour = set(), 0
hue = [0] * 12
p = 0
for y in range(h):
    f = raw[p]; line = bytearray(raw[p + 1:p + 1 + stride]); p += 1 + stride
    for x in range(stride):
        a = line[x - ch] if x >= ch else 0
        b = prev[x]
        c = prev[x - ch] if x >= ch else 0
        if f == 1:
            line[x] = (line[x] + a) & 255
        elif f == 2:
            line[x] = (line[x] + b) & 255
        elif f == 3:
            line[x] = (line[x] + (a + b) // 2) & 255
        elif f == 4:
            pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
            line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
    for x in range(w):
        px = line[x * ch:(x + 1) * ch]
        if ct == 3:
            px = pal[px[0]]
        if ct in (0, 4):
            greys.add(px[0])
        else:
            r, g, bl = px[0], px[1], px[2]
            mx_, mn_ = max(r, g, bl), min(r, g, bl)
            if mx_ - mn_ > 100:
                colour += 1
            if mx_ - mn_ > 60:
                d_ = mx_ - mn_
                if mx_ == r:
                    hh = ((g - bl) / d_) % 6
                elif mx_ == g:
                    hh = (bl - r) / d_ + 2
                else:
                    hh = (r - g) / d_ + 4
                hue[int(hh * 2) % 12] += 1
            elif max(r, g, bl) - min(r, g, bl) < 8:
                greys.add((r + g + bl) // 3)
    prev = line
print("size %d %d" % (w, h))
print("grey_levels %d" % len(greys))
print("colour_pixels %d" % colour)
print("overlay %s" % ("yes" if colour >= 50 else "no"))
print("hues %d" % sum(1 for v in hue if v >= 200))
