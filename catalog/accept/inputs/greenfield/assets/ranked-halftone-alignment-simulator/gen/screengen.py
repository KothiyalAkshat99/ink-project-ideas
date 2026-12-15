#!/usr/bin/env python3
"""Sunita's prepress/ folder for screenlab (ranked-halftone-alignment-simulator) + truth. Stdlib only, deterministic.

  python3 -I gen/screengen.py --seed 8812 --out samples --truth truth --check-inputs check_inputs          # committed
  python3 -I gen/screengen.py --seed 8812 --out samples --truth truth --check-inputs check_inputs --big    # + s9 scan

Writes the job ticket, the plate supplier's dot-gain CSV and plate spec, the prepress mark layout, and simulated
flatbed scans (RGB TIFF, Adobe Deflate, 1200 dpi) of the register-mark area of press sheets with planted per-colour
offsets and rotations, scanner placement (rotation, shift), paper noise, a smudge and a cut-off target. Truth is the
planted geometry plus closed-form screen values (moire periods, grey levels, smallest printable tint).
"""
import argparse
import json
import math
import random
import struct
import zlib
from pathlib import Path

PAPER = (244, 242, 236)
INKS = {"K": (28, 27, 30), "C": (18, 152, 214), "M": (214, 34, 128), "Y": (248, 222, 20)}
ORDER = ["K", "C", "M", "Y"]
DPI = 1200
REGION = (60.0, 45.0)                       # mm, the scanned area of the sheet's mark strip
TARGETS = {"T1": (6.0, 6.0), "T2": (34.0, 6.0), "T3": (6.0, 37.0), "T4": (34.0, 37.0)}
STEP = 6.0                                  # mm between the colour crosses of one target
ARM, LINE = 1.6, 0.15                       # cross half-arm length and line width, mm
CENTRE = (30.0, 22.5)                       # sheet point separations rotate about


def nominal():
    return {(t, c): (x + STEP * i, y) for t, (x, y) in TARGETS.items() for i, c in enumerate(ORDER)}


def rot(p, ang, about):
    a = math.radians(ang)
    x, y = p[0] - about[0], p[1] - about[1]
    return about[0] + x * math.cos(a) - y * math.sin(a), about[1] + x * math.sin(a) + y * math.cos(a)


# ------------------------------------------------------------------------------------------------ TIFF writer
def write_tiff(path, w, h, rows, dpi=DPI, unit="inch", compress=True, software="Epson Scan 2 6.4.94.0"):
    """rows: list of bytes (w*3 each). Baseline RGB 8-bit, strips of 32 rows, Deflate (8) or none (1)."""
    rps = 32
    strips = []
    for i in range(0, h, rps):
        raw = b"".join(rows[i:i + rps])
        strips.append(zlib.compress(raw, 6) if compress else raw)
    tags = []

    def tag(code, typ, count, value):
        tags.append((code, typ, count, value))
    out = bytearray(b"II*\x00" + struct.pack("<I", 0))
    extra = bytearray()
    base = 8
    data_off = base
    blobs = []
    for s in strips:
        blobs.append((data_off, s))
        data_off += len(s) + (len(s) & 1)
    soft = software.encode() + b"\x00"
    dt = b"2026:12:02 21:14:09\x00"
    ext_off = data_off
    bps_off = ext_off
    ext = struct.pack("<3H", 8, 8, 8)
    ext += b"\x00" * (len(ext) & 1)
    xres_off = ext_off + len(ext)
    if unit == "cm":
        num, den = int(round(dpi / 2.54 * 100)), 100
    else:
        num, den = dpi, 1
    ext += struct.pack("<2I", num, den)
    yres_off = ext_off + len(ext)
    ext += struct.pack("<2I", num, den)
    soft_off = ext_off + len(ext)
    ext += soft + b"\x00" * (len(soft) & 1)
    dt_off = ext_off + len(ext)
    ext += dt
    so_off = ext_off + len(ext)
    ext += struct.pack(f"<{len(strips)}I", *[o for o, _ in blobs])
    sc_off = ext_off + len(ext)
    ext += struct.pack(f"<{len(strips)}I", *[len(s) for _, s in blobs])
    ifd_off = ext_off + len(ext)
    tag(256, 4, 1, w)
    tag(257, 4, 1, h)
    tag(258, 3, 3, bps_off)
    tag(259, 3, 1, 8 if compress else 1)
    tag(262, 3, 1, 2)
    tag(273, 4, len(strips), so_off)
    tag(277, 3, 1, 3)
    tag(278, 4, 1, rps)
    tag(279, 4, len(strips), sc_off)
    if unit:
        tag(282, 5, 1, xres_off)
        tag(283, 5, 1, yres_off)
    tag(284, 3, 1, 1)
    if unit:
        tag(296, 3, 1, 3 if unit == "cm" else 2)
    tag(305, 2, len(soft), soft_off)
    tag(306, 2, len(dt), dt_off)
    ifd = struct.pack("<H", len(tags))
    for code, typ, count, value in sorted(tags):
        if typ == 3 and count == 1:
            ifd += struct.pack("<HHIHH", code, typ, count, value, 0)
        else:
            ifd += struct.pack("<HHII", code, typ, count, value)
    ifd += struct.pack("<I", 0)
    with open(path, "wb") as fh:
        fh.write(b"II*\x00" + struct.pack("<I", ifd_off))
        for o, s in blobs:
            fh.write(s + b"\x00" * (len(s) & 1))
        fh.write(ext)
        fh.write(ifd)


