"""Generate spanwise assets: inspection photos of bridge B127 from two visits (rendered from planar wall models with
known camera homographies), EXIF, photo logs, the council BMS element export, target layout sheets, clicked point
files, change regions, field journals, a lighting pair, a follow-up photo, and truth.

python3 -I gen/make_assets.py --out .      (numpy + Pillow; deterministic, seeded; ~1 min)
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, TiffImagePlugin

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)

PW, PH = 1200, 900            # photo size
F_PX = 1450.0                 # focal length in px for that size


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def wcsv(path, header, rows, delim=","):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, delimiter=delim, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


# ------------------------------------------------------------------ geometry
def rot(yaw, pitch, roll):
    y, p, r = map(math.radians, (yaw, pitch, roll))
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


def cam_h(wall_w, wall_h, dist_mm, yaw, pitch, roll, cx_off=0.0, cy_off=0.0):
    """homography wall (x mm right, y mm down, origin top-left) -> photo pixels"""
    K = np.array([[F_PX, 0, PW / 2], [0, F_PX, PH / 2], [0, 0, 1]])
    R = rot(yaw, pitch, roll)
    # camera looks along +z at the wall centre (shifted)
    centre = np.array([wall_w / 2 + cx_off, wall_h / 2 + cy_off, 0.0])
    C_ = centre - R.T @ np.array([0, 0, dist_mm])          # camera position in wall coords
    t = -R @ C_
    H = K @ np.column_stack([R[:, 0], R[:, 1], t])
    return H / H[2, 2]


def apply_h(H, pts):
    pts = np.asarray(pts, float)
    q = np.column_stack([pts, np.ones(len(pts))]) @ H.T
    return q[:, :2] / q[:, 2:3]


def dlt(src, dst):
    """normalised DLT, least squares over all points; returns H with H[2,2]=1 mapping src->dst"""
    def norm(p):
        c = p.mean(0)
        s = math.sqrt(2) / np.mean(np.linalg.norm(p - c, axis=1))
        return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    Ts, Td = norm(src), norm(dst)
    a = apply_h(Ts, src)
    b = apply_h(Td, dst)
    A = []
    for (x, y), (u, v) in zip(a, b):
        A.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        A.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, Vt = np.linalg.svd(np.array(A))
    Hn = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(Td) @ Hn @ Ts
    return H / H[2, 2]


def poly_area(p):
    p = np.asarray(p, float)
    x, y = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


# ------------------------------------------------------------------ wall rendering (1 px = 1 mm)
def fractal(rng, h, w_, octaves=5):
    out = np.zeros((h, w_))
    amp = 1.0
    for o in range(octaves):
        s = 2 ** (o + 2)
        g = rng.normal(0, 1, (h // s + 2, w_ // s + 2))
        im = Image.fromarray(((g - g.min()) / (np.ptp(g) + 1e-9) * 255).astype(np.uint8)).resize((w_, h), Image.BICUBIC)
        out += amp * (np.asarray(im, float) / 255 - 0.5)
        amp *= 0.55
    return out


def wall_base(seed, ww, wh):
    rng = np.random.default_rng(seed)
    g = 148 + 85 * fractal(rng, wh, ww) + rng.normal(0, 9, (wh, ww))
    pits = rng.random((wh, ww)) < 0.004
    g[pits] -= 60
    # formwork lines every 600 mm
    for x in range(600, ww, 600):
        g[:, x - 2:x + 2] -= 18
    stain = fractal(rng, wh, ww, 3)
    g -= 70 * np.clip(stain, 0, None) * np.linspace(0.3, 1.2, wh)[:, None]
    return np.clip(g, 30, 230)


def draw_crack(img, pts, width):
    d = ImageDraw.Draw(img)
    d.line([tuple(p) for p in pts], fill=45, width=width, joint="curve")


def crack_path(rng, start, n, step, angle):
    pts = [np.array(start, float)]
    a = angle
    for _ in range(n):
        a += rng.normal(0, 0.35)
        pts.append(pts[-1] + step * np.array([math.cos(a), math.sin(a)]))
    return pts


def draw_target(img, cx, cy, r=50):
    d = ImageDraw.Draw(img)
    d.rectangle([cx - 62, cy - 62, cx + 62, cy + 62], fill=235)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 0, 90, fill=20)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 180, fill=235)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 270, fill=20)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 270, 360, fill=235)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=20, width=3)


def spall(img_arr, rng, poly):
    m0 = Image.new("L", (img_arr.shape[1], img_arr.shape[0]), 0)
    ImageDraw.Draw(m0).polygon([tuple(p) for p in poly], fill=255)
    ring = (np.asarray(m0.filter(ImageFilter.MaxFilter(9)), float) - np.asarray(m0.filter(ImageFilter.MinFilter(9)), float)) / 255
    m = np.asarray(m0.filter(ImageFilter.GaussianBlur(2)), float) / 255
    rough = 120 + 110 * fractal(rng, img_arr.shape[0], img_arr.shape[1], 4) + rng.normal(0, 22, img_arr.shape)
    agg = rng.random(img_arr.shape) < 0.02
    rough[agg] += 70
    out = img_arr * (1 - m) + rough * m
    return np.clip(out - 75 * ring * (0.6 + 0.4 * rng.random(img_arr.shape)), 0, 255)


# ------------------------------------------------------------------ photo rendering
def render_photo(wall, H, gain=1.0, gradient=0.0, occl=None, seed=0, blur=0.7):
    rng = np.random.default_rng(seed)
    Hi = np.linalg.inv(H)
    ys, xs = np.mgrid[0:PH, 0:PW]
    q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5, np.ones(xs.size)]) # pixel centres
    p = Hi @ q
    u, v = p[0] / p[2] - 0.5, p[1] / p[2] - 0.5
    h_, w_ = wall.shape
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - u0, v - v0
    inside = (u0 >= 0) & (v0 >= 0) & (u0 < w_ - 1) & (v0 < h_ - 1)
    u0c, v0c = np.clip(u0, 0, w_ - 2), np.clip(v0, 0, h_ - 2)
    val = (wall[v0c, u0c] * (1 - fu) * (1 - fv) + wall[v0c, u0c + 1] * fu * (1 - fv) +
           wall[v0c + 1, u0c] * (1 - fu) * fv + wall[v0c + 1, u0c + 1] * fu * fv)
    bg = 95 + 20 * np.sin(xs.ravel() / 37.0) * np.cos(ys.ravel() / 53.0)       # vegetation / sky beyond the wall
    val = np.where(inside, val, bg).reshape(PH, PW)
    val = val * gain * (1 + gradient * (xs / PW - 0.5))
    if occl is not None:
        val = occl(val, xs, ys)
    img = Image.fromarray(np.clip(val, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    arr = np.asarray(img, float) + rng.normal(0, 2.5, (PH, PW))
    rgb = np.stack([arr * 1.02, arr * 1.0, arr * 0.95], axis=2)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def save_jpeg(img, path, make, model, when, exposure, fnum, iso, desc=None):
    ex = Image.Exif()
    ex[0x010F], ex[0x0110] = make, model
    ex[0x0132] = when.strftime("%Y:%m:%d %H:%M:%S")
    if desc:
        ex[0x010E] = desc
    ifd = ex.get_ifd(0x8769)
    ifd[0x9003] = when.strftime("%Y:%m:%d %H:%M:%S")
    ifd[0x829A] = TiffImagePlugin.IFDRational(*exposure)
    ifd[0x829D] = TiffImagePlugin.IFDRational(int(round(fnum * 10)), 10)
    ifd[0x8827] = iso
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=88, exif=ex.tobytes())


# ------------------------------------------------------------------ the bridge
ELEMENTS = [  # id, type, description, legacy ref, wall size (mm), targets (x, y mm)
    ("B127-A1", "Abutment", "Abutment 1 (west) front face", "A1 face", (2600, 1800),
     [(300, 300), (2300, 280), (2320, 1500), (280, 1520), (1300, 900)]),
    ("B127-P1N", "Pier", "Pier 1 north face", "P1 N face", (2400, 1800),
     [(260, 260), (2140, 250), (2150, 1540), (250, 1550), (1200, 880)]),
    ("B127-P1S", "Pier", "Pier 1 south face", "P1 S face", (2400, 1800),
     [(280, 300), (2120, 290), (2130, 1520), (270, 1510), (1180, 920)]),
    ("B127-A2", "Abutment", "Abutment 2 (east) front face", "A2 face", (2600, 1800),
     [(320, 310), (2280, 300), (2290, 1490), (310, 1500), (1310, 880)]),
    ("B127-SOF1", "Deck", "Deck soffit span 1, bay 2", "Soffit S1 bay 2", (2800, 2000),
     [(300, 300), (2500, 300), (2500, 1700), (300, 1700), (1400, 1000)]),
    ("B127-BRG1", "Bearing", "Bearing shelf pier 1 west", "P1 bearing shelf W", (2400, 1600),
     [(250, 250), (2150, 250), (2150, 1350), (250, 1350), (1200, 800)]),
]
EL = {e[0]: e for e in ELEMENTS}
TID = ["T1", "T2", "T3", "T4", "T5"]

wcsv(S / "bms" / "B127_elements.csv", ["StructureRef", "ElementRef", "ElementType", "Description", "LegacyRef",
                                       "LastCondition", "LastInspected"],
     [["B127", e[0], e[1], e[2], e[3], c, "2019-06-12"] for e, c in zip(ELEMENTS, [2, 3, 2, 2, 3, 2])])
for e in ELEMENTS:
    wcsv(S / "targets" / f"{e[0]}_targets.csv", ["target", "x_mm", "y_mm"], [[t, x, y] for t, (x, y) in zip(TID, e[5])])
w(S / "targets" / "README.txt", """Target layout sheets, B127 (installed at the 2019 principal inspection)
Stickers: 100 mm black/white quadrant targets on a 125 mm white square, fixed with epoxy.
Positions measured with a tape from the top-left corner of each face (x right, y down), +-5 mm.
T5 is the middle target on every face.
""")

WALLS19, WALLS25 = {}, {}
SPALL25 = {}
for k, e in enumerate(ELEMENTS):
    eid, (ww, wh), tg = e[0], e[4], e[5]
    rng = np.random.default_rng(100 + k)
    base = wall_base(200 + k, ww, wh)
    im = Image.fromarray(base.astype(np.uint8))
    paths = [crack_path(rng, (rng.uniform(500, ww - 500), rng.uniform(400, wh - 400)), 18, 30, rng.uniform(0, 6.28))
             for _ in range(3)]
    for pth in paths:
        draw_crack(im, pth, 3)
    for (x, y) in tg:
        draw_target(im, x, y)
    WALLS19[eid] = np.asarray(im, float)
    im25 = im.copy()
    for pth in paths:      # cracks grew
        ext = crack_path(rng, pth[-1], 8, 30, math.atan2(*(pth[-1] - pth[-2])[::-1]))
        draw_crack(im25, ext, 4)
    arr = np.asarray(im25, float)
    if eid in ("B127-P1N", "B127-A1", "B127-SOF1"):
        cx, cy = (900, 1250) if eid == "B127-P1N" else (1700, 1150) if eid == "B127-A1" else (1900, 700)
        poly = [(cx + 160 * math.cos(a) * (1 + 0.25 * math.sin(3 * a)), cy + 110 * math.sin(a) * (1 + 0.2 * math.cos(2 * a)))
                for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        arr = spall(arr, rng, poly)
        SPALL25[eid] = poly
    im25 = Image.fromarray(arr.astype(np.uint8))
    for (x, y) in tg:     # the stickers stay on top
        draw_target(im25, x, y)
    WALLS25[eid] = np.asarray(im25, float)

POSES19 = {"B127-A1": (3600, -6, 2, 1), "B127-P1N": (3300, 5, -3, -1), "B127-P1S": (3400, -3, 1, 0.5),
           "B127-A2": (3600, 8, -2, 1.5), "B127-SOF1": (3900, 2, 12, 2), "B127-BRG1": (3300, -4, 6, 0)}
POSES25 = {"B127-A1": (3500, 18, -4, 2), "B127-P1N": (3200, -22, 6, 3), "B127-P1S": (3500, 28, -5, -2),
           "B127-A2": (3700, -15, 3, -1), "B127-SOF1": (4000, -12, 18, -3), "B127-BRG1": (3400, 32, 8, 1)}
OFFS = {"B127-A1": (40, -30), "B127-P1N": (-60, 40), "B127-P1S": (30, 20), "B127-A2": (-40, 10), "B127-SOF1": (0, 0),
        "B127-BRG1": (20, -20)}


def H_for(eid, pose, off=(0, 0)):
    ww, wh = EL[eid][4]
    d, yaw, pitch, roll = pose
    return cam_h(ww, wh, d, yaw, pitch, roll, *off)


TRUTH = {"photos": {}}
REG = []


def shoot(folder, fname, eid, wall, H, when, cam, expo, seed, gain=1.0, gradient=0.0, occl=None, visit=None):
    img = render_photo(wall, H, gain, gradient, occl, seed)
    save_jpeg(img, S / folder / fname, cam[0], cam[1], when, expo[0], expo[1], expo[2])
    centres = apply_h(H, EL[eid][5]) if eid else None
    if eid and not fname.endswith("0036.JPG"):
        assert ((centres > 60).all() and (centres[:, 0] < PW - 60).all() and (centres[:, 1] < PH - 60).all()), (fname, centres)
    TRUTH["photos"][f"{folder}/{fname}"] = {"element": eid, "H_wall_to_photo": H.tolist(),
                                            "targets": centres.tolist() if eid else None}
    return centres


CAM19 = ("OLYMPUS CORPORATION", "TG-5")
CAM25 = ("OM Digital Solutions", "TG-7")
# visit 2019: camera clock on GMT (one hour slow in June); photo log in his old spreadsheet
t19 = dt.datetime(2019, 6, 12, 9, 2, 11)
log19 = []
n = 112
for k, e in enumerate(ELEMENTS):
    eid = e[0]
    fname = f"P612{n:04d}.JPG"
    shoot("photos/visit_2019-06", fname, eid, WALLS19[eid], H_for(eid, POSES19[eid]), t19 + dt.timedelta(minutes=9 * k),
          CAM19, ((1, 200), 4.0, 100), 1000 + k)
    log19.append([f"{n:04d}", e[3], ["minor cracking", "cracking, rust staining", "sound", "efflorescence at joint",
                                     "rust staining", "debris on shelf"][k]])
    n += 1
    if k == 2:
        gv = render_photo(np.full((400, 400), 120.0), np.eye(3), seed=1500)
        save_jpeg(gv, S / "photos/visit_2019-06" / f"P612{n:04d}.JPG", *CAM19, t19 + dt.timedelta(minutes=9 * k + 4),
                  (1, 400), 5.6, 100)
        log19.append([f"{n:04d}", "general view from N bank", ""])
        n += 1
w(S / "photos/visit_2019-06" / "photo_log_2019.csv", "Photo No.;Element ref;Comments\n" +
  "".join(";".join(r) + "\n" for r in log19))
# visit 2025
t25 = dt.datetime(2025, 6, 18, 10, 14, 3)
log25 = []
n = 34
EXPO25 = {"B127-SOF1": ((1, 30), 4.0, 400)}
for k, e in enumerate(ELEMENTS):
    eid = e[0]
    fname = f"P618{n:04d}.JPG"
    gain, grad = (0.62, 0.55) if eid == "B127-SOF1" else (1.0, 0.0)
    occl = None
    if eid == "B127-A2":
        Ha = H_for(eid, POSES25[eid], OFFS[eid])
        mc = apply_h(Ha, [EL[eid][5][3]])[0]          # moss over the lower half of T4

        def occl(val, xs, ys, mc=mc):
            m = ((xs - (mc[0] - 4)) ** 2 / 34 ** 2 + (ys - (mc[1] + 14)) ** 2 / 26 ** 2) < 1
            return np.where(m, 70 + 20 * np.sin(xs / 3.0) * np.cos(ys / 4.0), val)
    shoot("photos/visit_2025-06", fname, eid, WALLS25[eid], H_for(eid, POSES25[eid], OFFS[eid]),
          t25 + dt.timedelta(minutes=7 * k), CAM25, EXPO25.get(eid, ((1, 250), 4.0, 200)), 2000 + k, gain, grad, occl)
    log25.append([f"{n:04d}", eid, ["crack growth?", "new spalling low on face", "", "T4 part covered by moss",
                                    "low sun, check", ""][k]])
    n += 1
    if k == 1:   # a second, closer shot of the pier
        shoot("photos/visit_2025-06", f"P618{n:04d}.JPG", eid, WALLS25[eid], H_for(eid, (2400, -10, 4, 0), (-200, 300)),
              t25 + dt.timedelta(minutes=7 * k + 2), CAM25, ((1, 250), 4.0, 200), 2100)
        log25.append([f"{n:04d}", eid, "close-up of spall"])
        n += 1
gv = render_photo(np.full((400, 400), 110.0), np.eye(3), seed=2500)
save_jpeg(gv, S / "photos/visit_2025-06" / f"P618{n:04d}.JPG", *CAM25, t25 + dt.timedelta(minutes=50), (1, 500), 5.6, 100)
log25.append([f"{n:04d}", "", "general view from upstream"])
wcsv(S / "photos/visit_2025-06" / "photo_log_2025.csv", ["photo", "element", "note"], log25)

# register truth
reg = []
for folder, log, delim in (("photos/visit_2019-06", log19, ";"), ("photos/visit_2025-06", log25, ",")):
    legacy = {e[3]: e[0] for e in ELEMENTS}
    for num, ref, note in log:
        prefix = "P612" if "2019" in folder else "P618"
        fname = f"{prefix}{num}.JPG"
        ex = Image.open(S / folder / fname).getexif().get_ifd(0x8769)
        eid = ref if ref in EL else legacy.get(ref, "")
        reg.append([folder.split("/")[-1], fname, eid, ex[0x9003].replace(":", "-", 2)])
wcsv(T / "s1_register.csv", ["visit", "photo", "element", "exif_time"], reg)

# ------------------------------------------------------------------ s2: clicked points for P1N, truth homography
rng = np.random.default_rng(5)
P19 = "photos/visit_2019-06/P6120113.JPG"
P25 = "photos/visit_2025-06/P6180035.JPG"
c19 = np.array(TRUTH["photos"][P19]["targets"])
c25 = np.array(TRUTH["photos"][P25]["targets"])
cl19 = np.round(c19 + rng.uniform(-0.4, 0.4, c19.shape), 1)
cl25 = np.round(c25 + rng.uniform(-0.4, 0.4, c25.shape), 1)
wcsv(S / "alignment" / "B127-P1N_points.csv", ["target", "x_2019", "y_2019", "x_2025", "y_2025"],
     [[t, *a, *b] for t, a, b in zip(TID, cl19, cl25)])
H_true = np.array(TRUTH["photos"][P19]["H_wall_to_photo"]) @ np.linalg.inv(np.array(TRUTH["photos"][P25]["H_wall_to_photo"]))
H_true /= H_true[2, 2]
H_fit = dlt(cl25, cl19)
res = np.linalg.norm(apply_h(H_fit, cl25) - cl19, axis=1)
corners = np.array([[0, 0], [PW, 0], [PW, PH], [0, PH]], float)
wcsv(T / "s2_corners_P1N.csv", ["corner", "x", "y"], [[nm, f"{x:.2f}", f"{y:.2f}"] for nm, (x, y) in
                                                      zip(["top_left", "top_right", "bottom_right", "bottom_left"],
                                                          apply_h(H_true, corners))])
wcsv(T / "s2_residuals_P1N.csv", ["target", "residual_px"], [[t, f"{r:.3f}"] for t, r in zip(TID, res)])
TRUTH["s2"] = {"H_new_to_old": H_true.tolist(), "rms_px": float(np.sqrt(np.mean(res ** 2)))}

# ------------------------------------------------------------------ s4: target centres in every 2025 element photo
rows = []
for k, (key, ph) in enumerate(sorted(TRUTH["photos"].items())):
    if "2025-06" in key and ph["element"]:
        for t, (x, y) in zip(TID, ph["targets"]):
            if key.endswith("P6180038.JPG") and t == "T4":
                continue          # half under moss: not a fair detection target
            if 40 <= x <= PW - 40 and 40 <= y <= PH - 40:
                rows.append([key.split("/")[-1], t, f"{x:.2f}", f"{y:.2f}"])
wcsv(T / "s4_targets_2025.csv", ["photo", "target", "x", "y"], rows)
for ph in sorted({r[0] for r in rows}):
    wcsv(T / f"s4_targets_{ph.split('.')[0]}.csv", ["photo", "target", "x", "y"], [r for r in rows if r[0] == ph])

# ------------------------------------------------------------------ s5: Sian's clicks on A2 with T4 on the moss edge
PA19, PA25 = "photos/visit_2019-06/P6120116.JPG", "photos/visit_2025-06/P6180038.JPG"
a19 = np.array(TRUTH["photos"][PA19]["targets"])
a25 = np.array(TRUTH["photos"][PA25]["targets"])
k19 = np.round(a19 + rng.uniform(-0.4, 0.4, a19.shape), 1)
k25 = np.round(a25 + rng.uniform(-0.4, 0.4, a25.shape), 1)
k25[3] = np.round(a25[3] + np.array([5.0, -19.0]), 1)            # clicked the visible top edge of T4
wcsv(S / "alignment" / "B127-A2_points.csv", ["target", "x_2019", "y_2019", "x_2025", "y_2025"],
     [[t, *a, *b] for t, a, b in zip(TID, k19, k25)])
Hb = dlt(k25, k19)
rb = np.linalg.norm(apply_h(Hb, k25) - k19, axis=1)
keep = [0, 1, 2, 4]
Hg = dlt(k25[keep], k19[keep])
rg = np.linalg.norm(apply_h(Hg, k25[keep]) - k19[keep], axis=1)
TRUTH["s5"] = {"rms_all": float(np.sqrt(np.mean(rb ** 2))), "rms_without_T4": float(np.sqrt(np.mean(rg ** 2))),
               "outlier": "T4"}
assert TRUTH["s5"]["rms_all"] > 2.0 and TRUTH["s5"]["rms_without_T4"] < 1.0, TRUTH["s5"]
wcsv(T / "s5_outlier_A2.csv", ["target", "outlier"], [[t, "yes" if t == "T4" else "no"] for t in TID])
# check-only: clean clicks for A2 (must be accepted)
c_ok = k25.copy()
c_ok[3] = np.round(a25[3] + rng.uniform(-0.4, 0.4, 2), 1)
wcsv(C / "B127-A2_points_clean.csv", ["target", "x_2019", "y_2019", "x_2025", "y_2025"],
     [[t, *a, *b] for t, a, b in zip(TID, k19, c_ok)])

# ------------------------------------------------------------------ s6: change regions drawn on the 2019 photo of P1N
H19 = np.array(TRUTH["photos"][P19]["H_wall_to_photo"])
sp = np.array(SPALL25["B127-P1N"])
drawn = np.round(apply_h(H19, sp[::2]) + np.random.default_rng(6).uniform(-2, 2, (12, 2)), 1)
crack_box = np.round(apply_h(H19, [(1500, 400), (1900, 420), (1880, 700), (1490, 690)]), 1)
regions = {"photo": "visit_2019-06/P6120113.JPG", "element": "B127-P1N", "regions": [
    {"id": "R1", "kind": "spalling", "points_px": drawn.tolist(), "rating": 3, "note": "new spall, exposed aggregate"},
    {"id": "R2", "kind": "cracking", "points_px": crack_box.tolist(), "rating": 2, "note": "crack extended ~200 mm"}]}
w(S / "regions" / "B127-P1N_regions.json", json.dumps(regions, indent=1) + "\n")
tg = np.array(EL["B127-P1N"][5], float)
Hpw = dlt(c19, tg)           # photo -> wall (mm) from the true centres
areas = [[r["id"], f"{poly_area(apply_h(Hpw, r['points_px'])) / 100.0:.1f}"] for r in regions["regions"]]
naive = [[r["id"], f"{poly_area(r['points_px']):.0f}"] for r in regions["regions"]]
wcsv(T / "s6_areas_P1N.csv", ["region", "area_cm2"], areas)
TRUTH["s6_naive_px_area"] = naive
w(S / "regions" / "condition_scale.txt", """Condition rating scale used by the structures team (element level)
1  As new / no significant defects
2  Early signs of deterioration, minor defects, no action needed
3  Moderate deterioration, defects to monitor, minor repair possible
4  Significant deterioration, repair needed within 2 years
5  Severe, urgent action or load restriction
Region areas are reported in cm2 on the face of the element (not in photo pixels).
""")

# ------------------------------------------------------------------ s7: two field journals
base_t = dt.datetime(2025, 6, 18, 11, 0)


def jl(author, rows):
    return "".join(json.dumps(dict(r, author=author), ensure_ascii=False) + "\n" for r in rows)


g_rows = [
    {"ts": "2025-06-18T11:02:10+01:00", "entry": "g-001", "element": "B127-P1N", "region": "R1", "field": "note", "value": "new spall, exposed aggregate, no rebar visible", "base": None},
    {"ts": "2025-06-18T11:04:40+01:00", "entry": "g-002", "element": "B127-P1N", "region": "R1", "field": "rating", "value": 3, "base": None},
    {"ts": "2025-06-18T11:20:05+01:00", "entry": "g-003", "element": "B127-A1", "region": None, "field": "note", "value": "efflorescence spreading along construction joint", "base": None},
    {"ts": "2025-06-18T13:41:00+01:00", "entry": "g-004", "element": "B127-SOF1", "region": None, "field": "rating", "value": 3, "base": "s-002"},
    {"ts": "2025-06-18T14:05:30+01:00", "entry": "g-005", "element": "B127-BRG1", "region": None, "field": "note", "value": "debris cleared from shelf", "base": None},
]
s_rows = [
    {"ts": "2025-06-18T11:15:00+01:00", "entry": "s-001", "element": "B127-P1N", "region": "R2", "field": "note", "value": "crack extended ~200 mm, width 0.3 mm (gauge)", "base": None},
    {"ts": "2025-06-18T12:30:12+01:00", "entry": "s-002", "element": "B127-SOF1", "region": None, "field": "rating", "value": 2, "base": None},
    {"ts": "2025-06-18T13:50:44+01:00", "entry": "s-003", "element": "B127-SOF1", "region": None, "field": "rating", "value": 4, "base": "s-002"},
    {"ts": "2025-06-18T14:02:00+01:00", "entry": "s-004", "element": "B127-P1N", "region": "R1", "field": "rating", "value": 3, "base": "g-002"},
    {"ts": "2025-06-18T14:10:00+01:00", "entry": "s-005", "element": "B127-A2", "region": None, "field": "note", "value": "T4 target covered by moss - clean before next visit", "base": None},
]
w(S / "journals" / "toughbook-gareth.jsonl", jl("gpryce", g_rows))
w(S / "journals" / "toughbook-sian.jsonl", jl("smorgan", s_rows))
w(S / "journals" / "README.txt", """Field journals written offline on the two Toughbooks during the 18 June 2025 visit.
One JSON object per line. "base" is the entry the author was looking at when changing a value (null = first value).
Clocks on both Toughbooks were synced to the van's GPS that morning.
""")
merged = [["B127-A1", "", "note", "efflorescence spreading along construction joint", "gpryce", "no"],
          ["B127-A2", "", "note", "T4 target covered by moss - clean before next visit", "smorgan", "no"],
          ["B127-BRG1", "", "note", "debris cleared from shelf", "gpryce", "no"],
          ["B127-P1N", "R1", "note", "new spall, exposed aggregate, no rebar visible", "gpryce", "no"],
          ["B127-P1N", "R1", "rating", "3", "gpryce;smorgan", "no"],
          ["B127-P1N", "R2", "note", "crack extended ~200 mm, width 0.3 mm (gauge)", "smorgan", "no"],
          ["B127-SOF1", "", "rating", "", "gpryce;smorgan", "yes"]]
wcsv(T / "s7_merged.csv", ["element", "region", "field", "value", "authors", "conflict"], merged)
wcsv(T / "s7_conflicts.csv", ["element", "region", "field", "values"], [["B127-SOF1", "", "rating", "3 (gpryce) | 4 (smorgan)"]])

# ------------------------------------------------------------------ s8: lighting (soffit): EXIF EV difference + luminance ratio
PS19 = "photos/visit_2019-06/P6120117.JPG"
PS25 = "photos/visit_2025-06/P6180039.JPG"


def ev(path):
    ex = Image.open(S / path).getexif().get_ifd(0x8769)
    t, N, iso = float(ex[0x829A]), float(ex[0x829D]), int(ex[0x8827])
    return math.log2(N * N / t) - math.log2(iso / 100.0)


ev19, ev25 = ev(PS19), ev(PS25)
Hs19 = np.array(TRUTH["photos"][PS19]["H_wall_to_photo"])
Hs25 = np.array(TRUTH["photos"][PS25]["H_wall_to_photo"])
reg_wall = [(600, 500), (1300, 500), (1300, 1000), (600, 1000)]       # an unchanged patch of soffit
reg19 = np.round(apply_h(Hs19, reg_wall), 1)
w(S / "regions" / "B127-SOF1_regions.json", json.dumps({"photo": "visit_2019-06/P6120117.JPG", "element": "B127-SOF1",
  "regions": [{"id": "R1", "kind": "staining", "points_px": reg19.tolist(), "rating": 2,
               "note": "looks darker in 2025 - real or light?"}]}, indent=1) + "\n")
wcsv(S / "alignment" / "B127-SOF1_points.csv", ["target", "x_2019", "y_2019", "x_2025", "y_2025"],
     [[t, *np.round(a, 1), *np.round(b, 1)] for t, a, b in zip(TID, TRUTH["photos"][PS19]["targets"],
                                                               TRUTH["photos"][PS25]["targets"])])


def mean_lum_in(path, poly):
    im = np.asarray(Image.open(S / path).convert("L"), float)
    m = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    m = np.asarray(m) > 0
    return float(im[m].mean())


lum19 = mean_lum_in(PS19, reg19)
lum25 = mean_lum_in(PS25, apply_h(Hs25, reg_wall))
wcsv(T / "s8_exposure_SOF1.csv", ["quantity", "value"], [["ev_2019", f"{ev19:.3f}"], ["ev_2025", f"{ev25:.3f}"],
                                                         ["ev_difference", f"{ev25 - ev19:.3f}"],
                                                         ["luminance_ratio", f"{lum25 / lum19:.3f}"]])

# ------------------------------------------------------------------ s9: follow-up photo of P1N (Sept 2025, after cleaning)
PF = "photos/visit_2025-09_followup/P9020007.JPG"
shoot("photos/visit_2025-09_followup", "P9020007.JPG", "B127-P1N", WALLS25["B127-P1N"], H_for("B127-P1N", (3000, 12, -6, 2), (80, -50)),
      dt.datetime(2025, 9, 2, 15, 31, 40), CAM25, ((1, 320), 4.0, 200), 3000)
Hf = np.array(TRUTH["photos"][PF]["H_wall_to_photo"])
rows = []
for r in regions["regions"]:
    wall_pts = apply_h(Hpw, r["points_px"])
    for i, (x, y) in enumerate(apply_h(Hf, wall_pts)):
        rows.append([r["id"], i, f"{x:.2f}", f"{y:.2f}"])
wcsv(T / "s9_regions_in_followup.csv", ["region", "vertex", "x", "y"], rows)

# ------------------------------------------------------------------ s10: report template field list
wcsv(S / "report" / "report_fields.csv", ["field", "meaning", "example"], [
    ["StructureRef", "BMS structure reference", "B127"], ["ElementRef", "BMS element reference", "B127-P1N"],
    ["VisitOld", "date of the earlier visit", "2019-06-12"], ["VisitNew", "date of the later visit", "2025-06-18"],
    ["AlignedPair", "file name of the side-by-side aligned image", "B127-P1N_pair.png"],
    ["Overlay", "file name of the difference overlay", "B127-P1N_overlay.png"],
    ["RegionId", "region id", "R1"], ["RegionKind", "spalling / cracking / staining / other", "spalling"],
    ["AreaCm2", "region area on the element face, cm2, 1 decimal", "512.3"], ["Rating", "condition rating 1-5", "3"],
    ["Note", "inspector note", "new spall"], ["Authors", "who wrote the note (initials or user ids)", "gpryce"],
    ["Uncertain", "yes if marked uncertain until checked", "no"]])
w(S / "report" / "README.txt", "The Word template pulls one row per region from <element>_regions.csv using the field names in\n"
  "report_fields.csv, and the two images by file name. Images PNG, max 2000 px wide.\n")

# ------------------------------------------------------------------ check-only: an extra angled photo for detection
Hx = H_for("B127-P1S", (3000, -35, 10, 4), (-50, 60))
img = render_photo(WALLS25["B127-P1S"], Hx, seed=4000)
save_jpeg(img, C / "extra_P1S_angled.JPG", *CAM25, dt.datetime(2025, 6, 18, 12, 0), (1, 250), 4.0, 200)
wcsv(T / "s4_targets_extra.csv", ["photo", "target", "x", "y"],
     [["extra_P1S_angled.JPG", t, f"{x:.2f}", f"{y:.2f}"] for t, (x, y) in zip(TID, apply_h(Hx, EL["B127-P1S"][5]))])

# s10: the report rows for P1N (areas from s6; ratings/notes after the journal merge)
wcsv(T / "s10_regions_P1N.csv", ["RegionId", "RegionKind", "AreaCm2", "Rating"],
     [["R1", "spalling", areas[0][1], "3"], ["R2", "cracking", areas[1][1], "2"]])
w(T / "truth.json", json.dumps(TRUTH, indent=1) + "\n")
print("ok", TRUTH["s2"]["rms_px"], TRUTH["s5"], areas, ev25 - ev19, lum25 / lum19)
