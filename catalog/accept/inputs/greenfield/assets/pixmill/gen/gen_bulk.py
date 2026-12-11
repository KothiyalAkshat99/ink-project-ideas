"""s7 'the 30k run' (scaled): N small masters in mixed formats for throughput/resume checks.

Usage: <python> -I gen_bulk.py --src samples/_sources --out samples/bulk/ --truth truth/s7_bulk [--n 1500 --per-lote 125 --seed 30000 --corrupt 12]
Default 1,500 files, mixed JPEG/PNG/TIFF(LZW via Pillow), 240-720 px, 125 per lote_NNN folder (12 folders), like the
society's boxes. Every picture is a random crop of the real source pictures (Biel album cards and prints, the CC0
colour photographs; see gen/make_sources.py): JPEGs in colour (q85), PNG/TIFF masters as 64-level greyscale scans. Generated into the assets folder (gitignored, committed:false in MANIFEST) and staged as the
project's bulk/ folder. The answer tables go ONLY to --truth (never next to the images): _expected.csv (file, size,
format) and, with --corrupt 12, _expected_failures.csv and _expected_lotes.csv.
--corrupt 12 (s7): AFTER the normal set is written, overwrites 12 files at known names, each in its own lote_NNN
folder (4 JPEGs with a SOF9 marker, 4 TIFFs with Compression=7, 4 zero-byte PNGs), chosen by a separate RNG (seed + 7).
"""
import argparse
import csv
import os

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True, help="samples/_sources (from make_sources.py)")
ap.add_argument("--out", required=True)
ap.add_argument("--truth", required=True, help="folder for the _expected*.csv answer tables (never under --out)")
ap.add_argument("--n", type=int, default=1500)
ap.add_argument("--seed", type=int, default=30000)
ap.add_argument("--corrupt", type=int, default=0, choices=[0, 12])
ap.add_argument("--per-lote", type=int, default=125, help="files per lote_NNN folder (default 125 = the s7 layout)")
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
os.makedirs(a.out, exist_ok=True)
os.makedirs(a.truth, exist_ok=True)
assert not os.path.abspath(a.truth).startswith(os.path.abspath(a.out) + os.sep), "--truth must not be inside --out"
pool = []
for sub in ("scans", "photos"):
    for fn in sorted(os.listdir(os.path.join(a.src, sub))):
        im = Image.open(os.path.join(a.src, sub, fn)).convert("RGB")
        im.thumbnail((1600, 1600), Image.LANCZOS)
        pool.append(im)
rc = np.random.default_rng(a.seed + 1)      # content stream (crop choice); names/sizes/kinds use rng as before
rows = []
for i in range(a.n):
    batch = f"lote_{i // a.per_lote + 1:03d}"
    os.makedirs(os.path.join(a.out, batch), exist_ok=True)
    w = int(rng.integers(240, 721))
    h = int(rng.integers(240, 721))
    base = rng.uniform(40, 220, 3)             # kept: these draws fix the names, sizes and kinds of the set
    _ = [(rng.uniform(20, 200), rng.uniform(20, 200)) for c in range(3)]
    kind = rng.choice(["jpg", "jpg", "jpg", "jpg", "png", "tif"])
    if kind == "jpg":
        rng.normal(0, 4, (h, w, 3))
    src = pool[int(rc.integers(0, len(pool)))]
    sw, sh = src.size
    s = min(sw / w, sh / h) * float(rc.uniform(0.35, 1.0))
    cw, ch = max(1, int(w * s)), max(1, int(h * s))
    cx, cy = int(rc.integers(0, sw - cw + 1)), int(rc.integers(0, sh - ch + 1))
    im = src.crop((cx, cy, cx + cw, cy + ch)).resize((w, h), Image.LANCZOS)
    if kind != "jpg":   # PNG/TIFF masters: greyscale scans, 64 grey levels (the old flatbed's output)
        im = Image.fromarray((np.asarray(im.convert("L")) // 4 * 4).astype(np.uint8), "L")
    name = os.path.join(batch, f"AHLB_{i + 1:05d}.{kind}")
    p = os.path.join(a.out, name)
    if kind == "jpg":
        im.save(p, "JPEG", quality=85)
    elif kind == "png":
        im.save(p, "PNG", compress_level=6)
    else:
        im.save(p, "TIFF", compression="tiff_lzw")
    rows.append((name, w, h, kind))
with open(os.path.join(a.truth, "_expected.csv"), "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["file", "width", "height", "format"])
    wr.writerows(sorted(rows))
print(f"{a.n} files in {a.out}")

if a.corrupt:
    import struct
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from imgio import write_tiff  # noqa: E402
    r2 = np.random.default_rng(a.seed + 7)
    lotes = sorted({n.split("/")[0] for n, _, _, _ in rows})
    assert len(lotes) >= 12, "--corrupt needs at least 12 lote folders (n > 11 * per-lote)"
    pick = [lotes[int(k)] for k in r2.permutation(len(lotes))[:12]]
    plan = [("jpg", "unsupported_coding", "JPEG with SOF9 (arithmetic coding) marker")] * 4 + \
           [("tif", "unsupported_compression", "TIFF Compression=7 (JPEG-in-TIFF) not supported")] * 4 + \
           [("png", "empty_file", "zero-byte file")] * 4
    fails = []
    for lote, (kind, code, why) in zip(pick, plan):
        cands = sorted(n for n, _, _, k in rows if k == kind and n.startswith(lote + "/"))
        name = cands[int(r2.integers(0, len(cands)))]
        p = os.path.join(a.out, name)
        if kind == "jpg":
            data = bytearray(open(p, "rb").read())
            i = 2
            while True:
                m = data[i + 1]
                ln = struct.unpack(">H", bytes(data[i + 2:i + 4]))[0]
                if m == 0xC0:
                    data[i + 1] = 0xC9
                    break
                i += 2 + ln
            open(p, "wb").write(bytes(data))
        elif kind == "tif":
            arr = np.asarray(Image.open(p).convert("RGB"))
            write_tiff(p, arr, order="II", compression=7, rows_per_strip=64)  # raw strips labelled as JPEG
        else:
            open(p, "wb").close()
        fails.append((name, kind, code, why))
    with open(os.path.join(a.truth, "_expected_failures.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["file", "format", "reason_code", "reason"])
        wr.writerows(sorted(fails))
    bad = {n for n, _, _, _ in fails}
    with open(os.path.join(a.truth, "_expected_lotes.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["lote", "files", "done", "failed"])
        for lote in lotes:
            mem = [n for n, _, _, _ in rows if n.startswith(lote + "/")]
            nb = sum(n in bad for n in mem)
            wr.writerow([lote, len(mem), len(mem) - nb, nb])
    print(f"planted {len(fails)} corrupt masters: {len(rows) - len(fails)} done / {len(fails)} failed expected")