# ------------------------------------------------------------------------------------------------ scan simulation
def render_scan(rng, sep, scan_rot=0.0, scan_shift=(0.0, 0.0), dpi=DPI, smudge=None, cut=None, region=REGION,
                tiles=(1, 1)):
    """sep: colour -> (dx, dy, rot_deg) relative to K. Sheet mm -> scan px: rotate by scan_rot about the region
    centre, shift, scale by dpi. Returns (w, h, rows, truth positions in scan px)."""
    W, H = int(round(region[0] * tiles[0] / 25.4 * dpi)), int(round(region[1] * tiles[1] / 25.4 * dpi))
    if cut:
        W -= cut
    px = dpi / 25.4
    noise = [bytes(max(0, min(255, PAPER[k % 3] + rng.choice((-1, 0, 0, 0, 1)))) for k in range(W * 3)) for _ in range(3)]
    rows = [bytearray(noise[r % 3]) for r in range(H)]
    centre = (region[0] * tiles[0] / 2, region[1] * tiles[1] / 2)
    truth = {}

    def to_scan(p):
        q = rot(p, scan_rot, centre)
        return (q[0] + scan_shift[0]) * px, (q[1] + scan_shift[1]) * px

    for tx in range(tiles[0]):
        for ty in range(tiles[1]):
            for (t, c), (x, y) in nominal().items():
                x, y = x + tx * region[0], y + ty * region[1]
                dx, dy, rr = sep.get(c, (0.0, 0.0, 0.0))
                p = rot((x, y), rr, (CENTRE[0] + tx * region[0], CENTRE[1] + ty * region[1]))
                p = (p[0] + dx, p[1] + dy)
                cx, cy = to_scan(p)
                ang = scan_rot + rr
                name = t if tiles == (1, 1) else f"{t}_{tx}{ty}"
                truth[(name, c)] = (cx, cy)
                draw_cross(rows, W, H, cx, cy, ang, px, INKS[c])
    if smudge:
        (t, c), rad = smudge
        cx, cy = truth[(t, c)]
        cx += 0.9 * px
        cy -= 0.5 * px
        r = rad * px
        for yy in range(max(0, int(cy - r - 2)), min(H, int(cy + r + 3))):
            for xx in range(max(0, int(cx - r - 2)), min(W, int(cx + r + 3))):
                d = math.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
                cov = max(0.0, min(1.0, r - d + 0.5)) * 0.85
                if cov > 0:
                    blend(rows[yy], xx, INKS[c], cov)
    return W, H, [bytes(r) for r in rows], truth


def blend(row, x, ink, cov):
    i = x * 3
    for k in range(3):
        row[i + k] = int(round(row[i + k] * (1 - cov) + ink[k] * cov))


def draw_cross(rows, W, H, cx, cy, ang, px, ink):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    half = (ARM + LINE) * px + 2
    for yy in range(max(0, int(cy - half)), min(H, int(cy + half) + 1)):
        row = rows[yy]
        for xx in range(max(0, int(cx - half)), min(W, int(cx + half) + 1)):
            u0, v0 = xx + 0.5 - cx, yy + 0.5 - cy
            lu0, lv0 = (u0 * ca + v0 * sa) / px, (-u0 * sa + v0 * ca) / px
            m = LINE / 2 + 1.0 / px
            if not ((abs(lv0) <= m and abs(lu0) <= ARM + m) or (abs(lu0) <= m and abs(lv0) <= ARM + m)):
                continue
            n = 0
            for sy in (0.125, 0.375, 0.625, 0.875):
                for sx in (0.125, 0.375, 0.625, 0.875):
                    u, v = xx + sx - cx, yy + sy - cy
                    lu, lv = (u * ca + v * sa) / px, (-u * sa + v * ca) / px
                    if (abs(lu) <= ARM and abs(lv) <= LINE / 2) or (abs(lv) <= ARM and abs(lu) <= LINE / 2):
                        n += 1
            if n:
                blend(row, xx, ink, n / 16)


