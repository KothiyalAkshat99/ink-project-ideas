#!/usr/bin/env python3
"""jpegprobe: QA-side helper (stdlib only) that reports what the claims desk would check on a redacted photo.

usage: python3 -I jpegprobe.py FILE.jpg [x y w h]
Prints: size, whether an EXIF GPS IFD is present, DateTimeOriginal, and (with a region) the mean luminance (0-255) of
the 8x8 luma blocks fully inside the region and of the whole image, from the DC coefficients (baseline JPEG, any
sampling). Progressive or arithmetic-coded files print `unsupported: <marker>`.
"""
import struct, sys


def exif_info(app1):
    if not app1.startswith(b"Exif\0\0"):
        return False, None
    t = app1[6:]
    le = t[:2] == b"II"
    E = "<" if le else ">"
    def ifd(off):
        n = struct.unpack(E + "H", t[off:off + 2])[0]
        out = {}
        for i in range(n):
            tag, typ, cnt, val = struct.unpack(E + "HHII", t[off + 2 + 12 * i: off + 14 + 12 * i])
            raw = t[off + 2 + 12 * i + 8: off + 14 + 12 * i]
            out[tag] = (typ, cnt, val, raw)
        return out
    i0 = ifd(struct.unpack(E + "I", t[4:8])[0])
    gps = 0x8825 in i0
    dto = None
    if 0x8769 in i0:
        ex = ifd(i0[0x8769][2])
        if 0x9003 in ex:
            typ, cnt, val, raw = ex[0x9003]
            dto = t[val:val + cnt].rstrip(b"\0").decode("ascii", "replace")
    return gps, dto


def probe(data, region=None):
    i, app1s, frame, huff, q, comps = 2, [], None, {}, {}, None
    assert data[:2] == b"\xff\xd8", "not a JPEG"
    while True:
        while data[i] != 0xFF:
            i += 1
        m = data[i + 1]
        if m == 0xFF:
            i += 1; continue
        ln = struct.unpack(">H", data[i + 2:i + 4])[0]
        seg = data[i + 4:i + 2 + ln]
        if m == 0xE1:
            app1s.append(seg)
        elif m in (0xC0, 0xC1):
            p, h, w, nc = struct.unpack(">BHHB", seg[:6])
            comps = [(seg[6 + 3 * k], seg[7 + 3 * k] >> 4, seg[7 + 3 * k] & 15, seg[8 + 3 * k]) for k in range(nc)]
            frame = (w, h)
        elif m in (0xC2, 0xC3, 0xC9, 0xCA, 0xCB):
            return {"unsupported": hex(m)}, app1s
        elif m == 0xC4:
            k = 0
            while k < len(seg):
                tc = seg[k]; bits = seg[k + 1:k + 17]; nv = sum(bits); vals = seg[k + 17:k + 17 + nv]
                code, idx, tab = 0, 0, {}
                for ln_ in range(1, 17):
                    for _ in range(bits[ln_ - 1]):
                        tab[(ln_, code)] = vals[idx]; code += 1; idx += 1
                    code <<= 1
                huff[tc] = tab; k += 17 + nv
        elif m == 0xDB:
            k = 0
            while k < len(seg):
                pq, tq = seg[k] >> 4, seg[k] & 15
                if pq:
                    q[tq] = struct.unpack(">64H", seg[k + 1:k + 129]); k += 129
                else:
                    q[tq] = tuple(seg[k + 1:k + 65]); k += 65
        elif m == 0xDD:
            return {"unsupported": "restart intervals"}, app1s
        elif m == 0xDA:
            ns = seg[0]
            sel = {seg[1 + 2 * k]: (seg[2 + 2 * k] >> 4, seg[2 + 2 * k] & 15) for k in range(ns)}
            scan_start = i + 2 + ln
            break
        i += 2 + ln
    # entropy-coded data with stuffing removed
    raw = bytearray(); j = scan_start
    while j < len(data) - 1:
        b = data[j]
        if b == 0xFF:
            nb = data[j + 1]
            if nb == 0:
                raw.append(0xFF); j += 2; continue
            if 0xD0 <= nb <= 0xD7:
                j += 2; continue
            break
        raw.append(b); j += 1
    pos = [0]
    def bit():
        p = pos[0]; pos[0] += 1
        return (raw[p >> 3] >> (7 - (p & 7))) & 1 if (p >> 3) < len(raw) else 1
    def bits(n):
        v = 0
        for _ in range(n):
            v = (v << 1) | bit()
        return v
    def decode(tab):
        code = 0
        for ln_ in range(1, 17):
            code = (code << 1) | bit()
            if (ln_, code) in tab:
                return tab[(ln_, code)]
        raise ValueError("bad huffman code")
    def ext(v, n):
        return v if n == 0 or v >= (1 << (n - 1)) else v - (1 << n) + 1
    w, h = frame
    hmax = max(c[1] for c in comps); vmax = max(c[2] for c in comps)
    mcux, mcuy = -(-w // (8 * hmax)), -(-h // (8 * vmax))
    pred = {c[0]: 0 for c in comps}
    ydc = {}
    yid = comps[0][0]
    for my in range(mcuy):
        for mx in range(mcux):
            for cid, hs, vs, tq in comps:
                td, ta = sel[cid]
                for by in range(vs):
                    for bx in range(hs):
                        n = decode(huff[td])
                        pred[cid] += ext(bits(n), n)
                        k = 1
                        while k < 64:
                            rs = decode(huff[0x10 | ta])
                            r, s = rs >> 4, rs & 15
                            if s == 0:
                                if r == 15:
                                    k += 16; continue
                                break
                            k += r; bits(s); k += 1
                        if cid == yid:
                            ydc[((my * vs + by), (mx * hs + bx))] = pred[cid] * q[tq][0]
    res = {"size": f"{w}x{h}"}
    lum = lambda dc: dc / 8 + 128
    allv = [lum(v) for (r, c), v in ydc.items() if (c + 1) * 8 <= w and (r + 1) * 8 <= h]
    res["image_mean"] = sum(allv) / len(allv)
    if region:
        x, y, rw, rh = region
        inside = [lum(v) for (r, c), v in ydc.items()
                  if c * 8 >= x and (c + 1) * 8 <= x + rw and r * 8 >= y and (r + 1) * 8 <= y + rh]
        res["region_blocks"] = len(inside)
        res["region_mean"] = sum(inside) / len(inside) if inside else float("nan")
    return res, app1s


def main():
    data = open(sys.argv[1], "rb").read()
    region = tuple(int(v) for v in sys.argv[2:6]) if len(sys.argv) >= 6 else None
    res, app1s = probe(data, region)
    gps, dto = False, None
    for a in app1s:
        g, d = exif_info(a) if a.startswith(b"Exif") else (False, None)
        gps = gps or g; dto = dto or d
    if "unsupported" in res:
        print("unsupported:", res["unsupported"])
    else:
        print("size:", res["size"])
        print("image_mean: %.1f" % res["image_mean"])
        if region:
            print("region_blocks:", res["region_blocks"])
            print("region_mean: %.1f" % res["region_mean"])
    print("gps:", "present" if gps else "absent")
    print("datetime_original:", dto or "absent")


if __name__ == "__main__":
    main()
