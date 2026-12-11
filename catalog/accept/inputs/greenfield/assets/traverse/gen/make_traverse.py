"""Declan's instrument files, level books, control lists and design files for traverse + QA truth.

Usage: <python> -I gen/make_traverse.py --out samples --truth truth [--seed 1903]
numpy + stdlib. Deterministic. All sites, control names and coordinates are fictional (near Ennis, Co. Clare).
Truth is computed from the WRITTEN observations (what the tool reads) with the rules stated in the notes files.
"""
import argparse
import csv
import json
import math
import os

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--truth", required=True)
ap.add_argument("--seed", type=int, default=1903)
ap.add_argument("--estate-out", default=None, help="s2 T7: write the 20 estate traverses + control.csv here (session time)")
ap.add_argument("--estate-truth", default=None, help="s2 T7: QA-side per-traverse summary CSV (keep out of the project)")
A = ap.parse_args()
OUT, TR = A.out, A.truth
rng = np.random.default_rng(A.seed)
for s in range(1, 10):
    os.makedirs(os.path.join(OUT, f"jobs/s{s}"), exist_ok=True)
os.makedirs(TR, exist_ok=True)
RHO = 180 / math.pi * 3600  # arcsec per rad


def wcsv(path, rows, header=None):
    with open(path, "w", newline="") as f:
        if rows and isinstance(rows[0], dict):
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        else:
            w = csv.writer(f)
            if header:
                w.writerow(header)
            w.writerows(rows)


def bearing(p, q):
    """whole-circle bearing in radians from p to q (E, N)."""
    return math.atan2(q[0] - p[0], q[1] - p[1]) % (2 * math.pi)


# ---------------------------------------------------------------- GSI writers
GSI_NOTES = """GSI notes (from the Leica manual, copied out by Declan)

Each GSI-16 word: 2-digit word index (WI), 4 info characters, sign, 16 data digits. Line starts with '*'.
GSI-8 words: same but 8 data digits, no '*'.
Info character 6 (the last before the sign) is the UNIT:
  0 = metre, last digit 1 mm      1 = feet, last digit 1/1000 ft
  2 = 400 gon, last digit 1/100000 gon (GSI-16) or 1/1000 gon (GSI-8)
  3 = 360 deg decimal, last digit 1/100000 deg (GSI-16)
  4 = 360 deg sexagesimal: data = DDDMMSSs (last digit 1/10 sec)
  6 = metre, last digit 1/10 mm
WI: 11 point id (data is text, right aligned, may have letters/leading zeros)
    21 Hz angle, 22 V angle (zenith), 31 slope distance, 32 horizontal distance, 33 height difference
    51 ppm/prism constant (+PPPP+CCC ; our files: ppm already applied by the instrument -> info char 5 = 1)
    84/85/86 station E/N/H (set-up lines), 87 reflector height, 88 instrument height
Face right: V > 200 gon (or > 180 deg). Reduce: Hz_FL = Hz_FR - 200 gon, V_FL = 400 - V_FR.
Our rule: average the two faces (Hz and V) when both are there; one face alone is used as is.
HD = SD * sin(V) unless WI 32 is on the line, then WI 32 wins.
"""


def gsi_word(wi, value, unit, wide=True, info="..0", text=False):
    if text:
        data = str(value).rjust(16 if wide else 8, "0")
        return f"{wi:02d}{'0001' if wi == 11 else info + str(unit)}+{data}"
    if unit == 2:
        n = round(value / (1e-5 if wide else 1e-3))
    elif unit == 3:
        n = round(value / 1e-5)
    elif unit == 4:
        deg = value
        d = int(deg)
        m = int((deg - d) * 60)
        s = (deg - d - m / 60) * 3600
        tenth = round(s * 10)
        if tenth == 600:
            tenth = 0
            m += 1
        if m == 60:
            m = 0
            d += 1
        n = int(f"{d}{m:02d}{tenth:03d}")
    elif unit == 0:
        n = round(value * 1000)
    elif unit == 6:
        n = round(value * 10000)
    else:
        raise ValueError(unit)
    sign = "+" if n >= 0 else "-"
    return f"{wi:02d}{info}{unit}{sign}{abs(n):0{16 if wide else 8}d}"


def gsi_line(words, wide=True):
    return ("*" if wide else "") + " ".join(words) + " "


def simulate_obs(stn, tgt, orient, units_angle, hi=1.55, hr=1.60, faces=2, sig_a=1.0, ppm=1.5):
    """Return list of (Hz, V, SD) in instrument units (deg or gon) for each face. orient: bearing of Hz zero (rad)."""
    dE, dN = tgt[0] - stn[0], tgt[1] - stn[1]
    dH = (tgt[2] + hr) - (stn[2] + hi)
    hd = math.hypot(dE, dN)
    sd = math.sqrt(hd * hd + dH * dH)
    z = math.atan2(hd, dH)
    hz = (bearing(stn, tgt) - orient) % (2 * math.pi)
    out = []
    full = 400.0 if units_angle == "gon" else 360.0
    conv = full / (2 * math.pi)
    coll = rng.normal(0, 3) / RHO   # collimation error -> cancels in the mean of two faces
    for f in range(faces):
        e_hz = rng.normal(0, sig_a) / RHO
        e_v = rng.normal(0, sig_a) / RHO
        e_d = rng.normal(0, 0.001 + ppm * 1e-6 * sd)
        if f == 0:
            out.append(((hz + coll + e_hz) * conv % full, (z + e_v) * conv, sd + e_d))
        else:
            out.append(((hz - coll + e_hz) * conv + full / 2) % full) if False else \
                out.append((((hz - coll + e_hz) * conv + full / 2) % full, full - (z + e_v) * conv, sd + e_d))
    return out


def reduce_pair(obs, unit_full):
    """mean of faces in face-left terms (the stated rule). returns hz, v (instrument units), sd."""
    half = unit_full / 2
    hzs, vs, sds = [], [], []
    for hz, v, sd in obs:
        if v > half:
            hz = (hz - half) % unit_full
            v = unit_full - v
        hzs.append(hz)
        vs.append(v)
        sds.append(sd)
    base = hzs[0]
    hz = base + sum(((h - base + half) % unit_full - half) for h in hzs) / len(hzs)
    return hz % unit_full, sum(vs) / len(vs), sum(sds) / len(sds)


def quantize(val, unit):
    """round a value the way it is written in the file, then read back (so truth uses what the tool sees)."""
    w = gsi_word(21, val, unit)
    return parse_word(w)


def parse_word(w):
    unit = int(w[5])
    n = int(w[7:])
    sgn = -1 if w[6] == "-" else 1
    if unit == 2:
        return sgn * n * 1e-5
    if unit == 4:
        s = f"{n:08d}" if n < 1e7 else str(n)
        d, m, st = int(s[:-5]), int(s[-5:-3]), int(s[-3:]) / 10
        return sgn * (d + m / 60 + st / 3600)
    if unit == 0:
        return sgn * n / 1000
    if unit == 6:
        return sgn * n / 10000
    if unit == 3:
        return sgn * n * 1e-5
    raise ValueError(w)


# ---------------------------------------------------------------- s1: raw files to coordinates
s1_truth = []
S1 = os.path.join(OUT, "jobs/s1")
open(os.path.join(S1, "gsi-notes.txt"), "w").write(GSI_NOTES)