def sep_truth(sep, scan_rot, tol=0.05):
    rows = []
    for c in ORDER[1:]:
        dx, dy, rr = sep.get(c, (0.0, 0.0, 0.0))
        rows.append([c, round(dx, 4), round(dy, 4), round(rr, 4), "off" if math.hypot(dx, dy) > tol or abs(rr) > 0.02 else "ok"])
    return rows


def write_csv(p, header, rows):
    import csv
    with open(p, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# ------------------------------------------------------------------------------------------------ closed forms
def moire_mm(l1, a1, l2, a2):
    d = (a2 - a1) % 90.0
    if d > 45:
        d -= 90
    f = math.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * math.cos(math.radians(d)))
    return math.inf if f == 0 else 25.4 / f


def grey_levels(dpi, lpi):
    return int((dpi / lpi) ** 2) + 1


def min_dim_um(lpi, tint, shape, ratio=0.7):
    s = 25.4 / lpi * 1000
    a = tint / 100
    if shape == "round":
        return 2 * s * math.sqrt(a / math.pi)
    return 2 * ratio * s * math.sqrt(a / (ratio * math.pi))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=8812)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--big", action="store_true")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    P, TR, CI = Path(a.out) / "prepress", Path(a.truth), Path(a.check_inputs)
    for d in (P / "scans", TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    T = {}

    # job ticket, supplier files, mark layout
    (P / "job_8812_ticket.txt").write_text(
        "Job 8812  Masala Crunch 150 g  carton sleeve, 4 colour process + 2 spot (spots not screened)\n"
        "Press: 8-colour CI flexo, 400 m/min. Plates: 1.14 mm digital flexo, imaged at 2400 dpi.\n"
        "Screens (from Automation Engine ticket): C 150 lpi 15 deg, M 150 lpi 75 deg, Y 150 lpi 0 deg (7.5 deg on\n"
        "the first proof, see complaint), K 150 lpi 45 deg; round dots.\n"
        "Alternative asked by the plate supplier: 120 lpi elliptical (axis ratio 0.7) or 133 lpi round.\n"
        "Register tolerance on press: 0.05 mm per colour against black; 0.02 deg rotation.\n")
    gain = [(2, 9.0), (5, 13.5), (10, 17.0), (20, 20.5), (30, 22.0), (40, 22.5), (50, 21.5), (60, 19.0), (70, 15.5),
            (80, 11.0), (90, 6.0), (95, 3.0), (100, 0.0)]
    with open(P / "dotgain-flexo.csv", "w") as fh:
        fh.write("# Plate supplier fingerprint, anilox 4.0 bcm, 150 lpi round, measured 2026-10-14\n")
        fh.write("# values in percent; dot gain = measured tone value - nominal tint\n")
        fh.write("Tint %;Dot gain %\n")
        for t, g in sorted(gain, reverse=True):
            fh.write(f"{t};{str(g).replace('.', ',')}\n")
    (P / "plate_spec.txt").write_text(
        "Plate supplier spec sheet (extract): smallest dot held on press: 25 micrometre diameter (for an elliptical\n"
        "dot, its smaller axis). Elliptical dots are specified with axis ratio 0.7. Tints are set in 0.5 % steps.\n")
    nom = nominal()
    (P / "marks_layout.json").write_text(json.dumps({
        "units": "mm", "origin": "top-left of the scanned mark strip, x right, y down",
        "reference": "K", "cross": {"half_arm": ARM, "line": LINE},
        "rotation_centre": list(CENTRE),
        "marks": [{"target": t, "colour": c, "x": x, "y": y} for (t, c), (x, y) in sorted(nom.items())]}, indent=1) + "\n")

    def gain_at(t):
        g = sorted(gain)
        pts = [(0, 0.0)] + g
        for (t0, g0), (t1, g1) in zip(pts, pts[1:]):
            if t0 <= t <= t1:
                return g0 + (g1 - g0) * (t - t0) / (t1 - t0)
    write_csv(TR / "dotgain.csv", ["tint", "after"], [[t, round(t + gain_at(t), 2)] for t in (5, 10, 25, 35, 50, 75, 90)])

    # moire, grey levels, smallest tint
    pairs = [("C15-M75", 150, 15, 150, 75), ("C15-Y0", 150, 15, 150, 0), ("C15-Y7.5", 150, 15, 150, 7.5),
             ("K45-133K45", 150, 45, 133, 45), ("M75-K45", 150, 75, 150, 45)]
    write_csv(TR / "moire.csv", ["pair", "period_mm"], [[p, round(moire_mm(*v), 4)] for p, *v in pairs])
    hidden = [("A", 120, 22.5, 133, 52.5), ("B", 175, 15, 150, 15), ("C", 150, 82.5, 150, 7.5)]
    write_csv(TR / "moire_hidden.csv", ["pair", "period_mm"], [[p, round(moire_mm(*v), 4)] for p, *v in hidden])

    def smallest(lpi, shape):
        for t2 in range(1, 201):
            if min_dim_um(lpi, t2 / 2, shape) >= 25.0:
                return t2 / 2
    write_csv(TR / "settings_compare.csv", ["setting", "grey_levels", "min_dot_um_at_1pct", "smallest_tint_held"],
              [[nm, grey_levels(2400, l), round(min_dim_um(l, 1, sh), 1), smallest(l, sh)]
               for nm, l, sh in (("120-elliptical", 120, "elliptical"), ("133-round", 133, "round"), ("150-round", 150, "round"))])

    # scans
    S = P / "scans"
    scans = {
        "sheet_0412_straight": dict(sep={"C": (0.004, -0.006, 0.0), "M": (0.118, -0.052, 0.0), "Y": (-0.008, 0.003, 0.0)},
                                    scan_rot=0.0, scan_shift=(0.0, 0.0)),
        "sheet_0418_skewed": dict(sep={"C": (0.006, 0.002, 0.0), "M": (-0.004, 0.007, 0.0), "Y": (0.021, -0.015, 0.035)},
                                  scan_rot=1.3, scan_shift=(0.42, -0.31)),
        "sheet_0420_cm": dict(sep={"C": (-0.071, 0.012, 0.0), "M": (0.003, -0.002, 0.0), "Y": (0.002, 0.004, 0.0)},
                              scan_rot=-0.6, scan_shift=(-0.2, 0.15), unit="cm"),
        "sheet_0421_notag": dict(sep={"C": (0.0, 0.0, 0.0), "M": (0.0, 0.0, 0.0), "Y": (0.0, 0.0, 0.0)},
                                 scan_rot=0.4, scan_shift=(0.1, 0.1), unit=None),
        "sheet_0425_damaged": dict(sep={"C": (0.002, -0.003, 0.0), "M": (0.061, 0.044, 0.0), "Y": (-0.004, 0.002, 0.0)},
                                   scan_rot=0.8, scan_shift=(0.05, -0.12), smudge=(("T2", "M"), 0.9), cut=330),
    }
    reg_rows, unc_rows = [], []
    for name, kw in scans.items():
        unit = kw.pop("unit", "inch")
        W, H, rows, tr = render_scan(random.Random(name), **kw)
        write_tiff(S / f"{name}.tif", W, H, rows, unit=unit)
        for c, dx, dy, rr, st in sep_truth(kw["sep"], kw["scan_rot"]):
            reg_rows.append([name, c, dx, dy, rr, st])
        T[name] = {"scan_rotation_deg": kw["scan_rot"], "dpi_unit": unit, "w": W, "h": H}
        if "cut" in kw:
            px = DPI / 25.4
            for (t, c), (x, y) in tr.items():
                if x + (ARM + LINE) * px >= W:
                    unc_rows.append([name, t, c, "cut"])
        if kw.get("smudge"):
            (t, c), _ = kw["smudge"]
            unc_rows.append([name, t, c, "smudge"])
    for name in scans:
        if name.endswith("notag"):
            continue                                  # refused: no resolution tags
        write_csv(TR / f"registration_{name}.csv", ["colour", "dx_mm", "dy_mm", "rot_deg", "status"],
                  [r[1:] for r in reg_rows if r[0] == name])
    write_csv(TR / "uncertain.csv", ["target", "colour", "why"], sorted(r[1:] for r in unc_rows))

    # hidden: another straight scan with C off
    hw = dict(sep={"C": (-0.083, 0.061, 0.0), "M": (0.004, 0.001, 0.0), "Y": (0.0, -0.006, 0.0)}, scan_rot=0.0,
              scan_shift=(0.0, 0.0))
    W, H, rows, _ = render_scan(random.Random("hidden"), **hw)
    write_tiff(CI / "sheet_0430_straight.tif", W, H, rows)
    write_csv(TR / "registration_sheet_0430_straight.csv", ["colour", "dx_mm", "dy_mm", "rot_deg", "status"],
              sep_truth(hw["sep"], 0.0))

    (P / "proof_request.txt").write_text(
        "Night shift asks (Prakash, 2026-12-06): one proof per sheet we check, as a TIFF we can print on the\n"
        "office proofer and a CSV with the numbers: per colour dx, dy (mm, against black), rotation, ok/off against\n"
        "the ticket tolerance, uncertain marks named. Same settings file in, same proof out, every time.\n"
        "We stopped saving scans as JPEG in October; the new flatbed profile writes TIFF only.\n")
    (P / "README_sunita.txt").write_text(
        "Conventions for screenlab (Sunita, prepress)\n\n"
        "Screens: ruling in lpi, angle in degrees counter-clockwise from the x axis. A screen repeats every 90 deg.\n"
        "Moire between two screens: the beat of their frequency vectors. Reduce the angle difference into\n"
        "-45..45 deg; |f1 - f2| = sqrt(L1^2 + L2^2 - 2 L1 L2 cos(d)); period = 25.4 / |f1 - f2| mm.\n"
        "Grey levels of a screen = floor((device dpi / lpi)^2) + 1.\n"
        "Dot size: round dot of area a in a cell of side s: diameter 2 s sqrt(a / pi). Elliptical, axis ratio r:\n"
        "smaller axis 2 r s sqrt(a / (r pi)). Smallest tint held: the lowest tint in 0.5 % steps whose dot (smaller\n"
        "axis) is at least the plate's minimum dot.\n"
        "Dot gain: the supplier's CSV gives gain at listed tints; interpolate linearly, 0 at 0 % and 100 %.\n"
        "Scans: Epson flatbed, RGB TIFF; the dpi comes from the TIFF resolution tags (inch or centimetre unit). No\n"
        "tag, no measurement.\n"
        "Registration: marks_layout.json gives every cross's nominal place (mm on the sheet). Black is the\n"
        "reference: fit the scan's rotation, shift and scale from the four black crosses, then each colour's dx, dy\n"
"(mm, x right, y down, the colour's shift at the layout's rotation centre) and rotation (deg) against black.\n"
        "Off = more than 0.05 mm or 0.02 deg (ticket). A cross that is smudged or not wholly on the scan is uncertain: name it and leave it out.\n")
    (P / "settings_job_8812.toml").write_text(
        "# screenlab settings for job 8812 (Sunita)\n[job]\nid = \"8812\"\nticket = \"job_8812_ticket.txt\"\n\n"
        "[tolerance]\noffset_mm = 0.05\nrotation_deg = 0.02\n\n[scan]\nfile = \"scans/sheet_0412_straight.tif\"\n"
        "layout = \"marks_layout.json\"\n\n[proof]\nout = \"proofs/sheet_0412\"\n")

    if a.big:
        sep = {"C": (0.012, -0.009, 0.0), "M": (-0.044, 0.071, 0.0), "Y": (0.005, 0.0, 0.0)}
        W, H, rows, _ = render_scan(random.Random("big"), sep=sep, scan_rot=0.25, scan_shift=(0.3, 0.2), tiles=(3, 4))
        (P / "scans" / "big").mkdir(exist_ok=True)
        write_tiff(P / "scans/big/sheet_0501_fullwidth.tif", W, H, rows, compress=False)
        marks = []
        for tx in range(3):
            for ty in range(4):
                for (t, c), (x, y) in sorted(nominal().items()):
                    marks.append({"target": f"{t}_{tx}{ty}", "colour": c, "x": round(x + tx * REGION[0], 3),
                                  "y": round(y + ty * REGION[1], 3)})
        (P / "scans/big/marks_layout_fullwidth.json").write_text(json.dumps({
            "units": "mm", "origin": "top-left of the scanned area", "reference": "K",
            "cross": {"half_arm": ARM, "line": LINE}, "rotation_centre": [90.0, 90.0], "marks": marks}, indent=1) + "\n")
    T["big"] = {"sep": {"C": [0.012, -0.009, 0.0], "M": [-0.044, 0.071, 0.0], "Y": [0.005, 0.0, 0.0]}, "scan_rot": 0.25,
                "tiles": [3, 4]}
    write_csv(TR / "registration_sheet_0501_fullwidth.csv", ["colour", "dx_mm", "dy_mm", "rot_deg", "status"],
              sep_truth({k: tuple(v) for k, v in T["big"]["sep"].items()}, 0.25))
    T["s1"] = {"spacing_mm": round(25.4 / 150, 5), "spacing_px": round(2400 / 150, 3)}
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
