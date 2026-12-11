#!/usr/bin/env python3
"""Customer media images for fatrescue (s1-s8) + the s9 scale image, with truth.

Every image is written by fsimg.py (our own FAT/exFAT writer) and is sparse on disk; copy with `cp --sparse=always`
or `tar -S`. Photo content is procedural (no people), encoded as baseline/progressive JPEG with a hand-built EXIF
block (DateTimeOriginal + embedded thumbnail). Videos are real H.264 MP4s made by ffmpeg from its test-pattern source.

Needs: Pillow, numpy, ffmpeg (--ffmpeg). Usage:
  python -I make_images.py --out samples/images --truth truth [--seed 5] [--only s1,s3] [--scale]
  --scale writes s9/big-dense.img (240 MiB, 960 files) instead of the s1-s8 set.
Sizes (2026-12-11 clean-up): every image is small enough that one session's files stay under 300 MB even when
written dense (FAT32 cards use 512-byte or 1 KiB clusters, so they stay FAT32 by cluster count).
"""
import argparse, csv, datetime as dt, hashlib, io, json, os, random, struct, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fsimg import Image as Img, Fat, ExFat, write_mbr, write_gpt, SECTOR  # noqa: E402

MiB = 1 << 20
GiB = 1 << 30


# ------------------------------------------------------------------ content
# Camera that "took" the photos of the image being built: set per step (real makes/models, as the cards would carry).
CAM = [b"samsung\0", b"SM-A525F\0"]


def exif_block(when, make=None, model=None, thumb=None):
    make = make or CAM[0]; model = model or CAM[1]
    ents0, ents_exif, ents1 = [], [], []
    dto = when.strftime("%Y:%m:%d %H:%M:%S").encode() + b"\0"
    # layout: header(8) IFD0 | ExifIFD | IFD1 | data area
    def ifd(entries, next_off, base, data_area):
        out = struct.pack("<H", len(entries))
        for tag, typ, count, val in entries:
            if isinstance(val, bytes):
                if len(val) <= 4:
                    out += struct.pack("<HHI", tag, typ, count) + val.ljust(4, b"\0")
                else:
                    off = base + len(data_area[0])
                    data_area[0] += val + (b"\0" if len(val) % 2 else b"")
                    out += struct.pack("<HHII", tag, typ, count, off)
            else:
                fmt = "<HHIH2x" if typ == 3 else "<HHII"
                out += struct.pack(fmt, tag, typ, count, val)
        return out + struct.pack("<I", next_off)
    n0, ne, n1 = 5, 1, 3
    off0 = 8
    offe = off0 + 2 + 12 * n0 + 4
    off1 = offe + 2 + 12 * ne + 4
    data_base = off1 + 2 + 12 * n1 + 4
    area = [b""]
    ifd0 = ifd([(0x010F, 2, len(make), make), (0x0110, 2, len(model), model), (0x0112, 3, 1, 1),
                (0x0132, 2, 20, dto), (0x8769, 4, 1, offe)], off1 if thumb else 0, data_base, area)
    ifde = ifd([(0x9003, 2, 20, dto)], 0, data_base, area)
    if thumb:
        toff = data_base + len(area[0]) + 0
        # thumbnail goes after the data area, its offset must be known: compute area first
        area2 = [area[0]]
        ifd1 = ifd([(0x0103, 3, 1, 6), (0x0201, 4, 1, data_base + len(area[0])), (0x0202, 4, 1, len(thumb))], 0,
                   data_base, area2)
        tiff = b"II*\0" + struct.pack("<I", 8) + ifd0 + ifde + ifd1 + area[0] + thumb
    else:
        tiff = b"II*\0" + struct.pack("<I", 8) + ifd0 + ifde + b"\0" * (2 + 12 * n1 + 4) + area[0]
    payload = b"Exif\0\0" + tiff
    return b"\xFF\xE1" + struct.pack(">H", len(payload) + 2) + payload


def photo(rng, w, h):
    """Procedural landscape-ish picture: sky gradient, hills, blobs, grain."""
    y = np.linspace(0, 1, h)[:, None]
    top = np.array(rng.integers(60, 200, 3)); bot = np.array(rng.integers(100, 255, 3))
    sky = (top * (1 - y[..., None]) + bot * y[..., None]) * np.ones((1, w, 1))
    img = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for k in range(int(rng.integers(2, 5))):
        base = int(h * rng.uniform(0.45, 0.8))
        pts = [(0, h)] + [(x, base - int(40 * np.sin(x / rng.uniform(30, 90) + k))) for x in range(0, w + 20, 20)] + [(w, h)]
        d.polygon(pts, fill=tuple(int(v) for v in rng.integers(20, 160, 3)))
    for _ in range(int(rng.integers(3, 12))):
        x, yy, r = int(rng.integers(0, w)), int(rng.integers(0, h)), int(rng.integers(5, w // 6))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    arr = np.asarray(img).astype(np.int16) + rng.integers(-6, 7, (h, w, 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def jpeg(rng, when, w=640, h=427, q=80, progressive=False, thumb=True):
    im = photo(rng, w, h)
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, progressive=progressive)
    main = b.getvalue()
    th = None
    if thumb:
        tb = io.BytesIO(); im.resize((160, 107)).save(tb, "JPEG", quality=70); th = tb.getvalue()
    return main[:2] + exif_block(when, thumb=th) + main[2:]


def mp4(ff, seconds, size="640x360", rate=25, seed=0, bitrate="1500k"):
    cmd = [ff, "-v", "error", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate={rate}", "-f", "lavfi", "-i",
           f"sine=frequency={300 + seed * 37}:sample_rate=48000", "-t", str(seconds), "-c:v", "libx264", "-preset",
           "veryfast", "-b:v", bitrate, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-fflags", "+bitexact",
           "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-threads", "1"]
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix=".mp4")
    os.close(fd)
    try:
        subprocess.run(cmd + ["-y", tmp], check=True, capture_output=True)
        return open(tmp, "rb").read()
    finally:
        os.remove(tmp)


def md5(b):
    return hashlib.md5(b).hexdigest()


# ------------------------------------------------------------------ truth helpers
class Truth:
    def __init__(self, path):
        self.path, self.rows, self.extra = path, [], {}

    def add(self, **kw):
        self.rows.append(kw)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump({"files": self.rows, **self.extra}, open(self.path, "w"), indent=1, default=str)


def t_local(base, rng, span_h=10):
    return base + dt.timedelta(seconds=int(rng.integers(0, span_h * 3600)))


