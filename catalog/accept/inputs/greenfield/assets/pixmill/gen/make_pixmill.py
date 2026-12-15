"""Build pixmill's masters/ folder (s1-s6, s8-s10) + truth/ from the downloaded PD sources and synthetic charts.

Usage: <python> -I gen/make_pixmill.py --src samples/_sources --out samples/masters --truth truth [--seed 1890]
Needs numpy + Pillow. Deterministic for a given seed. s7 bulk/huge inputs come from gen_bulk.py / gen_huge.py.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import struct
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFile, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgio import ADOBE_RGB, PROPHOTO, icc_matrix_profile, write_png, write_tiff  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--truth", required=True)
ap.add_argument("--seed", type=int, default=1890)
args = ap.parse_args()
rng = np.random.default_rng(args.seed)
SRC, OUT, TRUTH = args.src, args.out, args.truth
os.makedirs(TRUTH, exist_ok=True)

INFO = []      # truth rows for `pixmill info`
PIX = []       # pixel hashes of the canonical decode
NOTES = {}


def src(name):
    for sub in ("scans", "photos"):
        p = os.path.join(SRC, sub, name)
        if os.path.exists(p):
            return Image.open(p)
    raise FileNotFoundError(name)


def photo(name, maxside, mode="RGB"):
    im = src(name).convert(mode)
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    return im


def sepia(im, tone=(1.07, 0.98, 0.80)):
    g = np.asarray(im.convert("L"), np.float64) / 255.0
    rgb = np.stack([np.clip(g * t, 0, 1) for t in tone], -1)
    return rgb


def d(sess):
    p = os.path.join(OUT, sess)
    os.makedirs(p, exist_ok=True)
    return p


def rel(p):
    return os.path.relpath(p, OUT)


def h(arr):
    a = np.ascontiguousarray(arr)
    if a.dtype == np.uint16:
        a = a.astype("<u2")
    return hashlib.sha256(a.tobytes()).hexdigest()


def info(path, fmt, w, hgt, ch, bits, colour, orient=1, icc="", dpi="", note=""):
    INFO.append(dict(file=rel(path), format=fmt, width=w, height=hgt, channels=ch, bits=bits, colour=colour,
                     orientation=orient, icc=icc, dpi=dpi, note=note))


def pix(path, arr, exact=True, note=""):
    if arr.ndim == 2:
        arr = arr[:, :, None]
    PIX.append(dict(file=rel(path), shape="x".join(map(str, arr.shape)), dtype=str(arr.dtype), sha256=h(arr),
                    exact="yes" if exact else "ref-decode(Pillow/libjpeg-turbo) +-1", note=note))


def fit_inside(w, hh, box):
    s = min(box / w, box / hh, 1.0)
    return max(1, int(np.floor(w * s + 0.5))), max(1, int(np.floor(hh * s + 0.5)))


# ------------------------------------------------------------------ s1: TIFF + PNG masters (8-bit sRGB-ish)
S1 = d("s1")
albums = [f"album_{i:02d}.jpg" for i in range(1, 13)]
kod = ["foto_01.png", "foto_02.png", "foto_03.png", "foto_04.png", "foto_05.png", "foto_06.png", "foto_07.png",
       "foto_08.png", "foto_09.png", "foto_10.png", "foto_11.png", "foto_12.png"]

pngs = []
a = np.asarray(photo(albums[1], 1024))
p = f"{S1}/BHL-0001_postal_ribeira.png"; write_png(p, a, 2, 8, filters=(0, 1, 2, 3, 4)); pngs.append((p, a, 2, 8, "rgb"))
a = np.asarray(photo(kod[0], 768))
p = f"{S1}/BHL-0002_porta_vermelha.png"; write_png(p, a, 2, 8, filters=(4, 3, 2, 1, 0, 4, 4)); pngs.append((p, a, 2, 8, "rgb"))
a = np.asarray(photo(albums[4], 900))
p = f"{S1}/BHL-0003_ponte_entrelacado.png"; write_png(p, a, 2, 8, interlace=True); pngs.append((p, a, 2, 8, "rgb"))
a = np.asarray(photo(kod[8], 768, "L"))
p = f"{S1}/BHL-0004_farol_cinza_entrelacado.png"; write_png(p, a, 0, 8, interlace=True, filters=(1, 4)); pngs.append((p, a, 0, 8, "gray"))
# palette + tRNS (postcard logo with transparent corners)
pim = photo(kod[10], 600).quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
idx = np.asarray(pim).copy()
idx[:40, :40] = 63
pal = np.array(pim.getpalette()[:64 * 3], np.uint8).reshape(64, 3)
trns = [255] * 63 + [0]
p = f"{S1}/BHL-0005_carimbo_paleta.png"; write_png(p, idx[:, :, None], 3, 8, palette=pal, trns=trns)
rgba = np.concatenate([pal[idx], np.array(trns, np.uint8)[idx][:, :, None]], -1)
pngs.append((p, rgba, 3, 8, "palette+tRNS"))
# 4-bit palette
pim = photo(albums[6], 700).convert("L").quantize(16)
idx = np.asarray(pim)
pal = np.array(pim.getpalette()[:16 * 3], np.uint8).reshape(16, 3)
p = f"{S1}/BHL-0006_igreja_16cores.png"; write_png(p, idx[:, :, None], 3, 4, palette=pal)
pngs.append((p, pal[idx], 3, 4, "palette"))
# gray + alpha
g = np.asarray(photo(albums[5], 800, "L"))
al = np.full_like(g, 255); al[:, :30] = 0; al[:, 30:60] = 128
p = f"{S1}/BHL-0007_bolsa_cinza_alfa.png"; write_png(p, np.stack([g, al], -1), 4, 8); pngs.append((p, np.stack([g, al], -1), 4, 8, "gray+alpha"))
# 16-bit gray / rgb read
g16 = (np.asarray(photo(albums[7], 900, "L"), np.uint16) * 257 + rng.integers(0, 200, (1,)).astype(np.uint16)) \
    .clip(0, 65535).astype(np.uint16)
p = f"{S1}/BHL-0008_hospital_16bit.png"; write_png(p, g16, 0, 16); pngs.append((p, g16, 0, 16, "gray"))
c16 = (np.asarray(photo(kod[5], 768), np.uint16) * 257).astype(np.uint16)
p = f"{S1}/BHL-0009_janelas_16bit.png"; write_png(p, c16, 2, 16, filters=(2, 4)); pngs.append((p, c16, 2, 16, "rgb"))
a = np.asarray(photo(kod[11], 768).convert("RGBA")).copy(); a[..., 3] = np.linspace(255, 64, a.shape[1]).astype(np.uint8)[None, :]
p = f"{S1}/BHL-0010_mural_rgba.png"; write_png(p, a, 6, 8); pngs.append((p, a, 6, 8, "rgba"))
a = np.asarray(photo(albums[9], 1000))
p = f"{S1}/BHL-0011_arrabaldes_idat_partido.png"; write_png(p, a, 2, 8, idat_split=8192); pngs.append((p, a, 2, 8, "rgb"))
a = np.asarray(photo(kod[9], 768))
phys = struct.pack(">IIB", 11811, 11811, 1)
text = b"Description\x00Celeiro vermelho, doacao familia Sousa"
p = f"{S1}/BHL-0012_celeiro_dpi300.png"; write_png(p, a, 2, 8, extra_chunks=[(b"pHYs", phys), (b"tEXt", text)])
pngs.append((p, a, 2, 8, "rgb"))
a = np.asarray(photo(kod[2], 640))
p = f"{S1}/BHL-0013_chapeus.PNG"; write_png(p, a, 2, 8, filters=(3,)); pngs.append((p, a, 2, 8, "rgb"))
for p, arr, ct, bd, col in pngs:
    hh, ww = arr.shape[:2]
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    info(p, "PNG", ww, hh, ch, bd, col, dpi="300" if "dpi300" in p else "")
    pix(p, arr, note="palette expanded to RGB(A)" if ct == 3 else "")

tifs = []
a = np.asarray(photo(albums[0], 1024)); p = f"{S1}/BHL-0101_douro_II.tif"
write_tiff(p, a, order="II", dpi=600, software="EPSON Scan"); tifs.append((p, a, "II none"))
a = np.asarray(photo(albums[2], 1024)); p = f"{S1}/BHL-0102_passeio_MM.tif"
write_tiff(p, a, order="MM", dpi=600, software="EPSON Scan"); tifs.append((p, a, "MM none"))
a = np.asarray(photo(albums[3], 960)); p = f"{S1}/BHL-0103_jardim_packbits.tif"
write_tiff(p, a, order="II", compression=32773, rows_per_strip=8); tifs.append((p, a, "II PackBits"))
a = np.asarray(photo(albums[10], 960)); p = f"{S1}/BHL-0104_massarelos_packbits_MM.tif"
write_tiff(p, a, order="MM", compression=32773, rows_per_strip=1); tifs.append((p, a, "MM PackBits rps1"))
a = np.asarray(photo(kod[6], 768)); p = f"{S1}/BHL-0105_tiras_16.tif"
write_tiff(p, a, order="II", rows_per_strip=16); tifs.append((p, a, "II strips16"))
a = np.asarray(photo(kod[7], 768)); p = f"{S1}/BHL-0106_tiras_37.tif"
write_tiff(p, a, order="II", rows_per_strip=37); tifs.append((p, a, "II strips37 (height%37!=0)"))
a = np.asarray(photo(kod[3], 768).convert("RGBA")).copy(); a[..., 3] = 255; a[:64, :, 3] = 0
p = f"{S1}/BHL-0107_barco_alfa_assoc.tif"
pre = a.astype(np.uint16); pre[..., :3] = (pre[..., :3] * pre[..., 3:4] + 127) // 255
write_tiff(p, pre.astype(np.uint8), order="II", extra_alpha=1); tifs.append((p, pre.astype(np.uint8), "II ExtraSamples=1 associated"))
a = np.asarray(photo(kod[4], 768).convert("RGBA")).copy(); a[..., 3] = np.linspace(0, 255, a.shape[0]).astype(np.uint8)[:, None]
p = f"{S1}/BHL-0108_janela_alfa.tif"; write_tiff(p, a, order="MM", extra_alpha=2); tifs.append((p, a, "MM ExtraSamples=2 unassociated"))
g = np.asarray(photo(albums[11], 1024, "L")); p = f"{S1}/BHL-0109_praia_cinza.tif"
write_tiff(p, g, order="II", compression=32773, rows_per_strip=64, dpi=400); tifs.append((p, g, "II gray PackBits"))
for p, arr, note in tifs:
    hh, ww = arr.shape[:2]
    ch = 1 if arr.ndim == 2 else arr.shape[2]
    info(p, "TIFF", ww, hh, ch, 8, {1: "gray", 3: "rgb", 4: "rgba"}[ch], dpi="600" if "EPSON" in note or "_II." in p or "_MM." in p else "", note=note)
    pix(p, arr, note=note)
NOTES["s1"] = f"{len(pngs)} PNG + {len(tifs)} TIFF masters"

# expected fit-inside sizes for s1 recipes
with open(f"{TRUTH}/s1_fit_inside.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "box", "out_w", "out_h", "rule"])
    for r in INFO:
        for box in (300, 800, 2000):
            ow, oh = fit_inside(int(r["width"]), int(r["height"]), box)
            w.writerow([r["file"], box, ow, oh, "scale=min(box/w,box/h,1); round half up; never upscale"])

# ------------------------------------------------------------------ s2: phone + scanner JPEGs
S2 = d("s2")


def exif_bytes(orientation=1, make="samsung", model="SM-A505FN", dt="2024:03:12 10:15:22", big_endian=False,
               thumb=None):
    E = ">" if big_endian else "<"
    ents0 = []
    mk = make.encode() + b"\x00"
    md = model.encode() + b"\x00"
    dtb = dt.encode() + b"\x00"
    ents0.append((0x010F, 2, len(mk), mk))
    ents0.append((0x0110, 2, len(md), md))
    ents0.append((0x0112, 3, 1, struct.pack(E + "H", orientation) + b"\x00\x00"))
    ents0.append((0x0132, 2, len(dtb), dtb))
    n0 = len(ents0)
    ifd0_off = 8
    ifd1_off_pos = None
    data_start = ifd0_off + 2 + 12 * n0 + 4
    blob = b""
    ifd = struct.pack(E + "H", n0)
    for tag, typ, cnt, val in ents0:
        if len(val) <= 4:
            ifd += struct.pack(E + "HHI", tag, typ, cnt) + val.ljust(4, b"\x00")
        else:
            ifd += struct.pack(E + "HHII", tag, typ, cnt, data_start + len(blob))
            blob += val
            if len(blob) % 2:
                blob += b"\x00"
    if thumb is not None:
        ifd1_off = data_start + len(blob)
        ifd += struct.pack(E + "I", ifd1_off)
        th_off = ifd1_off + 2 + 12 * 3 + 4
        ifd1 = struct.pack(E + "H", 3)
        ifd1 += struct.pack(E + "HHI", 0x0103, 3, 1) + struct.pack(E + "H", 6) + b"\x00\x00"
        ifd1 += struct.pack(E + "HHII", 0x0201, 4, 1, th_off)
        ifd1 += struct.pack(E + "HHII", 0x0202, 4, 1, len(thumb))
        ifd1 += struct.pack(E + "I", 0)
        blob += ifd1 + thumb
    else:
        ifd += struct.pack(E + "I", 0)
    hdr = (b"MM\x00*" if big_endian else b"II*\x00") + struct.pack(E + "I", 8)
    return b"Exif\x00\x00" + hdr + ifd + blob


def save_jpeg(path, im, **kw):
    buf = io.BytesIO()
    im.save(buf, "JPEG", **kw)
    data = buf.getvalue()
    with open(path, "wb") as f:
        f.write(data)
    return data


def ref_decode(path):
    im = Image.open(path)
    im.load()
    return np.asarray(im)


jp = []
crop_src = [photo(n, 1400) for n in (kod[0], kod[3], kod[9], kod[11], kod[6], albums[4], albums[8], kod[10])]
for i, (sub, tag) in enumerate([(0, "444"), (1, "422"), (2, "420"), (0, "444"), (1, "422"), (2, "420")]):
    im = crop_src[i]
    p = f"{S2}/IMG_2024031{i}_10{i}522_{tag}.jpg"
    save_jpeg(p, im, quality=88, subsampling=sub, exif=exif_bytes())
    jp.append((p, f"baseline {tag}", 1))
im = crop_src[2].resize((1001, 667), Image.LANCZOS)
p = f"{S2}/scan_familia_costa_1001x667.jpg"; save_jpeg(p, im, quality=90, subsampling=2, dpi=(300, 300)); jp.append((p, "odd size MCU padding", 1))
im = crop_src[5].convert("RGB").resize((999, 1333), Image.LANCZOS)
p = f"{S2}/scan_familia_costa_999x1333.jpg"; save_jpeg(p, im, quality=90, subsampling=1); jp.append((p, "odd size 4:2:2", 1))
p = f"{S2}/IMG_20240402_181102_dri4.jpg"; save_jpeg(p, crop_src[3], quality=85, restart_marker_blocks=4); jp.append((p, "DRI 4 MCUs", 1))
p = f"{S2}/IMG_20240402_181140_rstrows.jpg"; save_jpeg(p, crop_src[4], quality=85, restart_marker_rows=1); jp.append((p, "restart every MCU row", 1))
p = f"{S2}/scanner_velho_q12.jpg"; save_jpeg(p, crop_src[6], quality=12); jp.append((p, "very low quality tables", 1))
p = f"{S2}/scanner_velho_q100.jpg"; save_jpeg(p, crop_src[7], quality=100, subsampling=0); jp.append((p, "q100 all-ones tables", 1))
qt = [list(range(1, 65)), [max(1, 64 - i) for i in range(64)]]
p = f"{S2}/scanner_velho_tabelas_proprias.jpg"; save_jpeg(p, crop_src[1], qtables=qt, subsampling=2); jp.append((p, "custom quant tables", 1))
p = f"{S2}/postal_cinzento.jpg"; save_jpeg(p, photo(albums[7], 1200, "L"), quality=85); jp.append((p, "grayscale", 1))
p = f"{S2}/postal_cinzento_2.jpg"; save_jpeg(p, photo(albums[10], 1100, "L"), quality=70, restart_marker_blocks=7); jp.append((p, "grayscale DRI 7", 1))
full = save_jpeg(f"{S2}/_tmp.jpg", crop_src[2], quality=85)
os.remove(f"{S2}/_tmp.jpg")
p = f"{S2}/IMG_20240415_090001_cortada.jpg"
with open(p, "wb") as f:
    f.write(full[: int(len(full) * 0.62)])
jp.append((p, "TRUNCATED at 62% -> partial image + warning", 1))
for o, name in ((6, "IMG_20240501_120055.jpg"), (3, "IMG_20240501_120102.jpg")):
    disp = crop_src[o % 4]
    stored = disp.transpose(Image.Transpose.ROTATE_90) if o == 6 else disp.transpose(Image.Transpose.ROTATE_180)
    p = f"{S2}/{name}"; save_jpeg(p, stored, quality=87, exif=exif_bytes(orientation=o)); jp.append((p, f"EXIF orientation {o} (s2 only reports it)", o))
for p, note, o in jp:
    try:
        arr = ref_decode(p)
    except OSError:
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        arr = ref_decode(p)
        ImageFile.LOAD_TRUNCATED_IMAGES = False
    im = Image.open(p)
    info(p, "JPEG", im.width, im.height, len(im.getbands()), 8, "gray" if im.mode == "L" else "ycbcr", orient=o,
         dpi="300" if "1001x667" in p else "", note=note)
    pix(p, arr, exact=False, note=note)
NOTES["s2"] = f"{len(jp)} JPEGs"

# ------------------------------------------------------------------ s3: orientation set + patch charts
S3 = d("s3")


def chart_upright(w=900, hgt=600):
    im = photo(kod[8], max(w, hgt)).resize((w, hgt), Image.LANCZOS).convert("RGB")
    dr = ImageDraw.Draw(im)
    dr.rectangle([20, 20, 200, 60], fill=(255, 0, 0))          # red bar top-left = "up/left" marker
    dr.rectangle([20, 20, 60, 300], fill=(0, 0, 255))          # blue bar down the left edge
    dr.polygon([(w - 120, 30), (w - 40, 30), (w - 80, 110)], fill=(0, 200, 0))  # green triangle top-right
    return im


inv = {1: None, 2: Image.Transpose.FLIP_LEFT_RIGHT, 3: Image.Transpose.ROTATE_180, 4: Image.Transpose.FLIP_TOP_BOTTOM,
       5: Image.Transpose.TRANSPOSE, 6: Image.Transpose.ROTATE_90, 7: Image.Transpose.TRANSVERSE,
       8: Image.Transpose.ROTATE_270}
up = chart_upright()
up_arr = np.asarray(up)
with open(f"{TRUTH}/s3_orientation.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "exif_orientation", "stored_w", "stored_h", "displayed_w", "displayed_h", "upright_sha256_of_lossless_twin"])
    for o in range(1, 9):
        stored = up if inv[o] is None else up.transpose(inv[o])
        # self-check: applying the orientation brings the chart upright
        chk = stored.copy()
        ex = chk.getexif(); ex[0x0112] = o
        b = io.BytesIO(); chk.save(b, "PNG", exif=ex); b.seek(0)
        assert np.array_equal(np.asarray(ImageOps.exif_transpose(Image.open(b)).convert("RGB")), up_arr), o
        p = f"{S3}/orientacao_{o}.jpg"
        save_jpeg(p, stored, quality=92, exif=exif_bytes(orientation=o, make="Canon", model="Canon EOS 450D"))
        tw = f"{S3}/orientacao_{o}_sem_perdas.png"   # lossless twin with the same EXIF so exact pixels can be compared
        ex = stored.getexif(); ex[0x0112] = o
        stored.save(tw, "PNG", exif=ex)
        w.writerow([rel(p), o, stored.width, stored.height, up.width, up.height, h(up_arr)])
        info(p, "JPEG", stored.width, stored.height, 3, 8, "ycbcr", orient=o, note="orientation set")
# patch charts
pat = np.zeros((600, 900, 3), np.uint8)
cols = rng.integers(0, 256, (6, 9, 3))
for yy in range(6):
    for xx in range(9):
        pat[yy * 100:(yy + 1) * 100, xx * 100:(xx + 1) * 100] = cols[yy, xx]
write_png(f"{S3}/carta_cores.png", pat, 2, 8)
ramp = np.tile(np.linspace(0, 255, 1024).round().astype(np.uint8)[None, :, None], (256, 1, 3))
write_png(f"{S3}/rampa_cinzentos.png", ramp, 2, 8)
info(f"{S3}/carta_cores.png", "PNG", 900, 600, 3, 8, "rgb", note="PSNR patches")
info(f"{S3}/rampa_cinzentos.png", "PNG", 1024, 256, 3, 8, "rgb", note="PSNR ramp")
pix(f"{S3}/carta_cores.png", pat)
pix(f"{S3}/rampa_cinzentos.png", ramp)
NOTES["s3"] = "8 orientation JPEGs + 8 lossless twins + 2 charts"

# ------------------------------------------------------------------ s4: quality charts + 20 photos
S4 = d("s4")
cb = ((np.indices((1024, 1024)).sum(0) % 2) * 255).astype(np.uint8)
write_png(f"{S4}/xadrez_1px.png", cb, 0, 8)
yy, xx = np.mgrid[-512:512, -512:512].astype(np.float64)
zp = (127.5 + 127.5 * np.cos(np.pi * (xx ** 2 + yy ** 2) / 1024.0)).round().astype(np.uint8)
write_png(f"{S4}/placa_zonas.png", zp, 0, 8)
edge = np.full((800, 1200), 30, np.uint8)
edge[:, 600:] = 225
ang = np.deg2rad(5)
yy, xx = np.mgrid[0:800, 0:1200]
edge[(xx - 600) * np.cos(ang) + (yy - 400) * np.sin(ang) > 0] = 225
edge[(xx - 600) * np.cos(ang) + (yy - 400) * np.sin(ang) <= 0] = 30
write_png(f"{S4}/aresta_inclinada.png", edge, 0, 8)
with open(f"{TRUTH}/s4_quality.json", "w") as f:
    json.dump({
        "xadrez_1px.png": {"downscale_to": 512, "expected_mean_srgb_gamma_correct": 188, "tolerance": 1,
                           "naive_mean": 128, "rule": "average in linear light: ((0^2.4 + 1)/2)->sRGB = 187.5"},
        "placa_zonas.png": {"note": "aliasing energy outside the passband must be below a box-filter reference at 4x down"},
        "aresta_inclinada.png": {"note": "overshoot/undershoot after sharpen must stay within [0,255] clamp; halo width"},
    }, f, indent=1)
names4 = [albums[i] for i in range(12)] + kod[:8]
for i, n in enumerate(names4):
    im = photo(n, 1600)
    p = f"{S4}/foto_{i + 1:02d}.tif" if i % 2 else f"{S4}/foto_{i + 1:02d}.png"
    a = np.asarray(im)
    if i % 2:
        write_tiff(p, a, order="II", compression=5, predictor=2, rows_per_strip=32)
    else:
        write_png(p, a, 2, 8)
    info(p, "TIFF" if p.endswith(".tif") else "PNG", im.width, im.height, 3, 8, "rgb")
    pix(p, a)
for n in ("xadrez_1px.png", "placa_zonas.png", "aresta_inclinada.png"):
    im = Image.open(f"{S4}/{n}")
    info(f"{S4}/{n}", "PNG", im.width, im.height, 1, 8, "gray", note="quality chart")
NOTES["s4"] = "3 charts + 20 photos"

# ------------------------------------------------------------------ s5: 16-bit AdobeRGB / ProPhoto TIFF, big-endian LZW pred 2
S5 = d("s5")
adobe_icc = icc_matrix_profile("Adobe RGB (1998) compatible", **ADOBE_RGB)
pro_icc = icc_matrix_profile("ProPhoto RGB compatible", **PROPHOTO)
srgb_prof = ImageCms.createProfile("sRGB")


def to16(x):
    return np.clip(np.round(x * 65535), 0, 65535).astype(np.uint16)


s5rows = []
for i in range(10):
    n = albums[i]
    rgb = sepia(photo(n, 1200), tone=(1.06, 0.97, 0.78) if i % 2 else (1.04, 1.0, 0.86))
    # encode as AdobeRGB values: sepia defined in sRGB -> linear -> XYZ -> AdobeRGB (approximation used only to make
    # plausible masters; the truth for the colour check comes from the patch chart below)
    p = f"{S5}/VID-{1890 + i}_placa_16bit_adobergb.tif"
    arr = to16(rgb ** (1.0 / 1.0))
    write_tiff(p, arr, bits=16, order="MM", compression=5, predictor=2, rows_per_strip=16, icc=adobe_icc, dpi=1200,
               software="SilverFast 8 (old Mac station)")
    info(p, "TIFF", arr.shape[1], arr.shape[0], 3, 16, "rgb", icc="Adobe RGB (1998) compatible", dpi="1200",
         note="MM LZW predictor 2")
    pix(p, arr)
# sky gradient for banding
H5, W5 = 900, 1400
t = np.linspace(0, 1, H5)[:, None]
sky = np.stack([0.32 + 0.20 * t, 0.50 + 0.22 * t, 0.78 + 0.12 * t], -1) * np.ones((1, W5, 1))
arr = to16(sky)
p = f"{S5}/VID-1900_ceu_gradiente.tif"
write_tiff(p, arr, bits=16, order="MM", compression=5, predictor=2, rows_per_strip=8, icc=adobe_icc)
info(p, "TIFF", W5, H5, 3, 16, "rgb", icc="Adobe RGB (1998) compatible", note="banding: 16->8 output must have no step > 1 code")
pix(p, arr)
# colour patch chart in AdobeRGB with truth computed analytically (matrix/TRC math, D50 PCS)
patches = rng.uniform(0.05, 0.95, (4, 6, 3))
patches[0, 0] = (0.0, 0.85, 0.2)   # out-of-sRGB-gamut green
patches[0, 1] = (0.5, 0.5, 0.5)
chart = np.zeros((400, 600, 3))
for yy in range(4):
    for xx in range(6):
        chart[yy * 100:(yy + 1) * 100, xx * 100:(xx + 1) * 100] = patches[yy, xx]
arr = to16(chart)
p = f"{S5}/carta_cor_adobergb.tif"
write_tiff(p, arr, bits=16, order="MM", compression=5, predictor=2, icc=adobe_icc)
info(p, "TIFF", 600, 400, 3, 16, "rgb", icc="Adobe RGB (1998) compatible", note="colour truth chart")
pix(p, arr)
# truth: AdobeRGB -> XYZ(D50) -> sRGB via LittleCMS (relative colorimetric) and analytically
M_a = np.array([ADOBE_RGB["rxyz"], ADOBE_RGB["gxyz"], ADOBE_RGB["bxyz"]]).T
srgb_d50 = np.array([[0.4360747, 0.3850649, 0.1430804], [0.2225045, 0.7168786, 0.0606169],
                     [0.0139322, 0.0971045, 0.7141733]])
lin = (arr[::100, ::100][:4, :6].astype(np.float64) / 65535.0) ** ADOBE_RGB["gamma"]
xyz = lin @ M_a.T
srgb_lin = xyz @ np.linalg.inv(srgb_d50).T
clip = (srgb_lin < 0) | (srgb_lin > 1)
srgb_lin = np.clip(srgb_lin, 0, 1)
srgb = np.where(srgb_lin <= 0.0031308, 12.92 * srgb_lin, 1.055 * srgb_lin ** (1 / 2.4) - 0.055)
lc = ImageCms.buildTransform(ImageCms.ImageCmsProfile(io.BytesIO(adobe_icc)), srgb_prof, "RGB", "RGB")
im8 = Image.fromarray((arr[::100, ::100][:4, :6] // 257).astype(np.uint8), "RGB")
lcms = np.asarray(ImageCms.applyTransform(im8, lc))
with open(f"{TRUTH}/s5_patches_adobergb_to_srgb.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row", "col", "adobe_r16", "adobe_g16", "adobe_b16", "srgb_r8_analytic", "srgb_g8_analytic",
                "srgb_b8_analytic", "srgb_r8_lcms_from8bit", "srgb_g8_lcms_from8bit", "srgb_b8_lcms_from8bit",
                "clipped"])
    for yy in range(4):
        for xx in range(6):
            a16 = arr[yy * 100, xx * 100]
            s8 = np.round(srgb[yy, xx] * 255).astype(int)
            w.writerow([yy, xx, *a16.tolist(), *s8.tolist(), *lcms[yy, xx].tolist(), int(clip[yy, xx].any())])
# ProPhoto one + an 8-bit control that must stay unchanged
rgb = sepia(photo(albums[11], 1100))
arr = to16(rgb)
p = f"{S5}/VID-1911_prophoto.tif"
write_tiff(p, arr, bits=16, order="II", compression=5, predictor=2, rows_per_strip=24, icc=pro_icc)
info(p, "TIFF", arr.shape[1], arr.shape[0], 3, 16, "rgb", icc="ProPhoto RGB compatible", note="II LZW pred2 ProPhoto")
pix(p, arr)
NOTES["s5"] = "10 16-bit AdobeRGB plates, sky gradient, colour chart, ProPhoto plate"

# ------------------------------------------------------------------ s6: donated web/odd JPEGs (40)
S6 = d("s6")
web = []
pool = albums + kod
for i in range(40):
    n = pool[i % len(pool)]
    im = photo(n, int(rng.choice([640, 800, 1024])))
    name = f"{S6}/familia_sousa_{i + 1:03d}.jpg"
    kind = "baseline"
    if i < 6:
        save_jpeg(name, im, quality=80, progressive=True, subsampling=2); kind = "progressive 4:2:0"
    elif i < 9:
        save_jpeg(name, im.convert("CMYK"), quality=85); kind = "CMYK Adobe APP14 (inverted)"
    elif i == 9:
        data = bytearray(save_jpeg(name, im, quality=85))
        j = data.find(b"\xff\xc0")
        data[j + 1] = 0xC9  # SOF9: arithmetic-coded sequential (scan data NOT re-encoded; refusal case)
        with open(name, "wb") as f:
            f.write(bytes(data))
        kind = "SOF9 arithmetic marker (must be refused clearly)"
    elif i in (10, 11):
        save_jpeg(name, im, quality=82, exif=exif_bytes(orientation=1, make="NIKON CORPORATION", model="COOLPIX P100",
                                                         big_endian=True)); kind = "EXIF big-endian"
    elif i in (12, 13):
        tb = io.BytesIO(); t = im.copy(); t.thumbnail((160, 160)); t.save(tb, "JPEG", quality=70)
        save_jpeg(name, im, quality=82, exif=exif_bytes(orientation=1, thumb=tb.getvalue())); kind = "EXIF with embedded thumbnail JPEG"
    elif i == 14:
        name = name[:-4] + ".JPG"; save_jpeg(name, im, quality=75); kind = "upper-case extension"
    elif i == 15:
        name = name[:-4] + ".jpeg"; im.save(name, "PNG"); kind = "PNG content with .jpeg extension"
    elif i == 16:
        open(name, "wb").close(); kind = "zero bytes"
    elif i == 17:
        name = name[:-4] + " (1).jpg"; save_jpeg(name, photo(pool[3], 800), quality=80); kind = "duplicate of familia_sousa_004 content"
    else:
        save_jpeg(name, im, quality=int(rng.integers(60, 92)), subsampling=int(rng.integers(0, 3)))
    web.append((name, kind))
with open(f"{TRUTH}/s6_expected.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "kind", "expect"])
    for name, kind in web:
        exp = "decode"
        if "SOF9" in kind:
            exp = "refuse: arithmetic coding not supported (clear message, run continues)"
        elif "zero" in kind:
            exp = "skip with warning"
        elif "CMYK" in kind:
            exp = "convert (inverted Adobe CMYK) or refuse clearly; never purple"
        elif "PNG content" in kind:
            exp = "detect by signature, not extension"
        w.writerow([rel(name), kind, exp])
        if exp == "decode" or "CMYK" in kind or "PNG" in kind:
            try:
                arr = ref_decode(name)
                pix(name, arr, exact=False, note=kind)
            except Exception:
                pass
NOTES["s6"] = "40 donated files incl 6 progressive, 3 CMYK, 1 SOF9, odd containers"

# ------------------------------------------------------------------ s8: tile masters with orientation tags
S8 = d("s8")
specs = [(1025, 769, 1, kod[0]), (769, 1025, 1, albums[3]), (2049, 1537, 6, albums[0]), (1600, 1200, 8, albums[1]),
         (513, 257, 1, kod[9]), (3000, 2000, 1, albums[5])]
with open(f"{TRUTH}/s8_dzi.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "stored_w", "stored_h", "orientation", "displayed_w", "displayed_h", "dzi_levels",
                "tiles_at_full_level", "tile_size", "overlap"])
    for i, (ww, hh, o, n) in enumerate(specs):
        disp = src(n).convert("RGB").resize((ww, hh) if o in (1,) else (hh, ww) if o in (6, 8) else (ww, hh),
                                            Image.LANCZOS)
        if o in (6, 8):
            disp = src(n).convert("RGB").resize((hh, ww), Image.LANCZOS)
            stored = disp.transpose(inv[o])
        else:
            stored = disp
        a = np.asarray(stored)
        p = f"{S8}/TILE-{i + 1:02d}_{a.shape[1]}x{a.shape[0]}_o{o}.tif"
        write_tiff(p, a, order="II", compression=5, predictor=2, rows_per_strip=64, orientation=o)
        dw, dh = disp.size
        lv = int(np.ceil(np.log2(max(dw, dh)))) + 1
        tiles = int(np.ceil(dw / 256)) * int(np.ceil(dh / 256))
        w.writerow([rel(p), a.shape[1], a.shape[0], o, dw, dh, lv, tiles, 256, 1])
        info(p, "TIFF", a.shape[1], a.shape[0], 3, 8, "rgb", orient=o, note="tile master")
        pix(p, np.asarray(disp), note="hash of the DISPLAYED (oriented) pixels")
NOTES["s8"] = "6 tile masters"

# ------------------------------------------------------------------ s9: flatbed scans with borders + skew, decoys
S9 = d("s9")
rows9 = []
for i in range(30):
    n = pool[(i * 7) % len(pool)]
    content = photo(n, int(rng.integers(700, 1000)))
    cw, ch_ = content.size
    border = ["white", "white", "black", "torn"][i % 4]
    pad = int(rng.integers(60, 180))
    angle = float(np.round(rng.uniform(-5, 5), 2))
    bg = (250, 250, 247) if border != "black" else (8, 8, 8)
    canvas = Image.new("RGB", (cw + 2 * pad, ch_ + 2 * pad), bg)
    canvas.paste(content, (pad, pad))
    if border == "torn":
        dr = ImageDraw.Draw(canvas)
        for k in range(0, canvas.width, 6):
            dr.line([(k, 0), (k, int(rng.integers(0, pad // 2)))], fill=(205, 200, 190), width=6)
    rot = canvas.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=bg)
    # content corners after rotation (truth crop box = axis-aligned bbox of the rotated content rectangle)
    cx, cy = canvas.width / 2, canvas.height / 2
    nx, ny = rot.width / 2, rot.height / 2
    th = np.deg2rad(angle)
    pts = []
    for (x, y) in [(pad, pad), (pad + cw, pad), (pad, pad + ch_), (pad + cw, pad + ch_)]:
        dx, dy = x - cx, y - cy
        rx = dx * np.cos(th) + dy * np.sin(th) + nx
        ry = -dx * np.sin(th) + dy * np.cos(th) + ny
        pts.append((rx, ry))
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    a = np.asarray(rot)
    p = f"{S9}/abilio_scan_{i + 1:03d}.tif"
    write_tiff(p, a, order="II", compression=5, predictor=2, rows_per_strip=32, dpi=600)
    rows9.append([rel(p), border, angle, round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys)), cw, ch_,
                  " ".join(f"{q[0]:.1f},{q[1]:.1f}" for q in pts), "crop+deskew"])
decoys = []
for i in range(2):
    im = photo(kod[12 - 1 - i], 1000)
    p = f"{S9}/abilio_scan_d{i + 1}_sangrado.tif"
    write_tiff(p, np.asarray(im), order="II", compression=5, predictor=2)
    rows9.append([rel(p), "none (full bleed)", 0.0, 0, 0, im.width, im.height, im.width, im.height, "", "DECOY: do not crop"])
for i in range(2):
    g = 255 - np.asarray(photo(albums[i + 6], 1000, "L"))
    g = (g * 0.35).astype(np.uint8)
    p = f"{S9}/abilio_scan_d{i + 3}_negativo_vidro.tif"
    write_tiff(p, g, order="II", compression=5, predictor=2)
    rows9.append([rel(p), "dark plate negative", 0.0, 0, 0, g.shape[1], g.shape[0], g.shape[1], g.shape[0], "", "DECOY: dark image, do not crop into it"])
im = photo(albums[2], 1000)
a = np.asarray(im).copy(); a[:, :12] = 0; a[:, -12:] = 0
p = f"{S9}/abilio_scan_d5_moldura_preta_parte_da_foto.tif"
write_tiff(p, a, order="II", compression=5, predictor=2)
rows9.append([rel(p), "thin black rebate inside photo", 0.0, 0, 0, a.shape[1], a.shape[0], a.shape[1], a.shape[0], "", "DECOY: 12 px rebate is part of the print"])
with open(f"{TRUTH}/s9_crop_deskew.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "border", "skew_deg_ccw", "bbox_x0", "bbox_y0", "bbox_x1", "bbox_y1", "content_w", "content_h",
                "content_corners_tl_tr_bl_br", "expect"])
    w.writerows(rows9)
# real album mounts (no truth; judged by eye) - full scans of 1885 album cards
for i in range(1, 13):
    im = src(f"album_{i:02d}.jpg").convert("RGB")
    im.thumbnail((1800, 1800), Image.LANCZOS)
    p = f"{S9}/album_biel_cartao_{i:02d}.jpg"
    save_jpeg(p, im, quality=90, dpi=(300, 300))
NOTES["s9"] = "30 planted scans + 5 decoys + 12 real album mount scans (no truth)"

# ------------------------------------------------------------------ s10: recipes, NFD/Ç paths
S10 = d("s10")
rec_old = """# receita antiga (formato do Ines, s4-s9)
access: 2000 inside jpeg q85 sharpen
thumb: 300 fill
web: 1200 inside png
watermark: "Associacao de Historia Local do Bonfim" bottom-right
tiles: dzi 256 1
"""
with open(f"{S10}/receita_antiga.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write(rec_old)
rec_yaml = """# receita.yaml - Abilio
derivatives:
  access:
    size: 2000
    fit: inside
    format: jpeg
    quality: 85
    sharpen: true
  thumb:
    size: 300
    fit: fill
  web:
    size: 1200
    format: png
