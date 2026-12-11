#!/usr/bin/env python3
"""Graça's PNG checker (stdlib only). Reads a non-interlaced or Adam7 PNG and prints facts as key=value lines.

  pxcheck.py OUT.png                      width, height, channels, bits, pixel_sha256, mean_cN/min_cN/max_cN
  pxcheck.py OUT.png --diff OTHER.png     max_abs, rmse, psnr_db (same size and channels required)
  pxcheck.py OUT.png --region x,y,w,h     region_mean_cN over the box
  pxcheck.py OUT.png --steps              max_step_row / max_step_col (largest jump between neighbours)
  pxcheck.py OUT.png --only KEY           print only that value

pixel_sha256 is the sha256 of the decoded samples in row-major order, channel-interleaved; palette is expanded to
RGB(A); 16-bit samples are written little-endian (two bytes each)."""
import hashlib
import math
import struct
import sys
import zlib

CH = {0: 1, 2: 3, 3: 3, 4: 2, 6: 4}


def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a PNG: " + path)
    pos, idat, plte, trns = 8, [], None, None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", body)
        elif typ == b"PLTE":
            plte = body
        elif typ == b"tRNS":
            trns = body
        elif typ == b"IDAT":
            idat.append(body)
        elif typ == b"IEND":
            break
    raw = zlib.decompress(b"".join(idat))
    nch = CH[ct]
    bpp_bits = bd * (1 if ct == 3 else nch)
    passes = [(0, 0, 1, 1)] if il == 0 else [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]
    full = [[None] * w for _ in range(h)]
    off = 0
    for x0, y0, dx, dy in passes:
        pw = (w - x0 + dx - 1) // dx if w > x0 else 0
        ph = (h - y0 + dy - 1) // dy if h > y0 else 0
        if pw == 0 or ph == 0:
            continue
        stride = (pw * bpp_bits + 7) // 8
        bpp = max(1, bpp_bits // 8)
        prev = bytearray(stride)
        for r in range(ph):
            ft = raw[off]
            line = bytearray(raw[off + 1:off + 1 + stride])
            off += 1 + stride
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                if ft == 1:
                    line[i] = (line[i] + a) & 255
                elif ft == 2:
                    line[i] = (line[i] + b) & 255
                elif ft == 3:
                    line[i] = (line[i] + (a + b) // 2) & 255
                elif ft == 4:
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            prev = line
            if bd == 16:
                vals = list(struct.unpack(">%dH" % (pw * nch), bytes(line)))
            elif bd == 8:
                vals = list(line)
            else:
                per = 8 // bd
                mask = (1 << bd) - 1
                vals = [(line[k // per] >> (8 - bd * (k % per + 1))) & mask for k in range(pw * (1 if ct == 3 else nch))]
            y = y0 + r * dy
            if ct == 3:
                for k in range(pw):
                    idx = vals[k]
                    px = list(plte[idx * 3:idx * 3 + 3])
                    if trns is not None:
                        px.append(trns[idx] if idx < len(trns) else 255)
                    full[y][x0 + k * dx] = px
            else:
                for k in range(pw):
                    full[y][x0 + k * dx] = vals[k * nch:(k + 1) * nch]
    if ct == 3:
        nch = 4 if trns is not None else 3
        bd = 8
    elif ct == 0 and bd < 8:
        bd = 8
    return w, h, nch, bd, full


def main(argv):
    path = argv[0]
    w, h, nch, bd, px = read_png(path)
    out = {"width": w, "height": h, "channels": nch, "bits": bd}
    fmt = "<%dH" % nch if bd == 16 else None
    hs = hashlib.sha256()
    for row in px:
        if fmt:
            hs.update(b"".join(struct.pack(fmt, *p) for p in row))
        else:
            hs.update(bytes(v for p in row for v in p))
    out["pixel_sha256"] = hs.hexdigest()
    for c in range(nch):
        col = [p[c] for row in px for p in row]
        out["mean_c%d" % c] = "%.3f" % (sum(col) / len(col))
        out["min_c%d" % c] = min(col)
        out["max_c%d" % c] = max(col)
    if "--diff" in argv:
        w2, h2, n2, b2, px2 = read_png(argv[argv.index("--diff") + 1])
        if (w2, h2, n2) != (w, h, nch):
            raise SystemExit("size/channels differ: %dx%dx%d vs %dx%dx%d" % (w, h, nch, w2, h2, n2))
        mx, sse, n = 0, 0, 0
        for r1, r2 in zip(px, px2):
            for p1, p2 in zip(r1, r2):
                for a, b in zip(p1, p2):
                    d = abs(a - b)
                    mx = max(mx, d)
                    sse += d * d
                    n += 1
        mse = sse / n
        peak = 65535 if bd == 16 else 255
        out["max_abs"] = mx
        out["rmse"] = "%.6f" % math.sqrt(mse)
        out["psnr_db"] = "inf" if mse == 0 else "%.4f" % (10 * math.log10(peak * peak / mse))
    if "--region" in argv:
        x, y, rw, rh = (int(v) for v in argv[argv.index("--region") + 1].split(","))
        for c in range(nch):
            col = [px[yy][xx][c] for yy in range(y, y + rh) for xx in range(x, x + rw)]
            out["region_mean_c%d" % c] = "%.3f" % (sum(col) / len(col))
    if "--steps" in argv:
        sr = max((abs(row[i][c] - row[i - 1][c]) for row in px for i in range(1, w) for c in range(nch)), default=0)
        sc = max((abs(px[j][i][c] - px[j - 1][i][c]) for j in range(1, h) for i in range(w) for c in range(nch)), default=0)
        out["max_step_row"], out["max_step_col"] = sr, sc
    if "--only" in argv:
        print(out[argv[argv.index("--only") + 1]])
        return
    for k, v in out.items():
        print("%s=%s" % (k, v))


if __name__ == "__main__":
    main(sys.argv[1:])