def write_radiation_job(fname, stn_id, stn, orient_deg, targets, ang_unit, dist_unit, wide=True, faces_for=None,
                        hd_words=()):
    full = 400.0 if ang_unit == 2 else 360.0
    lines = []
    lines.append(gsi_line([gsi_word(11, stn_id, 0, wide, text=True), gsi_word(84, stn[0], dist_unit, wide),
                           gsi_word(85, stn[1], dist_unit, wide), gsi_word(86, stn[2], dist_unit, wide),
                           gsi_word(88, 1.552, dist_unit, wide)], wide))
    rows = []
    for tid, tgt in targets:
        nf = 2 if (faces_for and tid in faces_for) else 1
        obs = simulate_obs(stn, tgt, math.radians(orient_deg), "gon" if ang_unit == 2 else "deg", hi=1.552, hr=1.600, faces=nf)
        qobs = []
        for (hz, v, sd) in obs:
            words = [gsi_word(11, tid, 0, wide, text=True), gsi_word(21, hz, ang_unit, wide), gsi_word(22, v, ang_unit, wide),
                     gsi_word(31, sd, dist_unit, wide, info="..1"), gsi_word(87, 1.600, dist_unit, wide)]
            hdw = None
            if tid in hd_words:
                hdv = sd * math.sin(v / full * 2 * math.pi) + 0.0
                words.insert(4, gsi_word(32, hdv, dist_unit, wide))
                hdw = parse_word(words[4])
            lines.append(gsi_line(words, wide))
            qobs.append((parse_word(words[1]), parse_word(words[2]), parse_word(words[3]), hdw))
        hz, v, sd = reduce_pair([(a, b, c) for a, b, c, _ in qobs], full)
        hdw = qobs[0][3]
        hd = hdw if hdw is not None else sd * math.sin(v / full * 2 * math.pi)
        vd = sd * math.cos(v / full * 2 * math.pi)
        brg = (math.radians(orient_deg) + hz / full * 2 * math.pi) % (2 * math.pi)
        E = stn[0] + hd * math.sin(brg)
        N = stn[1] + hd * math.cos(brg)
        H = stn[2] + 1.552 + vd - 1.600
        rows.append(dict(file=fname, station=stn_id, target=tid, faces=len(qobs), hz=round(hz, 6), v=round(v, 6),
                         sd=round(sd, 5), hd=round(hd, 5), vd=round(vd, 5), E=round(E, 4), N=round(N, 4), H=round(H, 4),
                         hd_from_wi32=hdw is not None))
    with open(os.path.join(S1, fname), "w", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    s1_truth.extend(rows)


stn = (1000.0, 5000.0, 21.345)
farm_pts = [(f"{i:04d}" if i % 5 else f"0A{i:02d}", (1000 + 120 * math.cos(i / 3.1) + rng.normal(0, 30),
                                                     5000 + 120 * math.sin(i / 3.1) + rng.normal(0, 30), 20 + rng.normal(0, 2)))
            for i in range(1, 19)]
write_radiation_job("farm-gsi16.gsi", "1000", stn, 37.5, farm_pts, 2, 0, faces_for={farm_pts[0][0], farm_pts[1][0], farm_pts[2][0]},
                    hd_words={farm_pts[4][0]})
house_pts = [(f"H{i}", (1000 + rng.normal(0, 25), 5000 + rng.normal(0, 25), 21 + rng.normal(0, 0.4))) for i in range(1, 13)]
write_radiation_job("house-gsi16.gsi", "1000", stn, 112.25, house_pts, 2, 6, faces_for={"H1", "H2"})
quarry_pts = [(f"Q{i:03d}", (1000 + rng.normal(0, 60), 5000 + rng.normal(0, 60), 35 + rng.normal(0, 8))) for i in range(1, 15)]
write_radiation_job("quarry-dms.gsi", "1000", stn, 243.0 * 0.9, quarry_pts, 4, 0, faces_for={"Q001", "Q002"})
old_pts = [(f"{i}", (1000 + rng.normal(0, 40), 5000 + rng.normal(0, 40), 21 + rng.normal(0, 1))) for i in range(101, 109)]
write_radiation_job("old-gsi8.gsi", "1000", stn, 0.0, old_pts, 2, 0, wide=False)
wcsv(os.path.join(TR, "s1_reduced_and_coords.csv"), s1_truth)
json.dump({"station_1000": dict(E=1000.0, N=5000.0, H=21.345, HI=1.552), "HR": 1.600,
           "hz_zero_bearings_deg": {"farm-gsi16.gsi": 37.5 * 0.9, "house-gsi16.gsi": 112.25 * 0.9,
                                    "quarry-dms.gsi": 243.0 * 0.9, "old-gsi8.gsi": 0.0},
           "note": "orient values in the generator are in the file's angle unit for gon files (37.5 gon, 112.25 gon) "
                   "-> stated here in degrees; quarry 218.7 deg; leading-zero/letter ids kept as text"},
          open(os.path.join(TR, "s1_setup.json"), "w"), indent=1)
open(os.path.join(S1, "setup.txt"), "w").write(
    "Station 1000 = E 1000.000 N 5000.000 H 21.345 (local site grid), HI 1.552, all reflector heights 1.600\n"
    "Hz zero bearing: farm 37.5 gon, house 112.25 gon, quarry 218 deg 42 min 00 sec, old gsi8 file 0\n")


# ---------------------------------------------------------------- s2: traverses (DMS degrees)
def traverse_files(name, pts, closed=True, extra_ang_err_sec=0.0, start_bs=None, end_fs=None):
    """pts: list of (id, (E,N,H)). closed loop: last leg returns to pts[0]. Writes GSI-16 in DMS with two faces."""
    lines = []
    obs = []
    n = len(pts)
    seq = list(range(n))
    stations = seq if closed else seq[1:-1]
    for k in stations:
        sid, sp = pts[k]
        if closed:
            bs = pts[(k - 1) % n]
            fs = pts[(k + 1) % n]
        else:
            bs = pts[k - 1]
            fs = pts[k + 1]
        orient = rng.uniform(0, 2 * math.pi)
        lines.append(gsi_line([gsi_word(11, sid, 0, text=True), gsi_word(88, 1.50, 0)]))
        rec = dict(station=sid, bs=bs[0], fs=fs[0])
        for role, tp in (("bs", bs), ("fs", fs)):
            o = simulate_obs(sp, tp[1], orient, "deg", hi=1.5, hr=1.5, faces=2, sig_a=1.0)
            q = []
            for hz, v, sd in o:
                if role == "fs" and k == stations[len(stations) // 2] and extra_ang_err_sec:
                    hz = hz + extra_ang_err_sec / 3600 * (1 if v < 180 else 1)
                words = [gsi_word(11, tp[0], 0, text=True), gsi_word(21, hz % 360, 4), gsi_word(22, v, 4),
                         gsi_word(31, sd, 0, info="..1"), gsi_word(87, 1.50, 0)]
                lines.append(gsi_line(words))
                q.append((parse_word(words[1]), parse_word(words[2]), parse_word(words[3])))
            rec[role] = reduce_pair(q, 360.0)
        obs.append(rec)
    with open(os.path.join(OUT, "jobs/s2", name), "w", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    return obs


def bowditch(obs, pts, closed, start_brg, end_brg=None, start=None, end=None, method="bowditch"):
    """obs per station: angle = Hz(FS) - Hz(BS) (clockwise). returns misclosures + adjusted coords."""
    angles = [((o["fs"][0] - o["bs"][0]) % 360.0) for o in obs]
    hds = []
    for o in obs:
        hz, v, sd = o["fs"]
        hds.append(sd * math.sin(math.radians(v)))
    n = len(angles)
    if closed:
        # interior angles measured clockwise from BS to FS around an anticlockwise-numbered loop
        expected = (n - 2) * 180.0
        s = sum(angles)
        mis = s - expected if abs(s - expected) < abs(s - (n + 2) * 180.0) else s - (n + 2) * 180.0
    else:
        b = start_brg
        for a in angles:
            b = (b + a - 180.0) % 360.0
        mis = ((b - end_brg + 180) % 360) - 180
    corr = -mis / n
    adj = [a + corr for a in angles]
    b = start_brg
    brgs = []
    for a in adj:
        b = (b + a - 180.0) % 360.0
        brgs.append(b)
    E, N = start
    nleg = len(adj) if closed else len(adj) - 1     # open: the last angle only closes on the far control bearing
    dE = [h * math.sin(math.radians(bb)) for h, bb in zip(hds[:nleg], brgs[:nleg])]
    dN = [h * math.cos(math.radians(bb)) for h, bb in zip(hds[:nleg], brgs[:nleg])]
    hds = hds[:nleg]
    if closed:
        eE, eN = sum(dE), sum(dN)
    else:
        eE, eN = E + sum(dE[:len(dE)]) - end[0], N + sum(dN) - end[1]
    L = sum(hds)
    coords = []
    cum = 0.0
    sE = sum(abs(x) for x in dE)
    sN = sum(abs(x) for x in dN)
    cE, cN = E, N
    for i in range(len(dE)):
        cum += hds[i]
        if method == "bowditch":
            kE = -eE * hds[i] / L
            kN = -eN * hds[i] / L
        else:
            kE = -eE * abs(dE[i]) / sE
            kN = -eN * abs(dN[i]) / sN
        cE += dE[i] + kE
        cN += dN[i] + kN
        coords.append((round(cE, 4), round(cN, 4)))
    lin = math.hypot(eE, eN)
    return dict(angular_misclosure_sec=round(mis * 3600, 2), correction_per_angle_sec=round(corr * 3600, 3),
                linear_misclosure_m=round(lin, 4), ratio=f"1:{int(L / lin) if lin else 0}", eE=round(eE, 4), eN=round(eN, 4),
                coords=coords, perimeter=round(L, 4))


# closed loop of 9 stations numbered anticlockwise -> measured clockwise BS->FS angles are interior angles
loop = []
for i in range(9):
    ang = 2 * math.pi * i / 9
    r = 150 + rng.normal(0, 25)
    loop.append((f"T{i + 1}", (2000 + r * math.cos(ang), 6000 + r * math.sin(ang), 15 + rng.normal(0, 1))))
# force one leg with dN = 0 (E decreasing) and the next with dE = 0 (bearing quadrant traps)
loop[3] = ("T4", (loop[2][1][0] - 140.0, loop[2][1][1], loop[3][1][2]))
loop[4] = ("T5", (loop[3][1][0], loop[3][1][1] - 120.0, loop[4][1][2]))
obs_loop = traverse_files("loop9.gsi", loop, closed=True)
obs_bad = traverse_files("bad-loop.gsi", loop, closed=True, extra_ang_err_sec=36.0)
start_brg = math.degrees(bearing(loop[0][1], loop[1][1]))
# the loop starts at T1 (fixed) with the bearing T9->T1 known, so the first leg bearing uses obs at T1
brg_in = math.degrees(bearing(loop[8][1], loop[0][1]))
res_loop_b = bowditch(obs_loop, loop, True, brg_in, start=loop[0][1][:2])
res_loop_t = bowditch(obs_loop, loop, True, brg_in, start=loop[0][1][:2], method="transit")
res_bad = bowditch(obs_bad, loop, True, brg_in, start=loop[0][1][:2])
link = [("CP-A", (3000.0, 7000.0, 12.0)), ("CP-B", (3105.512, 7020.337, 12.4))]
for i in range(4):
    p = link[-1][1]
    link.append((f"L{i + 1}", (p[0] + 95 + rng.normal(0, 20), p[1] + rng.normal(0, 40), 12 + rng.normal(0, 1))))
link.append(("CP-C", (link[-1][1][0] + 101.2, link[-1][1][1] + 14.8, 13.0)))
link.append(("CP-D", (link[-1][1][0] + 60.0, link[-1][1][1] - 75.0, 13.0)))
obs_link = traverse_files("link6.gsi", link, closed=False)
res_link = bowditch(obs_link, link, False, math.degrees(bearing(link[0][1], link[1][1])),
                    end_brg=math.degrees(bearing(link[-2][1], link[-1][1])), start=link[1][1][:2], end=link[-2][1][:2])
wcsv(os.path.join(OUT, "jobs/s2/control.csv"), [[p, f"{c[0]:.3f}", f"{c[1]:.3f}", f"{c[2]:.3f}"] for p, c in
                                                 [loop[0], loop[8]] + [link[0], link[1], link[-2], link[-1]]],
     header=["point", "E", "N", "H"])
json.dump({"loop9_bowditch": res_loop_b, "loop9_transit": res_loop_t, "bad_loop": res_bad,
           "bad_loop_tolerance_sec": round(10 * math.sqrt(9), 2), "link6_bowditch": res_link,
           "rules": "angles = mean-of-faces Hz(FS)-Hz(BS); misclosure distributed equally; Bowditch by leg length; "
                    "Transit by |dE|,|dN|; loop starts at T1 with bearing T9->T1 from control; coords listed T2..T1(closing)"},
          open(os.path.join(TR, "s2_traverses.json"), "w"), indent=1)

# ---------------------------------------------------------------- s3: level books
def level_book(points, start_rl, closure_mm):
    """points: list of (id, kind) with kind BS/IS/FS. Returns rows [pt, BS, IS, FS, remark] (None = blank).
    Each BS reading carries closure/n_setups of error, so the book misses its closing bench mark by closure_mm."""
    true = {points[0][0].strip(): start_rl}
    rows = []
    n_setups = sum(1 for _, k in points if k == "BS")
    per = [int(closure_mm) // n_setups + (1 if i < int(closure_mm) % n_setups else 0) for i in range(n_setups)]
    k_setup = 0
    hpc = None
    for pid, kind in points:
        key = pid.strip()
        if kind == "BS":
            r = round(1.2 + rng.uniform(0, 0.6), 3)
            hpc = true[key] + r
            rows.append([pid, round(r + per[k_setup] / 1000, 3), None, None, ""])
            k_setup += 1
            continue
        if key not in true:
            true[key] = hpc + 0.9 if key.startswith("SOFFIT") else hpc - (0.5 + rng.uniform(0, 2.4))
        r = round(hpc - true[key], 3)
        rows.append([pid, None, r if kind == "IS" else None, r if kind == "FS" else None, ""])
    return rows


def reduce_book(rows, start_rl):
    """rise-and-fall from the written readings (IS excluded from the arithmetic check)."""
    out = []
    rl = start_rl
    prev = None
    sbs = sfs = 0.0
    for pid, bs, is_, fs, rem in rows:
        if prev is None:
            out.append((pid, round(rl, 4)))
            prev = bs
            sbs += bs
            continue
        if is_ is None and fs is None:      # change point written again as its own BS row
            sbs += bs
            prev = bs
            out.append((pid, round(rl, 4)))
            continue
        cur = is_ if is_ is not None else fs
        rl = rl + (prev - cur)
        out.append((pid, round(rl, 4)))
        prev = cur
        if fs is not None:
            sfs += fs
        if bs is not None:
            sbs += bs
            prev = bs
    return out, round(sbs, 4), round(sfs, 4)


def hpc_book(rows, start_rl):
    out = []
    hpc = None
    rl = start_rl
    for pid, bs, is_, fs, rem in rows:
        if hpc is None:
            hpc = rl + bs
            out.append((pid, round(rl, 4)))
            continue
        if is_ is None and fs is None:
            hpc = rl + bs
            out.append((pid, round(rl, 4)))
            continue
        cur = is_ if is_ is not None else fs
        rl = hpc - cur
        out.append((pid, round(rl, 4)))
        if bs is not None:
            hpc = rl + bs
    return out


def blank(v):
    return "" if v is None else f"{v:.3f}"


seq1 = [("BM 4", "BS"), ("A", "IS"), ("B", "IS"), ("CP1", "FS"), ("CP1", "BS"), ("SOFFIT-1", "IS"), ("C", "IS"),
        ("CP2", "FS"), ("CP2", "BS"), ("D", "IS"), ("E", "IS"), ("CP3", "FS"), ("CP3", "BS"), ("BM 4", "FS")]
book1 = level_book(seq1, 14.732, 7.0)
with open(os.path.join(OUT, "jobs/s3/house-book.csv"), "w", newline="") as f:
    f.write("Job,House site Kilnamona,Date,2026-04-14,Instrument,digital level\r\n")
    w = csv.writer(f, lineterminator="\r\n")
    w.writerow(["Point", "BS", "IS", "FS", "Remarks"])
    for r_ in book1:
        rem = "inverted staff" if r_[0].startswith("SOFFIT") else ("change point" if r_[0].startswith("CP") else "")
        w.writerow([r_[0], blank(r_[1]), blank(r_[2]), blank(r_[3]), rem])
red1, sbs1, sfs1 = reduce_book(book1, 14.732)
hpc1 = hpc_book(book1, 14.732)
assert all(abs(a[1] - b[1]) < 1e-9 for a, b in zip(red1, hpc1))
seq2 = [("BM 7", "BS")] + sum([[(f"R{i}", "IS"), (f"CP{i}", "FS"), (f"CP{i}", "BS")] for i in range(1, 8)], []) + [("BM 7", "FS")]
book2 = level_book(seq2, 9.880, 19.0)
with open(os.path.join(OUT, "jobs/s3/road-book.txt"), "w") as f:
    f.write("road levels  Cahercalla  typed up from the field book by Declan\n")
    f.write("pt       bs      is      fs\n")
    for r_ in book2:
        f.write((f"{r_[0]:<8} {blank(r_[1]):<7} {blank(r_[2]):<7} {blank(r_[3]):<7}".rstrip() + "\n").replace(".", ","))
red2, sbs2, sfs2 = reduce_book(book2, 9.880)
wcsv(os.path.join(OUT, "jobs/s3/benchmarks.csv"), [["BM 4", "14.732", "local BM, gate pier"],
                                                   ["BM 7", "9.880", "nail in kerb, Cahercalla road"]],
     header=["name", "RL", "description"])
json.dump({"house_book": dict(rls=red1, sum_bs=sbs1, sum_fs=sfs1, misclosure_mm=round((red1[-1][1] - 14.732) * 1000, 1),
                              tolerance_mm=round(12 * math.sqrt(0.42), 1),
                              note="SOFFIT reading is negative (inverted staff); rise-and-fall == HPC checked"),
           "road_book": dict(rls=red2, sum_bs=sbs2, sum_fs=sfs2, misclosure_mm=round((red2[-1][1] - 9.880) * 1000, 1),
                             tolerance_mm=round(12 * math.sqrt(0.9), 1)),
           "check_rule": "sum BS - sum FS = last RL - first RL (IS excluded)"},
          open(os.path.join(TR, "s3_levels.json"), "w"), indent=1)

# ---------------------------------------------------------------- s4: farm parcel with arc frontage + split
R_ARC = 140.0
cx, cy = 5000.0, 9000.0 - R_ARC
arc_a0, arc_a1 = math.radians(70), math.radians(110)
pA = (cx + R_ARC * math.cos(arc_a0), cy + R_ARC * math.sin(arc_a0))
pB = (cx + R_ARC * math.cos(arc_a1), cy + R_ARC * math.sin(arc_a1))
body = [pB]
for i in range(20):
    t = i / 19
    body.append((pB[0] - 60 - 40 * math.sin(t * math.pi) + rng.normal(0, 4) - 10 * t, pB[1] - 20 - 210 * t + rng.normal(0, 3)))
for i in range(1, 3):
    body.append((body[-1][0] + 70 * i * 0.9 + rng.normal(0, 3), body[-1][1] - 5 + rng.normal(0, 3)))
body.append((pA[0] + 55, pA[1] - 230))
body.append(pA)
pts4 = [(f"P{i + 1}", p) for i, p in enumerate(body)]


def shoelace(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2


def seg_area(r, theta):
    return r * r / 2 * (theta - math.sin(theta))


poly = [pA, pB] + body[1:-1]       # pA -> (arc) -> pB -> body ... back to pA
A_chord = abs(shoelace(poly))
theta = arc_a1 - arc_a0
A_total = A_chord + seg_area(R_ARC, theta)   # arc bulges outward (north)
with open(os.path.join(OUT, "jobs/s4/considine.csv"), "w", newline="") as f:
    f.write(f"# Considine farm, Ballyea - boundary points (local grid), road frontage is an arc between P{len(pts4)} and P1\n")
    w = csv.writer(f)
    w.writerow(["pt", "E", "N", "note"])
    for pid, p in pts4:
        note = "arc start (road)" if pid == "P1" else ("arc end (road)" if pid == pts4[-1][0] else "")
        w.writerow([pid, f"{p[0]:.3f}", f"{p[1]:.3f}", note])
    f.write(f"# ARC P{len(pts4)} -> P1 radius {R_ARC:.3f} centre {cx:.3f} {cy:.3f} (bulges north, away from the field)\n")


def clip_halfplane(poly, n, c):
    """keep points with n.p >= c (polygon clipping)."""
    out = []
    for i in range(len(poly)):
        P, Q = poly[i], poly[(i + 1) % len(poly)]
        dp, dq = n[0] * P[0] + n[1] * P[1] - c, n[0] * Q[0] + n[1] * Q[1] - c
        if dp >= 0:
            out.append(P)
        if (dp >= 0) != (dq >= 0):
            t = dp / (dp - dq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


chord = (pB[0] - pA[0], pB[1] - pA[1])
nrm = (-chord[1], chord[0])
ln = math.hypot(*nrm)
nrm = (nrm[0] / ln, nrm[1] / ln)
if nrm[1] < 0:
    nrm = (-nrm[0], -nrm[1])
c0 = nrm[0] * pA[0] + nrm[1] * pA[1]


def road_side_area(off):
    part = clip_halfplane(poly, nrm, c0 - off)
    return abs(shoelace(part)) + seg_area(R_ARC, theta)


lo, hi = 0.0, 400.0
for _ in range(200):
    mid = (lo + hi) / 2
    if road_side_area(mid) < 20000.0:
        lo = mid
    else:
        hi = mid
off = (lo + hi) / 2
part = clip_halfplane(poly, nrm, c0 - off)
new_pts = [p for p in part if abs(nrm[0] * p[0] + nrm[1] * p[1] - (c0 - off)) < 1e-6]
gate = body[8]
open(os.path.join(OUT, "jobs/s4/gate.csv"), "w").write(f"pt,E,N,note\nP9,{gate[0]:.3f},{gate[1]:.3f},gate pillar (fixed)\n")
json.dump({"area_total_m2": round(A_total, 3), "area_polygon_on_chord": round(A_chord, 3),
           "segment_area": round(seg_area(R_ARC, theta), 3),
           "split_parallel_to_chord": dict(offset_from_chord_m=round(off, 4), new_corners=[[round(x, 4), round(y, 4)] for x, y in new_pts],
                                           road_side_area=round(road_side_area(off), 3)),
           "note": "split line parallel to the frontage CHORD (persona confirms in T3); gate-pillar split: QA computes "
                   "through the gate pillar P9: see split_through_gate_P9"},
          open(os.path.join(TR, "s4_areas.json"), "w"), indent=1)

# ---------------------------------------------------------------- s5: ITM (GRS80 TM) + control
a_ = 6378137.0
f_ = 1 / 298.257222101
k0, lon0, lat0, FE, FN = 0.999820, math.radians(-8.0), math.radians(53.5), 600000.0, 750000.0


def tm_forward(lat, lon):
    n = f_ / (2 - f_)
    A_ = a_ / (1 + n) * (1 + n * n / 4 + n ** 4 / 64)
    al = [n / 2 - 2 * n * n / 3 + 5 * n ** 3 / 16, 13 * n * n / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240]
    e = math.sqrt(f_ * (2 - f_))

    def merid(phi):
        t = math.sinh(math.atanh(math.sin(phi)) - e * math.atanh(e * math.sin(phi)))
        xi = math.atan2(t, 1.0)
        return xi

    def xy(phi, lam):
        t = math.sinh(math.atanh(math.sin(phi)) - e * math.atanh(e * math.sin(phi)))
        xi_p = math.atan2(t, math.cos(lam))
        eta_p = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
        xi = xi_p + sum(al[j] * math.sin(2 * (j + 1) * xi_p) * math.cosh(2 * (j + 1) * eta_p) for j in range(3))
        eta = eta_p + sum(al[j] * math.cos(2 * (j + 1) * xi_p) * math.sinh(2 * (j + 1) * eta_p) for j in range(3))
        return k0 * A_ * eta, k0 * A_ * xi

    E, N = xy(lat, lon - lon0)
    _, N0 = xy(lat0, 0.0)
    return FE + E, FN + N - N0


def scale_conv(lat, lon, d=1e-7):
    E0, N0 = tm_forward(lat, lon)
    E1, N1 = tm_forward(lat + d, lon)
    E2, N2 = tm_forward(lat, lon + d)
    e2 = f_ * (2 - f_)
    M = a_ * (1 - e2) / (1 - e2 * math.sin(lat) ** 2) ** 1.5
    Nn = a_ / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    k = math.hypot(E2 - E0, N2 - N0) / (Nn * math.cos(lat) * d)
    conv = math.degrees(math.atan2(E1 - E0, N1 - N0))
    return k, conv


tp = []
for name, lat, lon, h in (("CP-ENN-01", 52.8433, -8.9861, 12.4), ("CP-ENN-02", 52.8517, -8.9702, 21.9),
                          ("CP-QUIN-07", 52.8189, -8.8622, 38.0), ("CP-KILN-03", 52.8735, -9.0521, 61.2),
                          ("CP-ENNIS-SE", 52.8350, -8.9405, 15.7), ("TEST-MALIN", 55.37, -7.37, 0.0),
                          ("TEST-MIZEN", 51.45, -9.82, 0.0), ("TEST-CM", 53.5, -8.0, 0.0)):
    E, N = tm_forward(math.radians(lat), math.radians(lon))
    k, conv = scale_conv(math.radians(lat), math.radians(lon))
    tp.append(dict(point=name, lat=lat, lon=lon, h_ellipsoid=h, E_itm=round(E, 4), N_itm=round(N, 4),
                   point_scale_factor=round(k, 8), convergence_deg=round(conv, 6)))
wcsv(os.path.join(TR, "s5_itm_points.csv"), tp)
with open(os.path.join(OUT, "jobs/s5/control_itm.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "E", "N", "H_OD", "source"])
    for r_ in tp[:5]:
        w.writerow([r_["point"], f"{r_['E_itm']:.3f}", f"{r_['N_itm']:.3f}", f"{r_['h_ellipsoid'] - 55.0 + 55.0:.3f}",
                    "county control list (2019 issue)"])
with open(os.path.join(OUT, "jobs/s5/geographic_test.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "lat", "lon"])
    for r_ in tp:
        w.writerow([r_["point"], r_["lat"], r_["lon"]])
json.dump({"projection": "ITM: TM on GRS80, k0 0.999820, lon0 -8, lat0 53.5, FE 600000, FN 750000",
           "combined_factor_rule": "CF = point scale factor x R/(R+h), R = 6383000 m, h = mean ellipsoidal height",
           "ground_vs_grid": "grid area = ground area x CF^2", "job_mean_h_ellipsoidal": 35.0,
           "cf_at_CP-ENN-01_h35": round(tp[0]["point_scale_factor"] * 6383000.0 / (6383000.0 + 35.0), 8),
           "ground_312.456_to_grid": round(312.456 * tp[0]["point_scale_factor"] * 6383000.0 / (6383000.0 + 35.0), 4),
           "convergence_CP-ENN-01_deg": tp[0]["convergence_deg"]}, open(os.path.join(TR, "s5_rules.json"), "w"), indent=1)
with open(os.path.join(OUT, "jobs/s5/itm-test.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "lat", "lon", "E", "N", "note"])
    for r_ in tp[5:]:
        w.writerow([r_["point"], r_["lat"], r_["lon"], f"{r_['E_itm']:.3f}", f"{r_['N_itm']:.3f}", "test point from the ITM notes"])

# ---------------------------------------------------------------- s6: network LSA (directions + distances)
net = {}
ctr = [("N01", (533500.0, 677000.0)), ("N02", (534100.0, 677150.0))]
for i, (pid, c) in enumerate(ctr):
    net[pid] = c
for i in range(3, 13):
    ang = 2 * math.pi * i / 10
    net[f"N{i:02d}"] = (533800 + 280 * math.cos(ang) + rng.normal(0, 40), 677100 + 220 * math.sin(ang) + rng.normal(0, 40))
ids = list(net)
pairs = set()
for a in ids:
    near = sorted(ids, key=lambda b: math.dist(net[a], net[b]))[1:5]
    for b in near:
        pairs.add(tuple(sorted((a, b))))
pairs = sorted(pairs)
dirs = []
dists = []
sig_dir = 1.5 / RHO
for st in ids:
    tg = [b for p in pairs for b in p if st in p and b != st]
    if not tg:
        continue
    o = rng.uniform(0, 2 * math.pi)
    for t in tg:
        dirs.append((st, t, (bearing(net[st], net[t]) - o + rng.normal(0, 1) * sig_dir) % (2 * math.pi)))
blunder = None
for k, (a, b) in enumerate(pairs):
    if k % 2:
        continue
    d = math.dist(net[a], net[b])
    s = 0.001 + 1.5e-6 * d
    val = d + rng.normal(0, s)
    if k == 6:
        val += 0.025
        blunder = (a, b)
    dists.append((a, b, val, s))
with open(os.path.join(OUT, "jobs/s6/dispute_network.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["type", "from", "to", "value", "unit", "sigma"])
    for st, t, v in dirs:
        dd = math.degrees(v)
        tenths = round(dd * 36000)
        d_, rem = divmod(tenths, 36000)
        m_, st10 = divmod(rem, 600)
        w.writerow(["DIR", st, t, f"{d_:03d}.{m_:02d}{st10:03d}", "ddd.mmsss", "1.5 sec"])
    for a, b, v, s in dists:
        w.writerow(["DIST", a, b, f"{v:.4f}", "m", "1mm+1.5ppm"])
wcsv(os.path.join(OUT, "jobs/s6/fixed.csv"), [[p, f"{c[0]:.3f}", f"{c[1]:.3f}"] for p, c in ctr], header=["point", "E", "N"])


def lsa(fixed, approx, dirs, dists, drop=None):
    unk = [p for p in approx if p not in fixed]
    stations = sorted({d[0] for d in dirs})
    X = {p: list(approx[p]) for p in approx}
    for it in range(10):
        rows = []
        l = []
        wts = []
        nU = 2 * len(unk) + len(stations)
        col = {p: 2 * i for i, p in enumerate(unk)}
        ocol = {s: 2 * len(unk) + i for i, s in enumerate(stations)}
        # orientation approx
        ori = {}
        for s in stations:
            vals = [(bearing(X[s], X[t]) - v) for (s2, t, v) in dirs if s2 == s]
            ori[s] = math.atan2(sum(math.sin(x) for x in vals), sum(math.cos(x) for x in vals))
        for (s, t, v) in dirs:
            row = np.zeros(nU)
            dE, dN = X[t][0] - X[s][0], X[t][1] - X[s][1]
            d2 = dE * dE + dN * dN
            if s in col:
                row[col[s]] += -dN / d2
                row[col[s] + 1] += dE / d2
            if t in col:
                row[col[t]] += dN / d2
                row[col[t] + 1] += -dE / d2
            row[ocol[s]] = -1
            calc = (bearing(X[s], X[t]) - ori[s])
            mis = ((v - calc + math.pi) % (2 * math.pi)) - math.pi
            rows.append(row)
            l.append(mis)
            wts.append(1 / sig_dir ** 2)
        for (a, b, v, s) in dists:
            if drop and (a, b) == drop:
                continue
            row = np.zeros(nU)
            dE, dN = X[b][0] - X[a][0], X[b][1] - X[a][1]
            d = math.hypot(dE, dN)
            if a in col:
                row[col[a]] -= dE / d
                row[col[a] + 1] -= dN / d
            if b in col:
                row[col[b]] += dE / d
                row[col[b] + 1] += dN / d
            rows.append(row)
            l.append(v - d)
            wts.append(1 / s ** 2)
        Am = np.array(rows)
        P = np.diag(wts)
        Nm = Am.T @ P @ Am
        x = np.linalg.solve(Nm, Am.T @ P @ np.array(l))
        for p in unk:
            X[p][0] += x[col[p]]
            X[p][1] += x[col[p] + 1]
        if np.max(np.abs(x[:2 * len(unk)])) < 1e-7:
            break
    v_ = Am @ x - np.array(l)
    dof = len(l) - nU
    s02 = float(v_ @ P @ v_ / dof)
    Q = np.linalg.inv(Nm)
    Qvv = np.linalg.inv(P) - Am @ Q @ Am.T
    std_res = [float(abs(v_[i]) / math.sqrt(max(Qvv[i, i], 1e-30))) for i in range(len(l))]
    ell = {}
    for p in unk:
        i = col[p]
        qee, qnn, qen = Q[i, i], Q[i + 1, i + 1], Q[i, i + 1]
        tmp = math.sqrt((qee - qnn) ** 2 / 4 + qen ** 2)
        a2, b2 = (qee + qnn) / 2 + tmp, (qee + qnn) / 2 - tmp
        th = math.degrees(0.5 * math.atan2(2 * qen, qnn - qee)) % 180
        ell[p] = dict(a_mm=round(math.sqrt(max(a2, 0)) * 1000, 2), b_mm=round(math.sqrt(max(b2, 0)) * 1000, 2), theta_deg_from_N=round(th, 2))
    return X, s02, dof, std_res, ell


approx = {p: (c[0] + rng.normal(0, 0.5), c[1] + rng.normal(0, 0.5)) if p not in dict(ctr) else c for p, c in net.items()}
X, s02, dof, sr, ell = lsa(dict(ctr), approx, dirs, dists)
nd = len(dirs)
imax = int(np.argmax(sr))
X2, s02b, dof2, sr2, ell2 = lsa(dict(ctr), approx, dirs, dists, drop=blunder)
json.dump({"with_blunder": dict(sigma0_sq=round(s02, 4), dof=dof, max_std_residual=round(max(sr), 3),
                                max_at=("DIST", dists[imax - nd][0], dists[imax - nd][1]) if imax >= nd else ("DIR", dirs[imax][0], dirs[imax][1])),
           "blunder_planted": dict(distance=blunder, size_m=0.025),
           "after_removing_blunder": dict(sigma0_sq=round(s02b, 4), dof=dof2,
                                          coords={p: [round(c[0], 4), round(c[1], 4)] for p, c in X2.items()},
                                          ellipses_1sigma_a_priori=ell2),
           "n_directions": len(dirs), "n_distances": len(dists), "fixed": [p for p, _ in ctr],
           "weights": "directions 1.5\"; distances 1 mm + 1.5 ppm; orientation unknown per station"},
          open(os.path.join(TR, "s6_lsa.json"), "w"), indent=1)

# ---------------------------------------------------------------- s7: partner's Topcon (GTS-7 style) + damaged GSI
TOPCON_NOTES = """Topcon notes from Padraig (how his GTS-7 style raw files look)
JOB / INST / UNITS header lines. UNITS M or F (feet), angle unit D (deg-min-sec as ddd.mmss).
STN pt,ih,code        station set-up (instrument height)
BKB pt,bearing,hz     backsight with its bearing and the Hz reading
BS pt,th              backsight target height
SS pt,th,code         side shot target height
HV hz,vz              angles only
SD hz,vz,sd           angles + slope distance
A second STN line for the same station = re-setup (new ih).
"""
open(os.path.join(OUT, "jobs/s7/topcon-notes.txt"), "w").write(TOPCON_NOTES)


def dms(deg):
    d = int(deg)
    m = int((deg - d) * 60)
    s = (deg - d - m / 60) * 3600
    if round(s) == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{d}.{m:02d}{int(round(s)):02d}"


top_truth = []
for k in range(4):
    st = (1000.0 + 5 * k, 5000.0 - 3 * k, 22.0)
    feet = (k == 2)
    lines = [f"JOB  CRUSOE{k + 1}", "INST GTS-7", f"UNITS {'F' if feet else 'M'},D"]
    if k == 3:
        lines.insert(2, "UNITS M,D")   # mixed: header says metres twice (copied file)
    ih = 1.48
    lines.append(f"STN 1000,{ih / 0.3048 if feet else ih:.3f},STN")
    bs = (st[0] + 80, st[1] + 60, 21.0)
    brg = math.degrees(bearing(st, bs))
    lines.append(f"BKB B1,{dms(brg)},0.0000")
    lines.append(f"BS B1,{1.5 / 0.3048 if feet else 1.5:.3f}")
    for j in range(10):
        tp_ = (st[0] + rng.normal(0, 50), st[1] + rng.normal(0, 50), 22 + rng.normal(0, 1.5))
        if j == 6:
            ih = 1.55
            lines.append(f"STN 1000,{ih / 0.3048 if feet else ih:.3f},RESETUP")
        o = simulate_obs(st, tp_, math.radians(brg), "deg", hi=ih, hr=1.5, faces=1)[0]
        hz, v, sd = o
        th = 1.5
        lines.append(f"SS D{j + 1},{th / 0.3048 if feet else th:.3f},DET")
        lines.append(f"SD {dms(hz)},{dms(v)},{(sd / 0.3048 if feet else sd):.4f}")
        if j == 3:  # duplicate observation same face
            lines.append(f"SS D{j + 1},{th / 0.3048 if feet else th:.3f},DET")
            lines.append(f"SD {dms(hz)},{dms(v)},{(sd / 0.3048 if feet else sd) + 0.0004:.4f}")
        top_truth.append(dict(file=f"crusoe{k + 1}.raw", pt=f"D{j + 1}", E=round(tp_[0], 3), N=round(tp_[1], 3),
                              H=round(tp_[2], 3), units="feet" if feet else "metres", ih_used=ih))
    open(os.path.join(OUT, f"jobs/s7/crusoe{k + 1}.raw"), "w").write("\r\n".join(lines) + "\r\n")
wcsv(os.path.join(TR, "s7_topcon_true_points.csv"), top_truth)
src = open(os.path.join(S1, "farm-gsi16.gsi"), newline="").read().split("\r\n")
dmg = src[:9] + [src[9][:37]] + src[10:]   # line cut off on the card
open(os.path.join(OUT, "jobs/s7/farm-card-damaged.gsi"), "w", newline="").write("\r\n".join(dmg))
dmg2 = src[:14]   # file ends mid-job
open(os.path.join(OUT, "jobs/s7/farm-card-short.gsi"), "w", newline="").write("\r\n".join(dmg2) + src[14][:20])
json.dump({"farm-card-damaged.gsi": "line 10 truncated mid-word -> warning with file:line, rest used",
           "farm-card-short.gsi": "file ends inside line 15 -> warning, 14 lines used",
           "crusoe4.raw": "UNITS line twice (metres) - fine", "crusoe3.raw": "feet: convert ih/th/sd",
           "duplicates": "D4 observed twice same face in every Topcon file: mean or keep first (stated), never double count",
           "resetup": "STN repeated before D7 with new ih 1.55"}, open(os.path.join(TR, "s7_expect.json"), "w"), indent=1)

# ---------------------------------------------------------------- s8: piecewise-planar site, breaklines, design level
# terrain = planar facets split by a kerb line (x = 30) and a ditch line (y = 18): any triangulation that respects
# the breaklines integrates the surface exactly; one that crosses them does not.
def ground(x, y):
    if x < 30:
        z = 12.9 + 0.012 * x + 0.006 * y
    else:
        z = 12.55 + 0.004 * x + 0.010 * y
    if y < 18:
        z -= 0.35 * (18 - y) / 18
    return z


det = []
for i in range(412):
    if i < 60:
        x, y = (30.0, rng.uniform(0, 40)) if i % 2 else (rng.uniform(0, 60), 18.0)
    else:
        x, y = rng.uniform(0, 60), rng.uniform(0, 40)
    det.append((f"S{i + 1}", x, y, ground(x, y)))
for c in ((0, 0), (60, 0), (60, 40), (0, 40), (30, 0), (30, 40), (0, 18), (60, 18), (30, 18)):
    det.append((f"C{len(det)}", float(c[0]), float(c[1]), ground(*c)))
wcsv(os.path.join(OUT, "jobs/s8/site_points.csv"), [[p, f"{x + 2000:.3f}", f"{y + 3000:.3f}", f"{z:.3f}"] for p, x, y, z in det],
     header=["pt", "E", "N", "H"])
open(os.path.join(OUT, "jobs/s8/breaklines.txt"), "w").write(
    "kerb: E 2030.000 from N 3000.000 to N 3040.000\nditch: N 3018.000 from E 2000.000 to E 2060.000\n")
open(os.path.join(OUT, "jobs/s8/slab.txt"), "w").write(
    "slab + driveway outline (E,N): 2010,3005 2050,3005 2050,3035 2010,3035\ndesign level 13.000 (flat)\n")
# exact volume over the slab rectangle [10,50]x[5,35] relative to 12.350, by dense midpoint integration
xs = np.linspace(10, 50, 4001)[:-1] + 0.005
ys = np.linspace(5, 35, 3001)[:-1] + 0.005
cut = fill = 0.0
cell = 0.01 * 0.01
for yv in ys[::1]:
    zz = np.array([ground(xv, yv) for xv in xs[::10]])
    dz = zz - 13.0
    cut += float(np.sum(dz[dz > 0])) * 0.1 * 0.01
    fill += float(-np.sum(dz[dz < 0])) * 0.1 * 0.01
json.dump({"cut_m3": round(cut, 2), "fill_m3": round(fill, 2), "tolerance": "0.5 %",
           "note": "terrain is planar between breaklines; trig-height + bench mark priority checks use s3 house RLs"},
          open(os.path.join(TR, "s8_volumes.json"), "w"), indent=1)

# ---------------------------------------------------------------- s9: stakeout
corners = [(2015.000, 3010.000), (2027.400, 3010.000), (2027.400, 3019.800), (2015.000, 3019.800), (2021.200, 3014.900)]
st9, bs9 = (2005.000, 3002.000), (2060.000, 3002.000)
with open(os.path.join(OUT, "jobs/s9/design_points.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pt", "E", "N", "note"])
    for i, c in enumerate(corners):
        w.writerow([f"HC{i + 1}", f"{c[0]:.3f}", f"{c[1]:.3f}", "house corner" if i < 4 else "centre peg"])
open(os.path.join(OUT, "jobs/s9/station.txt"), "w").write(f"station ST1 {st9[0]:.3f} {st9[1]:.3f}\nbacksight BS1 {bs9[0]:.3f} {bs9[1]:.3f}\n")
so = []
b0 = bearing(st9, bs9)
for i, c in enumerate(corners):
    b = bearing(st9, c)
    turn = math.degrees((b - b0) % (2 * math.pi))
    so.append(dict(pt=f"HC{i + 1}", bearing_deg=round(math.degrees(b), 6), bearing_dms=dms(math.degrees(b)),
                   turn_from_bs_deg=round(turn, 6), turn_gon=round(turn / 0.9, 5), hd=round(math.dist(st9, c), 4)))
wcsv(os.path.join(TR, "s9_stakeout.csv"), so)
# ---------------------------------------------------------------- s4 extra: split line through the gate pillar
def area_side(theta):
    d = (math.cos(theta), math.sin(theta))
    n_ = (-d[1], d[0])
    if n_[0] * nrm[0] + n_[1] * nrm[1] < 0:
        n_ = (-n_[0], -n_[1])
    c_ = n_[0] * gate[0] + n_[1] * gate[1]
    part_ = clip_halfplane(poly, n_, c_)
    return abs(shoelace(part_)) + seg_area(R_ARC, theta_arc), part_, n_, c_


theta_arc = theta
base = math.atan2(chord[1], chord[0])
lo_, hi_ = base - 0.6, base + 0.6
f_lo = area_side(lo_)[0] - 20000.0
for _ in range(200):
    mid_ = (lo_ + hi_) / 2
    fm = area_side(mid_)[0] - 20000.0
    if (fm > 0) == (f_lo > 0):
        lo_, f_lo = mid_, fm
    else:
        hi_ = mid_
A_g, part_g, n_g, c_g = area_side((lo_ + hi_) / 2)
ends = [p_ for p_ in part_g if abs(n_g[0] * p_[0] + n_g[1] * p_[1] - c_g) < 1e-6 and math.dist(p_, gate) > 1e-6]
t4 = json.load(open(os.path.join(TR, "s4_areas.json")))
t4["split_through_gate_P9"] = dict(road_side_area=round(A_g, 3), line_bearing_deg=round(math.degrees(
    math.atan2(math.cos((lo_ + hi_) / 2), math.sin((lo_ + hi_) / 2))) % 180, 4),
    far_end=[[round(x, 4), round(y, 4)] for x, y in ends])
json.dump(t4, open(os.path.join(TR, "s4_areas.json"), "w"), indent=1)

# ---------------------------------------------------------------- s6 extra: a datum-defect variant (one fixed point)
wcsv(os.path.join(OUT, "jobs/s6/fixed_only_one.csv"), [[ctr[0][0], f"{ctr[0][1][0]:.3f}", f"{ctr[0][1][1]:.3f}"]],
     header=["point", "E", "N"])

# ---------------------------------------------------------------- s7 extra: card with NUL bytes, dates in Topcon headers
house = open(os.path.join(S1, "house-gsi16.gsi"), "rb").read()
cut_at = house.find(b"\r\n", len(house) // 2) + 2
open(os.path.join(OUT, "jobs/s7/house-card-nul.gsi"), "wb").write(house[:cut_at] + b"\x00" * 512 + house[cut_at:])
for k in range(4):
    pth = os.path.join(OUT, f"jobs/s7/crusoe{k + 1}.raw")
    lines = open(pth, newline="").read().split("\r\n")
    lines.insert(2, f"DATE {['04-11-2026', '04-13-2026', '10-02-2026', '10-23-2026'][k]}")   # month-day-year
    open(pth, "w", newline="").write("\r\n".join(lines))
t7 = json.load(open(os.path.join(TR, "s7_expect.json")))
t7["house-card-nul.gsi"] = "512 NUL bytes after the middle line (card corruption) -> skipped with a file:line warning, all observations kept"
t7["dates"] = "Topcon DATE lines are month-day-year: crusoe1 = 11 April 2026, crusoe2 = 13 April, crusoe3 = 2 October, crusoe4 = 23 October"
json.dump(t7, open(os.path.join(TR, "s7_expect.json"), "w"), indent=1)

# ---------------------------------------------------------------- s8 extra: trig heights incl. BM 4 at long range
K_REFR, R_E = 0.13, 6371000.0
stn8 = ("STN8", (2030.0, 3020.0, 13.104))
hi8, hr8 = 1.585, 1.800
bm4_true_trig = 14.732 + 0.018        # trig gives 18 mm more than the levelled RL (which must win)
targets8 = [("BM 4", (2030.0 + 412.0 * math.sin(1.1), 3020.0 + 412.0 * math.cos(1.1), bm4_true_trig))]
for i in range(14):
    d_ = 40 + 25 * i
    a_ = 0.4 * i
    targets8.append((f"T{i + 1}", (2030.0 + d_ * math.sin(a_), 3020.0 + d_ * math.cos(a_), 12.6 + 0.08 * i)))
lines8, trig = [], []
lines8.append(gsi_line([gsi_word(11, "STN8", 0, text=True), gsi_word(84, stn8[1][0], 0), gsi_word(85, stn8[1][1], 0),
                        gsi_word(86, stn8[1][2], 0), gsi_word(88, hi8, 0)]))
for tid, tp_ in targets8:
    hd = math.dist(stn8[1][:2], tp_[:2])
    cr = (1 - K_REFR) * hd * hd / (2 * R_E)
    dh = tp_[2] + hr8 - (stn8[1][2] + hi8) - cr          # what the instrument sees (curvature+refraction removed)
    sd = math.hypot(hd, dh)
    z = math.atan2(hd, dh)
    hz = bearing(stn8[1], tp_)
    w_ = [gsi_word(11, tid.replace(" ", ""), 0, text=True), gsi_word(21, hz / math.pi * 200.0, 2),
          gsi_word(22, z / math.pi * 200.0, 2), gsi_word(31, sd, 0, info="..1"), gsi_word(87, hr8, 0)]
    lines8.append(gsi_line(w_))
    sdq, zq = parse_word(w_[3]), parse_word(w_[2]) / 200.0 * math.pi
    hdq = sdq * math.sin(zq)
    H = stn8[1][2] + hi8 + sdq * math.cos(zq) - hr8 + (1 - K_REFR) * hdq * hdq / (2 * R_E)
    trig.append(dict(pt=tid, hd=round(hdq, 4), c_and_r_m=round((1 - K_REFR) * hdq * hdq / (2 * R_E), 5),
                     H_trig=round(H, 4), H_final=14.732 if tid == "BM 4" else round(H, 4),
                     source="level (s3 house book)" if tid == "BM 4" else "trig"))
open(os.path.join(OUT, "jobs/s8/trig-shots.gsi"), "w", newline="").write("\r\n".join(lines8) + "\r\n")
wcsv(os.path.join(TR, "s8_trig_heights.csv"), trig)

# ---------------------------------------------------------------- s9 extra: Aoife's check shots on the pegs
chk = []
for i, c in enumerate(corners):
    e_ = (rng.normal(0, 0.004), rng.normal(0, 0.004))
    if i == 2:
        e_ = (0.021, -0.012)          # peg knocked by the digger
    chk.append([f"HC{i + 1}", f"{c[0] + e_[0]:.3f}", f"{c[1] + e_[1]:.3f}"])
wcsv(os.path.join(OUT, "jobs/s9/check_shots.csv"), chk, header=["pt", "E", "N"])
wcsv(os.path.join(TR, "s9_check_residuals.csv"),
     [dict(pt=r_[0], dE_mm=round((float(r_[1]) - corners[i][0]) * 1000, 1), dN_mm=round((float(r_[2]) - corners[i][1]) * 1000, 1),
           radial_mm=round(math.hypot(float(r_[1]) - corners[i][0], float(r_[2]) - corners[i][1]) * 1000, 1),
           over_10mm=math.hypot(float(r_[1]) - corners[i][0], float(r_[2]) - corners[i][1]) > 0.010)
      for i, r_ in enumerate(chk)])

print("traverse assets done:", json.dumps({"loop_mis_sec": res_loop_b["angular_misclosure_sec"], "bad": res_bad["angular_misclosure_sec"],
                                            "area": round(A_total, 2), "s02": round(s02, 3), "cut": round(cut, 1)}))


# =====================================================================================================================
# ENRICHMENT 2026-12-07 (additive). Everything above runs first and is unchanged, so every earlier output stays
# byte-identical. New randomness comes only from the new stream below (simulate_obs/traverse_files read the global
# `rng`, which is rebound here AFTER all earlier outputs are written). New truth is computed from the WRITTEN files,
# re-parsed here, i.e. from exactly what the tool reads.
# New files: s3/two-peg.txt, s3/sight-lengths.csv, s5/loop9_itm_control.csv,
# s8/outlines.txt, s9/free_station.csv, s9/ffl.txt, s10/osi_revised_control.csv; truth/s*_enrich.json,
# truth/s1_lines.csv, truth/s6_redundancy.csv, truth/s7_topcon_reduced.csv, truth/qa_inputs/*.
# =====================================================================================================================
from fractions import Fraction
from decimal import Decimal

rng = np.random.default_rng(20261207)
QA = os.path.join(TR, "qa_inputs")
os.makedirs(QA, exist_ok=True)
os.makedirs(os.path.join(OUT, "jobs/s10"), exist_ok=True)


def jdump(obj, name):
    with open(os.path.join(TR, name), "w") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def dms_txt(deg, nd=1):
    """d°mm'ss.s" with rounding at the last shown decimal (no 60.0 seconds)."""
    q = 10 ** nd
    t = round((deg % 360.0) * 3600 * q)
    d, r = divmod(t, 3600 * q)
    m, s = divmod(r, 60 * q)
    return f"{d}°{m:02d}′{s // q:02d}.{s % q:0{nd}d}″"


def inverse(p, q):
    b = math.degrees(bearing(p, q))
    return dict(bearing_deg=round(b, 7), bearing_dms=dms_txt(b, 2), bearing_gon=round(b / 0.9, 6),
                hd=round(math.dist(p[:2], q[:2]), 5))


def gsi_lines(path):
    """written GSI file -> list of (line_no, text) split on CRLF, empty lines dropped."""
    raw = open(path, "rb").read().decode("latin-1")
    return [(i, t) for i, t in enumerate(raw.split("\r\n"), start=1) if t.strip("\x00 ")]


def words_of(t):
    return {int(w[:2]): w for w in t.replace("\x00", "").lstrip("*").split()}


# ---------------------------------------------------------------- s1 (new): file:line, inverse, face check, counts
ids_by_file = {}
for r_ in s1_truth:
    ids_by_file.setdefault(r_["file"], []).extend([r_["target"]] * r_["faces"])
s1_lines, s1_summary, face_check, hz_roundtrip = [], {}, [], []
for fn in ("farm-gsi16.gsi", "house-gsi16.gsi", "quarry-dms.gsi", "old-gsi8.gsi"):
    recs = gsi_lines(os.path.join(S1, fn))
    ids = iter(ids_by_file[fn])
    n_setup = n_obs = 0
    for ln, t in recs:
        w = words_of(t)
        if 84 in w:
            n_setup += 1
            continue
        if 21 in w:
            n_obs += 1
            unit = int(w[21][5])
            s1_lines.append(dict(file=fn, line=ln, word11_data=w[11][7:], point_id=next(ids), hz_word=w[21],
                                 hz=parse_word(w[21]), angle_unit={2: "gon", 4: "dms", 3: "deg"}[unit]))
    pairs = sum(1 for r_ in s1_truth if r_["file"] == fn and r_["faces"] == 2)
    s1_summary[fn] = dict(setups=n_setup, observations=n_obs, two_face_pairs=pairs, targets=n_obs - pairs)


def face_pairs(path):
    """two-face targets in a gon radiation file -> collimation and index error (stated convention)."""
    out = []
    recs = [(ln, words_of(t)) for ln, t in gsi_lines(path)]
    obs_ = [(ln, w) for ln, w in recs if 21 in w]
    for (l1, w1), (l2, w2) in zip(obs_, obs_[1:]):
        if w1[11] != w2[11]:
            continue
        hz1, v1, hz2, v2 = parse_word(w1[21]), parse_word(w1[22]), parse_word(w2[21]), parse_word(w2[22])
        if v1 > 200:
            (hz1, v1, l1), (hz2, v2, l2) = (hz2, v2, l2), (hz1, v1, l1)
        two_c = ((hz1 - (hz2 - 200.0)) + 200.0) % 400.0 - 200.0       # HzFL - (HzFR - 200 gon)
        c = two_c / 2
        i_ = (v1 + v2 - 400.0) / 2                                      # (VFL + VFR - 400 gon) / 2
        out.append(dict(point_word11=w1[11][7:], lines=[l1, l2], hz_fl=hz1, hz_fr=hz2, v_fl=v1, v_fr=v2,
                        two_c_mgon=round(two_c * 1000, 3), collimation_c_mgon=round(c * 1000, 3),
                        collimation_c_sec=round(c * 3240, 2), index_error_mgon=round(i_ * 1000, 3),
                        index_error_sec=round(i_ * 3240, 2),
                        flagged_over_10mgon=bool(abs(c) * 1000 > 10 or abs(i_) * 1000 > 10)))
    return out


face_check = face_pairs(os.path.join(S1, "farm-gsi16.gsi"))
# QA copy: farm job with one bad collimation pair (0002 FR Hz +50 mgon) and one bad index pair (0003 FR V +30 mgon)
farm_txt = open(os.path.join(S1, "farm-gsi16.gsi"), "rb").read().decode("latin-1").split("\r\n")
for k_, (pid_, wi_, dv) in enumerate((("0002", 21, 0.050), ("0003", 22, 0.030))):
    for j_, t in enumerate(farm_txt):
        w = words_of(t) if t else {}
        if 21 in w and w[11][7:].lstrip("0") == pid_.lstrip("0") and parse_word(w[22]) > 200:
            farm_txt[j_] = t.replace(w[wi_], gsi_word(wi_, parse_word(w[wi_]) + dv, 2))
            break
open(os.path.join(QA, "s1_farm_facecheck_bad.gsi"), "w", newline="").write("\r\n".join(farm_txt))
face_check_bad = face_pairs(os.path.join(QA, "s1_farm_facecheck_bad.gsi"))
assert not any(r_["flagged_over_10mgon"] for r_ in face_check)
assert [r_["flagged_over_10mgon"] for r_ in face_check_bad] == [False, True, True]
for r_ in s1_lines:
    if r_["file"] == "farm-gsi16.gsi":
        d_ = dms_txt(r_["hz"] * 0.9, 1)
        dd, rest = d_.split("°")
        mm, ss = rest.split("′")
        back = (int(dd) + int(mm) / 60 + float(ss.rstrip("″")) / 3600) / 0.9
        hz_roundtrip.append(dict(line=r_["line"], hz_gon=r_["hz"], dms=d_, back_gon=round(back, 6),
                                 diff_mgon=round((back - r_["hz"]) * 1000, 4)))
assert all(abs(r_["diff_mgon"]) < 0.1 for r_ in hz_roundtrip)
wcsv(os.path.join(TR, "s1_lines.csv"), s1_lines)
c1 = {r_["target"]: (r_["E"], r_["N"]) for r_ in s1_truth if r_["file"] == "farm-gsi16.gsi"}
jdump({"inverse_qa_points": {"A": [1000.0, 5000.0], "B": [1100.0, 4900.0], "A_to_B": inverse((1000.0, 5000.0), (1100.0, 4900.0)),
                             "B_to_A": inverse((1100.0, 4900.0), (1000.0, 5000.0))},
       "inverse_example_from_s1_coords": {"from": "0001", "to": "0A05", **inverse(c1["0001"], c1["0A05"])},
       "face_check_rule": "2c = HzFL - (HzFR - 200 gon); collimation c = 2c/2; index error i = (VFL + VFR - 400 gon)/2; "
                          "1 mgon = 3.24\"; flag when |c| or |i| > 10 mgon (QA copy is flagged under the 2c convention too)",
       "face_check_farm": face_check,
       "face_check_qa_copy": dict(file="qa_inputs/s1_farm_facecheck_bad.gsi", pairs=face_check_bad,
                                  edits="0002 face-right Hz +50 mgon; 0003 face-right V +30 mgon"),
       "per_job_summary": s1_summary,
       "bulk_140_summary": "gen_gsi_bulk.py writes _summary.csv (setups, observations, two_face_pairs) next to _counts.csv",
       "farm_hz_roundtrip_gon_dms_gon": hz_roundtrip,
       "line_provenance": "truth/s1_lines.csv: file, 1-based CRLF line number, raw word-11 data, generator id, Hz word + value"},
      "s1_enrich.json")


# ---------------------------------------------------------------- s2 (new): leg tables, estate batch, QA copies
def read_traverse(path):
    """written DMS traverse file -> [dict(station, bs_name, fs_name, bs=(hz,v,sd), fs=(hz,v,sd), raw)] (BS first)."""
    out = []
    cur = None
    for ln, t in gsi_lines(path):
        w = words_of(t)
        pid = w[11][7:].lstrip("0")
        if 21 not in w:
            cur = dict(station=pid, targets=[], raw={})
            out.append(cur)
            continue
        if not cur["targets"] or cur["targets"][-1] != pid:
            cur["targets"].append(pid)
        cur["raw"].setdefault(pid, []).append((parse_word(w[21]), parse_word(w[22]), parse_word(w[31])))
    res = []
    for c in out:
        b, f_ = c["targets"]
        res.append(dict(station=c["station"], bs_name=b, fs_name=f_, bs=reduce_pair(c["raw"][b], 360.0),
                        fs=reduce_pair(c["raw"][f_], 360.0), raw=c["raw"]))
    return res


def read_control(path):
    rows = list(csv.reader(open(path)))
    h = rows[0]
    return {r_[h.index("point")]: (float(r_[h.index("E")]), float(r_[h.index("N")])) for r_ in rows[1:]}


def adjust_table(obs, closed, start_brg, start, end=None, end_brg=None, method="bowditch", scale=1.0):
    """reference adjustment with per-leg table. angle = Hz(FS) - Hz(BS) (clockwise); HD = SD sin V of the FS
    pointing (x scale for grid work); misclosure spread equally; Bowditch by leg length / Transit by |dE|,|dN|."""
    angles = [((o["fs"][0] - o["bs"][0]) % 360.0) for o in obs]
    hds = [o["fs"][2] * math.sin(math.radians(o["fs"][1])) * scale for o in obs]
    n = len(angles)
    kind = None
    if closed:
        s = sum(angles)
        kind = "interior" if abs(s - (n - 2) * 180.0) < abs(s - (n + 2) * 180.0) else "exterior"
        mis = s - ((n - 2) if kind == "interior" else (n + 2)) * 180.0
    else:
        b = start_brg
        for a in angles:
            b = (b + a - 180.0) % 360.0
        mis = ((b - end_brg + 180) % 360) - 180
    corr = -mis / n
    adj = [a + corr for a in angles]
    brgs, b = [], start_brg
    for a in adj:
        b = (b + a - 180.0) % 360.0
        brgs.append(b)
    nleg = n if closed else n - 1
    hds, brgs = hds[:nleg], brgs[:nleg]
    dE = [h * math.sin(math.radians(bb)) for h, bb in zip(hds, brgs)]
    dN = [h * math.cos(math.radians(bb)) for h, bb in zip(hds, brgs)]
    eE = sum(dE) + (0.0 if closed else start[0] - end[0])
    eN = sum(dN) + (0.0 if closed else start[1] - end[1])
    L, sE, sN = sum(hds), sum(abs(x) for x in dE), sum(abs(x) for x in dN)
    legs, (cE, cN) = [], start
    for i in range(nleg):
        if method == "bowditch":
            kE, kN = -eE * hds[i] / L, -eN * hds[i] / L
        else:
            kE, kN = -eE * abs(dE[i]) / sE, -eN * abs(dN[i]) / sN
        p0 = (cE, cN)
        cE, cN = cE + dE[i] + kE, cN + dN[i] + kN
        inv = inverse(p0, (cE, cN))
        legs.append(dict(leg=f"{obs[i]['station']}-{obs[i]['fs_name']}", hd=round(hds[i], 5),
                         bearing_after_angular_adj=dms_txt(brgs[i], 2), dE=round(dE[i], 5), dN=round(dN[i], 5),
                         corr_E=round(kE, 5), corr_N=round(kN, 5), E=round(cE, 4), N=round(cN, 4),
                         adj_bearing_deg=inv["bearing_deg"], adj_bearing_dms=inv["bearing_dms"], adj_distance=inv["hd"],
                         _kE=kE, _kN=kN, _E=cE, _N=cN))
    lin = math.hypot(eE, eN)
    res = dict(method=method, angle_kind=kind, angular_misclosure_sec=round(mis * 3600, 2),
               correction_per_angle_sec=round(corr * 3600, 3), linear_misclosure_m=round(lin, 4),
               ratio=f"1:{int(L / lin) if lin else 0}", ratio_N=round(L / lin, 1) if lin else None,
               eE=round(eE, 5), eN=round(eN, 5), sum_corr_E=round(sum(l_["_kE"] for l_ in legs), 6),
               sum_corr_N=round(sum(l_["_kN"] for l_ in legs), 6), perimeter=round(L, 4),
               adjusted_angles=[dict(station=o["station"], angle_dms=dms_txt(a, 2), angle_deg=round(a, 8))
                                for o, a in zip(obs, adj)],
               sum_adjusted_angles_deg=round(sum(adj), 9), legs=legs)
    return res


def strip_(res):
    for l_ in res["legs"]:
        for k in ("_kE", "_kN", "_E", "_N"):
            l_.pop(k, None)
    return res


S2 = os.path.join(OUT, "jobs/s2")
ctl2 = read_control(os.path.join(S2, "control.csv"))
o_loop = read_traverse(os.path.join(S2, "loop9.gsi"))
assert [(o["bs"], o["fs"]) for o in o_loop] == [(o["bs"], o["fs"]) for o in obs_loop]
brg_in_w = math.degrees(bearing(ctl2["T9"], ctl2["T1"]))
t_loop_b = adjust_table(o_loop, True, brg_in_w, ctl2["T1"])
t_loop_t = adjust_table(o_loop, True, brg_in_w, ctl2["T1"], method="transit")
# same rules as the stored truth: from the generator's unrounded control the coordinates must match s2_traverses.json
chk_b = adjust_table(o_loop, True, brg_in, loop[0][1][:2])
assert all(abs(l_["E"] - c[0]) < 1.5e-4 and abs(l_["N"] - c[1]) < 1.5e-4 for l_, c in zip(chk_b["legs"], res_loop_b["coords"]))
o_link = read_traverse(os.path.join(S2, "link6.gsi"))
t_link = adjust_table(o_link, False, math.degrees(bearing(ctl2["CP-A"], ctl2["CP-B"])), ctl2["CP-B"], end=ctl2["CP-C"],
                      end_brg=math.degrees(bearing(ctl2["CP-C"], ctl2["CP-D"])))
for t_ in (t_loop_b, t_loop_t, t_link):
    assert abs(t_["sum_corr_E"] + t_["eE"]) < 1e-5 and abs(t_["sum_corr_N"] + t_["eN"]) < 1e-5
shift_written = max(max(abs(l_["E"] - c[0]), abs(l_["N"] - c[1])) for l_, c in zip(t_loop_b["legs"], res_loop_b["coords"]))

# estate: 20 closed loops (5-10 stations), 2 with a planted angle error over 10"sqrt(n). Generated at session time
# (--estate-out/--estate-truth) from its own stream, so the stored outputs do not depend on whether it is written.
est_rows = []
if A.estate_out:
    rng_main, rng = rng, np.random.default_rng(20261208)
    os.makedirs(A.estate_out, exist_ok=True)
    est_ctrl, est_plant = [], {6: None, 14: None}
    for k in range(20):
        n = int(rng.integers(5, 11))
        cx_, cy_ = 4000.0 + 700 * (k % 5), 8000.0 + 700 * (k // 5)
        pts = []
        for i in range(n):
            ang = 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n
            r = 130 + rng.normal(0, 20)
            pts.append((f"E{k + 1:02d}{i + 1:02d}", (cx_ + r * math.cos(ang), cy_ + r * math.sin(ang), 20 + rng.normal(0, 1))))
        tol = 10 * math.sqrt(n)
        extra = round(tol + 12 + rng.uniform(0, 15), 1) if k in est_plant else 0.0
        traverse_files(os.path.relpath(os.path.join(A.estate_out, f"estate{k + 1:02d}.gsi"), S2), pts, closed=True, extra_ang_err_sec=extra)
        for p in (pts[0], pts[-1]):
            est_ctrl.append([f"estate{k + 1:02d}", p[0], f"{p[1][0]:.3f}", f"{p[1][1]:.3f}", f"{p[1][2]:.3f}"])
        est_plant[k] = extra
    wcsv(os.path.join(A.estate_out, "control.csv"), est_ctrl, header=["traverse", "point", "E", "N", "H"])
    ctl_e = {}
    for r_ in list(csv.reader(open(os.path.join(A.estate_out, "control.csv"))))[1:]:
        ctl_e.setdefault(r_[0], []).append((r_[1], (float(r_[2]), float(r_[3]))))
    for k in range(20):
        name = f"estate{k + 1:02d}"
        ob = read_traverse(os.path.join(A.estate_out, f"{name}.gsi"))
        (p1, c1_), (pn, cn_) = ctl_e[name]
        t_ = adjust_table(ob, True, math.degrees(bearing(cn_, c1_)), c1_)
        tol = 10 * math.sqrt(len(ob))
        ok = abs(t_["angular_misclosure_sec"]) <= tol
        assert ok == (k not in (6, 14)), (name, t_["angular_misclosure_sec"], tol)
        est_rows.append(dict(traverse=name, stations=len(ob), angular_misclosure_sec=t_["angular_misclosure_sec"],
                             tolerance_sec=round(tol, 2), linear_misclosure_m=t_["linear_misclosure_m"], ratio=t_["ratio"],
                             ratio_N=t_["ratio_N"], result="pass" if ok else "fail (not adjusted)",
                             planted_angle_error_sec=est_plant[k] or "",
                             adjusted_closing_point=f"{t_['legs'][-1]['E']:.4f} {t_['legs'][-1]['N']:.4f}" if ok else ""))
    wcsv(A.estate_truth or os.path.join(A.estate_out, "_estate_truth.csv"), est_rows)
    rng = rng_main


# QA copy 1: loop9 with one leg's distance 0.5 m long (T3-T4 forward and back pointings) -> fails 1:10 000
def rewrite_traverse(path_in, path_out, fn):
    lines_ = open(path_in, "rb").read().decode("latin-1").split("\r\n")
    cur = None
    out_ = []
    for t in lines_:
        if not t:
            out_.append(t)
            continue
        w = words_of(t)
        if 21 not in w:
            cur = w[11][7:].lstrip("0")
            out_.append(t)
            continue
        out_.append(fn(cur, w[11][7:].lstrip("0"), w, t))
    open(path_out, "w", newline="").write("\r\n".join(out_))


def longer(st, tg, w, t):
    if (st, tg) in (("T3", "T4"), ("T4", "T3")):
        return t.replace(w[31], gsi_word(31, parse_word(w[31]) + 0.5, 0, info="..1"))
    return t


rewrite_traverse(os.path.join(S2, "loop9.gsi"), os.path.join(QA, "s2_loop9_leg_0p5m_long.gsi"), longer)
t_long = adjust_table(read_traverse(os.path.join(QA, "s2_loop9_leg_0p5m_long.gsi")), True, brg_in_w, ctl2["T1"])
assert t_long["ratio_N"] < 10000 < t_loop_b["ratio_N"]

# QA copy 2: loop9 observed the other way round (T1, T9, T8 ... T2) -> clockwise BS->FS angles are EXTERIOR.
# Every pointing is the same physical pointing: Hz to the next station from the original FS readings, Hz to the
# previous station from the original BS readings; leg distances/zeniths reused (mirrored) so the reduced legs equal
# the forward file's legs exactly.
raw = {o["station"]: o for o in o_loop}
order = [o["station"] for o in o_loop]
rev = [order[0]] + order[:0:-1]
lines_r = []
for k, st in enumerate(rev):
    o = raw[st]
    nxt_rev, prv_rev = rev[(k - 1) % 9], rev[(k + 1) % 9]       # BS, FS in the reversed run
    lines_r.append(gsi_line([gsi_word(11, st, 0, text=True), gsi_word(88, 1.50, 0)]))
    for tgt, hz_src in ((nxt_rev, o["raw"][nxt_rev]), (prv_rev, o["raw"][prv_rev])):
        leg_src = raw[tgt]["raw"][st]                            # the same leg measured from the other end
        for fc_, ((hz, _, _), (_, v, sd)) in enumerate(zip(hz_src, leg_src)):
            v2 = 180.0 - v if fc_ == 0 else 540.0 - v
            lines_r.append(gsi_line([gsi_word(11, tgt, 0, text=True), gsi_word(21, hz % 360, 4), gsi_word(22, v2, 4),
                                     gsi_word(31, sd, 0, info="..1"), gsi_word(87, 1.50, 0)]))
open(os.path.join(QA, "s2_loop9_exterior.gsi"), "w", newline="").write("\r\n".join(lines_r) + "\r\n")
o_rev = read_traverse(os.path.join(QA, "s2_loop9_exterior.gsi"))
ang_rev = [((o["fs"][0] - o["bs"][0]) % 360.0) for o in o_rev]
corr_rev = -(sum(ang_rev) - 11 * 180.0) / 9
t_rev = adjust_table(o_rev, True, (brg_in_w + 180.0) - (ang_rev[0] + corr_rev) + 180.0, ctl2["T1"])
assert t_rev["angle_kind"] == "exterior"
fwd = {l_["leg"].split("-")[1]: (l_["_E"], l_["_N"]) for l_ in t_loop_b["legs"]}
revc = {l_["leg"].split("-")[1]: (l_["_E"], l_["_N"]) for l_ in t_rev["legs"]}
ext_diff = max(math.dist(fwd[p], revc[p]) for p in fwd)
assert ext_diff < 1e-6, ext_diff
jdump({"rules": "angle = Hz(FS) - Hz(BS) from the mean of faces; HD from the FS pointing; misclosure spread equally; "
                "start point and fixed bearing from the WRITTEN control.csv (T9->T1 into the loop; CP-A->CP-B, CP-C->CP-D "
                "for the link); corrections: Bowditch k = -e x leg/L, Transit k = -e x |dE|/sum|dE| (N likewise); "
                "adjusted bearing/distance = inverse of the adjusted coordinates",
       "loop9_bowditch": strip_(t_loop_b), "loop9_transit": strip_(t_loop_t), "link6_bowditch": strip_(t_link),
       "note_written_control": f"s2_traverses.json was computed from the generator's unrounded T1 (E 2155.3648); "
                               f"control.csv says 2155.365, so a tool starting from the file lands up to "
                               f"{shift_written * 1000:.2f} mm away from the stored coordinates. The coordinates above "
                               f"start from the written control and are the ones to check at +-0.1 mm.",
       "estate_batch": "generated at session time: make_traverse.py --estate-out jobs/s2/estate --estate-truth "
                       "<QA path>.csv (control.csv = first and last station of each loop; fixed bearing last->first, as "
                       "for loop9); planted failures estate07, estate15; the truth CSV has one row per traverse",
       "stretch_min_ratio": dict(threshold="1:10000", loop9=t_loop_b["ratio"], loop9_passes=True,
                                 qa_copy="qa_inputs/s2_loop9_leg_0p5m_long.gsi (T3-T4 SD +0.500 m both directions)",
                                 qa_copy_linear_misclosure_m=t_long["linear_misclosure_m"], qa_copy_ratio=t_long["ratio"],
                                 qa_copy_passes=False),
       "stretch_exterior": dict(qa_copy="qa_inputs/s2_loop9_exterior.gsi (stations T1,T9,T8..T2; same pointings)",
                                angle_sum_deg=round(sum(ang_rev), 6), expected_sum_deg=(9 + 2) * 180,
                                angular_misclosure_sec=t_rev["angular_misclosure_sec"],
                                fixed_bearing="T1->T9 from control (= reverse of T9->T1)",
                                coords_equal_loop9_within_m=float(f"{ext_diff:.1e}")),
       "stretch_adjusted_angles_loop9": dict(angles=t_loop_b["adjusted_angles"],
                                             sum_deg=t_loop_b["sum_adjusted_angles_deg"], expected=7 * 180)},
      "s2_enrich.json")


# ---------------------------------------------------------------- s3 (new): two-peg, field-book table, c&r, lengths
S3 = os.path.join(OUT, "jobs/s3")
open(os.path.join(S3, "two-peg.txt"), "w").write(
    "Two-peg test  Kilnamona  2026-04-14 08:10  digital level  (Aoife)\n"
    "Pegs A and B driven 50.000 m apart.\n"
    "\n"
    "Set-up 1: midway between the pegs (25.0 m to A, 25.0 m to B)\n"
    "  staff on A   1.432\n"
    "  staff on B   1.217\n"
    "Set-up 2: on the line of the pegs, 3.0 m behind A (3.0 m to A, 53.0 m to B)\n"
    "  staff on A   1.512\n"
    "  staff on B   1.301\n"
    "\n"
    "Tolerance (practice rule): collimation error not more than 3 mm over the 50 m between the pegs.\n")
F_ = Fraction
true_dh = F_("1.432") - F_("1.217")                  # B above A
app_dh = F_("1.512") - F_("1.301")
e_per_m = (true_dh - app_dh) / (F_(53) - F_(3))       # reading error grows e per metre of sight (line inclined)
err_50 = e_per_m * 50
two_peg = dict(true_dh_A_to_B=float(true_dh), apparent_dh=float(app_dh), collimation_mm_per_m=float(e_per_m * 1000),
               error_over_50m_mm=float(err_50 * 1000), tolerance_mm=3.0, result="fail",
               line_of_sight="inclined upwards (far reading too high)",
               corrected_far_reading_B=float(F_("1.301") - e_per_m * 53),
               corrected_far_reading_B_3dp=f"{float(F_('1.301') - e_per_m * 53):.3f}",
               corrected_near_reading_A=float(F_("1.512") - e_per_m * 3),
               rule="e = (true dH - apparent dH)/(53 - 3); corrected reading = reading - e x sight length")
assert abs(two_peg["error_over_50m_mm"] - 4.0) < 1e-9 and two_peg["corrected_far_reading_B_3dp"] == "1.297"


def read_book(kind):
    """written book -> [(point, BS, IS, FS, remark)] as Decimal/None (exact)."""
    rows_ = []
    if kind == "house":
        rr = list(csv.reader(open(os.path.join(S3, "house-book.csv"), newline="")))[2:]
        for r_ in rr:
            rows_.append((r_[0], *[Decimal(x) if x else None for x in r_[1:4]], r_[4]))
    else:
        for t in open(os.path.join(S3, "road-book.txt")).read().splitlines()[2:]:
            pid = t[:8].rstrip()
            cols = [t[9:16].strip(), t[17:24].strip(), t[25:].strip()]
            rows_.append((pid, *[Decimal(x.replace(",", ".")) if x else None for x in cols], ""))
    return rows_


def fieldbook(rows_, start_rl):
    out_, rl, prev = [], Decimal(start_rl), None
    s_bs = s_fs = s_rise = s_fall = Decimal(0)
    for pid, bs, is_, fs, rem in rows_:
        rise = fall = None
        if prev is not None and (is_ is not None or fs is not None):
            cur = is_ if is_ is not None else fs
            d = prev - cur
            rise, fall = (d, None) if d >= 0 else (None, -d)
            rl += d
            prev = cur
        if fs is not None:
            s_fs += fs
        if bs is not None:
            s_bs += bs
            prev = bs
        s_rise += rise or 0
        s_fall += fall or 0
        out_.append(dict(point=pid, BS=str(bs) if bs is not None else "", IS=str(is_) if is_ is not None else "",
                         FS=str(fs) if fs is not None else "", rise=str(rise) if rise is not None else "",
                         fall=str(fall) if fall is not None else "", RL=str(rl), remarks=rem))
    first, last = Decimal(start_rl), rl
    assert s_rise - s_fall == s_bs - s_fs == last - first
    return dict(rows=out_, sum_BS=str(s_bs), sum_FS=str(s_fs), sum_rise=str(s_rise), sum_fall=str(s_fall),
                last_minus_first=str(last - first))


fb_house = fieldbook(read_book("house"), "14.732")
fb_road = fieldbook(read_book("road"), "9.880")
assert [r_["RL"] for r_ in fb_house["rows"]] == [f"{x[1]:.3f}" for x in red1]


# sight lengths (stadia/digital level distances) for both books, in book row order
def lengths_for(rows_, total, flagged=(), river=None):
    setups_, cur = [], None
    for i, (pid, bs, is_, fs, rem) in enumerate(rows_):
        if bs is not None and is_ is None and fs is None:
            cur = dict(bs=i, mid=[], fs=None)
            setups_.append(cur)
        elif fs is not None:
            cur["fs"] = i
        else:
            cur["mid"].append(i)
    L = {}
    for k, s in enumerate(setups_, start=1):
        b = round(float(rng.uniform(40, 60)), 1)
        f = round(b + (float(rng.choice([-1, 1])) * round(float(rng.uniform(6.5, 9.0)), 1) if k in flagged
                       else round(float(rng.uniform(-3.0, 3.0)), 1)), 1)
        L[s["bs"]], L[s["fs"]] = b, f
        for i in s["mid"]:
            L[i] = round(float(rng.uniform(8, 38)), 1)
    run = sum(L[s["bs"]] + L[s["fs"]] for s in setups_)
    fix = round(total - run, 1)                         # spread over setup 1 BS/FS (keeps its balance)
    s0 = setups_[0]
    L[s0["bs"]] = round(L[s0["bs"]] + round(fix / 2, 1), 1)
    L[s0["fs"]] = round(L[s0["fs"]] + round(fix - round(fix / 2, 1), 1), 1)
    if river is not None:
        L[river] = 120.0
    assert abs(sum(L[s["bs"]] + L[s["fs"]] for s in setups_) - total) < 1e-9
    return L, setups_


hb, rb = read_book("house"), read_book("road")
L_house, su_house = lengths_for(hb, 420.0, flagged=(2, 4))
river_row = next(i for i, r_ in enumerate(rb) if r_[0] == "R4")
L_road, su_road = lengths_for(rb, 900.0, river=river_row)
sl_rows = []
for book, rows_, L in (("house-book.csv", hb, L_house), ("road-book.txt", rb, L_road)):
    for i, r_ in enumerate(rows_):
        kind = "BS" if r_[1] is not None else ("IS" if r_[2] is not None else "FS")
        sl_rows.append([book, i + 1, r_[0], kind, f"{L[i]:.1f}"])
wcsv(os.path.join(S3, "sight-lengths.csv"), sl_rows, header=["book", "row", "point", "reading", "length_m"])
balance = []
for k, s in enumerate(su_house, start=1):
    d = round(L_house[s["bs"]] - L_house[s["fs"]], 1)
    balance.append(dict(setup=k, bs_point=hb[s["bs"]][0], fs_point=hb[s["fs"]][0], bs_m=L_house[s["bs"]],
                        fs_m=L_house[s["fs"]], diff_m=d, flagged=abs(d) > 5))
assert [b["setup"] for b in balance if b["flagged"]] == [2, 4]


# closure distribution for the house book (+7 mm): by setups and by distance (stated conventions)
def distribute(rows_, red, setups_, L, mis_m):
    D = sum(L[s["bs"]] + L[s["fs"]] for s in setups_)
    cum, out_ = 0.0, []
    for k, s in enumerate(setups_, start=1):
        cum += L[s["bs"]] + L[s["fs"]]
        for i in [s["bs"]] + s["mid"] + [s["fs"]]:
            if i == s["bs"] and k > 1:
                continue
            c_set = 0.0 if i == s["bs"] else -mis_m * k / len(setups_)
            c_dst = 0.0 if i == s["bs"] else -mis_m * cum / D
            out_.append(dict(row=i + 1, point=rows_[i][0], RL_raw=red[i][1], corr_setup_mm=round(c_set * 1000, 2),
                             RL_by_setup=round(red[i][1] + c_set, 4), corr_distance_mm=round(c_dst * 1000, 2),
                             RL_by_distance=round(red[i][1] + c_dst, 4)))
    return out_


dist_house = distribute(hb, red1, su_house, L_house, (red1[-1][1] - 14.732))
cr = 0.0675 * (120.0 / 1000) ** 2
rl_r4 = next(Decimal(r_["RL"]) for r_ in fb_road["rows"] if r_["point"] == "R4")
jdump({"two_peg": two_peg,
       "fieldbook_house": fb_house, "fieldbook_road": fb_road,
       "fieldbook_note": "rise/fall between consecutive readings of a setup (IS included); a change point's repeated BS "
                         "row has no rise/fall; sum rise - sum fall = sum BS - sum FS = last RL - first RL exactly; "
                         "remarks copied byte-for-byte from house-book.csv (road book has none)",
       "sight_lengths": "jobs/s3/sight-lengths.csv (row = data row of the book, 1-based); run length house 420.0 m "
                        "(k 0.42 km), road 900.0 m (k 0.90 km), counted as sum of BS + FS lengths (IS excluded)",
       "c_and_r": dict(rule="0.0675 d^2 m (d in km), only sights over 100 m", sight="road-book.txt R4 (IS across the river) 120.0 m",
                       correction_m=round(cr, 6), correction_mm=round(cr * 1000, 2),
                       R4_RL_raw=str(rl_r4), R4_RL_corrected=round(float(rl_r4) + cr, 5),
                       other_RLs="unchanged (R4 is an intermediate sight)"),
       "house_distribution": dict(misclosure_mm=round((red1[-1][1] - 14.732) * 1000, 1),
                                  convention="by setups: points read from setup k get -mis x k/4; by distance: -mis x "
                                             "(cumulative BS+FS length to the end of that setup)/420 m, IS points take "
                                             "their setup's change-point correction; starting BM 0",
                                  rows=dist_house),
       "stretch_sight_balance_house": dict(rule="|BS - FS| > 5 m flagged", setups=balance, flagged=[2, 4])},
      "s3_enrich.json")


# ---------------------------------------------------------------- s4 (new): units, schedule, thirds, perpendicular split
rows4 = [r_ for r_ in csv.reader(open(os.path.join(OUT, "jobs/s4/considine.csv"))) if r_ and not r_[0].startswith("#")][1:]
P4 = {r_[0]: (float(r_[1]), float(r_[2])) for r_ in rows4}
names4 = [r_[0] for r_ in rows4]
poly_w = [P4[names4[-1]]] + [P4[n_] for n_ in names4[:-1]]          # P25 -> (chord) -> P1 ... P24
chord_w = math.dist(P4["P1"], P4[names4[-1]])
th_w = 2 * math.asin(chord_w / (2 * R_ARC))
seg_w = seg_area(R_ARC, th_w)
A_poly_w = abs(shoelace(poly_w))
A_whole_w = A_poly_w + seg_w
ACRE = 4046.8564224
th_c = (math.atan2(P4["P1"][1] - 8860.0, P4["P1"][0] - 5000.0) - math.atan2(P4[names4[-1]][1] - 8860.0, P4[names4[-1]][0] - 5000.0))
nrm_w = (0.0, 1.0) if abs(P4["P1"][1] - P4[names4[-1]][1]) < 1e-9 else None
assert nrm_w is not None                                             # the written chord is due E-W
c0_w = P4["P1"][1]


def north_of(poly_, y):
    return clip_halfplane(poly_, (0.0, 1.0), y)


def south_of(poly_, y):
    return clip_halfplane(poly_, (0.0, -1.0), -y)


def road_area_w(off):
    return abs(shoelace(north_of(poly_w, c0_w - off))) + seg_w


def solve_off(target):
    lo_, hi_ = 0.0, 400.0
    for _ in range(200):
        m_ = (lo_ + hi_) / 2
        if road_area_w(m_) < target:
            lo_ = m_
        else:
            hi_ = m_
    return (lo_ + hi_) / 2


off1 = solve_off(20000.0)
rem_w = A_whole_w - 20000.0
off2, off3 = solve_off(20000.0 + rem_w / 3), solve_off(20000.0 + 2 * rem_w / 3)
ys = [c0_w - off1, c0_w - off2, c0_w - off3]
parts = [south_of(north_of(poly_w, ys[1]), ys[0]), south_of(north_of(poly_w, ys[2]), ys[1]), south_of(poly_w, ys[2])]
thirds = []
for k, pp in enumerate(parts, start=1):
    ap_ = abs(shoelace(pp))
    thirds.append(dict(part=k, area_m2=round(ap_, 3), corners=[[round(x, 4), round(y, 4)] for x, y in pp]))
    assert abs(ap_ - rem_w / 3) < 1e-4
new1 = sorted([p for p in north_of(poly_w, ys[0]) if abs(p[1] - ys[0]) < 1e-6])
old_corners = json.load(open(os.path.join(TR, "s4_areas.json")))["split_parallel_to_chord"]["new_corners"]
d_2ha = max(math.dist(a, b) for a, b in zip(new1, sorted(old_corners)))


def leg_of(p):
    """the boundary leg (Pi-Pj) a new corner lies on and its distances to both ends (ties)."""
    seq = names4
    for a_n, b_n in zip(seq, seq[1:]):
        a, b = P4[a_n], P4[b_n]
        cr_ = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if abs(cr_) / math.dist(a, b) < 1e-6 and min(a[1], b[1]) - 1e-6 <= p[1] <= max(a[1], b[1]) + 1e-6:
            return dict(leg=f"{a_n}-{b_n}", to_first=round(math.dist(a, p), 4), to_second=round(math.dist(b, p), 4))
    return None


ties = [dict(corner=[round(p[0], 4), round(p[1], 4)], **leg_of(p)) for p in new1]
# gate-pillar split re-solved on the written coordinates (comparison with the stored value)
gate_w = P4["P9"]


def gate_area(theta_):
    d = (math.cos(theta_), math.sin(theta_))
    n_ = (-d[1], d[0])
    if n_[1] < 0:
        n_ = (-n_[0], -n_[1])
    part_ = clip_halfplane(poly_w, n_, n_[0] * gate_w[0] + n_[1] * gate_w[1])
    return abs(shoelace(part_)) + seg_w, part_, n_


lo_, hi_ = base - 0.6, base + 0.6
f_lo = gate_area(lo_)[0] - 20000.0
for _ in range(200):
    m_ = (lo_ + hi_) / 2
    fm = gate_area(m_)[0] - 20000.0
    if (fm > 0) == (f_lo > 0):
        lo_, f_lo = m_, fm
    else:
        hi_ = m_
_, part_g2, n_g2 = gate_area((lo_ + hi_) / 2)
far2 = [p for p in part_g2 if abs(n_g2[0] * (p[0] - gate_w[0]) + n_g2[1] * (p[1] - gate_w[1])) < 1e-6 and math.dist(p, gate_w) > 1e-6]
old_far = json.load(open(os.path.join(TR, "s4_areas.json")))["split_through_gate_P9"]["far_end"][0]
d_gate = math.dist(far2[0], old_far)
# boundary schedule
sched = []
for a_n, b_n in zip(names4, names4[1:]):
    iv = inverse(P4[a_n], P4[b_n])
    sched.append(dict(leg=f"{a_n}-{b_n}", bearing_dms=iv["bearing_dms"], bearing_deg=iv["bearing_deg"], distance=iv["hd"]))
arc_len = R_ARC * th_w
perim = sum(s_["distance"] for s_ in sched) + arc_len
perim_exact = sum(math.dist(P4[a], P4[b]) for a, b in zip(names4, names4[1:])) + arc_len
# stretch: split perpendicular to the chord at chainage 40.000 m from P1 towards P25 (dense arc polygon)
cxw = (P4["P1"][0] + P4[names4[-1]][0]) / 2
cyw = c0_w - math.sqrt(R_ARC ** 2 - (chord_w / 2) ** 2)
a0_, a1_ = math.atan2(P4[names4[-1]][1] - cyw, P4[names4[-1]][0] - cxw), math.atan2(P4["P1"][1] - cyw, P4["P1"][0] - cxw)
NARC = 20000
arcp = [(cxw + R_ARC * math.cos(a0_ + (a1_ - a0_) * j / NARC), cyw + R_ARC * math.sin(a0_ + (a1_ - a0_) * j / NARC))
        for j in range(NARC + 1)]
dense = arcp + [P4[n_] for n_ in names4[1:-1]]                       # P25 -(arc)-> P1, P2 ... P24
A_dense = abs(shoelace(dense))
x_ch = P4["P1"][0] + 40.0
west = clip_halfplane(dense, (-1.0, 0.0), -x_ch)
east = clip_halfplane(dense, (1.0, 0.0), x_ch)
Aw_, Ae_ = abs(shoelace(west)), abs(shoelace(east))
arc_pt = (x_ch, cyw + math.sqrt(R_ARC ** 2 - (x_ch - cxw) ** 2))
south_pt = [p for p in clip_halfplane(poly_w, (-1.0, 0.0), -x_ch) if abs(p[0] - x_ch) < 1e-9 and p[1] < c0_w - 1]
assert abs(A_dense - A_whole_w) < 1e-3 and abs(Aw_ + Ae_ - A_dense) < 1e-6
jdump({"computed_from": "the WRITTEN considine.csv coordinates (3 dp); arc R 140 through the written P25/P1, central "
                        "angle from the chord (2 asin(c/2R))",
       "WARNING_existing_truth": f"s4_areas.json was computed from unrounded generator coordinates. From the file a tool "
                                 f"gets whole area {A_whole_w:.3f} m2, not 50567.951 (diff {A_whole_w - 50567.951:+.3f} m2, "
                                 f"beyond the +-0.01 check). Use the values here. 2 ha corners move "
                                 f"{d_2ha * 1000:.2f} mm, gate split far end {d_gate * 1000:.2f} mm.",
       "whole_area_m2": round(A_whole_w, 3), "polygon_on_chord_m2": round(A_poly_w, 3), "segment_m2": round(seg_w, 3),
       "alt_segment_from_written_centre": dict(segment_m2=round(seg_area(R_ARC, th_c), 3), whole_m2=round(A_poly_w + seg_area(R_ARC, th_c), 3),
                                               note="central angle from the comment line's centre 5000.000 8860.000 "
                                                    "instead of the chord; accept either (+-0.01 m2 covers both only "
                                                    "if QA allows the method difference)"),
       "area_units": dict(m2=round(A_whole_w, 3), ha=round(A_whole_w / 1e4, 4), acres=round(A_whole_w / ACRE, 4),
                          acre_m2=ACRE, two_ha_piece_acres=round(20000.0 / ACRE, 4)),
       "split_2ha_parallel_written": dict(offset_from_chord_m=round(off1, 4), line_N=round(ys[0], 4),
                                         new_corners=[[round(x, 4), round(y, 4)] for x, y in new1]),
       "split_gate_P9_written": dict(far_end=[[round(x, 4), round(y, 4)] for x, y in far2]),
       "boundary_schedule": dict(straight_legs=sched, arc=dict(from_="P25", to="P1", radius=R_ARC, chord=round(chord_w, 4),
                                                               central_angle_dms=dms_txt(math.degrees(th_w), 2),
                                                               arc_length=round(arc_len, 4)),
                                 perimeter=round(perim_exact, 4)),
       "remainder_thirds": dict(remainder_m2=round(rem_w, 3), each_m2=round(rem_w / 3, 3),
                                lines_N=[round(y, 4) for y in ys[1:]], parts=thirds,
                                note="idea file says 30 567.95 / 10 189.32 (unrounded coordinates); from the file "
                                     f"{rem_w:.2f} / {rem_w / 3:.2f}"),
       "stretch_ties_2ha_corners": ties,
       "stretch_perpendicular_split": dict(chainage_from_P1_m=40.0, line_E=round(x_ch, 4), west_m2=round(Aw_, 3),
                                           east_m2=round(Ae_, 3), sum_m2=round(Aw_ + Ae_, 3),
                                           corner_on_arc=[round(arc_pt[0], 4), round(arc_pt[1], 4)],
                                           corner_south=[[round(p[0], 4), round(p[1], 4)] for p in south_pt],
                                           method="arc as 20000 chords (area error < 1e-5 m2)")},
      "s4_enrich.json")


# ---------------------------------------------------------------- s5 (new): ITM loop control, near queries, line factors
a_, f_ = 6378137.0, 1 / 298.257222101      # the s8 code above reuses a_ as a loop variable: restore GRS80 for tm_forward
def tm_inverse(E, N):
    lat, lon = lat0, lon0
    for _ in range(30):
        e0, n0 = tm_forward(lat, lon)
        h = 1e-7
        e1, n1 = tm_forward(lat + h, lon)
        e2, n2 = tm_forward(lat, lon + h)
        J = np.array([[(e1 - e0) / h, (e2 - e0) / h], [(n1 - n0) / h, (n2 - n0) / h]])
        d = np.linalg.solve(J, np.array([E - e0, N - n0]))
        lat, lon = lat + d[0], lon + d[1]
        if abs(d[0]) + abs(d[1]) < 1e-14:
            break
    return lat, lon


def k_point(lat, lon, h=1e-6):
    """point scale factor by central differences along the parallel: |d(E,N)/dlon| / (nu cos lat)."""
    ea, na = tm_forward(lat, lon + h)
    eb, nb = tm_forward(lat, lon - h)
    e2 = f_ * (2 - f_)
    nu = a_ / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    return math.hypot(ea - eb, na - nb) / (2 * h) / (nu * math.cos(lat))


def conv_point(lat, lon, h=1e-6):
    ea, na = tm_forward(lat + h, lon)
    eb, nb = tm_forward(lat - h, lon)
    return math.degrees(math.atan2(ea - eb, na - nb))


def k_grid(E, N):
    return k_point(*tm_inverse(E, N))


assert abs(k_point(math.radians(52.8433), math.radians(-8.9861)) - tp[0]["point_scale_factor"]) < 2e-8
R_CF, H_JOB = 6383000.0, 35.0
O_itm = (538400.0, 680600.0)                                       # T1 on ITM (fictional), > 3 km from the OSi list
lp_true = {pid: c for pid, c in loop}
cen = (sum(c[0] for c in lp_true.values()) / 9 - lp_true["T1"][0] + O_itm[0],
       sum(c[1] for c in lp_true.values()) / 9 - lp_true["T1"][1] + O_itm[1])
CF_loop = k_grid(*cen) * R_CF / (R_CF + H_JOB)


def to_itm(pid):
    c = lp_true[pid]
    return (O_itm[0] + CF_loop * (c[0] - lp_true["T1"][0]), O_itm[1] + CF_loop * (c[1] - lp_true["T1"][1]), c[2])


S5 = os.path.join(OUT, "jobs/s5")
wcsv(os.path.join(S5, "loop9_itm_control.csv"),
     [[p, f"{to_itm(p)[0]:.3f}", f"{to_itm(p)[1]:.3f}", f"{to_itm(p)[2]:.3f}", "loop9 control tied to ITM (GNSS, Oct 2026)"]
      for p in ("T1", "T9")], header=["point", "E", "N", "H", "source"])
ctl5 = read_control(os.path.join(S5, "loop9_itm_control.csv"))
t_itm = adjust_table(o_loop, True, math.degrees(bearing(ctl5["T9"], ctl5["T1"])), ctl5["T1"], scale=CF_loop)
itm_pts = {"T1": ctl5["T1"]}
itm_pts.update({l_["leg"].split("-")[1]: (l_["_E"], l_["_N"]) for l_ in t_itm["legs"]})
k_st = {p: k_grid(*c) for p, c in itm_pts.items()}
k_mean = sum(k_st.values()) / len(k_st)
lf = []
for o, l_ in zip(o_loop, t_itm["legs"]):
    p, q = itm_pts[o["station"]], itm_pts[o["fs_name"]]
    km = k_grid((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    ks = (k_st[o["station"]] + 4 * km + k_st[o["fs_name"]]) / 6
    hd_ell = o["fs"][2] * math.sin(math.radians(o["fs"][1])) * R_CF / (R_CF + H_JOB)
    lf.append(dict(leg=l_["leg"], k1=round(k_st[o["station"]], 10), k_mid=round(km, 10), k2=round(k_st[o["fs_name"]], 10),
                   k_line_simpson=round(ks, 10), k_job_mean=round(k_mean, 10), hd_ground=round(hd_ell / R_CF * (R_CF + H_JOB), 4),
                   grid_dist_simpson=round(hd_ell * ks, 4), grid_dist_job_mean=round(hd_ell * k_mean, 4),
                   diff_mm=round(hd_ell * (ks - k_mean) * 1000, 4)))
ctl_itm = {r_[0]: (float(r_[1]), float(r_[2])) for r_ in list(csv.reader(open(os.path.join(S5, "control_itm.csv"))))[1:]}
queries = []
for (qe, qn, rad) in ((533569.381, 677384.967, 500.0), (534100.0, 677850.0, 1000.0), (535600.0, 677400.0, 1500.0),
                      (535000.0, 677500.0, 3000.0), (538400.0, 680600.0, 500.0)):
    ds = {p: math.dist((qe, qn), c) for p, c in ctl_itm.items()}
    assert all(abs(d - rad) > 5 for d in ds.values())
    queries.append(dict(near=[qe, qn], radius=rad, frame="itm",
                        control_points_within=sorted([p for p, d in ds.items() if d <= rad], key=lambda p: ds[p]),
                        distances={p: round(d, 3) for p, d in sorted(ds.items(), key=lambda x: x[1])}))
dms_pts = []
for r_ in list(csv.reader(open(os.path.join(S5, "itm-test.csv"))))[1:]:
    la, lo = float(r_[1]), float(r_[2])
    li, loi = tm_inverse(float(r_[3]), float(r_[4]))
    dms_pts.append(dict(name=r_[0], lat_dms=dms_txt(la, 5) + " N", lon_dms=dms_txt(-lo, 5) + " W",
                        lat_from_written_EN=dms_txt(math.degrees(li), 5) + " N",
                        lon_from_written_EN=dms_txt(-math.degrees(loi), 5) + " W",
                        diff_lat_sec=round((math.degrees(li) - la) * 3600, 6), diff_lon_sec=round((math.degrees(loi) - lo) * 3600, 6)))
sched5 = []
for p, c in itm_pts.items():
    la, lo = tm_inverse(*c)
    sched5.append(dict(point=p, E=round(c[0], 4), N=round(c[1], 4), point_scale_factor=round(k_point(la, lo), 8),
                       convergence_deg=round(conv_point(la, lo), 6), convergence_dms=dms_txt(conv_point(la, lo), 1)))
jdump({"loop9_on_itm": dict(control="jobs/s5/loop9_itm_control.csv (T1, T9 on ITM; written 3 dp)",
                            rule=f"Bowditch on ITM: start T1, fixed bearing T9->T1 from that file, every HD x combined "
                                 f"factor {CF_loop:.9f} (k at the loop centroid {k_grid(*cen):.9f} x R/(R+35), "
                                 f"R 6 383 000); arc-to-chord ignored (< 0.01\" on 150 m legs)",
                            angular_misclosure_sec=t_itm["angular_misclosure_sec"], linear_misclosure_m=t_itm["linear_misclosure_m"],
                            coords={p: [round(c[0], 4), round(c[1], 4)] for p, c in itm_pts.items()}),
       "line_scale_factors": dict(rule="k_line = (k1 + 4 k_mid + k2)/6 from the ITM end/mid points; job-mean factor = "
                                       "mean of the 9 station point scale factors; grid distance = ellipsoidal HD x k; "
                                       "diff = Simpson - job-mean in mm", legs=lf, k_job_mean=round(k_mean, 10)),
       "near_queries": dict(source="jobs/s5/control_itm.csv (5 OSi control); local-ground points never returned; the "
                                   "last query is centred on loop9 T1 and returns no OSi control (T1/T9 only if the "
                                   "loop9 ITM control was imported as itm)", queries=queries),
       "stretch_grid_schedule_loop9": sched5,
       "stretch_dms_test_points": dms_pts},
      "s5_enrich.json")


# ---------------------------------------------------------------- s6 (new): redundancy, relative ellipse, scaling, MDB
def read_network(path):
    d_, s_ = [], []
    for r_ in list(csv.reader(open(path)))[1:]:
        if r_[0] == "DIR":
            v = r_[3]
            dd, rest = v.split(".")
            ang = int(dd) + int(rest[:2]) / 60 + int(rest[2:]) / 10 / 3600
            d_.append((r_[1], r_[2], math.radians(ang)))
        else:
            dist_ = float(r_[3])
            s_.append((r_[1], r_[2], dist_, 0.001 + 1.5e-6 * dist_))
    return d_, s_


def ellipse(qee, qnn, qen):
    tmp = math.sqrt((qee - qnn) ** 2 / 4 + qen ** 2)
    a2, b2 = (qee + qnn) / 2 + tmp, (qee + qnn) / 2 - tmp
    th = math.degrees(0.5 * math.atan2(2 * qen, qnn - qee)) % 180
    return math.sqrt(max(a2, 0)), math.sqrt(max(b2, 0)), th


def lsa_full(fixed, approx_, dirs_, dists_, drop=None):
    """same model as lsa() above (directions with one orientation unknown per station + distances), returning the
    matrices; final linearisation at the converged coordinates."""
    dists_ = [d for d in dists_ if not (drop and (d[0], d[1]) == drop)]
    unk = [p for p in approx_ if p not in fixed]
    stations = sorted({d[0] for d in dirs_})
    X_ = {p: list(approx_[p]) for p in approx_}
    col = {p: 2 * i for i, p in enumerate(unk)}
    ocol = {s: 2 * len(unk) + i for i, s in enumerate(stations)}
    nU = 2 * len(unk) + len(stations)
    for it in range(12):
        ori = {}
        for s in stations:
            vals = [(bearing(X_[s], X_[t]) - v) for (s2, t, v) in dirs_ if s2 == s]
            ori[s] = math.atan2(sum(math.sin(x) for x in vals), sum(math.cos(x) for x in vals))
        rows_, l_, w_, lab = [], [], [], []
        for (s, t, v) in dirs_:
            row = np.zeros(nU)
            dE, dN = X_[t][0] - X_[s][0], X_[t][1] - X_[s][1]
            d2 = dE * dE + dN * dN
            if s in col:
                row[col[s]] += -dN / d2
                row[col[s] + 1] += dE / d2
            if t in col:
                row[col[t]] += dN / d2
                row[col[t] + 1] += -dE / d2
            row[ocol[s]] = -1
            rows_.append(row)
            l_.append(((v - (bearing(X_[s], X_[t]) - ori[s]) + math.pi) % (2 * math.pi)) - math.pi)
            w_.append(1 / sig_dir ** 2)
            lab.append(("DIR", s, t, sig_dir * RHO, "sec"))
        for (a, b, v, s) in dists_:
            row = np.zeros(nU)
            dE, dN = X_[b][0] - X_[a][0], X_[b][1] - X_[a][1]
            d = math.hypot(dE, dN)
            if a in col:
                row[col[a]] -= dE / d
                row[col[a] + 1] -= dN / d
            if b in col:
                row[col[b]] += dE / d
                row[col[b] + 1] += dN / d
            rows_.append(row)
            l_.append(v - d)
            w_.append(1 / s ** 2)
            lab.append(("DIST", a, b, s * 1000, "mm"))
        Am, P_, lv = np.array(rows_), np.diag(w_), np.array(l_)
        Nm = Am.T @ P_ @ Am
        x = np.linalg.solve(Nm, Am.T @ P_ @ lv)
        for p in unk:
            X_[p][0] += x[col[p]]
            X_[p][1] += x[col[p] + 1]
        if np.max(np.abs(x[:2 * len(unk)])) < 1e-9 and it > 0:
            break
    v_ = Am @ x - lv
    dof_ = len(lv) - nU
    s02_ = float(v_ @ P_ @ v_ / dof_)
    Q_ = np.linalg.inv(Nm)
    Qvv_ = np.linalg.inv(P_) - Am @ Q_ @ Am.T
    r_ = np.diag(Qvv_ @ P_)
    return dict(X=X_, s02=s02_, dof=dof_, Q=Q_, col=col, v=v_, Qvv=Qvv_, r=r_, lab=lab, P=P_)


dirs_w, dists_w = read_network(os.path.join(OUT, "jobs/s6/dispute_network.csv"))
assert len(dirs_w) == 52 and len(dists_w) == 13
fix6 = read_control(os.path.join(OUT, "jobs/s6/fixed.csv"))
A6 = lsa_full(fix6, approx, dirs_w, dists_w)
B6 = lsa_full(fix6, approx, dirs_w, dists_w, drop=blunder)
red_rows = []
for R6, tag in ((A6, "all_65"), (B6, "without_N02-N10")):
    assert abs(R6["r"].sum() - R6["dof"]) < 1e-6 and R6["r"].min() >= -1e-12 and R6["r"].max() <= 1 + 1e-12
    for i, (typ, a, b, sig, unit) in enumerate(R6["lab"]):
        w_i = abs(R6["v"][i]) / math.sqrt(R6["Qvv"][i, i])
        v_u = R6["v"][i] * (RHO if typ == "DIR" else 1000)
        red_rows.append(dict(case=tag, type=typ, frm=a, to=b, sigma=round(sig, 4), unit=unit, residual=round(v_u, 4),
                             redundancy=round(float(R6["r"][i]), 6), std_residual=round(w_i, 3),
                             mdb=round(sig * 4.13 / math.sqrt(R6["r"][i]), 3)))
wcsv(os.path.join(TR, "s6_redundancy.csv"), red_rows)


def rel_ellipse(R6, p, q, scale=1.0):
    i, j = R6["col"][p], R6["col"][q]
    Qd = R6["Q"][i:i + 2, i:i + 2] + R6["Q"][j:j + 2, j:j + 2] - R6["Q"][i:i + 2, j:j + 2] - R6["Q"][j:j + 2, i:i + 2]
    a, b, th = ellipse(Qd[0, 0], Qd[1, 1], Qd[0, 1])
    dE, dN = R6["X"][q][0] - R6["X"][p][0], R6["X"][q][1] - R6["X"][p][1]
    u = np.array([dE, dN]) / math.hypot(dE, dN)
    sd = math.sqrt(u @ Qd @ u)
    return dict(a_mm=round(a * 1000 * scale, 3), b_mm=round(b * 1000 * scale, 3), theta_deg_from_N=round(th, 2),
                sigma_distance_mm=round(sd * 1000 * scale, 3), distance_m=round(math.hypot(dE, dN), 4))


def abs_ellipses(R6, scale=1.0):
    out_ = {}
    for p, i in R6["col"].items():
        a, b, th = ellipse(R6["Q"][i, i], R6["Q"][i + 1, i + 1], R6["Q"][i, i + 1])
        out_[p] = dict(a_mm=round(a * 1000 * scale, 3), b_mm=round(b * 1000 * scale, 3), theta_deg_from_N=round(th, 2))
    return out_


top = sorted([r_ for r_ in red_rows if r_["case"] == "all_65"], key=lambda r_: -r_["std_residual"])[:8]
old6 = json.load(open(os.path.join(TR, "s6_lsa.json")))
dcoord = max(math.dist(B6["X"][p], old6["after_removing_blunder"]["coords"][p]) for p in B6["X"])
sc = math.sqrt(B6["s02"])
jdump({"computed_from": "the WRITTEN dispute_network.csv (directions to 0.1\", distances to 0.1 mm) and fixed.csv",
       "compare_with_s6_lsa_json": dict(sigma0_sq_with_blunder=round(A6["s02"], 4), sigma0_sq_without=round(B6["s02"], 4),
                                        dof=[A6["dof"], B6["dof"]], max_coord_diff_mm=round(dcoord * 1000, 4),
                                        note="s6_lsa.json was computed from the unrounded observations; differences "
                                             "are far inside the +-0.1 mm / 0.01 checks"),
       "redundancy": dict(file="truth/s6_redundancy.csv", rule="r_i = (Qvv P)_ii; sum r_i = dof",
                          sum_all_65=round(float(A6["r"].sum()), 9), dof_all_65=A6["dof"],
                          sum_without_blunder=round(float(B6["r"].sum()), 9), dof_without_blunder=B6["dof"],
                          min_r=round(float(A6["r"].min()), 6), max_r=round(float(A6["r"].max()), 6)),
       "relative_ellipse_N05_N06": dict(a_priori_1sigma_without_blunder=rel_ellipse(B6, "N05", "N06"),
                                        a_priori_1sigma_with_blunder=rel_ellipse(A6, "N05", "N06"),
                                        a_posteriori_without_blunder=rel_ellipse(B6, "N05", "N06", sc)),
       "a_posteriori_scaling": dict(rule="ellipse x sqrt(sigma0^2) (blunder removed)", sigma0_sq=round(B6["s02"], 6),
                                    factor=round(sc, 6), a_priori=abs_ellipses(B6), a_posteriori=abs_ellipses(B6, sc)),
       "stretch_mdb": "column mdb in truth/s6_redundancy.csv = sigma x 4.13 / sqrt(r) (sec for directions, mm for distances)",
       "stretch_drop_N02_N10": dict(sigma0_sq=round(B6["s02"], 4), dof=B6["dof"]),
       "stretch_sorted_residuals_with_blunder": top},
      "s6_enrich.json")


# ---------------------------------------------------------------- s7 (new): check-command truth, Topcon reduce, setups
import re
S7 = os.path.join(OUT, "jobs/s7")
GSI16_WORD = re.compile(r"^\d{2}[0-9.]{4}[+-][0-9A-Za-z]{16}$")


def check_gsi(fn):
    raw = open(os.path.join(S7, fn), "rb").read()
    parts_ = raw.split(b"\r\n")
    ends_crlf = raw.endswith(b"\r\n")
    used, skipped, warns, n_obs = [], [], [], 0
    for i, b in enumerate(parts_, start=1):
        if i == len(parts_) and ends_crlf:
            break                                            # nothing after the last CRLF
        t = b.decode("latin-1")
        if "\x00" in t:
            warns.append(f"{fn}:{i}: {t.count(chr(0))} NUL bytes removed (card corruption), line kept")
            t = t.replace("\x00", "")
        if not t.strip():
            continue
        ws = t.lstrip("*").split()
        ok_ = t.startswith("*") and ws and all(GSI16_WORD.match(w) for w in ws)
        last_no_crlf = (i == len(parts_) and not ends_crlf)
        if ok_ and not last_no_crlf:
            used.append(i)
            n_obs += any(w.startswith("21") for w in ws)
        else:
            skipped.append(i)
            warns.append(f"{fn}:{i}: " + ("file ends inside this line (partial), skipped" if last_no_crlf
                                          else "line cut off mid-word, skipped"))
    return dict(file=fn, format="GSI-16", lines_used=len(used), lines_skipped=skipped, observations=n_obs, warnings=warns)


def ddd_mmss(s):
    d, r_ = s.split(".")
    return int(d) + int(r_[:2]) / 60 + int(r_[2:4]) / 3600


top_rows, top_setups, check_rows = [], {}, []
for k in range(4):
    fn = f"crusoe{k + 1}.raw"
    txt = open(os.path.join(S7, fn), newline="").read().split("\r\n")
    feet, ih, th, pt, n_l, n_obs = False, None, None, None, 0, 0
    seen = set()
    setups_ = []
    for i, t in enumerate(txt, start=1):
        if not t.strip():
            continue
        n_l += 1
        tag, _, rest = t.partition(" ")
        f_ = [x.strip() for x in rest.split(",")]
        if tag == "UNITS":
            feet = f_[0] == "F"
        elif tag == "STN":
            ih = float(f_[1])
            setups_.append(dict(station=f_[0], code=f_[2], stn_line=i, ih_file=f_[1],
                                ih_m=round(ih * 0.3048 if feet else ih, 4), first_line=i, last_line=i))
        elif tag in ("SS", "BS"):
            pt, th = f_[0], float(f_[1])
        if setups_:
            setups_[-1]["last_line"] = i
        if tag == "SD":
            n_obs += 1
            hz, v, sd = ddd_mmss(f_[0]), ddd_mmss(f_[1]), float(f_[2])
            fac_i, fac_u = (0.3048, 1200 / 3937) if feet else (1.0, 1.0)
            key = (pt, f_[0], f_[1])
            top_rows.append(dict(file=fn, line=i, pt=pt, hz_deg=round(hz, 8), v_deg=round(v, 8), sd_file=f_[2],
                                 units="feet" if feet else "metres", sd_m=round(sd * fac_i, 5),
                                 sd_m_us_survey=round(sd * fac_u, 5), hd_m=round(sd * fac_i * math.sin(math.radians(v)), 5),
                                 hd_m_us_survey=round(sd * fac_u * math.sin(math.radians(v)), 5),
                                 ih_m=round(ih * fac_i, 4), th_m=round(th * fac_i, 4),
                                 duplicate_of_previous=key in seen))
            seen.add(key)
    top_setups[fn] = setups_
    check_rows.append(dict(file=fn, format="Topcon GTS-7", lines_used=n_l, lines_skipped=[], observations=n_obs,
                           warnings=[]))
for fn in ("farm-card-damaged.gsi", "farm-card-short.gsi", "house-card-nul.gsi"):
    check_rows.append(check_gsi(fn))
wcsv(os.path.join(TR, "s7_topcon_reduced.csv"), top_rows)
# crusoe1: reduced HD vs the true geometry (station 1000 at E 1000 N 5000)
tt = [r_ for r_ in top_truth if r_["file"] == "crusoe1.raw"]
hd_true = {r_["pt"]: math.dist((1000.0, 5000.0), (r_["E"], r_["N"])) for r_ in tt}
c1_err = max(abs(r_["hd_m"] - hd_true[r_["pt"]]) for r_ in top_rows if r_["file"] == "crusoe1.raw")
jdump({"check_command": dict(rows=check_rows, files=len(check_rows),
                             rule="lines_used = non-empty lines parsed; GSI words must match WI(2) info(4) sign data(16); "
                                  "a final line without CRLF is partial; NUL runs are stripped with a warning and the "
                                  "line kept; exit non-zero when any file has a warning; no output files"),
       "topcon_reduce": dict(file="truth/s7_topcon_reduced.csv", note="one row per SD record incl. the duplicated D4 "
                             "(flagged); international foot 0.3048 m, US survey foot 1200/3937 m (crusoe3 only); HD = "
                             "SD sin V; ih/th from the STN/SS lines in force", crusoe1_max_hd_error_vs_true_geometry_m=round(c1_err, 5)),
       "strict_mode": "farm-card-damaged.gsi, farm-card-short.gsi, house-card-nul.gsi each refused with the file:line "
                      "of their first warning (see check_command.rows[].warnings[0]); the Topcon files pass",
       "stretch_setups": top_setups},
      "s7_enrich.json")


# ---------------------------------------------------------------- s8 (new): outlines, spot heights, split volumes, TIN ref
S8 = os.path.join(OUT, "jobs/s8")
open(os.path.join(S8, "outlines.txt"), "w").write(
    "outlines from the builder (E,N), together they make up the slab + driveway rectangle in slab.txt\n"
    "slab: 2010,3005 2028,3005 2028,3035 2010,3035  design level 13.000 (flat)\n"
    "driveway: 2028,3005 2050,3005 2050,3035 2028,3035  design level 13.000 (flat)\n"
    "driveway option B (builder's alternative): 13.000 at N 3035.000 falling 1 in 40 towards N 3005.000 (12.250)\n")
site = [(r_[0], float(r_[1]) - 2000.0, float(r_[2]) - 3000.0, float(r_[3]))
        for r_ in list(csv.reader(open(os.path.join(S8, "site_points.csv"))))[1:]]
SX = np.array([s[1] for s in site])
SY = np.array([s[2] for s in site])
SZ = np.array([s[3] for s in site])


def delaunay(xs_, ys_):
    """Bowyer-Watson (reference implementation, no geometry packages). returns CCW triangles (index triples)."""
    pts_ = list(zip(xs_, ys_)) + [(-1e4, -1e4), (1e4, -1e4), (0.0, 1e4)]
    n_ = len(xs_)

    def cc_(t):
        (ax, ay), (bx, by), (cx_, cy_) = (pts_[j] for j in t)
        d = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
        ux = ((ax * ax + ay * ay) * (by - cy_) + (bx * bx + by * by) * (cy_ - ay) + (cx_ * cx_ + cy_ * cy_) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx_ - bx) + (bx * bx + by * by) * (ax - cx_) + (cx_ * cx_ + cy_ * cy_) * (bx - ax)) / d
        return ux, uy, (ax - ux) ** 2 + (ay - uy) ** 2
    tris_ = {(n_, n_ + 1, n_ + 2): cc_((n_, n_ + 1, n_ + 2))}
    for i in range(n_):
        x, y = pts_[i]
        bad = [t for t, c in tris_.items() if (x - c[0]) ** 2 + (y - c[1]) ** 2 < c[2] * (1 - 1e-12)]
        cnt = {}
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                cnt[e] = cnt.get(e, 0) + 1
                cnt[(e[1], e[0])] = cnt.get((e[1], e[0]), 0) + 1
            del tris_[t]
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if cnt[e] == 1:
                    nt = (e[0], e[1], i)
                    tris_[nt] = cc_(nt)
    return [t for t in tris_ if max(t) < n_]


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def crosses(p, q, u, v):
    P_ = lambda i: (SX[i], SY[i])
    return (orient(P_(p), P_(q), P_(u)) * orient(P_(p), P_(q), P_(v)) < 0 and
            orient(P_(u), P_(v), P_(p)) * orient(P_(u), P_(v), P_(q)) < 0)


def enforce(tris_, segs):
    """constraint recovery by edge flips (Sloan); the breaklines become triangle edges."""
    tris_ = [list(t) for t in tris_]
    for p, q in segs:
        for _ in range(10000):
            edges_ = {}
            for k, t in enumerate(tris_):
                for j in range(3):
                    edges_.setdefault(frozenset((t[j], t[(j + 1) % 3])), []).append(k)
            if frozenset((p, q)) in edges_:
                break
            flipped = False
            for e, ks in edges_.items():
                if len(ks) != 2 or p in e or q in e:
                    continue
                u, v = tuple(e)
                if not crosses(p, q, u, v):
                    continue
                t1, t2 = tris_[ks[0]], tris_[ks[1]]
                w1 = next(j for j in t1 if j not in e)
                w2 = next(j for j in t2 if j not in e)
                if not crosses(w1, w2, u, v):
                    continue                                     # quad not convex, try another crossing edge
                a_, b_ = (w1, u, w2), (w1, w2, v)
                pt_ = lambda i: (SX[i], SY[i])
                tris_[ks[0]] = list(a_) if orient(*map(pt_, a_)) > 0 else [w1, w2, u]
                tris_[ks[1]] = list(b_) if orient(*map(pt_, b_)) > 0 else [w1, v, w2]
                flipped = True
                break
            assert flipped, (p, q)
    return [tuple(t) for t in tris_]


T0 = delaunay(list(SX), list(SY))
kerb_ids = sorted([i for i in range(len(site)) if SX[i] == 30.0], key=lambda i: SY[i])
ditch_ids = sorted([i for i in range(len(site)) if SY[i] == 18.0], key=lambda i: SX[i])
segs8 = list(zip(kerb_ids, kerb_ids[1:])) + list(zip(ditch_ids, ditch_ids[1:]))
TC = enforce(T0, segs8)


def n_cross(tris_):
    E_ = {frozenset((t[j], t[(j + 1) % 3])) for t in tris_ for j in range(3)}
    return sum(1 for e in E_ for (p, q) in segs8 if not (set(e) & {p, q}) and crosses(p, q, *tuple(e)))


assert n_cross(TC) == 0
assert abs(sum(abs(orient((SX[a], SY[a]), (SX[b], SY[b]), (SX[c], SY[c]))) / 2 for a, b, c in TC) - 2400.0) < 1e-6


def tin_volumes(tris_, x0, x1, y0, y1, design, step=0.05):
    """cut/fill of the TIN against design(x, y) over [x0,x1]x[y0,y1] by midpoint sampling."""
    gx = np.arange(x0 + step / 2, x1, step)
    gy = np.arange(y0 + step / 2, y1, step)
    GX, GY = np.meshgrid(gx, gy)
    Z = np.full(GX.shape, np.nan)
    for a, b, c in tris_:
        xa, ya, xb, yb, xc, yc = SX[a], SY[a], SX[b], SY[b], SX[c], SY[c]
        i0 = max(int(math.floor((min(xa, xb, xc) - gx[0]) / step)), 0)
        i1 = min(int(math.ceil((max(xa, xb, xc) - gx[0]) / step)) + 1, len(gx))
        j0 = max(int(math.floor((min(ya, yb, yc) - gy[0]) / step)), 0)
        j1 = min(int(math.ceil((max(ya, yb, yc) - gy[0]) / step)) + 1, len(gy))
        if i0 >= i1 or j0 >= j1:
            continue
        px, py = GX[j0:j1, i0:i1], GY[j0:j1, i0:i1]
        det = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
        l1 = ((yb - yc) * (px - xc) + (xc - xb) * (py - yc)) / det
        l2 = ((yc - ya) * (px - xc) + (xa - xc) * (py - yc)) / det
        l3 = 1 - l1 - l2
        ins = (l1 >= -1e-12) & (l2 >= -1e-12) & (l3 >= -1e-12)
        sub = Z[j0:j1, i0:i1]
        sub[ins] = (l1 * SZ[a] + l2 * SZ[b] + l3 * SZ[c])[ins]
    assert not np.isnan(Z).any()
    dz = Z - design(GX, GY)
    return float(dz[dz > 0].sum() * step * step), float(-dz[dz < 0].sum() * step * step)


def ground_v(x, y):
    z = np.where(x < 30, 12.9 + 0.012 * x + 0.006 * y, 12.55 + 0.004 * x + 0.010 * y)
    return z - np.where(y < 18, 0.35 * (18 - y) / 18, 0.0)


def true_volumes(x0, x1, y0, y1, design, step=0.01):
    cut_ = fill_ = 0.0
    gx = np.arange(x0 + step / 2, x1, step)
    for yv in np.arange(y0 + step / 2, y1, step):
        dz = ground_v(gx, np.full_like(gx, yv)) - design(gx, yv)
        cut_ += float(dz[dz > 0].sum()) * step * step
        fill_ += float(-dz[dz < 0].sum()) * step * step
    return cut_, fill_


flat = lambda x, y: 13.0 + 0 * x
fall = lambda x, y: 13.0 - (35.0 - y) / 40.0 + 0 * x
vol = {}
for nm, (x0, x1), dsg in (("slab", (10, 28), flat), ("driveway", (28, 50), flat), ("combined", (10, 50), flat),
                         ("driveway_option_B_1in40", (28, 50), fall)):
    tc, tf = true_volumes(x0, x1, 5, 35, dsg)
    cc, cf = tin_volumes(TC, x0, x1, 5, 35, dsg)
    dc, df = tin_volumes(T0, x0, x1, 5, 35, dsg)
    vol[nm] = dict(true_surface_cut_m3=round(tc, 2), true_surface_fill_m3=round(tf, 2),
                   tin_breaklines_cut_m3=round(cc, 2), tin_breaklines_fill_m3=round(cf, 2),
                   tin_plain_delaunay_cut_m3=round(dc, 2), tin_plain_delaunay_fill_m3=round(df, 2))
assert abs(vol["slab"]["true_surface_cut_m3"] + vol["driveway"]["true_surface_cut_m3"] - vol["combined"]["true_surface_cut_m3"]) < 0.02


def tin_at(tris_, x, y):
    for a, b, c in tris_:
        xa, ya, xb, yb, xc, yc = SX[a], SY[a], SX[b], SY[b], SX[c], SY[c]
        det = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
        l1 = ((yb - yc) * (x - xc) + (xc - xb) * (y - yc)) / det
        l2 = ((yc - ya) * (x - xc) + (xa - xc) * (y - yc)) / det
        if min(l1, l2, 1 - l1 - l2) >= -1e-12:
            return l1 * SZ[a] + l2 * SZ[b] + (1 - l1 - l2) * SZ[c], (a, b, c)
    return None, None


def same_facet(t):
    left = [SX[j] < 30 for j in t]
    south = [SY[j] < 18 for j in t if SY[j] != 18.0]
    north = [SY[j] > 18 for j in t if SY[j] != 18.0]
    return (all(left) or not any(left)) and (all(south) or all(north))


spots = []
while len(spots) < 10:
    x, y = float(rng.uniform(1, 59)), float(rng.uniform(1, 39))
    if abs(x - 30) < 4 or abs(y - 18) < 4:
        continue
    z_t, t = tin_at(TC, x, y)
    if not same_facet(t):
        continue
    z_true = float(ground_v(np.array(x), np.array(y)))
    assert abs(z_t - z_true) < 0.001
    spots.append(dict(E=round(2000 + x, 3), N=round(3000 + y, 3), H_true_surface=round(z_true, 4), H_tin=round(z_t, 4)))
# s9 stretch: finished floor level pegs
open(os.path.join(OUT, "jobs/s9/ffl.txt"), "w").write("finished floor level (house slab) 13.150\n")
ffl = []
for i, c in enumerate(corners):
    x, y = c[0] - 2000, c[1] - 3000
    z_true = float(ground_v(np.array(x), np.array(y)))
    z_t, t = tin_at(TC, x, y)
    ffl.append(dict(pt=f"HC{i + 1}", H_true_surface=round(z_true, 4), H_tin=round(z_t, 4), same_facet_triangle=same_facet(t),
                    ffl_minus_true=round(13.15 - z_true, 4), ffl_minus_tin=round(13.15 - z_t, 4)))
jdump({"WARNING_existing_volumes": "the kerb (E 2030) is a 0.43-0.59 m STEP in the generator surface but the kerb "
                                  "points carry only the low (east) side, so no TIN from site_points.csv can reproduce "
                                  "the fine-integration figures 131.51/95.67 (s8_volumes.json): a breakline TIN gives "
                                  f"{vol['combined']['tin_breaklines_cut_m3']}/{vol['combined']['tin_breaklines_fill_m3']}"
                                  f", plain Delaunay {vol['combined']['tin_plain_delaunay_cut_m3']}/"
                                  f"{vol['combined']['tin_plain_delaunay_fill_m3']}. Check TIN volumes against the "
                                  "tin_breaklines_* numbers below (any breakline TIN differs only in the strip west of "
                                  "the kerb; tolerance should be wider than 0.5 % there).",
       "outlines": "jobs/s8/outlines.txt: slab E 2010-2028, driveway E 2028-2050, both N 3005-3035, design 13.000",
       "volumes": vol,
       "tin_reference": dict(method="Bowyer-Watson Delaunay + breakline recovery by edge flips (kerb E 2030, ditch N "
                                    "3018 as constrained edges); volumes by 0.05 m midpoint sampling",
                             triangles=len(TC), plain_delaunay_edges_crossing_breaklines=n_cross(T0)),
       "spot_heights": dict(points=spots, rule="QA points >= 4 m from kerb and ditch, inside a triangle whose "
                                              "vertices lie on one planar facet, so any TIN = the plane +-0.5 mm",
                            outside_hull_example=[2065.0, 3020.0]),
       "stretch_contours": "surface: z = 12.9 + 0.012x + 0.006y (x < 30) else 12.55 + 0.004x + 0.010y, minus "
                           "0.35(18 - y)/18 when y < 18 (x = E - 2000, y = N - 3000)",
       "stretch_driveway_1in40": vol["driveway_option_B_1in40"],
       "s9_stretch_ffl": dict(ffl=13.15, file="jobs/s9/ffl.txt", corners=ffl)},
      "s8_enrich.json")


# ---------------------------------------------------------------- s9 (new): offset pegs, free station
S9 = os.path.join(OUT, "jobs/s9")
dp9 = [(r_[0], (float(r_[1]), float(r_[2]))) for r_ in list(csv.reader(open(os.path.join(S9, "design_points.csv"))))[1:]]
st_rows = open(os.path.join(S9, "station.txt")).read().split("\n")
st9w = tuple(float(x) for x in st_rows[0].split()[2:4])
bs9w = tuple(float(x) for x in st_rows[1].split()[2:4])
house_c = [c for n_, c in dp9[:4]]


def stake(stn_, ori_deg, p):
    b = math.degrees(bearing(stn_, p))
    t = (b - ori_deg) % 360.0
    return dict(turn_deg=round(t, 7), turn_dms=dms_txt(t, 2), turn_gon=round(t / 0.9, 6), hd=round(math.dist(stn_, p), 4))


b0w = math.degrees(bearing(st9w, bs9w))
pegs = []
for i in range(4):
    c = house_c[i]
    for nb in (house_c[(i - 1) % 4], house_c[(i + 1) % 4]):      # the two wall lines through this corner
        u = ((c[0] - nb[0]) / math.dist(c, nb), (c[1] - nb[1]) / math.dist(c, nb))
        p = (c[0] + 2.0 * u[0], c[1] + 2.0 * u[1])
        side = "W" if u[0] < -0.5 else "E" if u[0] > 0.5 else "S" if u[1] < 0 else "N"
        pegs.append(dict(corner=f"HC{i + 1}", peg=f"HC{i + 1}-{side}", E=round(p[0], 4), N=round(p[1], 4),
                         **stake(st9w, b0w, p)))
# free station: Hz (gon) and HD from an unknown set-up to 3 known pegs
fs_true = (2009.437, 2995.215)
known = [("ST1", st9w), ("BS1", bs9w), ("PG3", (2036.500, 3046.250))]
ori_true = float(rng.uniform(0, 2 * math.pi))
fs_rows = []
for nm, c in known:
    hz = (bearing(fs_true, c) - ori_true + rng.normal(0, 1.0) / RHO) % (2 * math.pi)
    d = math.dist(fs_true, c)
    hd = d + rng.normal(0, 0.001 + 1.5e-6 * d)
    fs_rows.append([nm, f"{c[0]:.3f}", f"{c[1]:.3f}", f"{hz / math.pi * 200.0:.5f}", f"{hd:.4f}"])
with open(os.path.join(S9, "free_station.csv"), "w", newline="") as f:
    f.write("# free station FS1, Aoife 2026-05-06: Hz in gon (face left), HD in metres; peg coordinates from the job\n")
    w = csv.writer(f)
    w.writerow(["peg", "E", "N", "Hz_gon", "HD_m"])
    w.writerows(fs_rows)
obs9 = [(r_[0], (float(r_[1]), float(r_[2])), float(r_[3]) / 200.0 * math.pi, float(r_[4]))
        for r_ in list(csv.reader(open(os.path.join(S9, "free_station.csv"))))[2:]]
# least squares: unknowns E, N, orientation; weights 1" directions, 1 mm + 1.5 ppm distances (reference)
X9 = np.array([sum(c[0] for _, c, _, _ in obs9) / 3, sum(c[1] for _, c, _, _ in obs9) / 3, 0.0])
X9[2] = (bearing(X9[:2], obs9[0][1]) - obs9[0][2]) % (2 * math.pi)
for _ in range(30):
    Am, lv, wv = [], [], []
    for nm, c, hz, hd in obs9:
        dE, dN = c[0] - X9[0], c[1] - X9[1]
        d2 = dE * dE + dN * dN
        d = math.sqrt(d2)
        Am.append([-dN / d2, dE / d2, -1.0])
        lv.append(((hz - (bearing(X9[:2], c) - X9[2]) + math.pi) % (2 * math.pi)) - math.pi)
        wv.append(1 / (1.0 / RHO) ** 2)
        Am.append([-dE / d, -dN / d, 0.0])
        lv.append(hd - d)
        wv.append(1 / (0.001 + 1.5e-6 * hd) ** 2)
    Am, lv, Pm = np.array(Am), np.array(lv), np.diag(wv)
    dx = np.linalg.solve(Am.T @ Pm @ Am, Am.T @ Pm @ lv)
    X9 = X9 + dx
    if np.max(np.abs(dx[:2])) < 1e-10:
        break
vres = Am @ dx - lv
res9 = []
for k, (nm, c, hz, hd) in enumerate(obs9):
    d = math.dist(X9[:2], c)
    res9.append(dict(peg=nm, dir_residual_sec=round(vres[2 * k] * RHO, 3), lateral_mm=round(vres[2 * k] * d * 1000, 2),
                     dist_residual_mm=round(vres[2 * k + 1] * 1000, 2)))
fs_est = (float(X9[0]), float(X9[1]))
ori_deg = math.degrees(X9[2]) % 360.0
assert math.dist(fs_est, fs_true) < 0.003
stake_free = [dict(pt=n_, **stake(fs_est, ori_deg, c)) for n_, c in dp9]
jdump({"offset_pegs": dict(rule="2.000 m beyond each corner along both wall lines through it; turn angle clockwise "
                                "from the backsight BS1 at ST1, HD from ST1 (station.txt)", pegs=pegs),
       "free_station": dict(file="jobs/s9/free_station.csv", true_station=list(fs_true),
                            true_orientation_deg=round(math.degrees(ori_true), 6),
                            lsq_station=[round(fs_est[0], 4), round(fs_est[1], 4)],
                            lsq_orientation_deg=round(ori_deg, 7), lsq_orientation_gon=round(ori_deg / 0.9, 6),
                            lsq_minus_true_mm=round(math.dist(fs_est, fs_true) * 1000, 2),
                            rule="least squares on E, N, orientation; weights 1\" (Hz) and 1 mm + 1.5 ppm (HD); "
                                 "check the station against lsq_station +-1 mm (true_station is within "
                                 f"{math.dist(fs_est, fs_true) * 1000:.1f} mm)",
                            residuals=res9,
                            stakeout_from_free_station="Hz to set = bearing(FS1 -> point) - orientation",
                            stakeout=stake_free)},
      "s9_enrich.json")

# ---------------------------------------------------------------- s10 (new): OSi revision of the register's control
S10 = os.path.join(OUT, "jobs/s10")
old_ctl = {r_[0]: (float(r_[1]), float(r_[2]), r_[3]) for r_ in list(csv.reader(open(os.path.join(S5, "control_itm.csv"))))[1:]}
for r_ in list(csv.reader(open(os.path.join(S5, "loop9_itm_control.csv"))))[1:]:
    old_ctl[r_[0]] = (float(r_[1]), float(r_[2]), r_[3])
shift10 = {"CP-ENN-02": (0.023, -0.031), "CP-QUIN-07": (-0.017, 0.012), "T9": (0.028, 0.019)}
with open(os.path.join(S10, "osi_revised_control.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "E", "N", "H_OD", "revision_date", "note"])
    for p, (e, n_, h) in old_ctl.items():
        dE, dN = shift10.get(p, (0.0, 0.0))
        w.writerow([p, f"{e + dE:.3f}", f"{n_ + dN:.3f}", h, "2026-11-02", "re-issued after Ennis resurvey 2026"])
new_ctl = {r_[0]: (float(r_[1]), float(r_[2])) for r_ in list(csv.reader(open(os.path.join(S10, "osi_revised_control.csv"))))[1:]}
hist = {}
for p in old_ctl:
    dE, dN = new_ctl[p][0] - old_ctl[p][0], new_ctl[p][1] - old_ctl[p][1]
    hist[p] = dict(revised=bool(abs(dE) + abs(dN) > 1e-9), dE_mm=round(dE * 1000, 1), dN_mm=round(dN * 1000, 1),
                   radial_mm=round(math.hypot(dE, dN) * 1000, 1), versions=2 if abs(dE) + abs(dN) > 1e-9 else 1)
t_new = adjust_table(o_loop, True, math.degrees(bearing(new_ctl["T9"], new_ctl["T1"])), new_ctl["T1"], scale=CF_loop)
new_pts = {"T1": new_ctl["T1"]}
new_pts.update({l_["leg"].split("-")[1]: (l_["_E"], l_["_N"]) for l_ in t_new["legs"]})
rev10 = {p: dict(old=[round(itm_pts[p][0], 4), round(itm_pts[p][1], 4)], new=[round(new_pts[p][0], 4), round(new_pts[p][1], 4)],
                 dE_mm=round((new_pts[p][0] - itm_pts[p][0]) * 1000, 2), dN_mm=round((new_pts[p][1] - itm_pts[p][1]) * 1000, 2))
         for p in itm_pts}
jdump({"revision_file": "jobs/s10/osi_revised_control.csv: the full control list as re-issued (all 7 points, date "
                        "2026-11-02); only 3 values actually changed",
       "history": hist,
       "history_rule": "version 1 = the s5 import (control_itm.csv / loop9_itm_control.csv), version 2 only where a "
                       "value changed; shift = revised - old",
       "loop9_revision": dict(rule="same as s5_enrich loop9_on_itm (Bowditch on ITM, combined factor), on the revised "
                                   "T1/T9; the original revision stays as delivered", points=rev10,
                              angular_misclosure_sec=t_new["angular_misclosure_sec"]),
       "county_network": "gen_network200.py --qa-reference <file>: reference adjustments on fixed.csv and "
                         "fixed_revised.csv (sigma0^2, dof, worst standardised residual, largest ellipse, coords)"},
      "s10_enrich.json")
print("traverse enrichment done:", json.dumps({"estate_fail": [r_["traverse"] for r_ in est_rows if r_["result"] != "pass"] or "not written",
                                               "area_written": round(A_whole_w, 3), "s02": [round(A6["s02"], 4), round(B6["s02"], 4)],
                                               "tin_cut_fill": [vol["combined"]["tin_breaklines_cut_m3"], vol["combined"]["tin_breaklines_fill_m3"]]}))
