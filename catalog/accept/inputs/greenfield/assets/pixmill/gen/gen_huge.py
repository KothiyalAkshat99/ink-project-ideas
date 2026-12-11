"""s7 'the 1890 newspaper': a huge 16-bit grayscale TIFF of a two-page spread, written strip by strip.

Usage: <python> -I gen_huge.py --src samples/_sources/jornal --out jornal_1890.tif [--width 10000 --height 7200 --seed 1890 --order MM]
Default 10000x7200, 144 MB (uncompressed, MM, 64-row strips). The picture is the real spread of pages 3-4 of
"A Estação, Jornal Illustrado para a Familia", 31 July 1890 (public domain; gen/make_sources.py extracts the two page
scans from the PDF), laid on a flatbed lid as a 16-bit re-scan would be: each page resampled (bicubic, float) to 95 %
of the height, a soft gutter shadow, sensor noise per strip (seeded). Generated into the assets folder (gitignored,
committed:false in MANIFEST) and staged as the project's bulk/ folder.
Prints the per-strip mean table path as truth (mean of each 1000x1000 block, 16-bit).
"""
import argparse
import struct

import os

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--src", required=True, help="folder with pagina_3.jpg and pagina_4.jpg (from make_sources.py)")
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
    # the spread: two real page scans side by side on the scanner lid, resampled in float to keep 16-bit tones
    pages = [Image.open(os.path.join(a.src, f"pagina_{k}.jpg")).convert("L") for k in (3, 4)]
    ph = int(round(H * 0.95))
    pws = [int(round(pg.width * ph / pg.height)) for pg in pages]
    x0 = (W - sum(pws)) // 2
    y0 = (H - ph) // 2
    base = np.empty((H, W), np.float32)
    yy_all = np.arange(H, dtype=np.float32)[:, None] / H
    xx_all = np.arange(W, dtype=np.float32)[None, :] / W
    base[:] = 61000 - 2500 * (xx_all - 0.5) ** 2 - 1500 * yy_all            # lid, slightly uneven light
    x = x0
    for pg, pw in zip(pages, pws):
        pf = np.asarray(Image.fromarray(np.asarray(pg, np.float32), "F").resize((pw, ph), Image.BICUBIC), np.float32)
        base[y0:y0 + ph, x:x + pw] = np.clip(pf, 0, 255) * 257.0
        x += pw
    gut = x0 + pws[0]
    base *= (1.0 - 0.28 * np.exp(-((np.arange(W, dtype=np.float32) - gut) / (W * 0.01)) ** 2))[None, :]
    del pages
    block_sums = {}
    for si in range(nstrips):
        y0s = si * R
        y1 = min(H, y0s + R)
        rng = np.random.default_rng(a.seed * 100003 + si)
        img = base[y0s:y1] + rng.normal(0, 300, (y1 - y0s, W))
        y0 = y0s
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
