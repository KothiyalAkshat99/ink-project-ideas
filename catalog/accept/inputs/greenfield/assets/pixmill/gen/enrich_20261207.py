"""Enrichment 2026-12-07: new inputs + truth for the `(new)` and stretch checks of pixmill s1-s10.

Usage: <python> -I gen/enrich_20261207.py --masters samples/masters --src samples/_sources --truth truth --qa check_inputs
Runs AFTER make_pixmill.py and only READS what it made (masters + truth); it never rewrites an existing file.
New inputs go to new names in masters/sN/ (where the idea file puts them) or, when they are stretch-only or would
change a main check's file count, to check_inputs/sN/ (outside samples/: the checks feed them to the product when the stretch is pulled; never staged
into the project).
All randomness comes from numpy default_rng(20261207 + k) streams private to this script. Deterministic.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import struct
import sys
import unicodedata

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

import numpy as np
from PIL import Image, ImageDraw, ImageFile, ImageCms

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgio import ADOBE_RGB, PROPHOTO, write_png, write_tiff  # noqa: E402
import ref_resample as RR  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--masters", required=True)
ap.add_argument("--src", required=True)
ap.add_argument("--truth", required=True)
ap.add_argument("--qa", required=True)
args = ap.parse_args()
M, SRC, T, QA = args.masters, args.src, args.truth, args.qa
SEED = 20261207


def R(k):
    return np.random.default_rng(SEED + k)


def md(*p):
    q = os.path.join(*p)
    os.makedirs(q, exist_ok=True)
    return q


def h(arr):
    a = np.ascontiguousarray(arr)
    if a.dtype == np.uint16:
        a = a.astype("<u2")
    return hashlib.sha256(a.tobytes()).hexdigest()


def fsha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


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


def dec3(fr):
    """Fraction -> string with 3 decimals, half up."""
    return str((Decimal(fr.numerator) / Decimal(fr.denominator)).quantize(Decimal("0.001"), ROUND_HALF_UP))


def jdump(name, obj):
    with open(os.path.join(T, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def wcsv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


INFO_NEW = []   # same columns as truth/info.csv, for new input files
PIX_NEW = []    # same columns as truth/pixels.csv


def rel(p):
    if os.path.abspath(p).startswith(os.path.abspath(QA) + os.sep):   # check-only inputs: path from the assets folder
        return "check_inputs/" + os.path.relpath(p, QA).replace(os.sep, "/")
    return os.path.relpath(p, M).replace(os.sep, "/")


def info(p, fmt, w, hh, ch, bits, colour, orient=1, icc="", dpi="", note=""):
    INFO_NEW.append(dict(file=rel(p), format=fmt, width=w, height=hh, channels=ch, bits=bits, colour=colour,
                         orientation=orient, icc=icc, dpi=dpi, note=note))


def pix(p, arr, exact=True, note=""):
    if arr.ndim == 2:
        arr = arr[:, :, None]
    PIX_NEW.append(dict(file=rel(p), shape="x".join(map(str, arr.shape)), dtype=str(arr.dtype), sha256=h(arr),
                        exact="yes" if exact else "ref-decode(Pillow/libjpeg-turbo) +-1", note=note))


def ref_decode(p, truncated=False):
    ImageFile.LOAD_TRUNCATED_IMAGES = truncated
    try:
        im = Image.open(p)
        im.load()
        return np.asarray(im)
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = False


# ---------------------------------------------------------------- JPEG segment helpers
def segments(data):
    """List of (marker, start, end) for segments from SOI up to (and including) the first SOS header."""
    out = []
    i = 2
    while i < len(data):
        assert data[i] == 0xFF, i
        m = data[i + 1]
        ln = struct.unpack(">H", data[i + 2:i + 4])[0]
        out.append((m, i, i + 2 + ln))
        i += 2 + ln
        if m == 0xDA:
            break
    return out


def patch_sof(data, new_marker, precision=None):
    b = bytearray(data)
    for m, s, e in segments(data):
        if m in (0xC0, 0xC1, 0xC2):
            b[s + 1] = new_marker
            if precision is not None:
                b[s + 4] = precision
            return bytes(b)
    raise ValueError("no SOF")


def replace_app1(data, app1_payload):
    """Drop any Exif APP1, insert app1_payload (starting with b'Exif\\0\\0') after APP0 (or SOI)."""
    segs = segments(data)
    keep = b""
    inserted = False
    pos = 2
    for m, s, e in segs:
        seg = data[s:e]
        if m == 0xE1 and data[s + 4:s + 10] == b"Exif\x00\x00":
            pos = e
            continue
        keep += seg
        if not inserted and m == 0xE0 and app1_payload is not None:
            keep += b"\xff\xe1" + struct.pack(">H", len(app1_payload) + 2) + app1_payload
            inserted = True
        pos = e
    if not inserted and app1_payload is not None:
        keep = b"\xff\xe1" + struct.pack(">H", len(app1_payload) + 2) + app1_payload + keep
    return data[:2] + keep + data[pos:]


# ---------------------------------------------------------------- EXIF writer with Exif + GPS sub-IFDs
def build_exif(ifd0, exif=None, gps=None, big_endian=False):
    """ifd0/exif/gps: lists of (tag, type, value). type 2 ASCII (bytes, NUL added), 3 SHORT list, 4 LONG list,
    5 RATIONAL list of (n, d), 7 UNDEFINED bytes, 1 BYTE list. Returns (payload, layout dict of offsets)."""
    E = ">" if big_endian else "<"

    def enc(typ, v):
        if typ == 2:
            return v + b"\x00", len(v) + 1
        if typ == 7:
            return v, len(v)
        if typ == 1:
            return bytes(v), len(v)
        if typ == 3:
            return b"".join(struct.pack(E + "H", x) for x in v), len(v)
        if typ == 4:
            return b"".join(struct.pack(E + "I", x) for x in v), len(v)
        if typ == 5:
            return b"".join(struct.pack(E + "II", *x) for x in v), len(v)
        raise ValueError(typ)

    ifds = [("ifd0", list(ifd0))]
    if exif:
        ifds.append(("exif", list(exif)))
    if gps:
        ifds.append(("gps", list(gps)))
    if exif:
        ifds[0][1].append((0x8769, 4, [0]))
    if gps:
        ifds[0][1].append((0x8825, 4, [0]))
    for _, ents in ifds:
        ents.sort(key=lambda e: e[0])

    def size(ents):
        n = 2 + 12 * len(ents) + 4
        for tag, typ, v in ents:
            b, _ = enc(typ, v)
            if len(b) > 4:
                n += len(b) + (len(b) % 2)
        return n

    offs = {}
    o = 8
    for name, ents in ifds:
        offs[name] = o
        o += size(ents)
    out = bytearray((b"MM\x00*" if big_endian else b"II*\x00") + struct.pack(E + "I", 8))
    for name, ents in ifds:
        ents = [(t, ty, [offs["exif"]] if t == 0x8769 else [offs["gps"]] if t == 0x8825 else v) for t, ty, v in ents]
        base = offs[name]
        data_off = base + 2 + 12 * len(ents) + 4
        ifd = struct.pack(E + "H", len(ents))
        blob = b""
        for tag, typ, v in ents:
            b, cnt = enc(typ, v)
            if len(b) <= 4:
                ifd += struct.pack(E + "HHI", tag, typ, cnt) + b.ljust(4, b"\x00")
            else:
                ifd += struct.pack(E + "HHII", tag, typ, cnt, data_off + len(blob))
                blob += b + (b"\x00" if len(b) % 2 else b"")
        ifd += struct.pack(E + "I", 0)
        out += ifd + blob
    return b"Exif\x00\x00" + bytes(out), offs


def deg_rationals(x):
    """Decimal degrees -> ((d,1),(m,1),(s*100,100)) with seconds rounded half up to 0.01"""
    x = Fraction(x).limit_denominator(10 ** 9)
    d = int(x)
    mfr = (x - d) * 60
    m = int(mfr)
    s100 = int((Decimal((mfr - m) * 60 * 100 * 10 ** 6 // 1) / Decimal(10 ** 6)).quantize(Decimal(1), ROUND_HALF_UP))
    return [(d, 1), (m, 1), (s100, 100)]


def gps_entries(lat, lon):
    la, lo = deg_rationals(abs(lat)), deg_rationals(abs(lon))
    ents = [(0x0000, 1, [2, 3, 0, 0]), (0x0001, 2, b"N" if lat >= 0 else b"S"), (0x0002, 5, la),
            (0x0003, 2, b"E" if lon >= 0 else b"W"), (0x0004, 5, lo)]
    return ents, la, lo


def rat_str(r):
    return " ".join(f"{n}/{d}" for n, d in r)


# ================================================================= S1
S1 = os.path.join(M, "s1")
pixcsv = {r["file"]: r for r in csv.DictReader(open(os.path.join(T, "pixels.csv"), encoding="utf-8"))}
infocsv = {r["file"]: r for r in csv.DictReader(open(os.path.join(T, "info.csv"), encoding="utf-8"))}


def decode_master(p):
    """Canonical decode used for truth (verified against truth/pixels.csv): palette expanded to RGB(A), 16-bit
    kept native, TIFF associated alpha kept as stored (premultiplied) samples."""
    im = Image.open(p)
    if im.mode == "P":
        im = im.convert("RGBA" if "transparency" in im.info else "RGB")
    a = np.asarray(im)
    if im.mode in ("I;16", "I;16B", "I"):
        a = a.astype(np.uint16)
    if a.ndim == 2:
        a = a[:, :, None]
    key = rel(p)
    want = pixcsv[key]["sha256"]
    if h(a) != want and a.dtype == np.uint8 and pixcsv[key]["dtype"] == "uint16":
        a = a.astype(np.uint16) * 257  # 16-bit RGB PNG written as v8*257; Pillow gives v16>>8
    if h(a) != want and im.mode == "RGBA" and "assoc" in key:
        pass
    assert h(a) == want, (key, "decode does not match pixels.csv")
    return a


s1_files = sorted(f for f in os.listdir(S1) if os.path.isfile(os.path.join(S1, f)))
assert len(s1_files) == 22
stats = {}
dec_s1 = {}
for f in s1_files:
    a = decode_master(os.path.join(S1, f))
    dec_s1[f] = a
    n = a.shape[0] * a.shape[1]
    ch = []
    for c in range(a.shape[2]):
        v = a[:, :, c].astype(np.int64)
        ch.append({"mean": dec3(Fraction(int(v.sum()), n)), "min": int(v.min()), "max": int(v.max()),
                   "sum": int(v.sum()), "n": n})
    stats[f] = {"dtype": str(a.dtype), "channels": a.shape[2], "per_channel": ch}

# diff pair (new): masters/s1/diff/a.png + b.png
DD = md(S1, "diff")
rng = R(1)
yy, xx = np.mgrid[0:512, 0:512]
base = np.asarray(photo("foto_09.png", 512).resize((512, 512), Image.LANCZOS), np.int64)
noise = rng.integers(-3, 4, (512, 512, 3))
a_img = np.clip(base + noise, 0, 255)
BX, BY, BW = 200, 160, 100
blk = a_img[BY:BY + BW, BX:BX + BW]
a_img[BY:BY + BW, BX:BX + BW] = np.minimum(blk, 245)          # a <= 245 in the block
a_img = a_img.astype(np.uint8)
b_img = a_img.copy()
b_img[BY:BY + BW, BX:BX + BW] = a_img[BY:BY + BW, BX:BX + BW] + 10
write_png(os.path.join(DD, "a.png"), a_img, 2, 8)
write_png(os.path.join(DD, "b.png"), b_img, 2, 8)
d_ = b_img.astype(np.int64) - a_img.astype(np.int64)
sse = int((d_ ** 2).sum())
nsamp = d_.size
mse = Fraction(sse, nsamp)
rmse = math.sqrt(mse)
psnr = 10 * math.log10(255 ** 2 / float(mse))
for nm, arr in (("a.png", a_img), ("b.png", b_img)):
    info(os.path.join(DD, nm), "PNG", 512, 512, 3, 8, "rgb", note="s1 diff pair")
    pix(os.path.join(DD, nm), arr, note="s1 diff pair")

crop_boxes = [("BHL-0001_postal_ribeira.png", (100, 50, 300, 200)), ("BHL-0102_passeio_MM.tif", (0, 0, 512, 256)),
              ("BHL-0109_praia_cinza.tif", None)]
crops = []
for f, box in crop_boxes:
    a = dec_s1[f]
    hh, ww = a.shape[:2]
    if box is None:
        box = (ww - 200, hh - 150, 200, 150)
    x, y, w, hgt = box
    crops.append({"file": "s1/" + f, "x": x, "y": y, "w": w, "h": hgt, "decoded_shape": list(a.shape),
                  "sha256_of_crop": h(a[y:y + hgt, x:x + w]),
                  "fit_inside_after_crop": {str(b): RR.fit_inside(w, hgt, b) for b in (300, 800)}})

totals = {}
for f in s1_files:
    r = infocsv["s1/" + f]
    t = totals.setdefault(r["format"], {"files": 0, "bytes": 0})
    t["files"] += 1
    t["bytes"] += os.path.getsize(os.path.join(S1, f))

jdump("truth_s1.json", {
    "_note": "s1 enrichment truth (2026-12-07). Stats are over the canonical decode in truth/pixels.csv: palette "
             "expanded to RGB(A), 16-bit samples NATIVE (0..65535), gray+alpha = 2 channels, TIFF ExtraSamples=1 "
             "(associated alpha) = the stored premultiplied samples. mean = exact sum/n rounded half up to 3 decimals. "
             "Folder convert reads only the 22 files directly in masters/s1/ (diff/ is a subfolder; a recursive run "
             "would add 2 rows).",
    "fit_inside_rule": "scale=min(box/w,box/h,1); size = floor(dim*scale+0.5); never upscale",
    "fit_inside_example_4000x2667_in_1600": list(RR.fit_inside(4000, 2667, 1600)),
    "manifest": {"rows": 22, "order": "ordinal (byte-wise) name order",
                 "names_in_order": s1_files,
                 "fit_inside_1600": {f: list(RR.fit_inside(int(infocsv["s1/" + f]["width"]),
                                                           int(infocsv["s1/" + f]["height"]), 1600)) for f in s1_files},
                 "other_boxes": "truth/s1_fit_inside.csv (300/800/2000)",
                 "bytes_sha256": "per output file on disk (QA hashes the outputs; builder-encoder dependent)"},
    "stats": stats,
    "diff_pair": {"a": "s1/diff/a.png", "b": "s1/diff/b.png", "size": [512, 512], "block_xywh": [BX, BY, BW, BW],
                  "raised_by": 10, "a_max_in_block": int(a_img[BY:BY + BW, BX:BX + BW].max()),
                  "max_abs": int(np.abs(d_).max()), "sse": sse, "samples": nsamp,
                  "mse": f"{mse.numerator}/{mse.denominator}", "rmse": round(rmse, 6), "psnr_db": round(psnr, 4),
                  "psnr_formula": "10*log10(255^2/MSE), MSE over all samples of all 3 channels",
                  "a_vs_a": {"max_abs": 0, "rmse": 0, "psnr": "infinite"},
                  "size_mismatch_example": "diff s1/diff/a.png s1/BHL-0001_postal_ribeira.png -> refused, non-zero exit"},
    "stretch_crop": crops,
    "stretch_info_totals": totals,
})

# ================================================================= S2
S2 = os.path.join(M, "s2")
s2_new = []
twin = os.path.join(S2, "scanner_velho_tabelas_proprias.jpg")
tw_bytes = open(twin, "rb").read()
p_sof1 = os.path.join(S2, "scanner_sof1.jpg")
open(p_sof1, "wb").write(patch_sof(tw_bytes, 0xC1))
p_12 = os.path.join(S2, "scanner_12bit.jpg")
open(p_12, "wb").write(patch_sof(tw_bytes, 0xC1, precision=12))
a_sof1 = ref_decode(p_sof1)
a_twin = ref_decode(twin)
assert np.array_equal(a_sof1, a_twin)
info(p_sof1, "JPEG", a_sof1.shape[1], a_sof1.shape[0], 3, 8, "ycbcr", note="SOF1 extended sequential, 8-bit Huffman")
pix(p_sof1, a_sof1, exact=False, note="SOF1; identical scan data to scanner_velho_tabelas_proprias.jpg")
info(p_12, "JPEG", a_twin.shape[1], a_twin.shape[0], 3, 12, "ycbcr", note="SOF1 declaring 12-bit precision -> refuse")

phones = [  # name, source, make, model, DTO, gps (lat, lon) or None, orientation
    ("IMG_20240601_143012.jpg", "foto_07.png", "Xiaomi", "Redmi Note 9 Pro", "2024:06:01 14:30:12", (41.140833, -8.611389), 1),
    ("IMG_20240602_091544.jpg", "foto_08.png", "Apple", "iPhone 11", "2024:06:02 09:15:44", (41.158056, -8.674722), 1),
    ("IMG_20240603_180233.jpg", "foto_10.png", "samsung", "SM-G991B", "2024:06:03 18:02:33", (41.135, -8.613333), 1),
    ("IMG_20240604_120000.jpg", "foto_11.png", "motorola", "moto g(8) power", "2024:06:04 12:00:00", None, 1),
]
s2_exif_rows = []
ifd0_dumps = {}
for name, srcn, make, model, dto, gps, o in phones:
    ifd0 = [(0x010F, 2, make.encode()), (0x0110, 2, model.encode()), (0x0112, 3, [o]),
            (0x011A, 5, [(72, 1)]), (0x011B, 5, [(72, 1)]), (0x0128, 3, [2]),
            (0x0132, 2, dto.encode())]
    exif = [(0x9000, 7, b"0232"), (0x9003, 2, dto.encode()), (0x9004, 2, dto.encode())]
    gpse, la, lo = (gps_entries(*gps) if gps else (None, None, None))
    payload, offs = build_exif(ifd0, exif, gpse)
    p = os.path.join(S2, name)
    buf = io.BytesIO()
    photo(srcn, 1280).save(buf, "JPEG", quality=88, exif=payload)
    open(p, "wb").write(buf.getvalue())
    ex = Image.open(p).getexif()
    assert ex[0x010F] == make and ex.get_ifd(0x8769)[0x9003] == dto
    if gps:
        g = ex.get_ifd(0x8825)
        assert [float(v) for v in g[2]] == [n / d for n, d in la]
    a = ref_decode(p)
    info(p, "JPEG", a.shape[1], a.shape[0], 3, 8, "ycbcr", note="phone EXIF (Make/Model/DateTimeOriginal" + (", GPS)" if gps else ", no GPS)"))
    pix(p, a, exact=False, note="phone EXIF")
    dump = {"Make": make, "Model": model, "Orientation": str(o), "XResolution": "72/1", "YResolution": "72/1",
            "ResolutionUnit": "2", "DateTime": dto, "ExifIFDPointer": str(offs["exif"])}
    if gps:
        dump["GPSInfoIFDPointer"] = str(offs["gps"])
    ifd0_dumps["s2/" + name] = dump
    s2_exif_rows.append(["s2/" + name, dto, make, model, "yes" if gps else "no",
                         f"{gps[0]:.6f}" if gps else "", f"{gps[1]:.6f}" if gps else "",
                         rat_str(la) if gps else "", rat_str(lo) if gps else "", dto, "new phone file"])

# existing s2 files: read what is really there (written by make_pixmill.exif_bytes: IFD0 only, 0x0132 DateTime,
# no Exif sub-IFD -> no DateTimeOriginal, no GPS)
for f in sorted(os.listdir(S2)):
    rp = "s2/" + f
    if any(r[0] == rp for r in s2_exif_rows):
        continue
    p = os.path.join(S2, f)
    try:
        ex = Image.open(p).getexif()
    except Exception:
        ex = {}
    make = ex.get(0x010F, "") if ex else ""
    model = ex.get(0x0110, "") if ex else ""
    dt0 = ex.get(0x0132, "") if ex else ""
    dto = ex.get_ifd(0x8769).get(0x9003, "") if ex else ""
    gps = "yes" if ex and ex.get_ifd(0x8825) else "no"
    if make:
        assert (make, model, dt0) == ("samsung", "SM-A505FN", "2024:03:12 10:15:22"), f
    s2_exif_rows.append([rp, dto, make, model, gps, "", "", "", "", dt0,
                         "IFD0 DateTime (0x0132) only; no DateTimeOriginal" if make else "no EXIF"])
s2_exif_rows.sort(key=lambda r: r[0])
wcsv(os.path.join(T, "s2_exif.csv"), ["file", "DateTimeOriginal", "Make", "Model", "GPS", "lat_dec", "lon_dec",
                                      "GPSLatitude", "GPSLongitude", "IFD0_DateTime", "note"], s2_exif_rows)
wcsv(os.path.join(T, "s2_problems.csv"), ["file", "reason_code", "reason"], [
    ["s2/IMG_20240415_090001_cortada.jpg", "truncated", "file ends at 62% of the entropy data: partial image, rest grey"],
    ["s2/scanner_12bit.jpg", "unsupported_precision", "SOF1 with 12-bit sample precision (only 8-bit supported)"]])

# stretch: DC-only 1/8 decode references (libjpeg scaled IDCT via Pillow draft) for every decodable s2 JPEG
D8 = md(T, "s2_dc_eighth")
dc_rows = []
for f in sorted(os.listdir(S2)):
    if f in ("IMG_20240415_090001_cortada.jpg", "scanner_12bit.jpg"):
        continue
    p = os.path.join(S2, f)
    im = Image.open(p)
    W0, H0 = im.size
    im.draft(im.mode, (W0 // 8, H0 // 8))
    im.load()
    a = np.asarray(im)
    assert im.size == (math.ceil(W0 / 8), math.ceil(H0 / 8)), (f, im.size)
    out = os.path.join(D8, f[:-4] + ".png")
    write_png(out, a if a.ndim == 3 else a[:, :, None], 2 if a.ndim == 3 else 0, 8)
    dc_rows.append(["s2/" + f, W0, H0, a.shape[1], a.shape[0], h(a), rel_t := os.path.relpath(out, T)])
wcsv(os.path.join(T, "s2_dc_eighth.csv"), ["file", "w", "h", "w8", "h8", "sha256", "reference_png"], dc_rows)

# stretch: DRI 4 copy with one restart interval scrambled (QA-side: keeps masters/s2 problems list exact)
QA2 = md(QA, "s2")
dri = os.path.join(S2, "IMG_20240402_181102_dri4.jpg")
db = open(dri, "rb").read()
sos_end = segments(db)[-1][2]
rst = [i for i in range(sos_end, len(db) - 1) if db[i] == 0xFF and 0xD0 <= db[i + 1] <= 0xD7]
K = 200                                    # interval index (0-based); data between RST(K-1) and RST(K)
s0, s1_ = rst[K - 1] + 2, rst[K]
r2 = R(2)
junk = bytes(int(x) for x in r2.integers(0, 0xFF, s1_ - s0))   # never 0xFF -> no fake markers
bad = db[:s0] + junk + db[s1_:]
p_bad = os.path.join(QA2, "IMG_20240402_181102_dri4_intervalo_estragado.jpg")
open(p_bad, "wb").write(bad)
im = Image.open(dri)
samp = im.layer[0][1:3]
mcu_w, mcu_h = 8 * samp[0], 8 * samp[1]
mcux = math.ceil(im.width / mcu_w)
m0 = 4 * K
boxes = []
for m in range(m0, m0 + 4):
    boxes.append((m % mcux * mcu_w, m // mcux * mcu_h))
x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
x1 = min(im.width, max(b[0] for b in boxes) + mcu_w); y1 = min(im.height, max(b[1] for b in boxes) + mcu_h)
assert len({b[1] for b in boxes}) == 1
jdump("s2_stretch.json", {
    "dri_scrambled": {"file": "check_inputs/s2/IMG_20240402_181102_dri4_intervalo_estragado.jpg",
                      "intact_twin": "s2/IMG_20240402_181102_dri4.jpg", "restart_interval_mcus": 4,
                      "mcu_px": [mcu_w, mcu_h], "mcus_per_row": mcux, "scrambled_interval_index": K,
                      "scrambled_mcus": [m0, m0 + 3], "scrambled_bytes": [s0, s1_],
                      "affected_box_xyxy": [x0, y0, x1, y1],
                      "rule": "pixels outside the box (grown by 8 px for 4:2:0 chroma upsampling) <= 1 vs the intact "
                              "twin's reference decode (truth/pixels.csv); inside: grey fill or garbage, never a crash"},
    "dc_eighth": "truth/s2_dc_eighth.csv + truth/s2_dc_eighth/*.png: libjpeg-turbo scaled 1/8 decode "
                 "(Pillow draft), size ceil(w/8) x ceil(h/8); check +-2",
    "info_exif_ifd0_dump": ifd0_dumps,
    "sof1": {"file": "s2/scanner_sof1.jpg", "baseline_twin": "s2/scanner_velho_tabelas_proprias.jpg",
             "pixels_identical_to_twin": True},
})

# ================================================================= S3
S3 = os.path.join(M, "s3")
desc3 = "Coleção Biel – ponte D. Maria Pia, Porto"
s3_rows = []
gps3 = (41.139722, -8.597222)
for o in range(1, 9):
    old = os.path.join(S3, f"orientacao_{o}.jpg")
    dt = f"2023:09:{10 + o:02d} 16:4{o}:0{o}"
    ifd0 = [(0x010E, 2, desc3.encode("utf-8")), (0x010F, 2, b"Canon"), (0x0110, 2, b"Canon EOS 450D"),
            (0x0112, 3, [o]), (0x0132, 2, dt.encode())]
    exif = [(0x9000, 7, b"0230"), (0x9003, 2, dt.encode())]
    gpse, la, lo = gps_entries(*gps3)
    payload, _ = build_exif(ifd0, exif, gpse, big_endian=(o % 2 == 0))
    new = os.path.join(S3, f"orientacao_{o}_gps.jpg")
    open(new, "wb").write(replace_app1(open(old, "rb").read(), payload))
    assert np.array_equal(ref_decode(new), ref_decode(old))
    ex = Image.open(new).getexif()
    assert ex[0x0112] == o and ex.get_ifd(0x8769)[0x9003] == dt
    info(new, "JPEG", Image.open(new).width, Image.open(new).height, 3, 8, "ycbcr", orient=o,
         note="orientation set + full EXIF (" + ("MM" if o % 2 == 0 else "II") + ")")
    s3_rows.append(["s3/" + os.path.basename(new), o, "MM" if o % 2 == 0 else "II", "Canon", "Canon EOS 450D", dt,
                    desc3, desc3.encode("utf-8").hex(), "N", rat_str(la), "W", rat_str(lo),
                    "same scan data as s3/orientacao_%d.jpg (upright truth in s3_orientation.csv)" % o])
wcsv(os.path.join(T, "s3_exif.csv"), ["file", "orientation", "byte_order", "Make", "Model", "DateTimeOriginal",
                                      "ImageDescription_utf8", "ImageDescription_hex", "GPSLatitudeRef", "GPSLatitude",
                                      "GPSLongitudeRef", "GPSLongitude", "note"], s3_rows)
photos3 = ["vista_01.jpg", "vista_02.jpg",
           "vista_03.jpg", "vista_04.jpg",
           "vista_05.jpg", "vista_06.jpg", "vista_07.jpg",
           "vista_08.jpg", "vista_09.jpg",
           "foto_07.png"]
ph_rows = []
for i, n in enumerate(photos3):
    p = os.path.join(S3, f"foto_{i + 1:02d}.jpg")
    im = photo(n, 1200)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=95, subsampling=0); open(p, "wb").write(buf.getvalue())
    a = ref_decode(p)
    d1 = io.BytesIO(); Image.fromarray(a).save(d1, "JPEG", quality=85)
    d2 = io.BytesIO(); Image.fromarray(a).save(d2, "JPEG", quality=85, optimize=True)
    assert np.array_equal(np.asarray(Image.open(io.BytesIO(d1.getvalue()))), np.asarray(Image.open(io.BytesIO(d2.getvalue()))))
    ph_rows.append(["s3/" + os.path.basename(p), a.shape[1], a.shape[0], len(d1.getvalue()), len(d2.getvalue()),
                    f"{100 * (1 - len(d2.getvalue()) / len(d1.getvalue())):.2f}"])
    info(p, "JPEG", a.shape[1], a.shape[0], 3, 8, "ycbcr", note="s3 photo (q95 4:4:4 source)")
    pix(p, a, exact=False, note="s3 photo")
wcsv(os.path.join(T, "s3_photos.csv"), ["file", "w", "h", "pillow_q85_bytes", "pillow_q85_optimize_bytes",
                                        "saving_pct"], ph_rows)

# ================================================================= S4
S4 = os.path.join(M, "s4")
# logo with alpha: transparent pixels carry BLACK colour so non-premultiplied resampling shows dark fringes
SS = 4
Wl, Hl = 800, 400
big = Image.new("L", (Wl * SS, Hl * SS), 0)
dr = ImageDraw.Draw(big)
dr.ellipse([40 * SS, 40 * SS, 360 * SS, 360 * SS], fill=255)
dr.ellipse([90 * SS, 90 * SS, 310 * SS, 310 * SS], fill=0)
dr.rectangle([150 * SS, 150 * SS, 250 * SS, 250 * SS], fill=255)
for k, x in enumerate(range(400, 760, 90)):
    dr.rectangle([x * SS, (120 + 20 * (k % 2)) * SS, (x + 60) * SS, 300 * SS], fill=255)
dr.line([(400 * SS, 330 * SS), (760 * SS, 330 * SS)], fill=255, width=6 * SS)
alpha = np.asarray(big.resize((Wl, Hl), Image.BOX))
logo = np.zeros((Hl, Wl, 4), np.uint8)
logo[..., 0], logo[..., 1], logo[..., 2] = 150, 30, 40
logo[alpha == 0, :3] = 0
logo[..., 3] = alpha
p_logo = os.path.join(S4, "logotipo_ahlb_alfa.png")
write_png(p_logo, logo, 6, 8)
info(p_logo, "PNG", Wl, Hl, 4, 8, "rgba", note="logo with alpha; RGB of transparent pixels is black (fringe trap)")
pix(p_logo, logo, note="logo with alpha")

REF = md(T, "s4_ref")
s4_inputs = sorted(f for f in os.listdir(S4) if os.path.isfile(os.path.join(S4, f)))
assert len(s4_inputs) == 24, s4_inputs
ref_rows = []
for f in s4_inputs:
    p = os.path.join(S4, f)
    a = np.asarray(Image.open(p))
    hh, ww = a.shape[:2]
    if f.startswith("foto_"):
        ow, oh = RR.fit_inside(ww, hh, 300)
        for flt in ("box", "triangle", "lanczos3"):
            out = RR.resample(a, ow, oh, flt)
            q = os.path.join(REF, f"{os.path.splitext(f)[0]}_{flt}_{ow}x{oh}.png")
            write_png(q, out, 2, 8)
            pl = np.asarray(Image.fromarray(a).resize((ow, oh), {"box": Image.BOX, "triangle": Image.BILINEAR,
                                                                  "lanczos3": Image.LANCZOS}[flt]), np.float64)
            ref_rows.append([f"s4/{f}", flt, ow, oh, h(out), os.path.relpath(q, T),
                             f"{np.sqrt(((pl - out) ** 2).mean()):.3f}"])
cb = np.asarray(Image.open(os.path.join(S4, "xadrez_1px.png")))
cbm = {}
for size in (512, 256):
    for flt in ("box", "triangle", "lanczos3"):
        o = RR.resample(cb, size, size, flt)
        cbm[f"{flt}_{size}"] = {"mean": dec3(Fraction(int(o.astype(np.int64).sum()), o.size)),
                                "min": int(o.min()), "max": int(o.max())}
flat = RR.flatten(logo, (255, 255, 255))
qf = os.path.join(REF, "logotipo_ahlb_alfa_sobre_branco.png")
write_png(qf, flat, 2, 8)
lo300 = RR.fit_inside(Wl, Hl, 300)
logo_l3 = RR.resample(logo, *lo300, "lanczos3")
write_png(os.path.join(REF, f"logotipo_ahlb_alfa_lanczos3_{lo300[0]}x{lo300[1]}.png"), logo_l3, 6, 8)
# fill-crop stretch: QA-side 4000x2667 and 2667x4000 grids
QA4 = md(QA, "s4")
gw, gh = 4000, 2667
gy, gx = np.mgrid[0:gh, 0:gw]
grid = np.zeros((gh, gw, 3), np.uint8)
grid[..., 0] = (gx * 255 // (gw - 1)).astype(np.uint8)
grid[..., 1] = (gy * 255 // (gh - 1)).astype(np.uint8)
grid[..., 2] = 128
grid[(gx % 100 == 0) | (gy % 100 == 0)] = 0
write_png(os.path.join(QA4, "grelha_4000x2667.png"), grid, 2, 8, filters=(1,), level=9)
write_png(os.path.join(QA4, "grelha_2667x4000.png"), np.ascontiguousarray(grid.transpose(1, 0, 2)), 2, 8,
          filters=(1,), level=9)


def fill_geom(w, hh, box_w, box_h, anchor):
    s = max(Fraction(box_w, w), Fraction(box_h, hh))
    rw = max(box_w, int(math.floor(w * s + Fraction(1, 2))))
    rh = max(box_h, int(math.floor(hh * s + Fraction(1, 2))))
    x0 = (rw - box_w) // 2
    y0 = 0 if anchor == "top" else (rh - box_h) // 2
    return {"scale": f"{s.numerator}/{s.denominator}", "resized": [rw, rh], "crop_xy": [x0, y0], "out": [box_w, box_h]}


heat = {"pair": ["s1/diff/a.png", "s1/diff/b.png"], "rule": "pixel = min(255, |a-b| * k) per channel",
        "nonzero_block_xywh": [BX, BY, BW, BW], "abs_diff_in_block": 10, "abs_diff_elsewhere": 0,
        "examples": {str(k): {"in_block": min(255, 10 * k), "elsewhere": 0} for k in (1, 4, 10, 16, 26, 30)}}
jdump("s4_reference.json", {
    "_note": "Reference resampler = gen/ref_resample.py (conventions in its docstring). Thumbnails at fit-inside 300.",
    "inputs_24_in_order": ["s4/" + f for f in s4_inputs],
    "run_recipe_access1600_thumb300": {f"s4/{f}": {"access_1600": list(RR.fit_inside(*Image.open(os.path.join(S4, f)).size, 1600)),
                                                    "thumb_300": list(RR.fit_inside(*Image.open(os.path.join(S4, f)).size, 300))}
                                       for f in s4_inputs},
    "manifest_rows": 48,
    "checkerboard_means_srgb": cbm,
    "checkerboard_expected": "188 +-1 for every filter (50 % linear -> sRGB 187.516)",
    "flatten_logo_on_white": {"reference_png": "s4_ref/logotipo_ahlb_alfa_sobre_branco.png", "sha256": h(flat),
                              "bg": [255, 255, 255], "rule": "linear light: c*a + bg*(1-a), then sRGB, half up"},
    "logo_lanczos3_300": {"reference_png": f"s4_ref/logotipo_ahlb_alfa_lanczos3_{lo300[0]}x{lo300[1]}.png",
                          "sha256": h(logo_l3), "rule": "premultiplied alpha"},
    "fill_crop": {"qa_inputs": ["check_inputs/s4/grelha_4000x2667.png", "check_inputs/s4/grelha_2667x4000.png"],
                  "rule": "scale=max(bw/w,bh/h); resized dims floor(dim*scale+0.5); crop x centred; y centred or 0 (top)",
                  "4000x2667_to_300x300_centre": fill_geom(4000, 2667, 300, 300, "centre"),
                  "4000x2667_to_300x300_top": fill_geom(4000, 2667, 300, 300, "top"),
                  "2667x4000_to_300x300_centre": fill_geom(2667, 4000, 300, 300, "centre"),
                  "2667x4000_to_300x300_top": fill_geom(2667, 4000, 300, 300, "top"),
                  "note": "for the landscape grid top == centre (crop only moves horizontally); the portrait grid "
                          "is where the anchor matters"},
    "heatmap": heat,
})
wcsv(os.path.join(T, "s4_ref.csv"), ["file", "filter", "w", "h", "sha256", "reference_png",
                                     "rmse_vs_pillow_same_filter_srgb_space"], ref_rows)

# ================================================================= S5
S5 = os.path.join(M, "s5")


def tiff_tag(path, want):
    d = open(path, "rb").read()
    E = ">" if d[:2] == b"MM" else "<"
    off = struct.unpack(E + "I", d[4:8])[0]
    n = struct.unpack(E + "H", d[off:off + 2])[0]
    for k in range(n):
        tag, typ, cnt, val = struct.unpack(E + "HHII", d[off + 2 + 12 * k: off + 14 + 12 * k])
        if tag == want:
            return d[val:val + cnt]
    return None


def s15(b):
    return Fraction(struct.unpack(">i", b)[0], 65536)


def icc_parse(icc):
    n = struct.unpack(">I", icc[128:132])[0]
    tags = {}
    for k in range(n):
        sig, o, ln = struct.unpack(">4sII", icc[132 + 12 * k: 144 + 12 * k])
        tags[sig.decode()] = icc[o:o + ln]
    out = {"desc": None, "model": None}
    d = tags["desc"]
    L = struct.unpack(">I", d[8:12])[0]
    out["desc"] = d[12:12 + L - 1].decode("ascii")
    if "rXYZ" in tags:
        out["model"] = "matrix/TRC"
        out["M"] = [[s15(tags[c][8 + 4 * r:12 + 4 * r]) for c in ("rXYZ", "gXYZ", "bXYZ")] for r in range(3)]
        out["gamma"] = Fraction(struct.unpack(">H", tags["rTRC"][12:14])[0], 256)
    elif "kTRC" in tags:
        out["model"] = "gray TRC"
        out["gamma"] = Fraction(struct.unpack(">H", tags["kTRC"][12:14])[0], 256)
    out["wtpt"] = [s15(tags["wtpt"][8 + 4 * r:12 + 4 * r]) for r in range(3)]
    out["colour_space"] = icc[16:20].decode()
    return out


def lab(xyz, wp):
    eps, kap = 216 / 24389, 24389 / 27
    f = []
    for v, w in zip(xyz, wp):
        t = v / w
        f.append(t ** (1 / 3) if t > eps else (kap * t + 16) / 116)
    return (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))


def de2000(l1, l2):
    L1, a1, b1 = l1; L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dL = L2 - L1; dC = C2p - C1p
    if C1p * C2p == 0:
        dh = 0
    elif abs(h2p - h1p) <= 180:
        dh = h2p - h1p
    elif h2p - h1p > 180:
        dh = h2p - h1p - 360
    else:
        dh = h2p - h1p + 360
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lb = (L1 + L2) / 2; Cbp = (C1p + C2p) / 2
    if C1p * C2p == 0:
        hb = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hb = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hb = (h1p + h2p + 360) / 2
    else:
        hb = (h1p + h2p - 360) / 2
    Tt = 1 - 0.17 * math.cos(math.radians(hb - 30)) + 0.24 * math.cos(math.radians(2 * hb)) + \
        0.32 * math.cos(math.radians(3 * hb + 6)) - 0.20 * math.cos(math.radians(4 * hb - 63))
    dth = 30 * math.exp(-(((hb - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lb - 50) ** 2 / math.sqrt(20 + (Lb - 50) ** 2)
    Sc = 1 + 0.045 * Cbp; Sh = 1 + 0.015 * Cbp * Tt
    Rt = -math.sin(math.radians(2 * dth)) * Rc
    return math.sqrt((dL / Sl) ** 2 + (dC / Sc) ** 2 + (dH / Sh) ** 2 + Rt * (dC / Sc) * (dH / Sh))


icc_rows = []
icc_cache = {}
for f in sorted(os.listdir(S5)):
    p = os.path.join(S5, f)
    b = tiff_tag(p, 34675)
    pi = icc_parse(b) if b else {"desc": "", "model": ""}
    icc_cache[f] = pi
    icc_rows.append(["s5/" + f, pi["desc"], pi["model"], str(pi.get("gamma", "")),
                     float(pi["gamma"]) if pi.get("gamma") else ""])
wcsv(os.path.join(T, "s5_icc.csv"), ["file", "icc_desc", "icc_model", "trc_gamma_exact", "trc_gamma"], icc_rows)

adobe = icc_cache["carta_cor_adobergb.tif"]
Ma = np.array([[float(v) for v in r] for r in adobe["M"]])
ga = float(adobe["gamma"])
wp = [float(v) for v in adobe["wtpt"]]
srgb_d50 = np.array([[0.4360747, 0.3850649, 0.1430804], [0.2225045, 0.7168786, 0.0606169],
                     [0.0139322, 0.0971045, 0.7141733]])
lab_rows = []
for r in csv.DictReader(open(os.path.join(T, "s5_patches_adobergb_to_srgb.csv"))):
    v16 = np.array([int(r["adobe_r16"]), int(r["adobe_g16"]), int(r["adobe_b16"])], np.float64)
    xyz = Ma @ ((v16 / 65535.0) ** ga)
    L = lab(xyz, wp)
    s8 = np.array([int(r["srgb_r8_analytic"]), int(r["srgb_g8_analytic"]), int(r["srgb_b8_analytic"])])
    xyz_c = srgb_d50 @ RR.srgb_to_lin(s8.astype(np.uint8))
    Lc = lab(xyz_c, (0.9642, 1.0, 0.8249))
    row, col = int(r["row"]), int(r["col"])
    lab_rows.append([row, col, col * 100, row * 100, 100, 100, f"{L[0]:.4f}", f"{L[1]:.4f}", f"{L[2]:.4f}",
                     f"{Lc[0]:.4f}", f"{Lc[1]:.4f}", f"{Lc[2]:.4f}", f"{de2000(L, Lc):.4f}", r["clipped"]])
wcsv(os.path.join(T, "s5_lab_d50.csv"), ["row", "col", "x", "y", "w", "h", "L_master", "a_master", "b_master",
                                         "L_srgb_copy", "a_srgb_copy", "b_srgb_copy", "dE00_copy_vs_master",
                                         "clipped_out_of_srgb"], lab_rows)
# sky steps (array is analytic in make_pixmill.py: no randomness) -- verified against pixels.csv
H5, W5 = 900, 1400
t5 = np.linspace(0, 1, H5)[:, None]
sky = np.stack([0.32 + 0.20 * t5, 0.50 + 0.22 * t5, 0.78 + 0.12 * t5], -1) * np.ones((1, W5, 1))
sky16 = np.clip(np.round(sky * 65535), 0, 65535).astype(np.uint16)
assert h(sky16) == pixcsv["s5/VID-1900_ceu_gradiente.tif"]["sha256"]
lin = (sky16[:, :1].astype(np.float64) / 65535) ** ga
xyz = lin @ Ma.T
sl = np.clip(xyz @ np.linalg.inv(srgb_d50).T, 0, 1)
s8 = RR.lin_to_srgb8(sl)
naive8 = np.floor(sky16[:, :1].astype(np.float64) / 257 + 0.5).astype(np.int64)


def steps(col):
    d = np.abs(np.diff(col.astype(np.int64), axis=0))
    return [int(d[:, 0, c].max()) for c in range(3)]


jdump("s5_stretch.json", {
    "sky_steps": {"file": "s5/VID-1900_ceu_gradiente.tif",
                  "note": "the gradient runs top->bottom; every row is constant, so the largest step ALONG A ROW is 0. "
                          "Steps below are between vertically adjacent pixels (down a column), per channel R,G,B.",
                  "along_row_max_step": 0,
                  "down_column_max_step_16bit": steps(sky16[:, :1]),
                  "down_column_max_step_8bit_after_adobe_to_srgb_round_half_up": steps(s8),
                  "down_column_max_step_8bit_naive_v_div_257": steps(naive8[:, :, :])},
    "icc": "truth/s5_icc.csv (13 masters; desc text + model; TRC gamma is u8Fixed8 so 2.2 is stored as 563/256)",
    "lab": "truth/s5_lab_d50.csv: patch boxes, D50 Lab of the 16-bit master (matrix/TRC from the embedded profile, "
           "s15Fixed16 values as stored, white = profile wtpt) and of the analytic 8-bit sRGB copy; dE00 between them. "
           "Patch (0,0) is out of sRGB gamut: its copy can not be within 1.0 of the master (clipped).",
})


def gray_icc(desc, gamma):
    from imgio import _curv, _desc, _text, _xyz, _s15
    tags = [(b"desc", _desc(desc)), (b"cprt", _text("No copyright, use freely")),
            (b"wtpt", _xyz(0.9642, 1.0, 0.8249)), (b"kTRC", _curv(gamma))]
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
    header = struct.pack(">I", size) + b"none" + bytes([2, 0x10, 0, 0]) + b"mntrGRAYXYZ " + \
        struct.pack(">HHHHHH", 2024, 1, 1, 0, 0, 0) + b"acsp" + b"\x00" * 4 + struct.pack(">I", 0) + b"\x00" * 8 + \
        b"\x00" * 8 + struct.pack(">I", 0) + _s15(0.9642) + _s15(1.0) + _s15(0.8249) + b"\x00" * 4 + b"\x00" * 16 + \
        b"\x00" * 28
    assert len(header) == 128
    return header + table + body


QA5 = md(QA, "s5")
gicc = gray_icc("Gray Gamma 2.2 compatible", 2.2)
g8 = 255 - np.asarray(photo("vista_07.jpg", 1000, "L"), np.int64)
rng = R(5)
g16 = np.clip(g8 * 257 + rng.integers(-128, 129, g8.shape), 0, 65535).astype(np.uint16)
p_g = os.path.join(QA5, "negativo_gray_icc.tif")
write_tiff(p_g, g16, bits=16, order="MM", compression=5, predictor=2, rows_per_strip=16, icc=gicc, dpi=1200)
gp = icc_parse(gicc)
Y = (g16.astype(np.float64) / 65535.0) ** float(gp["gamma"])
gref = RR.lin_to_srgb8(Y)
write_png(os.path.join(T, "s5_negativo_gray_srgb_ref.png"), gref, 0, 8)
try:
    lc = ImageCms.buildTransform(ImageCms.ImageCmsProfile(io.BytesIO(gicc)), ImageCms.createProfile("sRGB"), "L", "RGB")
    lc8 = np.asarray(ImageCms.applyTransform(Image.fromarray((g16 >> 8).astype(np.uint8), "L"), lc))[..., 1]
    lcms_note = f"LittleCMS from the 8-bit-truncated plate: max |diff| vs reference = {int(np.abs(lc8.astype(int) - gref.astype(int)).max())}"
except Exception as e:  # informational only
    lcms_note = f"LittleCMS cross-check unavailable: {type(e).__name__}"
jdump("s5_gray_icc.json", {"file": "check_inputs/s5/negativo_gray_icc.tif", "size": [g16.shape[1], g16.shape[0]],
                           "icc_desc": gp["desc"], "icc_model": gp["model"], "trc_gamma_exact": str(gp["gamma"]),
                           "pixels_sha256_u16le": h(g16),
                           "reference_srgb_png": "s5_negativo_gray_srgb_ref.png", "reference_sha256": h(gref),
                           "rule": "Y = (v/65535)^gamma (gray PCS = Y * D50 white -> R=G=B=Y in sRGB); sRGB encode; "
                                   "round half up; check within 1 code",
                           "cross_check": lcms_note})
info(p_g, "TIFF", g16.shape[1], g16.shape[0], 1, 16, "gray", icc="Gray Gamma 2.2 compatible", dpi="1200",
     note="QA-side stretch: MM LZW pred2 grey + gray-TRC ICC")
pix(p_g, g16, note="QA-side stretch")

# ================================================================= S6
S6 = os.path.join(M, "s6")


def strip_app1(data):
    return replace_app1(data, None)


f22 = os.path.join(S6, "familia_sousa_022.jpg")
p_copy = os.path.join(S6, "familia_sousa_022 - Copia.jpg")
open(p_copy, "wb").write(open(f22, "rb").read())
a019 = ref_decode(os.path.join(S6, "familia_sousa_019.jpg"))
a020 = ref_decode(os.path.join(S6, "familia_sousa_020.jpg"))
a021 = ref_decode(os.path.join(S6, "familia_sousa_021.jpg"))
DTO6 = "2009:06:13 11:02:40"


def exif6(dto):
    pl, _ = build_exif([(0x010F, 2, b"Canon"), (0x0110, 2, b"Canon PowerShot A570 IS"), (0x0132, 2, dto.encode())],
                       [(0x9000, 7, b"0220"), (0x9003, 2, dto.encode())])
    return pl


p419 = os.path.join(S6, "paroquia_web_0419.jpg")
b = io.BytesIO(); Image.fromarray(a019).save(b, "JPEG", quality=60, exif=exif6(DTO6)); open(p419, "wb").write(b.getvalue())
p420 = os.path.join(S6, "paroquia_web_0420.jpg")
b = io.BytesIO(); Image.fromarray(a020).save(b, "JPEG", quality=95, exif=exif6(DTO6)); d420 = b.getvalue()
open(p420, "wb").write(d420)
p420s = os.path.join(S6, "paroquia_web_0420_sem_exif.jpg")
open(p420s, "wb").write(strip_app1(d420))
assert open(p420s, "rb").read() != d420 and np.array_equal(ref_decode(p420s), ref_decode(p420))
assert not Image.open(p420s).getexif()
p421 = os.path.join(S6, "paroquia_web_0421_metade.jpg")
half = Image.fromarray(a021).resize((a021.shape[1] // 2, a021.shape[0] // 2), Image.LANCZOS)
b = io.BytesIO(); half.save(b, "JPEG", quality=85); open(p421, "wb").write(b.getvalue())
for p, note in ((p_copy, "byte-identical copy of familia_sousa_022.jpg"), (p419, "familia_sousa_019 re-saved q60 (+EXIF)"),
                (p420, "familia_sousa_020 re-saved q95 (+EXIF)"), (p420s, "paroquia_web_0420 with APP1 removed"),
                (p421, "familia_sousa_021 at 50 % re-saved q85")):
    a = ref_decode(p)
    info(p, "JPEG", a.shape[1], a.shape[0], 3, 8, "ycbcr", note=note)
    pix(p, a, exact=False, note=note)

# content groups by construction: make_pixmill s6 file i (0-based) uses pool[i % 24]; '(1)' file uses pool[3]
POOL_N = 24
content = {}
for i in range(40):
    content.setdefault(i % POOL_N, [])
names6 = sorted(os.listdir(S6))
by_index = {}
for f in names6:
    if f.startswith("familia_sousa_0"):
        i = int(f[14:17]) - 1
        by_index.setdefault(i, []).append(f)
refused = {"familia_sousa_017.jpg": ("empty_file", "zero bytes"),
           "familia_sousa_010.jpg": ("unsupported_coding", "SOF9 arithmetic-coded JPEG")}
groups = {}
for i, fs in by_index.items():
    for f in fs:
        if f in refused:
            continue
        key = 3 if "(1)" in f else (i % POOL_N)
        if f == "familia_sousa_022 - Copia.jpg":
            key = 21
        groups.setdefault(("pool", key), []).append(f)
groups[("pool", 18)].append("paroquia_web_0419.jpg")
groups[("pool", 19)] += ["paroquia_web_0420.jpg", "paroquia_web_0420_sem_exif.jpg"]
groups[("pool", 20)].append("paroquia_web_0421_metade.jpg")


def dhash(p):
    im = Image.open(p).convert("L").resize((9, 8), Image.LANCZOS)
    a = np.asarray(im, np.int64)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int("".join("1" if x else "0" for x in bits), 2)


dh = {f: dhash(os.path.join(S6, f)) for f in names6 if f not in refused}
pixh = {f: h(ref_decode(os.path.join(S6, f))) for f in dh}
exact_groups = {}
for f, hv in pixh.items():
    exact_groups.setdefault(hv, []).append(f)
exact_groups = sorted(sorted(v) for v in exact_groups.values() if len(v) > 1)
grows = []
gid = 0
multi = sorted((sorted(v) for v in groups.values() if len(v) > 1), key=lambda v: v[0])
within, across = [], []
for v in multi:
    gid += 1
    planted = any(x.startswith("paroquia") or "Copia" in x for x in v)
    for f in v:
        ex = [e for e in exact_groups if f in e]
        grows.append([f"G{gid:02d}", "s6/" + f, "planted (enrichment)" if planted else "incidental (same source photo in make_pixmill pool)",
                      "exact" if ex else "near", "s6/" + ex[0][0] if ex else ""])
    for x in v:
        for y in v:
            if x < y:
                within.append(bin(dh[x] ^ dh[y]).count("1"))
allg = [set(v) for v in multi]
fl = sorted(dh)
for i, x in enumerate(fl):
    for y in fl[i + 1:]:
        if not any(x in g and y in g for g in allg):
            across.append(bin(dh[x] ^ dh[y]).count("1"))
wcsv(os.path.join(T, "s6_groups.csv"), ["group", "member", "origin", "kind", "exact_group_first_member"], grows)
dto_rows = []
for f in names6:
    p = os.path.join(S6, f)
    try:
        ex = Image.open(p).getexif()
        dto = ex.get_ifd(0x8769).get(0x9003, "")
    except Exception:
        dto = ""
    dto_rows.append(["s6/" + f, dto])
# stretch: progressive JPEG cut after its third scan (QA-side)
QA6 = md(QA, "s6")
pdata = open(os.path.join(S6, "familia_sousa_002.jpg"), "rb").read()
sos = [i for i in range(len(pdata) - 1) if pdata[i] == 0xFF and pdata[i + 1] == 0xDA]
cut = pdata[:sos[3]]
p_cut = os.path.join(QA6, "familia_sousa_002_cortada_3_scans.jpg")
open(p_cut, "wb").write(cut)
part = ref_decode(p_cut, truncated=True)
write_png(os.path.join(T, "s6_partial_ref.png"), part, 2, 8)
jdump("s6_truth.json", {
    "refusals": [{"file": "s6/" + k, "reason_code": v[0], "reason": v[1]} for k, v in sorted(refused.items())],
    "png_named_jpeg": {"file": "s6/familia_sousa_016.jpeg", "true_format": "PNG", "expect": "read, not refused"},
    "cmyk": "s6/familia_sousa_007..009.jpg must be converted (the refusal list holds exactly the 2 rows above)",
    "exact_groups_by_decoded_pixels": [["s6/" + x for x in e] for e in exact_groups],
    "exact_groups_note": "the existing 'familia_sousa_018 (1).jpg' is NOT pixel-identical to familia_sousa_004.jpg "
                         "(800x643 baseline vs 640x514 progressive of the same photo): it is a near-duplicate. The "
                         "two exact groups are the new byte copy of 022 and the EXIF-stripped copy of paroquia_web_0420.",
    "near_groups": "truth/s6_groups.csv (every multi-member group; same source photo = same group)",
    "planted_near_pairs": [["s6/familia_sousa_019.jpg", "s6/paroquia_web_0419.jpg", "q60 re-save"],
                           ["s6/familia_sousa_020.jpg", "s6/paroquia_web_0420.jpg", "q95 re-save (+ pixel-identical EXIF-stripped copy)"],
                           ["s6/familia_sousa_021.jpg", "s6/paroquia_web_0421_metade.jpg", "50 % + q85"]],
    "incidental_groups": sum(1 for v in multi if not any(x.startswith("paroquia") or "Copia" in x for x in v)),
    "incidental_note": "make_pixmill reuses its 24-photo pool for files 025-040 and the '(1)' file, so 15 pairs + 1 "
                       "triple of same-photo files already exist (different size/quality): a correct near-duplicate "
                       "finder groups them too. CMYK members (007-009) group only if converted, not refused.",
    "dhash_9x8_lanczos_gray": {"within_group_hamming_max": max(within), "within_group_hamming": sorted(within),
                               "across_groups_hamming_min": min(across)},
    "dto_names_stretch": {"rows": dto_rows, "collision": ["s6/paroquia_web_0419.jpg", "s6/paroquia_web_0420.jpg"],
                          "note": "only the new paroquia files carry DateTimeOriginal; 0419 and 0420 share it "
                                  "(collision suffix); every other file falls back to its stated rule"},
    "progressive_partial": {"file": "check_inputs/s6/familia_sousa_002_cortada_3_scans.jpg", "cut_before_scan": 4,
                            "scans_in_full_file": len(sos), "reference_png": "s6_partial_ref.png",
                            "reference_sha256": h(part), "rule": "<= 8 vs reference partial decode (libjpeg-turbo via Pillow)"},
})

# ================================================================= S8
s8 = list(csv.DictReader(open(os.path.join(T, "s8_dzi.csv"))))
items = sorted(({"id": os.path.splitext(os.path.basename(r["file"]))[0], "width": int(r["displayed_w"]),
                 "height": int(r["displayed_h"]), "levels": int(r["dzi_levels"])} for r in s8), key=lambda x: x["id"])
jdump("s8_api.json", {"id_rule": "file stem (ordinal sort)", "geometry": "displayed (after EXIF/TIFF orientation)",
                      "items": items, "total": len(items),
                      "page_offset2_limit3": {"ids": [x["id"] for x in items[2:5]], "total": len(items)},
                      "unknown_id_example": "TILE-99", "negative_offset": 400})

# ================================================================= S9
S9 = os.path.join(M, "s9")
t9 = {r["file"]: r for r in csv.DictReader(open(os.path.join(T, "s9_crop_deskew.csv")))}
QA9 = md(QA, "s9")
REF9 = md(T, "s9_ajustes_ref")


def rot_pt(x, y, ang, W, H):
    """Point in the original frame -> frame after PIL rotate(ang, expand=True)."""
    th = math.radians(ang)
    nw = abs(W * math.cos(th)) + abs(H * math.sin(th))
    nh = abs(W * math.sin(th)) + abs(H * math.cos(th))
    dx, dy = x - W / 2, y - H / 2
    return dx * math.cos(th) + dy * math.sin(th) + nw / 2, -dx * math.sin(th) + dy * math.cos(th) + nh / 2


aj = []
ref9 = {}
bgc = {"white": (250, 250, 247), "black": (8, 8, 8), "torn": (250, 250, 247)}
for key, mode in (("s9/abilio_scan_005.tif", "crop"), ("s9/abilio_scan_006.tif", "angle"),
                  ("s9/abilio_scan_007.tif", "both")):
    r = t9[key]
    im = Image.open(os.path.join(M, key)).convert("RGB")
    W, H = im.size
    sk = float(r["skew_deg_ccw"])
    if mode == "crop":
        box = (int(r["bbox_x0"]), int(r["bbox_y0"]), int(r["bbox_x1"]) - int(r["bbox_x0"]),
               int(r["bbox_y1"]) - int(r["bbox_y0"]))
        out = im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
        aj.append([os.path.basename(key), *box, ""])
    else:
        ang = -sk
        rot = im.rotate(ang, resample=Image.BICUBIC, expand=True, fillcolor=bgc[r["border"]])
        if mode == "angle":
            out = rot
            aj.append([os.path.basename(key), "", "", "", "", f"{ang:.2f}"])
        else:
            pts = [tuple(map(float, q.split(","))) for q in r["content_corners_tl_tr_bl_br"].split()]
            rp = [rot_pt(x, y, ang, W, H) for x, y in pts]
            x0 = round(min(p[0] for p in rp)); y0 = round(min(p[1] for p in rp))
            x1 = round(max(p[0] for p in rp)); y1 = round(max(p[1] for p in rp))
            box = (x0, y0, x1 - x0, y1 - y0)
            out = rot.crop((x0, y0, x1, y1))
            aj.append([os.path.basename(key), *box, f"{ang:.2f}"])
    a = np.asarray(out)
    q = os.path.join(REF9, os.path.splitext(os.path.basename(key))[0] + f"_{mode}.png")
    write_png(q, a, 2, 8)
    ref9[key] = {"mode": mode, "output_size": [a.shape[1], a.shape[0]], "sha256": h(a),
                 "reference_png": os.path.relpath(q, T)}
aj.append(["abilio_scan_099.tif", 10, 10, 500, 400, ""])
wcsv(os.path.join(QA9, "ajustes.csv"), ["ficheiro", "x", "y", "largura", "altura", "angulo"], aj)
# stretch: 4 cards scanned sideways
QA9d = md(QA9, "deitadas")
rng = R(9)
qt_rows = []
for k, (n, turn) in enumerate((("foto_01.png", 90), ("foto_03.png", 270), ("foto_05.png", 90), ("foto_06.png", 270))):
    content = photo(n, 800)
    cw, ch_ = content.size
    pad = int(rng.integers(70, 150))
    canvas = Image.new("RGB", (cw + 2 * pad, ch_ + 2 * pad), (250, 250, 247))
    canvas.paste(content, (pad, pad))
    stored = canvas.transpose(Image.Transpose.ROTATE_90 if turn == 270 else Image.Transpose.ROTATE_270)
    # 'turn' = counter-clockwise rotation that makes the stored scan upright
    back = stored.rotate(turn, expand=True)
    assert np.array_equal(np.asarray(back), np.asarray(canvas))
    p = os.path.join(QA9d, f"abilio_cartao_deitado_{k + 1}.tif")
    write_tiff(p, np.asarray(stored), order="II", compression=5, predictor=2, rows_per_strip=32, dpi=600)
    sw, sh = stored.size
    # content bbox in the stored frame
    if turn == 90:      # stored = canvas rotated 90 cw: canvas (x,y) -> stored (H-1-y, x)
        bx = (canvas.height - pad - ch_, pad, canvas.height - pad, pad + cw)
    else:               # stored = canvas rotated 90 ccw: canvas (x,y) -> stored (y, W-1-x)
        bx = (pad, canvas.width - pad - cw, pad + ch_, canvas.width - pad)
    qt_rows.append(["check_inputs/s9/deitadas/" + os.path.basename(p), turn, sw, sh, *bx, cw, ch_])
wcsv(os.path.join(T, "s9_quarter_turns.csv"), ["file", "rotate_ccw_deg_to_upright", "stored_w", "stored_h",
                                               "bbox_x0", "bbox_y0", "bbox_x1", "bbox_y1", "upright_content_w",
                                               "upright_content_h"], qt_rows)
jdump("s9_ajustes.json", {
    "file": "check_inputs/s9/ajustes.csv", "rows": ref9,
    "missing_row": "abilio_scan_099.tif (no such scan): warned and skipped",
    "conventions": "x,y,largura,altura in the frame AFTER the angle is applied; angulo = degrees counter-clockwise "
                   "applied as PIL rotate(angulo, BICUBIC, expand=True, fill = border colour) about the image centre; "
                   "angle-only rows: rotated image, no crop; crop-only rows: plain crop of the stored scan. Rotation "
                   "references depend on the interpolator; compare rotated rows with the idea's +-1 only if the "
                   "builder states bicubic, else use size +-1 and a mean-abs tolerance.",
    "pad_rule": "--pad N: box = truth bbox grown by N on every side, clipped to the image",
    "quarter_turns": "truth/s9_quarter_turns.csv (QA-side files check_inputs/s9/deitadas/; the 35 planted + 12 album scans in "
                     "masters/s9 need no turn)",
})

# ================================================================= S10
S10 = os.path.join(M, "s10")
imgs10 = []
for root, dirs, files in os.walk(S10):
    dirs.sort()
    for f in sorted(files):
        if f.lower().endswith(".png"):
            imgs10.append(os.path.join(root, f))


def dzi_files(w, hh, ts=256):
    L = math.ceil(math.log2(max(w, hh))) + 1
    tot = 0
    per = []
    for lv in range(L):
        sc = 2 ** (L - 1 - lv)
        lw, lh = math.ceil(w / sc), math.ceil(hh / sc)
        n = math.ceil(lw / ts) * math.ceil(lh / ts)
        per.append(n)
        tot += n
    return L, tot, per


plan_imgs = []
for p in imgs10:
    w, hh = Image.open(p).size
    L, tot, per = dzi_files(w, hh)
    plan_imgs.append({"file": unicodedata.normalize("NFC", rel(p)), "w": w, "h": hh, "dzi_levels": L, "tiles": tot,
                      "tiles_per_level": per})
n10 = len(imgs10)
jdump("s10_plan.json", {
    "input_images": n10,
    "note": "the only images under masters/s10 are the 3 PNGs in the NFD folder 'Coleção Çerveira/Postais da Ribeira "
            "1905'; a non-recursive scan of masters/s10 itself finds 0 images. Counts below are for INDIR = that "
            "folder (or a recursive scan of masters/s10).",
    "receita.yaml": {"access": n10, "thumb": n10, "web": n10,
                     "tiles": {"pyramids": n10, "dzi_files": n10, "tile_files": sum(x["tiles"] for x in plan_imgs)}},
    "receita_antiga.txt": {"access": n10, "thumb": n10, "web": n10, "watermark": "removed (warned, 0 outputs)",
                           "tiles": {"pyramids": n10, "dzi_files": n10, "tile_files": sum(x["tiles"] for x in plan_imgs)},
                           "deprecation_line": True},
    "receita_com_erro.yaml": "error at the line:column in s10_recipes.json; non-zero exit; nothing written",
    "images": plan_imgs,
})

# ================================================================= new info / pixels rows
fields = ["file", "format", "width", "height", "channels", "bits", "colour", "orientation", "icc", "dpi", "note"]
for r in INFO_NEW:
    r["file"] = r["file"]
with open(os.path.join(T, "info_enrich.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(INFO_NEW, key=lambda r: r["file"]))
with open(os.path.join(T, "pixels_enrich.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(PIX_NEW[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(PIX_NEW, key=lambda r: r["file"]))
print(json.dumps({"info_rows": len(INFO_NEW), "pix_rows": len(PIX_NEW),
                  "diff": {"rmse": round(rmse, 4), "psnr": round(psnr, 3)},
                  "dhash_within_max": max(within), "dhash_across_min": min(across),
                  "s3_opt_saving_mean": round(float(np.mean([float(r[5]) for r in ph_rows])), 2)}, indent=1))