# ------------------------------------------------------------------ s1
def s1(out, T, rng, ff):
    CAM[:] = [b"Canon\0", b"Canon EOS 250D\0"]
    """The wedding card: two camera folders, a PC-made LFN folder, an MP4, a planted chain loop, plus the laptop
    backup folders (26 more folders, ~200 files, 10 photos split into 2-4 cluster runs; own RNG, seed 7101) written
    before the FAT. Then the superfloppy stick."""
    os.makedirs(out, exist_ok=True)
    size = 48 * MiB
    img = Img(os.path.join(out, "sd-wedding.img"), size)
    part = 8192
    write_mbr(img, [(0x0C, part, size // SECTOR - part)])
    fs = Fat(img, part, size // SECTOR - part, 32, 1, label="CANON_DC", oem=b"MSWIN4.1")
    tr = Truth(os.path.join(T, "s1-sd-wedding.json"))
    fs.add(["DCIM"], is_dir=True, lfn=False)
    base = dt.datetime(2024, 8, 17, 13, 0, 0)
    n = 0
    for folder in ("100CANON", "101CANON"):
        fs.add(["DCIM", folder], is_dir=True, lfn=False)
        # FAT32 dirs grow: give each camera folder enough clusters (1000 entries x 32 B)
    for d in fs.dirs:
        pass
    for key in [("DCIM", "100CANON"), ("DCIM", "101CANON")]:
        fs.dirs[key]["clusters"] = fs.dirs[key]["clusters"] + fs.alloc(8 * 4096 // fs.csize())
        ch = fs.dirs[key]["clusters"]
        for a, b in zip(ch, ch[1:]):
            fs.fat[a] = b
        fs.fat[ch[-1]] = fs.eoc
    for folder, count in (("100CANON", 999), ("101CANON", 901)):
        for i in range(count):
            n += 1
            when = base + dt.timedelta(seconds=n * 11 + int(rng.integers(0, 9)))
            data = jpeg(rng, when, 480, 320, q=75, thumb=(n % 4 == 0))
            name = f"IMG_{n:04d}.JPG"
            fs.add(["DCIM", folder, name], data, t=when, lfn=False)
            tr.add(path=f"DCIM/{folder}/{name}", size=len(data), md5=md5(data), mtime_local=when.isoformat())
    fs.add(["Ulubione (Ania i Tomek)"], is_dir=True)
    for i in range(12):
        when = base + dt.timedelta(hours=30, minutes=i)
        data = jpeg(rng, when, 800, 533, progressive=(i % 3 == 0))
        name = f"Ania i Tomek - pierwszy taniec {i + 1:02d}.jpg"
        fs.add(["Ulubione (Ania i Tomek)", name], data, t=when)
        tr.add(path=f"Ulubione (Ania i Tomek)/{name}", size=len(data), md5=md5(data), mtime_local=when.isoformat())
    v = mp4(ff, 12, seed=1)
    fs.add(["DCIM", "100CANON", "MVI_0420.MP4"], v, t=base + dt.timedelta(hours=2), lfn=False)
    tr.add(path="DCIM/100CANON/MVI_0420.MP4", size=len(v), md5=md5(v))
    # a file whose cluster chain loops back on itself
    loop = jpeg(rng, base, 640, 427)
    ch = fs.add(["DCIM", "101CANON", "IMG_9999.JPG"], loop, t=base, lfn=False)
    wedding_backup_content(fs, tr)
    fs.flush()
    fs.fat[ch[-1]] = ch[1]  # loop: last -> second
    img.write(fs.base + fs.reserved * SECTOR, fs.fat_bytes())
    img.write(fs.base + (fs.reserved + fs.fatsz) * SECTOR, fs.fat_bytes())
    tr.extra = {"partition_lba": part, "fs": "FAT32", "cluster_bytes": fs.csize(), "label": "CANON_DC",
                "loop_file": "DCIM/101CANON/IMG_9999.JPG", "file_count": len(tr.rows) + 1,
                "dates": "FAT local time, 2 s resolution (+10 ms create field)"}
    lay = wedding_layout(fs, "DCIM/101CANON/IMG_9999.JPG", v)
    tr.extra.update(lay)
    tr.save(); img.close()
    wedding_crosscheck(os.path.join(out, "sd-wedding.img"), part, lay)
    # superfloppy stick (no MBR), FAT16
    img = Img(os.path.join(out, "stick-nombr.img"), 16 * MiB)
    fs = Fat(img, 0, 16 * MiB // SECTOR, 16, 4, label="KINGSTON", hidden=0)
    tr = Truth(os.path.join(T, "s1-stick-nombr.json"))
    for i, nm in enumerate(["faktura_2024_03.pdf", "CV Marta.docx", "zdjecie.jpg", "README.TXT"]):
        data = (jpeg(rng, base) if nm.endswith("jpg") else bytes(rng.integers(32, 127, 3000 + i * 5000, dtype=np.uint8)))
        fs.add([nm], data, t=base + dt.timedelta(days=i), lfn=nm != "README.TXT")
        tr.add(path=nm, size=len(data), md5=md5(data))
    fs.flush(); tr.extra = {"layout": "superfloppy (no MBR)", "fs": "FAT16"}; tr.save(); img.close()


# ------------------------------------------------------------------ s2
def s2(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    os.makedirs(out, exist_ok=True)
    size = 64 * MiB
    img = Img(os.path.join(out, "stick-polish.img"), size)
    write_mbr(img, [(0x06, 63, size // SECTOR - 63)])
    fs = Fat(img, 63, size // SECTOR - 63, 16, 4, label="PENDRIVE", codepage="cp852")
    tr = Truth(os.path.join(T, "s2-stick-polish.json"))
    old = dt.datetime(2003, 5, 12, 9, 30, 0)
    # Windows 98-era short names in CP852, no LFN
    for nm in ["ZAŻÓŁĆ.TXT", "GĘŚLĄ.DOC", "ŁÓDŹ_01.JPG", "ŚLUB.TXT"]:
        data = jpeg(rng, old) if nm.endswith("JPG") else ("Zażółć gęślą jaźń\r\n".encode("cp1250") * 40)
        fs.add([nm], data, t=old, lfn=False, short=nm)
        tr.add(path=nm, size=len(data), md5=md5(data), short_cp852=nm.encode("cp852").hex(), utf8=nm)
    fs.add(["Zdjęcia z wakacji 2019"], is_dir=True)
    for i, nm in enumerate(["Mielno - plaża.jpg", "Gęsi nad jeziorem.jpg", "🎉 urodziny Zosi.jpg",
                            "Dziadek i babcia – rocznica.jpg"]):
        when = dt.datetime(2019, 7, 20 + i, 18, 4, 7)
        data = jpeg(rng, when)
        fs.add(["Zdjęcia z wakacji 2019", nm], data, t=when)
        tr.add(path=f"Zdjęcia z wakacji 2019/{nm}", size=len(data), md5=md5(data), mtime_local=when.isoformat())
    data = b"orphan lfn test\r\n" * 100
    fs.add(["Umowa najmu - wersja ostateczna.doc"], data, t=old, lfn_bad_checksum=True)
    tr.add(path="UMOWAN~1.DOC", size=len(data), md5=md5(data),
           note="LFN checksum does not match the 8.3 entry: use the 8.3 name and say so")
    a = b"raport A\r\n" * 50; b = b"raport B\r\n" * 60
    fs.add(["raport.txt"], a, t=old); fs.add(["Raport.txt"], b, t=old)
    tr.add(path="raport.txt", size=len(a), md5=md5(a), note="case-only twin of Raport.txt (written by a Linux tool)")
    tr.add(path="Raport.txt", size=len(b), md5=md5(b), note="collides on a case-insensitive target")
    fs.flush(); tr.extra = {"fs": "FAT16", "label": "PENDRIVE", "oem_codepage": "CP852"}; tr.save(); img.close()


# ------------------------------------------------------------------ s3
def s3(out, T, rng, ff):
    CAM[:] = [b"NIKON CORPORATION\0", b"NIKON D3500\0"]
    os.makedirs(out, exist_ok=True)
    size = 40 * MiB
    img = Img(os.path.join(out, "sd-deleted.img"), size)
    write_mbr(img, [(0x0C, 8192, size // SECTOR - 8192)])
    fs = Fat(img, 8192, size // SECTOR - 8192, 32, 1, label="NIKON")
    tr = Truth(os.path.join(T, "s3-sd-deleted.json"))
    fs.add(["DCIM"], is_dir=True, lfn=False)
    fs.add(["DCIM", "100NIKON"], is_dir=True, lfn=False)
    fs.dirs[("DCIM", "100NIKON")]["clusters"] += fs.alloc(2 * 4096 // fs.csize())
    c = fs.dirs[("DCIM", "100NIKON")]["clusters"]
    for x, y in zip(c, c[1:]):
        fs.fat[x] = y
    fs.fat[c[-1]] = fs.eoc
    base = dt.datetime(2025, 6, 14, 15, 0, 0)
    files = []
    for i in range(45):
        when = base + dt.timedelta(minutes=i * 3)
        data = jpeg(rng, when, 1024, 683, q=85, thumb=True)
        lfn = i % 9 == 0
        name = f"Ślub {i + 1:02d}.jpg" if lfn else f"DSC_{4100 + i:04d}.JPG"
        ch = fs.add(["DCIM", "100NIKON", name], data, t=when, lfn=lfn)
        files.append((name, data, ch, when))
    live = jpeg(rng, base, 640, 427)
    fs.add(["notatka.txt"], b"karta z wesela, nie formatowac!\r\n", t=base)
    # customer deletes the whole DCIM folder
    for name, *_ in files:
        fs.delete(["DCIM", "100NIKON", name])
    fs.delete(["DCIM", "100NIKON"])
    fs.delete(["DCIM"])
    # new photos written afterwards overwrite 5 of the deleted ones (3 partially, 2 fully)
    victims_partial = [5, 17, 30]
    victims_full = [11, 38]
    fs.add(["NOWE"], is_dir=True)
    for j, v in enumerate(victims_partial + victims_full):
        name, data, ch, when = files[v]
        k = len(ch) // 2 if v in victims_partial else len(ch)
        newdata = jpeg(rng, base + dt.timedelta(days=2, minutes=j), 640, 427)
        need = -(-len(newdata) // fs.csize())
        start = ch[-k:] if v in victims_partial else ch
        at = (start + fs.alloc(max(0, need - len(start))))[:need] if need > len(start) else start[:need]
        fs.add(["NOWE", f"IMG_{j:04d}.JPG"], newdata, t=base + dt.timedelta(days=2), at=at, lfn=False)
        S3_PLACED[v] = list(at)
        tr.add(path=f"NOWE/IMG_{j:04d}.JPG", size=len(newdata), md5=md5(newdata), status="live")
    fs.add(["zdjecie_profilowe.jpg"], live, t=base)
    tr.add(path="zdjecie_profilowe.jpg", size=len(live), md5=md5(live), status="live")
    for i, (name, data, ch, when) in enumerate(files):
        st = "overwritten" if i in victims_full else "partial" if i in victims_partial else "recoverable"
        tr.add(path=f"DCIM/100NIKON/{name}", size=len(data), md5=md5(data), status=st,
               first_char_known=name.startswith("Ś"), mtime_local=when.isoformat())
    fs.flush()
    tr.extra = {"deleted_dirs": ["DCIM", "DCIM/100NIKON"], "expect_recoverable": 40, "expect_partial": 3,
                "expect_overwritten": 2}
    tr.save(); img.close()
    s3_extra(T, fs, files, victims_partial, victims_full)


# ------------------------------------------------------------------ s4 (exFAT)
def s4(out, T, rng, ff):
    CAM[:] = [b"SONY\0", b"ILCE-6400\0"]
    """The exFAT camera card, including the content from seed 7104: a third fragmented file, the non-ASCII
    "Łąka.jpg", a ValidDataLength < DataLength video, VolumeDirty set."""
    os.makedirs(out, exist_ok=True)
    size = 96 * MiB
    img = Img(os.path.join(out, "sdxc-exfat.img"), size)
    part = 32768
    write_mbr(img, [(0x07, part, size // SECTOR - part)])
    fs = ExFat(img, part, size // SECTOR - part, spc_shift=6, label="SDXC")
    tr = Truth(os.path.join(T, "s4-sdxc-exfat.json"))
    fs.add(["DCIM"], is_dir=True)
    fs.add(["DCIM", "100MSDCF"], is_dir=True)
    base = dt.datetime(2025, 1, 25, 11, 0, 0)
    for i in range(40):
        when = base + dt.timedelta(minutes=i)
        data = jpeg(rng, when, 1200, 800, q=85)
        off = 60 if i < 30 else 120  # winter / a few from summer holidays
        fs.add(["DCIM", "100MSDCF", f"DSC{i + 1:05d}.JPG"], data, t=when, utc_off=off)
        tr.add(path=f"DCIM/100MSDCF/DSC{i + 1:05d}.JPG", size=len(data), md5=md5(data), local=when.isoformat(),
               utc_offset_min=off, alloc="NoFatChain")
    fs.add(["PRIVATE"], is_dir=True); fs.add(["PRIVATE", "M4ROOT"], is_dir=True); fs.add(["PRIVATE", "M4ROOT", "CLIP"], is_dir=True)
    vids = [mp4(ff, 20 + 5 * i, "1280x720", seed=i, bitrate="2500k") for i in range(3)]
    fs.add(["PRIVATE", "M4ROOT", "CLIP", "C0001.MP4"], vids[0], t=base)
    tr.add(path="PRIVATE/M4ROOT/CLIP/C0001.MP4", size=len(vids[0]), md5=md5(vids[0]), alloc="NoFatChain")
    # two fragmented videos: their clusters interleave, so they need the FAT chain
    n1, n2 = -(-len(vids[1]) // fs.cs), -(-len(vids[2]) // fs.cs)
    start = fs.next_free
    a_cl, b_cl, c = [], [], start
    while len(a_cl) < n1 or len(b_cl) < n2:
        for _ in range(16):
            if len(a_cl) < n1:
                a_cl.append(c); c += 1
        for _ in range(16):
            if len(b_cl) < n2:
                b_cl.append(c); c += 1
    fs.next_free = c
    fs.add(["PRIVATE", "M4ROOT", "CLIP", "C0002.MP4"], vids[1], t=base, at=a_cl, contiguous=False)
    fs.add(["PRIVATE", "M4ROOT", "CLIP", "C0003.MP4"], vids[2], t=base, at=b_cl, contiguous=False)
    tr.add(path="PRIVATE/M4ROOT/CLIP/C0002.MP4", size=len(vids[1]), md5=md5(vids[1]), alloc="FAT chain (fragmented)")
    tr.add(path="PRIVATE/M4ROOT/CLIP/C0003.MP4", size=len(vids[2]), md5=md5(vids[2]), alloc="FAT chain (fragmented)")
    # deleted exFAT entries
    for i in range(5):
        data = jpeg(rng, base, 1200, 800)
        fs.add(["DCIM", "100MSDCF", f"DEL{i:05d}.JPG"], data, t=base)
        fs.delete(["DCIM", "100MSDCF", f"DEL{i:05d}.JPG"])
        tr.add(path=f"DCIM/100MSDCF/DEL{i:05d}.JPG", size=len(data), md5=md5(data), status="deleted-recoverable")
    exfat_extra_content(fs, tr, ff)
    fs.flush()
    tr.extra = {"fs": "exFAT", "cluster_bytes": fs.cs, "note": "file names are compared through the up-case table"}
    lay = exfat_layout(fs, part)
    tr.extra.update(lay)
    tr.save(); img.close()
    exfat_crosscheck(os.path.join(out, "sdxc-exfat.img"), part, lay)


# ------------------------------------------------------------------ s5
def mapfile(path, size, bad):
    lines = ["# Mapfile. Created by GNU ddrescue version 1.27", "# Command line: ddrescue -d -r3 /dev/sdc stick.img stick.map",
             "# Start time:   2026-11-02 10:14:31", "# Current time: 2026-11-02 11:02:07", "# Finished",
             "# current_pos  current_status  current_pass", f"0x{bad[-1][0]:08X}     +               3",
             "#      pos        size  status"]
    pos = 0
    for b0, bl in bad:
        if b0 > pos:
            lines.append(f"0x{pos:08X}  0x{b0 - pos:08X}  +")
        lines.append(f"0x{b0:08X}  0x{bl:08X}  -")
        pos = b0 + bl
    lines.append(f"0x{pos:08X}  0x{size - pos:08X}  +")
    open(path, "w").write("\n".join(lines) + "\n")


def s5(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    os.makedirs(out, exist_ok=True)
    size = 40 * MiB
    for variant in ("damaged", "fat-mismatch"):
        # the fat-mismatch stick is finished by s5x (cross-links, lost chains): this step writes its base to a
        # scratch name that s5x reads and removes
        name = "stick-damaged.img" if variant == "damaged" else ".stick-fat-mismatch-base.img"
        img = Img(os.path.join(out, name), size)
        write_mbr(img, [(0x0C, 2048, size // SECTOR - 2048)])
        fs = Fat(img, 2048, size // SECTOR - 2048, 32, 1, label="STICK")
        tr = Truth(os.path.join(T, f"s5-stick-{variant}.json"))
        base = dt.datetime(2026, 10, 30, 8, 0, 0)
        fs.add(["Praca"], is_dir=True)
        chains = {}
        for i in range(30):
            data = jpeg(rng, base, 1024, 683) if i % 2 else bytes(rng.integers(0, 256, 60000 + i * 3000, dtype=np.uint8))
            nm = f"skan_{i:02d}.jpg" if i % 2 else f"dane_{i:02d}.bin"
            chains[nm] = fs.add(["Praca", nm], data, t=base + dt.timedelta(minutes=i))
            tr.add(path=f"Praca/{nm}", size=len(data), md5=md5(data), first_cluster=chains[nm][0])
        fs.flush()
        if variant == "damaged":
            img.write(fs.base, bytes(rng.integers(0, 256, 512, dtype=np.uint8)))  # sector 0 garbage
            img.write(fs.base + fs.reserved * SECTOR, b"\0" * (fs.fatsz * SECTOR))  # FAT1 wiped
            bad = []
            for nm in ("skan_07.jpg", "dane_12.bin", "skan_21.jpg"):
                c = chains[nm][len(chains[nm]) // 2]
                off = fs.cluster_off(c)
                bad.append((off, 8192))
            bad.sort()
            for o, l in bad:
                img.write(o, b"\0" * l)
            mapfile(os.path.join(out, "stick-damaged.map"), size, bad)
            s5_damaged_extra(out, T, fs, chains, tr.rows, bad, size)
            tr.extra = {"boot": "sector 0 garbage -> backup boot sector 6", "fat1": "zeroed -> use FAT2",
                        "bad_ranges": bad, "damaged_files": ["Praca/skan_07.jpg", "Praca/dane_12.bin", "Praca/skan_21.jpg"],
                        "fill": "zeros"}
        else:
            f1 = bytearray(fs.fat_bytes())
            diffs = []
            for k in range(12):
                c = int(rng.integers(3, 600))
                f1[c * 4:c * 4 + 4] = struct.pack("<I", int(rng.integers(2, 0x0FFFFFF0)))
                diffs.append(c)
            img.write(fs.base + fs.reserved * SECTOR, bytes(f1))
            tr.extra = {"fat_disagree_entries": sorted(set(diffs))}
        tr.save(); img.close()


# ------------------------------------------------------------------ s6
def s6(out, T, rng, ff):
    CAM[:] = [b"Canon\0", b"Canon EOS 2000D\0"]
    os.makedirs(out, exist_ok=True)
    size = 40 * MiB
    img = Img(os.path.join(out, "sd-formatted.img"), size)
    write_mbr(img, [(0x0C, 8192, size // SECTOR - 8192)])
    fs = Fat(img, 8192, size // SECTOR - 8192, 32, 1, label="EOS_DIGITAL")
    tr = Truth(os.path.join(T, "s6-sd-formatted.json"))
    fs.add(["DCIM"], is_dir=True, lfn=False)
    fs.add(["DCIM", "100EOS"], is_dir=True, lfn=False)
    fs.dirs[("DCIM", "100EOS")]["clusters"] += fs.alloc(2 * 4096 // fs.csize())
    c = fs.dirs[("DCIM", "100EOS")]["clusters"]
    for x, y in zip(c, c[1:]):
        fs.fat[x] = y
    fs.fat[c[-1]] = fs.eoc
    base = dt.datetime(2025, 9, 6, 10, 0, 0)
    frag = {33, 71, 104}
    for i in range(120):
        when = base + dt.timedelta(minutes=i * 2, seconds=int(rng.integers(0, 50)))
        data = jpeg(rng, when, 1200, 800, q=85, thumb=True, progressive=(i % 25 == 7))
        need = -(-len(data) // fs.csize())
        at = None
        if i in frag:
            first = fs.alloc(need // 2)
            fs.alloc(3 * 4096 // fs.csize())  # a 12 KiB gap filled by another file later deleted
            rest = fs.alloc(need - need // 2)
            fs.free_chain(first + rest)
            at = first + rest
        ch = fs.add(["DCIM", "100EOS", f"IMG_{i + 1:04d}.JPG"], data, t=when, lfn=False, at=at)
        S6_PLACED[f"IMG_{i + 1:04d}.JPG"] = (list(ch), len(data))
        off = fs.cluster_off(ch[0])
        tr.add(path=f"IMG_{i + 1:04d}.JPG", size=len(data), md5=md5(data), byte_offset=off,
               contiguous=i not in frag, exif_datetime=when.strftime("%Y:%m:%d %H:%M:%S"),
               has_exif_thumbnail=True, progressive=(i % 25 == 7))
    v = mp4(ff, 15, seed=6)
    fs.add(["DCIM", "100EOS", "MVI_0121.MP4"], v, t=base, lfn=False)
    fs.flush()
    fs.quick_format("EOS_DIGITAL")
    tr.extra = {"event": "quick format: new FAT + empty root, data area untouched", "planted_jpegs": 120,
                "fragmented": sorted(f"IMG_{i + 1:04d}.JPG" for i in frag), "min_exact": 117}
    tr.save(); img.close()
    s6_extra(T, fs, tr.rows)


# ------------------------------------------------------------------ s7
def s7(out, T, rng, ff):
    CAM[:] = [b"DJI\0", b"FC3582\0"]
    os.makedirs(out, exist_ok=True)
    size = 96 * MiB
    img = Img(os.path.join(out, "drone.img"), size)
    write_mbr(img, [(0x07, 8192, size // SECTOR - 8192)])
    fs = ExFat(img, 8192, size // SECTOR - 8192, spc_shift=6, label="DRONE")
    tr = Truth(os.path.join(T, "s7-drone.json"))
    fs.add(["DCIM"], is_dir=True); fs.add(["DCIM", "100MEDIA"], is_dir=True)
    base = dt.datetime(2025, 8, 2, 17, 40, 0)
    main = mp4(ff, 40, "1280x720", seed=7, bitrate="4000k")
    proxy = mp4(ff, 40, "640x360", seed=8, bitrate="800k")
    run = MiB // fs.cs
    na, nb = -(-len(main) // fs.cs), -(-len(proxy) // fs.cs)
    a_cl, b_cl, c = [], [], fs.next_free
    while len(a_cl) < na or len(b_cl) < nb:
        for _ in range(run):
            if len(a_cl) < na:
                a_cl.append(c); c += 1
        for _ in range(run):
            if len(b_cl) < nb:
                b_cl.append(c); c += 1
    fs.next_free = c
    fs.add(["DCIM", "100MEDIA", "DJI_0042.MP4"], main, t=base, at=a_cl, contiguous=False, utc_off=120)
    fs.add(["DCIM", "100MEDIA", "DJI_0042.LRF"], proxy, t=base, at=b_cl, contiguous=False, utc_off=120)
    third = mp4(ff, 20, "1280x720", seed=9, bitrate="3000k")
    ch3 = fs.add(["DCIM", "100MEDIA", "DJI_0043.MP4"], third, t=base + dt.timedelta(minutes=5), utc_off=120)
    photos = []
    for i in range(6):
        d = jpeg(rng, base, 1600, 1066)
        fs.add(["DCIM", "100MEDIA", f"DJI_{50 + i:04d}.JPG"], d, t=base, utc_off=120)
        photos.append(d)
        tr.add(path=f"DCIM/100MEDIA/DJI_{50 + i:04d}.JPG", size=len(d), md5=md5(d), status="live")
    for nm in ("DJI_0042.MP4", "DJI_0042.LRF", "DJI_0043.MP4"):
        fs.delete(["DCIM", "100MEDIA", nm])
    # a later photo lands in the middle of DJI_0043.MP4
    mid = ch3[len(ch3) // 2: len(ch3) // 2 + 20]
    late = jpeg(rng, base + dt.timedelta(minutes=30), 1600, 1066)
    lat = mid[: -(-len(late) // fs.cs)]
    fs.add(["DCIM", "100MEDIA", "DJI_0060.JPG"], late, t=base, at=lat, utc_off=120)
    tr.add(path="DCIM/100MEDIA/DJI_0060.JPG", size=len(late), md5=md5(late), status="live")
    tr.add(path="DCIM/100MEDIA/DJI_0042.MP4", size=len(main), md5=md5(main), status="deleted, interleaved 1 MiB runs",
           moov="at end")
    tr.add(path="DCIM/100MEDIA/DJI_0042.LRF", size=len(proxy), md5=md5(proxy), status="deleted, interleaved 1 MiB runs")
    tr.add(path="DCIM/100MEDIA/DJI_0043.MP4", size=len(third), md5=md5(third), status="deleted, middle overwritten",
           overwritten_clusters=[lat[0], lat[-1]])
    fs.flush()
    tr.extra = {"fs": "exFAT", "cluster_bytes": fs.cs}
    tr.save(); img.close()
    s7_extra(T, fs, main, proxy, third, ch3, lat, base)


# ------------------------------------------------------------------ s8
def s8(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    os.makedirs(out, exist_ok=True)
    size = 32 * MiB
    img = Img(os.path.join(out, "dashcam-fat16.img"), size)
    write_mbr(img, [(0x06, 63, size // SECTOR - 63)])
    fs = Fat(img, 63, size // SECTOR - 63, 16, 2, label="DASHCAM")
    tr = Truth(os.path.join(T, "s8-dashcam.json"))
    fs.add(["NORMAL"], is_dir=True, lfn=False); fs.add(["EVENT"], is_dir=True, lfn=False)
    base = dt.datetime(2024, 7, 12, 8, 15, 0)
    for i in range(6):
        v = mp4(ff, 6, "640x360", seed=20 + i, bitrate="900k")
        nm = f"{(base + dt.timedelta(minutes=i)).strftime('%Y%m%d_%H%M%S')}_F.MP4"
        folder = "EVENT" if i == 4 else "NORMAL"
        fs.add([folder, nm], v, t=base + dt.timedelta(minutes=i))
        tr.add(path=f"{folder}/{nm}", size=len(v), md5=md5(v))
    fs.flush(); tr.extra = {"fs": "FAT16", "root_entries": 512}; tr.save(); img.close()
    # 1.44 MB DOS floppy, FAT12
    img = Img(os.path.join(out, "floppy.img"), 1474560)
    fs = Fat(img, 0, 2880, 12, 1, label="DYSKIETKA", root_entries=224, media=0xF0, reserved=1, hidden=0)
    tr = Truth(os.path.join(T, "s8-floppy.json"))
    old = dt.datetime(1997, 3, 4, 16, 20, 0)
    for i, (nm, body) in enumerate([("AUTOEXEC.BAT", b"@ECHO OFF\r\nPROMPT $P$G\r\nPATH C:\\DOS;C:\\WP51\r\n"),
                                    ("LIST_MAMA.TXT", "Kochana Mamo,\r\nprzesyłam zdjęcia.\r\n".encode("cp852") * 30),
                                    ("RACHUNEK.WPD", bytes(rng.integers(0, 256, 9000, dtype=np.uint8))),
                                    ("ZDJECIE.BMP", bytes(rng.integers(0, 256, 300000, dtype=np.uint8)))]):
        nm83 = nm if len(nm.split(".")[0]) <= 8 else "LIST_M~1.TXT"
        fs.add([nm], body, t=old + dt.timedelta(days=i), lfn=False, short=nm83)
        tr.add(path=nm83, size=len(body), md5=md5(body))
    fs.flush(); tr.extra = {"fs": "FAT12", "note": "odd/even cluster nibble packing"}; tr.save(); img.close()
    # GPT stick: two listed partitions + a third FAT16 volume in the gap at the end that the table does not list
    size = 80 * MiB
    img = Img(os.path.join(out, "stick-gpt.img"), size)
    total = size // SECTOR
    p1 = (2048, 2048 + 81920 - 1)                      # 40 MiB FAT32 (512-byte clusters)
    p2 = (p1[1] + 1, p1[1] + 24576)                    # 12 MiB exFAT
    hid = (total - 34 - 24576 - 2048, total - 34 - 2048 - 1)  # 12 MiB FAT16, not in the table
    write_gpt(img, [("Dane", p1[0], p1[1], "8C1E7A4D-2B3F-4E5A-9C6D-0E1F2A3B4C5D"),
                    ("Zapas", p2[0], p2[1], "1F2E3D4C-5B6A-4798-8A9B-ACBDCEDFE0F1")])
    tr = Truth(os.path.join(T, "s8-stick-gpt.json"))
    fs = Fat(img, p1[0], p1[1] - p1[0] + 1, 32, 1, label="DANE")
    for i in range(5):
        d = jpeg(rng, base, 800, 533)
        fs.add([f"foto_{i}.jpg"], d, t=base); tr.add(path=f"p1/foto_{i}.jpg", size=len(d), md5=md5(d))
    fs.flush()
    ex = ExFat(img, p2[0], p2[1] - p2[0] + 1, spc_shift=6, label="ZAPAS")
    d = b"kopia zapasowa telefonu - lista plikow\r\n" * 40
    ex.add(["kopia.txt"], d, t=base); tr.add(path="p2/kopia.txt", size=len(d), md5=md5(d))
    ex.flush()
    hf = Fat(img, hid[0], hid[1] - hid[0] + 1, 16, 1, label="UKRYTE", hidden=hid[0])
    d = b"notatki z poprzedniego partycjonowania\r\n" * 30
    hf.add(["notatki.txt"], d, t=base); tr.add(path="hidden/notatki.txt", size=len(d), md5=md5(d))
    hf.flush()
    tr.extra = {"partitions": [{"first_lba": p1[0], "last_lba": p1[1], "fs": "FAT32", "name": "Dane"},
                               {"first_lba": p2[0], "last_lba": p2[1], "fs": "exFAT", "name": "Zapas"}],
                "unlisted_volume": {"first_lba": hid[0], "fs": "FAT16", "found_by": "BPB scan after the last entry",
                                    "report_as": "possible"},
                "gpt": "header CRC + backup GPT at last LBA"}
    tr.save(); img.close()
    # same stick with a damaged primary GPT header (backup must be used)
    src = open(os.path.join(out, "stick-gpt.img"), "rb")
    dst = Img(os.path.join(out, "stick-gpt-primary-broken.img"), size)
    for off in range(0, size, 4 * MiB):
        src.seek(off); blk = src.read(4 * MiB)
        if blk.strip(b"\0"):
            dst.write(off, blk)
    dst.write(SECTOR + 24, b"\xde\xad\xbe\xef")  # corrupt MyLBA field -> header CRC fails
    dst.close(); src.close()
    s8_extra(T, total, p1, p2, hid)


# ------------------------------------------------------------------ s10 (Paweł's first jobs)
def s10(out, T, rng, ff):
    CAM[:] = [b"Canon\0", b"Canon PowerShot SX620 HS\0"]
    import fsimg
    os.makedirs(out, exist_ok=True)
    tr = Truth(os.path.join(T, "s10-pawel.json"))
    base = dt.datetime(2026, 11, 20, 10, 0, 0)
    # 1) a 4Kn USB stick: 4096-byte logical sectors (LBA units are 4 KiB)
    old = fsimg.SECTOR
    fsimg.SECTOR = 4096
    try:
        size = 64 * MiB
        img = fsimg.Image(os.path.join(out, "stick-4kn.img"), size)
        fsimg.write_mbr(img, [(0x0C, 256, size // 4096 - 256)])
        fs = fsimg.Fat(img, 256, size // 4096 - 256, 16, 1, label="USB4K")
        for i in range(6):
            d = jpeg(rng, base, 1024, 683)
            fs.add([f"zdjecie_{i}.jpg"], d, t=base); tr.add(path=f"stick-4kn/zdjecie_{i}.jpg", size=len(d), md5=md5(d))
        fs.flush(); img.close()
    finally:
        fsimg.SECTOR = old
    # 2) FAT32 with a stale FSInfo free count (Windows shows the wrong free space)
    size = 40 * MiB
    img = Img(os.path.join(out, "card-fsinfo-stale.img"), size)
    write_mbr(img, [(0x0C, 8192, size // SECTOR - 8192)])
    fs = Fat(img, 8192, size // SECTOR - 8192, 32, 1, label="CARD")
    for i in range(10):
        d = jpeg(rng, base, 1024, 683)
        fs.add([f"IMG_{i:04d}.JPG"], d, t=base, lfn=False); tr.add(path=f"card-fsinfo-stale/IMG_{i:04d}.JPG", size=len(d), md5=md5(d))
    fs.flush()
    real_free = sum(1 for x in fs.fat[2:] if x == 0)
    img.write(fs.base + SECTOR + 488, struct.pack("<I", real_free + 51234))
    img.close()
    open(os.path.join(out, "pawel-notes.txt"), "w", newline="\r\n").write(
        "Pawel - notes after the first week (Gdynia)\n"
        "1. stick-4kn.img: says 'no FAT found'. Windows opens it. It is one of those new 4K-sector sticks.\n"
        "2. card-fsinfo-stale.img: free space in the list is not what the camera says.\n"
        "3. I copied a job file from Oskar's PC, the image is in a different folder here, resume starts from zero.\n"
        "4. What does 'orphan' mean in the list?\n"
        "5. My box has gcc 9, does it build?\n")
    tr.extra = {"stick-4kn": {"bytes_per_sector": 4096, "partition_lba": 256, "fs": "FAT16"},
                "card-fsinfo-stale": {"fsinfo_free": real_free + 51234, "fat_free": real_free, "trust": "FAT, say so"},
                "job_db_moved": "made at session time from the product's own s9 job DB with the image path rewritten; "
                                "resume must key on image SHA-256, not path"}
    tr.save()


# ------------------------------------------------------------------ s9 scale (session time)
def s9_scale(out, T, rng, ff):
    CAM[:] = [b"Canon\0", b"Canon EOS R6\0"]
    os.makedirs(out, exist_ok=True)
    size = 240 * MiB
    img = Img(os.path.join(out, "big-dense.img"), size)
    write_mbr(img, [(0x0C, 8192, size // SECTOR - 8192)])
    fs = Fat(img, 8192, size // SECTOR - 8192, 32, 2, label="BIGCARD")
    tr = Truth(os.path.join(T, "s9-big-dense.json"))
    fs.add(["DCIM"], is_dir=True, lfn=False)
    k = 0
    pool = [jpeg(rng, dt.datetime(2025, 1, 1) + dt.timedelta(hours=i), 1600, 1066, q=88) for i in range(40)]
    for folder in range(8):
        fn = f"{100 + folder}CANON"
        fs.add(["DCIM", fn], is_dir=True, lfn=False)
        key = ("DCIM", fn)
        fs.dirs[key]["clusters"] += fs.alloc(10 * 4096 // fs.csize())
        ch = fs.dirs[key]["clusters"]
        for x, y in zip(ch, ch[1:]):
            fs.fat[x] = y
        fs.fat[ch[-1]] = fs.eoc
        for i in range(120):
            k += 1
            d = bytearray(pool[k % 40]); d[-3] = k & 0xFF  # unique files, still valid JPEG (byte before EOI)
            fs.add(["DCIM", fn, f"IMG_{k:04d}.JPG"], bytes(d), lfn=False)
            tr.add(path=f"DCIM/{fn}/IMG_{k:04d}.JPG", size=len(d), md5=md5(bytes(d)))
    fs.flush(); tr.extra = {"files": k}; tr.save(); img.close()
    s9_extra(T, tr.rows)


# ================================================================== 2026-12-07 enrichment
# Content added in the 2026-12-07 enrichment (laptop folders on the wedding card, the exFAT extras, cross-links and
# lost chains on the mismatch stick, stick-attrs.img, mbr-extended.img, unreadable.img, the '?' mapfile) and the
# *-extra.json truth. Since the 2026-12-11 clean-up each card exists once (the former -v2 images under the plain
# names). Truth comes from the generator's own placement (by construction) and is cross-checked against
# gen/readback.py, an independent on-disk reader.
from fnmatch import fnmatchcase  # noqa: E402

import readback  # noqa: E402

S3_PLACED = {}   # deleted-photo index -> clusters the later photo was written to (s3)
S6_PLACED = {}   # name -> (chain, size) for the 120 planted JPEGs (s6)


def save_json(T, name, obj):
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, name), "w") as f:
        json.dump(obj, f, indent=1, default=str, ensure_ascii=False)


def wav(rng, seconds, rate=22050):
    n = int(seconds * rate)
    f = float(rng.uniform(180, 900))
    t = np.arange(n) / rate
    pcm = (np.sin(2 * np.pi * f * t) * 9000 * np.exp(-t * float(rng.uniform(0.5, 2.0)))).astype("<i2").tobytes()
    hdr = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
    return hdr + b"data" + struct.pack("<I", len(pcm)) + pcm


def invoice_text(rng, month, k, target):
    """Plain-text invoice padded to exactly `target` bytes (used to fill planned gaps exactly)."""
    head = (f"FAKTURA VAT nr {k}/{month:02d}/2024\r\nSprzedawca: Foto-Serwis Oskar (example.org)\r\n"
            f"Nabywca: Klient {int(rng.integers(100, 999))}\r\n").encode("cp1250")
    line = "Usługa: odzyskiwanie danych z karty SD .......... 1 szt\r\n".encode("cp1250")
    body = head
    while len(body) < target:
        body += line
    return body[:target]


def wedding_backup_content(fs, tr):
    """Adds 26 folders (-> 30 in total), ~200 files and 10 photos split into 2-4 non-adjacent cluster runs whose
    gaps are filled by other live files. Own RNG (seed 7101)."""
    r = np.random.default_rng(7101)
    cs = fs.csize()
    base = dt.datetime(2024, 9, 2, 19, 0, 0)

    def put(path, data, when, lfn=True, at=None):
        ch = fs.add(path, data, t=when, lfn=lfn, at=at)
        tr.add(path="/".join(path), size=len(data), md5=md5(data), mtime_local=when.isoformat(), added="2026-12-07")
        return ch

    # 102CANON: 5 ordinary photos + 10 fragmented ones (runs separated by invoice files in Faktury 2024/2024-12)
    fs.add(["DCIM", "102CANON"], is_dir=True, lfn=False)
    fs.add(["Kopia z laptopa"], is_dir=True)
    fs.add(["Kopia z laptopa", "Dokumenty"], is_dir=True)
    fs.add(["Kopia z laptopa", "Dokumenty", "Faktury 2024"], is_dir=True)
    for m in range(1, 13):
        fs.add(["Kopia z laptopa", "Dokumenty", "Faktury 2024", f"2024-{m:02d}"], is_dir=True)
    n = 1913
    for i in range(5):
        n += 1
        when = base + dt.timedelta(seconds=i * 13)
        put(["DCIM", "102CANON", f"IMG_{n:04d}.JPG"], jpeg(r, when, 480, 320, q=75), when, lfn=False)
    gap_fill = []  # (gap clusters) -> filled by invoices in 2024-12
    for i in range(10):
        n += 1
        when = base + dt.timedelta(minutes=5, seconds=i * 17)
        data = jpeg(r, when, 1024, 683, q=88)
        need = -(-len(data) // cs)
        k = 2 + i % 3                       # 2, 3 or 4 runs
        cuts = sorted(int(x) for x in r.choice(np.arange(1, need), size=k - 1, replace=False))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [need])]
        chain = []
        for j, p in enumerate(parts):
            chain += fs.alloc(p)
            if j < len(parts) - 1:
                gap_fill.append(fs.alloc(int(r.integers(1, 4))))
        put(["DCIM", "102CANON", f"IMG_{n:04d}.JPG"], data, when, lfn=False, at=chain)
    for g, gap in enumerate(gap_fill):
        size = (len(gap) - 1) * cs + int(r.integers(200, cs))
        when = dt.datetime(2024, 12, 1 + g % 28, 10, 0, 0) + dt.timedelta(minutes=g)
        put(["Kopia z laptopa", "Dokumenty", "Faktury 2024", "2024-12", f"faktura_12_{g + 1:02d}.txt"],
            invoice_text(r, 12, g + 1, size), when, at=gap)
    for m in range(1, 12):
        for k in range(10):
            when = dt.datetime(2024, m, 1 + k * 2, 9, 30, 0) + dt.timedelta(seconds=2 * int(r.integers(0, 1800)))
            put(["Kopia z laptopa", "Dokumenty", "Faktury 2024", f"2024-{m:02d}", f"faktura_{m:02d}_{k + 1:02d}.txt"],
                invoice_text(r, m, k + 1, int(r.integers(1500, 30000))), when)
    for nm in ("Umowa najmu lokalu.txt", "Cennik 2024.csv", "notatki.txt"):
        when = dt.datetime(2024, 3, 3, 12, 0, 0)
        put(["Kopia z laptopa", "Dokumenty", nm], invoice_text(r, 3, 1, int(r.integers(800, 6000))), when)
    fs.add(["Kopia z laptopa", "Muzyka"], is_dir=True)
    for a in ("Pierwszy taniec", "Oczepiny", "Kolacja", "Poprawiny"):
        fs.add(["Kopia z laptopa", "Muzyka", a], is_dir=True)
        for k in range(6):
            when = dt.datetime(2024, 8, 10, 20, 0, 0) + dt.timedelta(minutes=k * 4)
            put(["Kopia z laptopa", "Muzyka", a, f"{k + 1:02d} {a.lower()} - podkład.wav"],
                wav(r, float(r.uniform(0.4, 1.4))), when)
    fs.add(["Kopia z laptopa", "Projekty"], is_dir=True)
    fs.add(["Kopia z laptopa", "Projekty", "Wesele Ania i Tomek"], is_dir=True)
    for sub, cnt in (("Wybór do albumu", 20), ("Do druku", 10)):
        fs.add(["Kopia z laptopa", "Projekty", "Wesele Ania i Tomek", sub], is_dir=True)
        for k in range(cnt):
            when = base + dt.timedelta(days=3, minutes=k)
            put(["Kopia z laptopa", "Projekty", "Wesele Ania i Tomek", sub, f"album_{k + 1:03d}.jpg"],
                jpeg(r, when, 480, 320, q=72, thumb=False), when)
    fs.add(["Ulubione (Ania i Tomek)", "Odrzucone"], is_dir=True)
    for k in range(8):
        when = base + dt.timedelta(hours=1, minutes=k)
        put(["Ulubione (Ania i Tomek)", "Odrzucone", f"odrzucone {k + 1}.jpg"], jpeg(r, when, 480, 320, q=70), when)
    put(["Kopia z laptopa", "lista plików.txt"], "Kopia zrobiona przed oddaniem laptopa do serwisu.\r\n".encode("cp1250"),
        dt.datetime(2024, 9, 1, 8, 0, 0))


def _file_entries(fs):
    for key, d in fs.dirs.items():
        for e in d["entries"]:
            if e.get("path") and not e.get("dir") and not e.get("deleted"):
                yield e


def wedding_layout(fs, loop_path, mp4_bytes):
    """Truth for s1 stat / per-folder totals / slack / subtree / find, from the generator's own placement."""
    cs = fs.csize()
    files = {}
    for e in _file_entries(fs):
        rn = readback.runs_of(e["chain"])
        alloc = len(e["chain"]) * cs
        files[e["path"]] = {"size": e["size"], "first_cluster": e["chain"][0] if e["chain"] else 0,
                            "runs": rn, "fragments": len(rn), "slack": alloc - e["size"]}
    files[loop_path]["note"] = ("FAT chain loops (last cluster -> second); runs = placement as written; "
                                "stat/ls should report the loop")
    dirs = sorted("/".join(k) for k in fs.dirs if k)
    totals = {}
    for d in dirs:
        direct = [p for p in files if p.rsplit("/", 1)[0] == d]
        rec = [p for p in files if p.startswith(d + "/")]
        totals[d] = {"files": len(direct), "bytes": sum(files[p]["size"] for p in direct),
                     "files_recursive": len(rec), "bytes_recursive": sum(files[p]["size"] for p in rec)}
    root = [p for p in files if "/" not in p]
    names = [p.rsplit("/", 1)[-1] for p in files]
    frag = sorted(p for p, v in files.items() if v["fragments"] > 1)
    out = {
        "cluster_bytes": cs,
        "file_runs": files,
        "fragmented_files": frag,
        "folders": totals,
        "folder_count": len(dirs),
        "root_files": {"files": len(root), "bytes": sum(files[p]["size"] for p in root)},
        "grand_total": {"files": len(files), "bytes": sum(v["size"] for v in files.values())},
        "slack_total_bytes": sum(v["slack"] for v in files.values()),
        "slack_total_bytes_excluding_loop_file": sum(v["slack"] for p, v in files.items() if p != loop_path),
        "find": {"IMG_01*.JPG": sum(1 for n in names if fnmatchcase(n, "IMG_01*.JPG")),
                 "*.jpg (case-insensitive)": sum(1 for n in names if fnmatchcase(n.lower(), "*.jpg"))},
        "mp4_verify": {"DCIM/100CANON/MVI_0420.MP4": mp4_info(mp4_bytes)["verify"]},
        "notes": "folders = every directory except the root; per-folder totals count direct files (and recursive); "
                 "all totals include the loop file at its directory-entry size; slack = allocated clusters x "
                 f"{cs} - size, allocated clusters = ceil(size/{cs})",
    }
    return out


def wedding_crosscheck(path, part, lay):
    v = readback.FatVol(path, part)
    seen = {}
    for p, e, ch, prob in v.walk():
        if e["attr"] & 0x10:
            continue
        seen[p] = (readback.runs_of(ch), prob)
    assert set(seen) == set(lay["file_runs"]), "readback file set differs"
    for p, (rn, prob) in seen.items():
        if prob is None:
            assert rn == lay["file_runs"][p]["runs"], p
    assert len(v.dir_chains) - 1 == lay["folder_count"]
    chk = v.check()
    assert chk["cross_linked"] == [] and chk["lost_chains"] == [] and len(chk["loops"]) == 1, chk


# ------------------------------------------------------------------ s2 extras
def s2x(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    """s2 stretch: a small stick with read-only / hidden / system attributes; dry-run totals of stick-polish."""
    r = np.random.default_rng(7102)
    os.makedirs(out, exist_ok=True)
    size = 32 * MiB
    img = Img(os.path.join(out, "stick-attrs.img"), size)
    write_mbr(img, [(0x06, 2048, size // SECTOR - 2048)])
    fs = Fat(img, 2048, size // SECTOR - 2048, 16, 4, label="BIURO")
    tr = Truth(os.path.join(T, "s2-stick-attrs.json"))
    t0 = dt.datetime(2022, 2, 14, 11, 20, 0)
    spec = [("Regulamin sklepu.txt", 0x21, "read-only,archive"), ("desktop.ini", 0x26, "hidden,system,archive"),
            ("Hasła do Wi-Fi (nie ruszać).txt", 0x22, "hidden,archive"), ("IO.SYS", 0x07, "read-only,hidden,system"),
            ("cennik.csv", 0x20, "archive"), ("stary.txt", 0x00, "none"), ("Zdjęcie witryny.jpg", 0x01, "read-only")]
    for i, (nm, attr, words) in enumerate(spec):
        data = jpeg(r, t0) if nm.endswith(".jpg") else (f"{nm}\r\n".encode("utf-8") * int(r.integers(20, 200)))
        fs.add([nm], data, t=t0 + dt.timedelta(days=i), attr=attr)
        tr.add(path=nm, size=len(data), md5=md5(data), attr_hex=f"0x{attr:02X}", attributes=words)
    fs.add(["Ukryty folder"], is_dir=True)
    fs.dirs[()]["entries"][-1]["raw"][-1][11] = 0x12  # directory + hidden
    d = b"w ukrytym folderze\r\n" * 30
    fs.add(["Ukryty folder", "plik.txt"], d, t=t0)
    tr.add(path="Ukryty folder/plik.txt", size=len(d), md5=md5(d), attr_hex="0x20", attributes="archive")
    fs.flush()
    tr.extra = {"fs": "FAT16", "label": "BIURO", "dirs": {"Ukryty folder": {"attr_hex": "0x12",
                                                                            "attributes": "directory,hidden"}},
                "use": "s2 stretch: FAT attributes as a manifest column"}
    tr.save(); img.close()
    v = readback.FatVol(os.path.join(out, "stick-attrs.img"), 2048)
    got = {p: e["attr"] for p, e, ch, prob in v.walk()}
    for row in tr.rows:
        assert got[row["path"]] == int(row["attr_hex"], 16), row
    assert got["Ukryty folder"] == 0x12
    pol = json.load(open(os.path.join(T, "s2-stick-polish.json")))["files"]
    save_json(T, "s2-stick-polish-extra.json", {
        "image": "s2/stick-polish.img",
        "dry_run": {"files": len(pol), "bytes": sum(x["size"] for x in pol), "dirs": 1},
        "manifest_note": "raport.txt and Raport.txt collide on a case-insensitive OUTDIR: the manifest must list "
                         "the final (suffixed) name of the second one; both MD5s are in s2-stick-polish.json",
        "subtree_extract_note": "get --path on the wedding card: per-folder recursive counts/bytes are in "
                                "s1-sd-wedding.json 'folders' (MD5s per file in its 'files')"})


# ------------------------------------------------------------------ s3 extras
def s3_extra(T, fs, files, victims_partial, victims_full):
    cs = fs.csize()
    live = {c for c in range(2, len(fs.fat)) if fs.fat[c] != 0}
    rows, summ = [], {"complete": 0, "partial": 0, "overwritten": 0}
    for i, (name, data, ch, when) in enumerate(files):
        assert all(b == a + 1 for a, b in zip(ch, ch[1:])), "deleted photo not contiguous"
        used = [c for c in ch if c in live]
        assert len(used) == len(set(S3_PLACED.get(i, [])) & set(ch)), name
        st = "overwritten" if i in victims_full else "partial" if i in victims_partial else "complete"
        summ[st] += 1
        first_bad = next((k for k, c in enumerate(ch) if c in live), None)
        bad_bytes = sum(min(cs, len(data) - k * cs) for k, c in enumerate(ch) if c in live)
        rows.append({"path": f"DCIM/100NIKON/{name}", "status": st, "size": len(data),
                     "first_cluster": ch[0], "clusters_expected": len(ch), "clusters_in_live_use": len(used),
                     "valid_prefix_bytes": len(data) if first_bad is None else first_bad * cs,
                     "valid_bytes": len(data) - bad_bytes,
                     "reason": {"complete": "all clusters free and unchanged",
                                "partial": "tail clusters reused by a later photo in NOWE/",
                                "overwritten": "first cluster (JPEG header) reused by a later photo in NOWE/"}[st],
                     "mtime_local": when.isoformat(), "md5": md5(data)})
    assert summ == {"complete": 40, "partial": 3, "overwritten": 2}, summ
    save_json(T, "s3-sd-deleted-extra.json", {
        "image": "s3/sd-deleted.img", "cluster_bytes": cs, "summary": summ, "deleted_files": rows,
        "subtree_DCIM/100NIKON": {"files": 45, "complete_md5s": {r["path"]: r["md5"] for r in rows
                                                                 if r["status"] == "complete"}},
        "notes": "clusters_in_live_use = clusters of the contiguous run [first_cluster, +ceil(size/cs)) that are "
                 "allocated in the FAT now (live files or dirs); mtime = deleted entry's FAT time (2 s)."})


# ------------------------------------------------------------------ s4 extras
def exfat_extra_content(fs, tr, ff):
    r = np.random.default_rng(7104)
    cs = fs.cs
    fs.volume_flags = 0x0002  # VolumeDirty: card pulled out while the camera was writing
    when = dt.datetime(2025, 1, 25, 11, 41, 0)
    big = jpeg(r, when, 2000, 1333, q=92)
    need = -(-len(big) // cs)
    parts = [need // 3, need // 3, need - 2 * (need // 3)]
    laka_t = dt.datetime(2025, 1, 25, 12, 34, 57, 450000)
    laka = jpeg(r, laka_t, 1200, 800, q=85)
    note = ("Karta z aparatu Sony, wyjęta w trakcie nagrywania.\r\n" * 12).encode("utf-8")
    r1 = fs.alloc(parts[0])
    g1 = fs.alloc(-(-len(laka) // cs))
    r2 = fs.alloc(parts[1])
    g2 = fs.alloc(-(-len(note) // cs))
    r3 = fs.alloc(parts[2])
    fs.add(["DCIM", "100MSDCF", "DSC00041.JPG"], big, t=when, at=r1 + r2 + r3, contiguous=False)
    tr.add(path="DCIM/100MSDCF/DSC00041.JPG", size=len(big), md5=md5(big), local=when.isoformat(), utc_offset_min=60,
           alloc="FAT chain (fragmented, 3 runs)", added="2026-12-07")
    fs.add(["Łąka.jpg"], laka, t=laka_t, at=g1)
    tr.add(path="Łąka.jpg", size=len(laka), md5=md5(laka), local=laka_t.isoformat(), utc_offset_min=60,
           create_10ms=145, alloc="NoFatChain", added="2026-12-07",
           lookup="ŁĄKA.JPG must find it via the up-case table (ą->Ą, ł->Ł are case pairs there)")
    fs.add(["opis karty.txt"], note, t=when, at=g2)
    tr.add(path="opis karty.txt", size=len(note), md5=md5(note), local=when.isoformat(), utc_offset_min=60,
           alloc="NoFatChain", added="2026-12-07")
    v = mp4(ff, 8, "1280x720", seed=11, bitrate="2500k")
    data_len = -(-(len(v) + 3 * MiB) // cs) * cs
    stale = bytes(r.integers(0, 256, data_len - len(v), dtype=np.uint8))
    vt = dt.datetime(2025, 1, 25, 12, 40, 0)
    fs.add(["PRIVATE", "M4ROOT", "CLIP", "C0004.MP4"], v + stale, t=vt, valid_len=len(v))
    tr.add(path="PRIVATE/M4ROOT/CLIP/C0004.MP4", size=data_len, valid_data_length=len(v), md5=md5(v + b"\0" * len(stale)),
           md5_first_valid_bytes=md5(v), alloc="NoFatChain", added="2026-12-07",
           note="DataLength > ValidDataLength (recording interrupted): bytes past ValidDataLength are stale on the "
                "card and must be zero-filled on extract; md5 = extract with zero fill")


def exfat_layout(fs, part):
    cs = fs.cs
    files = {}
    for key, d in fs.dirs.items():
        for st in d["sets"]:
            if st.get("deleted") or st["dir"]:
                continue
            rn = readback.runs_of(st["chain"])
            files[st["path"]] = {"first_cluster": st["chain"][0], "runs": rn, "fragments": len(rn),
                                 "nofatchain": st["nofat"]}
    used = sum(bin(b).count("1") for b in fs.bitmap)
    lookups = {"dcim/100msdcf/dsc00001.jpg": "DCIM/100MSDCF/DSC00001.JPG"}
    if "Łąka.jpg" in files:
        lookups["ŁĄKA.JPG"] = "Łąka.jpg"
    return {"partition_lba": part, "label": fs.label, "serial": f"{fs.volid >> 16:04X}-{fs.volid & 0xFFFF:04X}",
            "cluster_bytes": cs, "cluster_count": fs.ncl, "free_clusters": fs.ncl - used,
            "free_bytes": (fs.ncl - used) * cs, "volume_dirty": bool(getattr(fs, "volume_flags", 0) & 2),
            "file_runs": files, "fragmented_files": sorted(p for p, v in files.items() if v["fragments"] > 1),
            "case_insensitive_lookups": lookups}


def exfat_crosscheck(path, part, lay):
    x = readback.ExFatVol(path, part)
    assert x.boot_checksum_ok
    assert x.label() == lay["label"] and x.bitmap_free() == lay["free_clusters"], (x.label(), x.bitmap_free())
    assert bool(x.flags & 2) == lay["volume_dirty"]
    got = {p: (readback.runs_of(ch), e) for p, e, ch in x.walk() if not e["attr"] & 0x10}
    for p, v in lay["file_runs"].items():
        assert got[p][0] == v["runs"] and got[p][1]["set_checksum_ok"], p


# ------------------------------------------------------------------ s5 extras
def _extents(fs, chain, size):
    cs = fs.csize()
    return [(fs.cluster_off(c), min(cs, size - k * cs)) for k, c in enumerate(chain) if size - k * cs > 0]


def _overlap(ext, ranges):
    tot = 0
    for o, ln in ext:
        for b0, bl in ranges:
            lo, hi = max(o, b0), min(o + ln, b0 + bl)
            if hi > lo:
                tot += hi - lo
    return tot


def s5_damaged_extra(out, T, fs, chains, rows, bad, size):
    per = {}
    for row in rows:
        nm = row["path"].split("/")[-1]
        ext = _extents(fs, chains[nm], row["size"])
        lost = _overlap(ext, bad)
        if lost:
            off_in_file = None
            for k, (o, ln) in enumerate(ext):
                if any(max(o, b0) < min(o + ln, b0 + bl) for b0, bl in bad):
                    b0 = min(b0 for b0, bl in bad if max(o, b0) < min(o + ln, b0 + bl))
                    off_in_file = k * fs.csize() + max(0, b0 - o)
                    break
            per[row["path"]] = {"lost_bytes": lost, "first_damaged_offset_in_file": off_in_file}
    # stretch: same image, a second mapfile from an unfinished run with two non-tried ('?') regions
    cs = fs.csize()
    c3 = chains["skan_03.jpg"]
    q1 = (fs.cluster_off(c3[2]), 4096)
    q2 = (fs.cluster_off(max(max(c) for c in chains.values()) + 500), 65536)
    regions = sorted([(o, l, "-") for o, l in bad] + [(q1[0], q1[1], "?"), (q2[0], q2[1], "?")])
    lines = ["# Mapfile. Created by GNU ddrescue version 1.27",
             "# Command line: ddrescue -d -r3 /dev/sdc stick.img stick.map",
             "# Start time:   2026-11-02 10:14:31", "# Current time: 2026-11-02 10:40:55",
             "# Interrupted by user", "# current_pos  current_status  current_pass",
             f"0x{q2[0]:08X}     ?               1", "#      pos        size  status"]
    pos = 0
    for o, l, stt in regions:
        if o > pos:
            lines.append(f"0x{pos:08X}  0x{o - pos:08X}  +")
        lines.append(f"0x{o:08X}  0x{l:08X}  {stt}")
        pos = o + l
    lines.append(f"0x{pos:08X}  0x{size - pos:08X}  +")
    with open(os.path.join(out, "stick-damaged-unknown.map"), "w") as f:
        f.write("\n".join(lines) + "\n")
    unk = {}
    for row in rows:
        nm = row["path"].split("/")[-1]
        u = _overlap(_extents(fs, chains[nm], row["size"]), [q1, q2])
        if u:
            unk[row["path"]] = u
    save_json(T, "s5-stick-damaged-extra.json", {
        "image": "s5/stick-damaged.img", "map": "s5/stick-damaged.map", "cluster_bytes": cs,
        "damaged_files": per, "bad_bytes_total": sum(l for o, l in bad),
        "lost_bytes_total_in_files": sum(v["lost_bytes"] for v in per.values()),
        "unknown_map": {"map": "s5/stick-damaged-unknown.map", "use": "s5 stretch: '?' (non-tried) regions",
                        "bad_ranges": [[o, l] for o, l in bad], "nontried_ranges": [list(q1), list(q2)],
                        "nontried_bytes_total": q1[1] + q2[1], "bad_bytes_total": sum(l for o, l in bad),
                        "files_with_unknown_bytes": unk,
                        "note": "the second '?' region lies in free space (no file)"}})


def s5x(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    """stick-fat-mismatch.img: the s5 base stick (scratch file) plus 2 cross-linked file pairs and 3 lost chains
    (2 orphaned file tails + 1 lost directory cluster pair), planted in both FAT copies; the 12 FAT1/FAT2
    disagreements of the original stay as they are. Plus unreadable.img for the check exit-code stretch."""
    r = np.random.default_rng(7105)
    src = os.path.join(out, ".stick-fat-mismatch-base.img")
    dstp = os.path.join(out, "stick-fat-mismatch.img")
    size = os.path.getsize(src)
    dst = Img(dstp, size)
    with open(src, "rb") as f:
        for off in range(0, size, 64 * 1024):
            f.seek(off); blk = f.read(64 * 1024)
            if blk.strip(b"\0"):
                dst.write(off, blk)
    part = 2048
    v = readback.FatVol(src, part, fat_copy=1)
    diffs = set(json.load(open(os.path.join(T, "s5-stick-fat-mismatch.json")))["fat_disagree_entries"])
    files = {p: ch for p, e, ch, prob in v.walk() if not e["attr"] & 0x10}
    cand = [p for p, ch in sorted(files.items(), key=lambda kv: kv[1][0])
            if len(ch) >= 8 and not set(ch) & diffs]
    assert len(cand) >= 4, cand
    fat_off = [v.base + (v.reserved + k * v.fatsz) * v.bps for k in range(2)]

    def setfat(c, val):
        assert c not in diffs
        for fo in fat_off:
            dst.write(fo + 4 * c, struct.pack("<I", val))

    planted_cross, planted_lost = [], []
    for X, Y in ((cand[0], cand[2]), (cand[1], cand[3])):
        cx, cy = files[X], files[Y]
        j = len(cx) // 2 - 1
        m = len(cy) // 2
        setfat(cx[j], cy[m])
        planted_cross.append({"files": sorted([X, Y]), "first_shared_cluster": cy[m],
                              "how": f"{X}: FAT entry of cluster {cx[j]} now points into {Y} at cluster {cy[m]}"})
        planted_lost.append({"start": cx[j + 1], "clusters": len(cx) - j - 1, "kind": f"orphaned tail of {X}"})
    used_max = max(max(ch) for ch in files.values())
    D = used_max + 64
    assert v.fat[D] == v.fat[D + 1] == 0
    t = dt.datetime(2019, 4, 2, 17, 45, 0)
    names = ["Faktura korekta 03.pdf", "umowa_2019.doc", "SKAN0001.JPG"]
    ents = Fat.make_entries(None, b".          ", ".", 0x10, D, 0, t, lfn=False) + \
        Fat.make_entries(None, b"..         ", "..", 0x10, 0, 0, t, lfn=False)
    shorts = [b"FAKTUR~1PDF", b"UMOWA_~1DOC", b"SKAN0001JPG"]
    dc = D + 2
    for nm, sh in zip(names, shorts):
        body = bytes(r.integers(0, 256, int(r.integers(3000, 12000)), dtype=np.uint8))
        ents += Fat.make_entries(None, sh, nm, 0x20, dc, len(body), t, lfn=nm != "SKAN0001.JPG")
        dst.write(part * SECTOR + v.coff(dc), body)
        dc += -(-len(body) // v.cs)
    blob = b"".join(bytes(e) for e in ents)
    dst.write(part * SECTOR + v.coff(D), blob.ljust(2 * v.cs, b"\0"))
    setfat(D, D + 1); setfat(D + 1, 0x0FFFFFFF)
    planted_lost.append({"start": D, "clusters": 2, "kind": "lost directory (old folder 'DOKUMENTY')",
                         "names_inside": names})
    dst.close()
    # FSInfo: keep it correct so it is not a third finding
    v2 = readback.FatVol(dstp, part, fat_copy=1)
    free = v2.check()["fat_free_clusters"]
    dst = open(dstp, "r+b")
    for sec in (1, 7):
        dst.seek(part * SECTOR + sec * SECTOR + 488); dst.write(struct.pack("<I", free))
    dst.close()
    os.remove(src)
    chk = readback.FatVol(dstp, part, fat_copy=1).check()
    assert sorted(x["start"] for x in chk["lost_chains"]) == sorted(x["start"] for x in planted_lost), chk
    assert {(x["start"], x["clusters"]) for x in chk["lost_chains"]} == {(x["start"], x["clusters"]) for x in planted_lost}
    assert [(x["files"], x["first_shared_cluster"]) for x in chk["cross_linked"]] == \
        sorted((x["files"], x["first_shared_cluster"]) for x in planted_cross), chk
    assert chk["loops"] == []
    # unreadable: MBR points at a partition whose boot sector and backup are garbage
    usz = 8 * MiB
    u = Img(os.path.join(out, "unreadable.img"), usz)
    write_mbr(u, [(0x0C, 2048, usz // SECTOR - 2048)])
    u.write(2048 * SECTOR, bytes(r.integers(0, 256, 64 * 1024, dtype=np.uint8)))
    u.close()
    save_json(T, "s5-stick-fat-mismatch-extra.json", {
        "image": "s5/stick-fat-mismatch.img", "based_on": "the files and the 12 FAT1/FAT2 disagreements in "
        "s5-stick-fat-mismatch.json",
        "fat_used_for_truth": "FAT2 (FAT1 additionally differs in the 12 listed entries)",
        "cross_linked_pairs": sorted(planted_cross, key=lambda x: x["files"]),
        "lost_chains": sorted(planted_lost, key=lambda x: x["start"]),
        "fsinfo_free": free,
        "check_exit_codes": {"s1/stick-nombr.img": 0, "s1/sd-wedding.img": 1, "s5/stick-fat-mismatch.img": 1,
                             "s5/unreadable.img": 2},
        "check_notes": {"s1/sd-wedding.img": "no cross-links, no lost chains; only the planted loop in "
                                             "DCIM/101CANON/IMG_9999.JPG",
                        "s1/stick-nombr.img": "clean (no cross-links, lost chains, loops)",
                        "s5/unreadable.img": "MBR ok, partition at LBA 2048: boot sector and backup boot sector "
                                             "(sector 6) are random bytes -> unreadable"}})


# ------------------------------------------------------------------ s6 extras
def s6_extra(T, fs, rows):
    cs = fs.csize()
    info = {}
    for row in rows:
        ch, size = S6_PLACED[row["path"]]
        ext = _extents(fs, ch, size)
        info[row["path"]] = {"start": ext[0][0], "end": max(o + l for o, l in ext), "runs": readback.runs_of(ch)}
    lo = info["IMG_0031.JPG"]["start"]
    hi = info["IMG_0061.JPG"]["start"]
    inside = sorted(p for p, v in info.items() if v["start"] >= lo and v["end"] <= hi)
    save_json(T, "s6-sd-formatted-extra.json", {
        "image": "s6/sd-formatted.img",
        "exif": {row["path"]: {"Make": "Canon", "Model": "Canon EOS 2000D", "DateTimeOriginal": row["exif_datetime"]}
                 for row in rows},
        "exif_note": "IFD0 Make/Model (ASCII) and ExifIFD DateTimeOriginal as written by the generator; same "
                     "camera for all 120",
        "carve_range_example": {"from": lo, "to": hi, "to_is_exclusive": True, "files_fully_inside": inside,
                                "count": len(inside)},
        "extents": info,
        "notes": "byte offsets are absolute in the image; end = last byte of the file + 1 (fragmented files span "
                 "their 3-cluster gap)"})


# ------------------------------------------------------------------ s7 extras
def _boxes(b, off=0, end=None):
    end = len(b) if end is None else end
    while off + 8 <= end:
        sz, typ = struct.unpack_from(">I4s", b, off)
        hdr = 8
        if sz == 1:
            sz = struct.unpack_from(">Q", b, off + 8)[0]; hdr = 16
        elif sz == 0:
            sz = end - off
        if sz < hdr:
            return
        yield typ.decode("latin-1"), off, off + hdr, off + sz
        off += sz


def _find(b, path, off=0, end=None):
    for typ, o, body, e in _boxes(b, off, end):
        if typ == path[0]:
            if len(path) == 1:
                return o, body, e
            r = _find(b, path[1:], body + (8 if typ == "stsd" else 0), e)
            if r:
                return r
    return None


def mp4_info(b):
    """Reference MP4 reader: mvhd duration, tkhd size, stsd codec, chunk table (stco/co64 + stsc + stsz)."""
    top = {t: (o, body, e) for t, o, body, e in _boxes(b)}
    moov = top["moov"]
    _, mb, _ = _find(b, ["mvhd"], moov[1], moov[2])
    ver = b[mb]
    ctime = struct.unpack_from(">Q" if ver else ">I", b, mb + 4)[0]
    ts, dur = struct.unpack_from(">IQ" if ver else ">II", b, mb + (20 if ver else 12))
    tracks, chunks = [], []
    for typ, o, body, e in _boxes(b, moov[1], moov[2]):
        if typ != "trak":
            continue
        _, tb, _ = _find(b, ["tkhd"], body, e)
        tid = struct.unpack_from(">I", b, tb + (20 if b[tb] else 12))[0]
        w, h = struct.unpack_from(">II", b, tb + (88 if b[tb] else 76))
        _, hb, _ = _find(b, ["mdia", "hdlr"], body, e)
        handler = b[hb + 8:hb + 12].decode()
        _, db, _ = _find(b, ["mdia", "mdhd"], body, e)
        mts, mdur = struct.unpack_from(">IQ" if b[db] else ">II", b, db + (20 if b[db] else 12))
        stbl = _find(b, ["mdia", "minf", "stbl"], body, e)
        _, sb, _ = _find(b, ["stsd"], stbl[1], stbl[2])
        codec = b[sb + 12:sb + 16].decode()
        co = _find(b, ["stco"], stbl[1], stbl[2]) or _find(b, ["co64"], stbl[1], stbl[2])
        n = struct.unpack_from(">I", b, co[1] + 4)[0]
        big = b[co[0] + 4:co[0] + 8] == b"co64"
        offs = [struct.unpack_from(">Q" if big else ">I", b, co[1] + 8 + k * (8 if big else 4))[0] for k in range(n)]
        _, scb, _ = _find(b, ["stsc"], stbl[1], stbl[2])
        sc = [struct.unpack_from(">III", b, scb + 8 + 12 * k) for k in range(struct.unpack_from(">I", b, scb + 4)[0])]
        _, szb, _ = _find(b, ["stsz"], stbl[1], stbl[2])
        ssz, scount = struct.unpack_from(">II", b, szb + 4)
        sizes = [ssz] * scount if ssz else list(struct.unpack_from(f">{scount}I", b, szb + 12))
        si = 0
        for k in range(n):
            spc = [x for x in sc if x[0] <= k + 1][-1][1]
            csz = sum(sizes[si:si + spc]); si += spc
            chunks.append({"track_id": tid, "handler": handler, "chunk": k + 1, "offset": offs[k], "size": csz})
        tracks.append({"track_id": tid, "handler": handler, "codec": codec, "width": w >> 16, "height": h >> 16,
                       "timescale": mts, "duration": mdur, "chunks": n, "samples": scount})
    chunks.sort(key=lambda c: c["offset"])
    ok = all(c["offset"] + c["size"] <= len(b) for c in chunks) and "mdat" in top
    vid = [t for t in tracks if t["handler"] == "vide"][0]
    return {"mvhd_timescale": ts, "mvhd_duration": dur, "duration_s": round(dur / ts, 3), "mvhd_creation_time": ctime,
            "width": vid["width"], "height": vid["height"], "video_codec": vid["codec"], "tracks": tracks,
            "moov_at_end": top["moov"][0] > top["mdat"][0], "verify": "OK" if ok else "BROKEN", "_chunks": chunks}


def s7_extra(T, fs, main, proxy, third, ch3, lat, base):
    cs = fs.cs
    asked = {"DJI_0042.MP4": (40, "1280x720"), "DJI_0042.LRF": (40, "640x360"), "DJI_0043.MP4": (20, "1280x720")}
    vids = {}
    for nm, data in (("DJI_0042.MP4", main), ("DJI_0042.LRF", proxy), ("DJI_0043.MP4", third)):
        mi = mp4_info(data)
        vids[f"DCIM/100MEDIA/{nm}"] = {k: v for k, v in mi.items() if not k.startswith("_")}
        vids[f"DCIM/100MEDIA/{nm}"]["ffmpeg_params"] = {"seconds": asked[nm][0], "size": asked[nm][1]}
    assert all(b == a + 1 for a, b in zip(ch3, ch3[1:]))
    k0 = ch3.index(lat[0])
    lo, hi = k0 * cs, min(len(third), (k0 + len(lat)) * cs)
    ch = mp4_info(third)["_chunks"]
    first_hit = next(c for c in ch if c["offset"] < hi and c["offset"] + c["size"] > lo)
    first_start_inside = next((c for c in ch if lo <= c["offset"] < hi), None)
    lost = hi - lo
    vids["DCIM/100MEDIA/DJI_0042.MP4"].update(recovered_bytes=len(main), coverage_pct=100.0, verify_after_reassembly="OK")
    vids["DCIM/100MEDIA/DJI_0042.LRF"].update(recovered_bytes=len(proxy), coverage_pct=100.0, verify_after_reassembly="OK")
    vids["DCIM/100MEDIA/DJI_0043.MP4"].update(
        recovered_bytes=len(third) - lost, coverage_pct=round(100 * (len(third) - lost) / len(third), 1),
        overwritten_byte_range_in_file=[lo, hi], verify_after_recovery="BROKEN",
        first_chunk_touching_lost_bytes={k: first_hit[k] for k in ("track_id", "handler", "chunk", "offset", "size")},
        first_chunk_starting_in_lost_bytes=None if first_start_inside is None else
        {k: first_start_inside[k] for k in ("track_id", "handler", "chunk", "offset")},
        playable_prefix_bytes=lo)
    save_json(T, "s7-drone-extra.json", {
        "image": "s7/drone.img", "videos": vids,
        "pairs": [{"main": "DCIM/100MEDIA/DJI_0042.MP4", "proxy": "DCIM/100MEDIA/DJI_0042.LRF",
                   "fs_create_time_local": base.isoformat(), "utc_offset_min": 120}],
        "unpaired": ["DCIM/100MEDIA/DJI_0043.MP4"],
        "notes": "durations/sizes parsed from mvhd/tkhd of the bytes written (reference parser in make_images.py); "
                 "ffmpeg's -t is the nominal length, mvhd may differ by the AAC priming/last frame. mvhd "
                 "creation_time is 0 in all three (ffmpeg +bitexact), so pairing is by file-system create time "
                 "and name stem. 'chunk' is 1-based per track; offsets are within the file."})


# ------------------------------------------------------------------ s8 extras
TYPE_NAMES = {"EBD0A0A2-B9E5-4433-87C0-68B6B72699C7": "Basic data",
              "C12A7328-F81F-11D2-BA4B-00A0C93EC93B": "EFI System"}


def s8_extra(T, total, p1, p2, hid):
    save_json(T, "s8-stick-gpt-extra.json", {
        "image": "s8/stick-gpt.img (and stick-gpt-primary-broken.img, same table via the backup GPT)",
        "disk_guid": "5A0C3E7B-1F2D-4C11-9E3B-7A1D2C3B4E5F",
        "partitions": [
            {"index": 1, "name": "Dane", "unique_guid": "8C1E7A4D-2B3F-4E5A-9C6D-0E1F2A3B4C5D",
             "type_guid": "EBD0A0A2-B9E5-4433-87C0-68B6B72699C7", "type_name": "Basic data",
             "first_lba": p1[0], "last_lba": p1[1], "fs": "FAT32", "aligned_1MiB": p1[0] % 2048 == 0},
            {"index": 2, "name": "Zapas", "unique_guid": "1F2E3D4C-5B6A-4798-8A9B-ACBDCEDFE0F1",
             "type_guid": "EBD0A0A2-B9E5-4433-87C0-68B6B72699C7", "type_name": "Basic data",
             "first_lba": p2[0], "last_lba": p2[1], "fs": "exFAT", "aligned_1MiB": p2[0] % 2048 == 0}],
        "partition_2_tree": [{"path": "kopia.txt", "see": "s8-stick-gpt.json p2/kopia.txt"}],
        "partition_3": "does not exist -> error, non-zero exit",
        "alignment_notes": {"s8/dashcam-fat16.img": "MBR partition at LBA 63: not 1 MiB aligned",
                            "s2/stick-polish.img": "MBR partition at LBA 63: not 1 MiB aligned",
                            "s8/stick-gpt.img unlisted FAT16": f"LBA {hid[0]}: not in the table, aligned_1MiB="
                                                               f"{hid[0] % 2048 == 0}"},
        "type_names": TYPE_NAMES})


def s8x(out, T, rng, ff):
    CAM[:] = [b"samsung\0", b"SM-A525F\0"]
    """mbr-extended.img: 1 primary + 2 logical FAT16 volumes in an EBR chain; logical 2 at EBR+63 (not 1 MiB
    aligned, the planted warning)."""
    r = np.random.default_rng(7108)
    os.makedirs(out, exist_ok=True)
    size = 32 * MiB
    img = Img(os.path.join(out, "mbr-extended.img"), size)
    total = size // SECTOR
    p1 = (2048, 16384)
    ext0 = p1[0] + p1[1]
    ebr1, l1 = ext0, (ext0 + 2048, 16384)
    ebr2 = l1[0] + l1[1]
    l2 = (ebr2 + 63, 14336)
    ext_len = total - ext0
    write_mbr(img, [(0x06, p1[0], p1[1]), (0x0F, ext0, ext_len)])

    def ebr(at, first, nxt):
        b = bytearray(512)
        b[446:462] = struct.pack("<B3sB3sII", 0, b"\xfe\xff\xff", 0x06, b"\xfe\xff\xff", first[0] - at, first[1])
        if nxt:
            b[462:478] = struct.pack("<B3sB3sII", 0, b"\xfe\xff\xff", 0x05, b"\xfe\xff\xff", nxt[0] - ext0, nxt[1])
        b[510:512] = b"\x55\xaa"
        img.write(at * SECTOR, bytes(b))
    ebr(ebr1, l1, (ebr2, l2[0] + l2[1] - ebr2))
    ebr(ebr2, l2, None)
    tr = Truth(os.path.join(T, "s8-mbr-extended.json"))
    t = dt.datetime(2009, 5, 23, 14, 0, 0)
    vols = []
    for k, ((start, n), label, files) in enumerate([
            (p1, "SYSTEM", [("BOOT.INI", b"[boot loader]\r\ntimeout=30\r\n")]),
            (l1, "DANE", [("zdjecie.jpg", None), ("lista.txt", "lista zakupów\r\n".encode("cp1250") * 20)]),
            (l2, "ARCHIWUM", [("archiwum.txt", b"stare dane\r\n" * 200)])]):
        fs = Fat(img, start, n, 16, 1, label=label, hidden=start)
        for nm, data in files:
            data = data if data is not None else jpeg(r, t, 640, 427)
            fs.add([nm], data, t=t, lfn=nm != nm.upper())
            tr.add(path=f"{'p1' if k == 0 else 'l' + str(k)}/{nm}", size=len(data), md5=md5(data))
        fs.flush()
        vols.append({"kind": "primary" if k == 0 else "logical", "number": k + 1 if k == 0 else 4 + k,
                     "first_lba": start, "sectors": n, "type": "0x06", "fs": "FAT16", "label": label,
                     "aligned_1MiB": start % 2048 == 0})
    img.close()
    tr.extra = {"partitions": vols, "extended": {"first_lba": ext0, "sectors": ext_len, "type": "0x0F"},
                "ebr_lbas": [ebr1, ebr2], "misaligned": ["logical 6 (second logical, LBA %d)" % l2[0]],
                "note": "Linux numbering: logical partitions are 5 and 6; EBR entry 1 is relative to its EBR, entry "
                        "2 is relative to the extended partition start; BPB hidden sectors = absolute LBA"}
    tr.save()
    for vv in vols:
        fv = readback.FatVol(os.path.join(out, "mbr-extended.img"), vv["first_lba"])
        assert fv.type == 16 and fv.check()["lost_chains"] == []


# ------------------------------------------------------------------ s9 extras (session time, with --scale)
def s9_extra(T, rows):
    order, per = [], {}
    for r_ in rows:
        f = r_["path"].rsplit("/", 1)[0]
        if f not in per:
            order.append(f); per[f] = {"files": 0, "bytes": 0}
        per[f]["files"] += 1; per[f]["bytes"] += r_["size"]
    save_json(T, "s9-big-dense-extra.json", {"folder_order": order, "folders": per,
                                             "total": {"files": len(rows), "bytes": sum(r_["size"] for r_ in rows)},
                                             "sha256": "see truth/checks.json s9.big_dense_sha256"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--ffmpeg", required=True)
    ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--only", default="s1,s2,s3,s4,s5,s6,s7,s8,s10,s2x,s5x,s8x")
    ap.add_argument("--scale", action="store_true")
    a = ap.parse_args()
    steps = {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8, "s10": s10}
    # s2x/s5x/s8x draw their content from their own seeds 7102/7105/7108; s5x must run after s5.
    steps.update({"s2x": s2x, "s5x": s5x, "s8x": s8x})
    if a.scale:
        s9_scale(os.path.join(a.out, "s9"), a.truth, np.random.default_rng(a.seed + 9), a.ffmpeg)
        return
    for k in a.only.split(","):
        n = int("".join(ch for ch in k[1:3] if ch.isdigit()))
        steps[k](os.path.join(a.out, f"s{n}"), a.truth, np.random.default_rng(a.seed * 100 + n), a.ffmpeg)


if __name__ == "__main__":
    main()