tiles:
  kind: dzi
  tile: 256
  overlap: 1
"""
with open(f"{S10}/receita.yaml", "wb") as f:
    f.write(b"\xef\xbb\xbf" + rec_yaml.replace("\n", "\r\n").encode("utf-8"))   # Notepad: BOM + CRLF
bad = rec_yaml.replace("    quality: 85\n", "    quality: 85\n   sharpen: yes\n")
with open(f"{S10}/receita_com_erro.yaml", "w", encoding="utf-8", newline="\n") as f:
    f.write(bad)
bad_line = bad.split("\n").index("   sharpen: yes") + 1
with open(f"{TRUTH}/s10_recipes.json", "w") as f:
    json.dump({"receita_com_erro.yaml": {"error_line": bad_line, "error_col": 4, "note": "bad indentation"},
               "receita.yaml": {"bom": True, "crlf": True, "must_load": True},
               "receita_antiga.txt": {"must_run": True, "warn": ["watermark removed in s9", "old format deprecated"]}},
              f, indent=1)
nfd_dir = os.path.join(S10, unicodedata.normalize("NFD", "Coleção Çerveira"), "Postais da Ribeira 1905")
os.makedirs(nfd_dir, exist_ok=True)
for i in range(3):
    im = photo(albums[i], 900)
    write_png(os.path.join(nfd_dir, unicodedata.normalize("NFD", f"Ribeira nº{i + 1} – São João.png")), np.asarray(im), 2, 8)
NOTES["s10"] = "old recipe, BOM+CRLF YAML, YAML with error, NFD-named folder with spaces/Ç"

with open(f"{TRUTH}/info.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(INFO[0].keys()))
    w.writeheader()
    w.writerows(INFO)
with open(f"{TRUTH}/pixels.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(PIX[0].keys()))
    w.writeheader()
    w.writerows(PIX)
print(json.dumps(NOTES, indent=1))
