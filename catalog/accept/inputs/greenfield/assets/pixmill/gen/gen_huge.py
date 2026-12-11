"""s7 'the 1890 newspaper page': a huge 16-bit grayscale TIFF, written strip by strip (never in memory).

Usage: <python> -I gen_huge.py --out jornal_1890.tif [--width 10000 --height 7200 --seed 1890 --order MM]
Default 10000x7200, 144 MB (uncompressed, MM, 64-row strips; a broadsheet page at about 600 dpi). Generated into the
assets folder (gitignored, committed:false in MANIFEST) and staged as the project's bulk/ folder.
Prints the per-strip mean table path as truth (mean of each 1000x1000 block, 16-bit).
"""
import argparse
import struct

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--width", type=int, default=10000)
ap.add_argument("--height", type=int, default=7200)
ap.add_argument("--rps", type=int, default=64)
ap.add_argument("--order", default="MM", choices=["MM", "II"])
ap.add_argument("--seed", type=int, default=1890)
ap.add_argument("--truth", default=None, help="write block means CSV here (QA side only)")
a = ap.parse_args()
W, H, R = a.width, a.height, a.rps
E = ">" if a.order == "MM" else "<"
nstrips = (H + R - 1) // R
sbytes = [W * 2 * min(R, H - i * R) for i in range(nstrips)]
tags = []


def tag(t, typ, vals):
    tags.append((t, typ, vals))


tag(256, 4, [W]); tag(257, 4, [H]); tag(258, 3, [16]); tag(259, 3, [1]); tag(262, 3, [1])
tag(273, 4, None); tag(277, 3, [1]); tag(278, 4, [R]); tag(279, 4, sbytes)
tag(282, 5, [(400, 1)]); tag(283, 5, [(400, 1)]); tag(296, 3, [2])
n = len(tags)
ifd_off = 8
extra_off = ifd_off + 2 + 12 * n + 4
off_arr_pos = extra_off
cnt_arr_pos = off_arr_pos + 4 * nstrips
res_pos = cnt_arr_pos + 4 * nstrips
data_start = res_pos + 16
offsets = []
p = data_start
for s in sbytes:
    offsets.append(p)
    p += s
with open(a.out, "wb") as f:
    f.write((b"MM\x00*" if a.order == "MM" else b"II*\x00") + struct.pack(E + "I", ifd_off))
    f.write(struct.pack(E + "H", n))
    for t, typ, vals in tags:
        if t == 273:
            f.write(struct.pack(E + "HHII", t, 4, nstrips, off_arr_pos))
        elif t == 279:
            f.write(struct.pack(E + "HHII", t, 4, nstrips, cnt_arr_pos))
        elif t == 282:
            f.write(struct.pack(E + "HHII", t, 5, 1, res_pos))
        elif t == 283:
            f.write(struct.pack(E + "HHII", t, 5, 1, res_pos + 8))
        elif typ == 3:
            f.write(struct.pack(E + "HHI", t, 3, 1) + struct.pack(E + "H", vals[0]) + b"\x00\x00")
        else:
            f.write(struct.pack(E + "HHII", t, 4, 1, vals[0]))
    f.write(struct.pack(E + "I", 0))
    f.write(b"".join(struct.pack(E + "I", o) for o in offsets))
    f.write(b"".join(struct.pack(E + "I", s) for s in sbytes))
    f.write(struct.pack(E + "IIII", 400, 1, 400, 1))
    assert f.tell() == data_start
    # page layout: 8 columns of text-like line art, a masthead, a halftone engraving block, foxing gradient
    cols = 8
    margin = W // 40
    colw = (W - 2 * margin) // cols
    block_sums = {}
    for si in range(nstrips):
        y0 = si * R
        y1 = min(H, y0 + R)
        rng = np.random.default_rng(a.seed * 100003 + si)
        yy = np.arange(y0, y1)[:, None]
        xx = np.arange(W)[None, :]
        paper = 52000 - 9000 * ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) - 6000 * (yy / H)
        img = paper + rng.normal(0, 600, (y1 - y0, W))
        mast = yy < H // 12
        line = ((yy // 90) % 2 == 0) & ((yy % 90) < 55)
        incol = ((xx - margin) % colw) < (colw - 140)
        inpage = (xx > margin) & (xx < W - margin) & (yy > H // 10) & (yy < H - H // 30)
        words = (np.sin(xx * 0.37 + (yy // 90) * 1.7) + np.sin(xx * 0.051 + yy // 90)) > -0.6
        ink = line & incol & inpage & words & ~mast
        img = np.where(ink, 9000 + rng.normal(0, 900, img.shape), img)
        mrow = mast & (yy > H // 40) & (((xx // 400) % 3) != 2) & (xx > margin) & (xx < W - margin)
        img = np.where(mrow & ((yy // 300) % 2 == 0), 6000, img)
        en = (xx > W * 0.38) & (xx < W * 0.62) & (yy > H * 0.3) & (yy < H * 0.55)
        dots = (np.sin(xx * 0.6) * np.sin(yy * 0.6) + np.cos(xx * 0.0011 + yy * 0.0007)) > 0.1
        img = np.where(en, np.where(dots, 12000, 47000), img)
        img = np.clip(img, 0, 65535).astype(np.uint16)
        f.write(img.astype(E + "u2").tobytes())
        if a.truth:
            for bx in range(0, W, 1000):
                key = (y0 // 1000, bx // 1000)
                s = block_sums.get(key, [0, 0])
                blk = img[:, bx:bx + 1000]
                s[0] += int(blk.sum(dtype=np.int64))
                s[1] += blk.size
                block_sums[key] = s
if a.truth:
    with open(a.truth, "w") as t:
        t.write("block_row,block_col,mean16\n")
        for (r, c), (s, k) in sorted(block_sums.items()):
            t.write(f"{r},{c},{s / k:.3f}\n")
print(f"wrote {a.out}: {W}x{H} 16-bit gray, {sum(sbytes) / 1e9:.2f} GB pixel data, {nstrips} strips")
