#!/usr/bin/env python3
"""Kenji's occ/ folder for occtime (ranked-occultation-clock-reconciliation) + truth. Stdlib only, deterministic.

  python3 -I gen/occgen.py --seed 1114 --out samples --truth truth --check-inputs check_inputs

One invented asteroid occultation on 2026-11-14 seen by ten invented stations in Hokkaido. Each recording is simulated
from the true UTC of every exposure: the star's flux with the square-well event integrated over the exposure, a 1PPS
GPS LED that is lit for the first 100 ms of every UTC second (only while the observer had it switched on), noise and
scintillation, then written with the station's own clock (VTI/GPS = UTC, a PC clock with offset and drift, an NTP
step, GPS time scale in FITS, a free-running 1PPS, a dropped frame, a trimmed file). Truth is what the clocks really
did and when the star really disappeared and reappeared.
"""
import argparse
import csv
import datetime as dt
import json
import math
import random
import struct
from pathlib import Path

EPOCH = dt.datetime(2026, 11, 14, 0, 0, 0)
GPS_UTC = 18.0                      # GPS - UTC in 2026 (no leap second since 2017)
LED_ON = 0.100
DT_TRUE = 1.85                      # shadow arrives 1.85 s later than Occult's prediction


def hms(t, nd=4):
    """seconds since EPOCH -> HH:MM:SS.ffff"""
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t - h * 3600 - m * 60
    return f"{h:02d}:{m:02d}:{s:0{3 + nd}.{nd}f}"


def iso(t, nd=4):
    return "2026-11-14T" + hms(t, nd)


def overlap(a, b, c, d):
    return max(0.0, min(b, d) - max(a, c))


def led_frac(t0, e):
    """fraction of exposure [t0, t0+e) during which the LED (on for [S, S+0.1) each UTC second) is lit"""
    tot = 0.0
    for s in range(int(math.floor(t0)) - 1, int(math.floor(t0 + e)) + 1):
        tot += overlap(t0, t0 + e, s, s + LED_ON)
    return tot / e


def star_frac(t0, e, D, R):
    """fraction of the exposure the star is visible"""
    return 1.0 - overlap(t0, t0 + e, D, R) / e


def simulate(rng, start, n, fps, D, R, led_spans, star=1800.0, bg=420.0, noise=28.0, scint=0.02, exp=None):
    e = exp or 1.0 / fps
    frames = []
    sc = 0.0
    for k in range(n):
        t = start + k / fps
        sc = 0.9 * sc + rng.gauss(0, scint)
        on = any(a <= t <= b for a, b in led_spans)
        lf = led_frac(t, e) if on else 0.0
        sig = star * star_frac(t, e, D, R) * (1 + sc) + rng.gauss(0, noise)
        frames.append({"k": k, "t": t, "target": sig, "bg": bg + rng.gauss(0, 3), "led": 3200.0 * lf + rng.gauss(0, 15),
                       "ledf": lf})
    return frames


def flashes(frames, fps):
    """true marker list: (frame index of onset, UTC second, fraction in onset frame)"""
    out = []
    for i in range(1, len(frames)):
        if frames[i]["ledf"] > 0 and frames[i - 1]["ledf"] == 0:
            out.append((frames[i]["k"], math.ceil(frames[i]["t"] - 1e-9) if frames[i]["ledf"] < 1 - 1e-9 else round(frames[i]["t"]),
                        frames[i]["ledf"]))
    return out


PYMOVIE_HDR = ["FrameNum", "timeInfo", "signal-target", "appsum-target", "avgbkg-target", "stdbkg-target", "nmaskpx-target",
               "signal-led", "appsum-led", "avgbkg-led", "stdbkg-led", "nmaskpx-led"]


def write_pymovie(path, frames, src, stamp=None, framenum0=0, drop=None, dup=None):
    with open(path, "w", newline="") as fh:
        fh.write("# PyMovie Version 3.8.1\n")
        fh.write(f"# source: {src}\n")
        fh.write("# date at run: 2026-11-15 09:12:44\n")
        fh.write("# aperture: target r=5.3 (static mask), led r=4.0\n")
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(PYMOVIE_HDR)
        n = framenum0
        for f in frames:
            if drop is not None and f["k"] in drop:
                continue                                 # the AVI simply lacks the frame: numbering stays continuous
            ti = f"[{hms(stamp(f['t']))}]" if stamp else ""
            row = [f"{n:.2f}", ti, f"{f['target']:.2f}", f"{f['target'] + 37 * f['bg']:.2f}", f"{f['bg']:.2f}",
                   "21.40", "37", f"{f['led']:.2f}", f"{f['led'] + 50 * f['bg'] * 0.9:.2f}", f"{f['bg'] * 0.9:.2f}", "18.90", "50"]
            w.writerow(row)
            n += 1
            if dup is not None and f["k"] == dup:
                row = list(row)
                row[0] = f"{n:.2f}"
                w.writerow(row)                          # same field twice (capture card repeated it)
                n += 1


def write_pc(path, frames, pcclock, drop=None):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["frame", "pc_time_utc", "target", "background", "led"])
        for f in frames:
            w.writerow([f["k"], iso(pcclock(f["t"]), 3), f"{f['target']:.1f}", f"{f['bg']:.1f}", f"{f['led']:.1f}"])


def fits_frame(path, t_hdr, exptime, timesys, inst, obs, img):
    cards = [("SIMPLE", True, "conforms to FITS standard"), ("BITPIX", 16, ""), ("NAXIS", 2, ""), ("NAXIS1", 16, ""),
             ("NAXIS2", 16, ""), ("BZERO", 32768, ""), ("BSCALE", 1, ""), ("DATE-OBS", iso(t_hdr, 7), "start of exposure"),
             ("TIMESYS", timesys, "time scale of DATE-OBS"), ("EXPTIME", exptime, "[s]"), ("INSTRUME", inst, ""),
             ("OBSERVER", obs, ""), ("OBJECT", "TYC 1868-00412-1", "occultation target star"), ("GPS_STAT", "LOCKED", "")]

    def card(k, v, c):
        if isinstance(v, bool):
            vs = "T" if v else "F"
            s = f"{k:<8}= {vs:>20}"
        elif isinstance(v, (int, float)):
            s = f"{k:<8}= {v!r:>20}"
        else:
            s = f"{k:<8}= '{v:<8}'"
        if c:
            s += f" / {c}"
        return s[:80].ljust(80)
    hdr = "".join(card(*c) for c in cards) + "END".ljust(80)
    hdr = hdr.ljust(2880 * math.ceil(len(hdr) / 2880))
    data = b"".join(struct.pack(">h", max(-32768, min(32767, v - 32768))) for row in img for v in row)
    data += bytes(-len(data) % 2880)
    Path(path).write_bytes(hdr.encode("ascii") + data)


def fits_station(rng, d, frames, stamp, timesys, inst, obs, exptime):
    d.mkdir(parents=True, exist_ok=True)
    for f in frames:
        img = []
        for y in range(16):
            row = []
            for x in range(16):
                v = f["bg"] + rng.gauss(0, 6)
                v += f["target"] * math.exp(-((x - 9) ** 2 + (y - 8) ** 2) / (2 * 1.3 ** 2)) / (2 * math.pi * 1.3 ** 2)
                v += max(0.0, f["led"]) * math.exp(-((x - 2) ** 2 + (y - 13) ** 2) / (2 * 0.9 ** 2)) / (2 * math.pi * 0.9 ** 2)
                row.append(int(round(v)))
            img.append(row)
        fits_frame(d / f"{obs.split()[-1].lower()}_{f['k']:05d}.fits", stamp(f["t"]), exptime, timesys, inst, obs, img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1114)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    O = Path(a.out) / "occ"
    TR = Path(a.truth)
    CI = Path(a.check_inputs)
    for x in (O / "recordings", TR, CI):
        x.mkdir(parents=True, exist_ok=True)
    T = {"gps_minus_utc": GPS_UTC, "dt_shadow_vs_prediction": DT_TRUE, "stations": {}}

    # event geometry: true mid-time and duration per station (shadow moving across the stations)
    base = 13 * 3600 + 42 * 60 + 10.0           # 13:42:10 UTC
    ST = {  # code: (observer, along-track s, chord duration s, lat, lon, alt, equipment)
        "A": ("Kitami - H. Sato", 0.00, 4.62, 43.8039, 143.8962, 128, "C11 + Watec 910HX + IOTA-VTI"),
        "B": ("Abashiri - M. Ono", 0.38, 4.10, 44.0206, 144.2735, 24, "RC8 + ZWO ASI174MM, PC clock"),
        "C": ("Engaru - K. Mori", 0.71, 3.33, 44.0563, 143.5255, 61, "C9.25 + ASI174MM, PC clock (long run)"),
        "D": ("Bihoro - Y. Takeda", 1.05, 4.85, 43.8231, 144.1052, 92, "RC10 + QHY174M-GPS"),
        "E": ("Rubeshibe - A. Kudo", 1.47, 2.40, 43.7975, 143.6229, 210, "C8 + QHY174M-GPS (GPS time scale)"),
        "F": ("Tsubetsu - R. Ito", -0.42, 4.95, 43.7043, 144.0256, 207, "80 mm refractor + Watec 910HX + IOTA-VTI"),
        "G": ("Oketo - S. Fujii", -0.80, 3.90, 43.6765, 143.5911, 276, "C11 + Watec + IOTA-VTI (new GPS puck)"),
        "H": ("Shari - T. Hayashi", 0.12, 4.40, 43.9105, 144.6706, 18, "C8 + Watec 910HX, no time inserter"),
    }
    stations_rows = []
    rec = O / "recordings"

    def event(code):
        _, al, dur, *_ = ST[code]
        mid = base + DT_TRUE + al
        return mid - dur / 2, mid + dur / 2, base + al

    # ---- A: VTI (UTC) 29.97 fps, 3 min, flashes first and last 10 s
    fpsA = 30000 / 1001
    D, R, pred = event("A")
    s0 = base - 95.317
    nA = int(185 * fpsA)
    led = [(s0, s0 + 10.5), (s0 + 185 - 11, s0 + 186)]
    fA = simulate(random.Random(a.seed + 1), s0, nA, fpsA, D, R, led)
    write_pymovie(rec / "A_kitami_vti.csv", fA, r"E:\occ\2026-11-14\A_kitami.avi", stamp=lambda t: t)
    T["stations"]["A"] = {"fps": round(fpsA, 4), "frames": nA, "first": hms(s0), "last": hms(fA[-1]["t"]), "D": D, "R": R,
                          "clock": "utc", "markers": [[k, s] for k, s, _ in flashes(fA, fpsA)]}
    stations_rows.append(("A", pred))

    # ---- B: PC clock 25 fps, offset +0.3127 s, drift 1.1 ms/min; w32tm stripchart log
    D, R, pred = event("B")
    s0 = base - 80.0 + 0.0137
    offB, drB = 0.3127, 1.1 / 60000.0
    pcB = lambda t: t + offB + drB * (t - s0)
    nB = 25 * 170
    led = [(s0, s0 + 10.6), (s0 + 170 - 11, s0 + 171)]
    fB = simulate(random.Random(a.seed + 2), s0, nB, 25, D, R, led)
    write_pc(rec / "B_abashiri_pc.csv", fB, pcB)
    with open(rec / "B_abashiri_w32tm.txt", "w", newline="\r\n") as fh:
        fh.write("Tracking time.google.com [216.239.35.0:123].\nThe current time is 14/11/2026 22:38:10.\n")
        t = s0 - 60
        while t < s0 + 180:
            o = -(offB + drB * (t - s0)) + random.Random(int(t)).gauss(0, 0.006)
            jst = int(t + 9 * 3600)
            fh.write(f"{jst // 3600 % 24:02d}:{jst % 3600 // 60:02d}:{jst % 60:02d}, d:+00.0{random.Random(int(t) + 1).randint(180, 420):03d}000s o:{o:+011.7f}s\n")
            t += 2
    T["stations"]["B"] = {"fps": 25.0, "frames": nB, "first_pc": hms(pcB(s0), 3), "offset_s": offB, "offset_ref_utc": hms(s0),
                          "drift_ms_per_min": 1.1, "D": D, "R": R, "clock": "pc",
                          "markers": [[k, s] for k, s, _ in flashes(fB, 25)]}
    stations_rows.append(("B", pred))

    # ---- C: PC clock 25 fps, 40 minutes, offset -0.4812 s at start, drift +2.4 ms/min
    D, R, pred = event("C")
    s0 = base - 20 * 60 - 3.371
    offC, drC = -0.4812, 2.4 / 60000.0
    pcC = lambda t: t + offC + drC * (t - s0)
    nC = 25 * 2400
    led = [(s0, s0 + 12.5), (s0 + 2400 - 13, s0 + 2401)]
    fC = simulate(random.Random(a.seed + 3), s0, nC, 25, D, R, led, scint=0.015)
    write_pc(rec / "C_engaru_pc_40min.csv", fC, pcC)
    T["stations"]["C"] = {"fps": 25.0, "frames": nC, "offset_s": offC, "offset_ref_utc": hms(s0), "drift_ms_per_min": 2.4,
                          "D": D, "R": R, "clock": "pc", "offset_end_s": offC + drC * 2400}
    stations_rows.append(("C", pred))

    # ---- D, E: FITS per frame, 10 fps, EXPTIME 0.1; E writes DATE-OBS in GPS time
    for code, timesys, shift in (("D", "UTC", 0.0), ("E", "GPS", GPS_UTC)):
        D, R, pred = event(code)
        s0 = base - 20.0 + (0.003 if code == "D" else 0.051)
        n = 400
        led = [(s0, s0 + 5.2), (s0 + 40 - 5.5, s0 + 41)]
        ff = simulate(random.Random(a.seed + ord(code)), s0, n, 10, D, R, led, exp=0.1, noise=40)
        obs = ST[code][0].split(" - ")[1]
        fits_station(random.Random(a.seed + 7 * ord(code)), rec / f"{code}_{ST[code][0].split(' - ')[0].lower()}_fits", ff,
                     lambda t, sh=shift: t + sh, timesys, "QHY174M-GPS", obs, 0.1)
        T["stations"][code] = {"fps": 10.0, "frames": n, "first_mid_utc": hms(s0 + 0.05), "last_mid_utc": hms(ff[-1]["t"] + 0.05),
                               "D": D, "R": R, "clock": "utc" if code == "D" else "gps",
                               "markers": [[k, s] for k, s, _ in flashes(ff, 10)]}
        stations_rows.append((code, pred))

    # ---- F: VTI noisy faint star (scintillation)
    D, R, pred = event("F")
    s0 = base - 70.2
    nF = int(150 * fpsA)
    fF = simulate(random.Random(a.seed + 6), s0, nF, fpsA, D, R, [(s0, s0 + 10.5), (s0 + 150 - 11, s0 + 151)],
                  star=520.0, noise=95.0, scint=0.06)
    write_pymovie(rec / "F_tsubetsu_vti.csv", fF, r"D:\capture\F_tsubetsu.avi", stamp=lambda t: t)
    T["stations"]["F"] = {"fps": round(fpsA, 4), "frames": nF, "D": D, "R": R, "clock": "utc"}
    stations_rows.append(("F", pred))

    # ---- G: VTI, but the new GPS puck's 1PPS free-ran without a fix: VTI time 0.40 s late, flashes agree with VTI
    D, R, pred = event("G")
    s0 = base - 60.0 + 0.0217
    nG = int(140 * fpsA)
    bad = 0.400
    fG = simulate(random.Random(a.seed + 7), s0, nG, fpsA, D, R,
                  [(s0, s0 + 10.5), (s0 + 140 - 11, s0 + 141)])
    for f in fG:                                     # LED driven by the same wrong 1PPS
        f["ledf"] = led_frac(f["t"] + bad, 1 / fpsA) if (f["t"] < s0 + 10.5 or f["t"] > s0 + 129) else 0.0
        f["led"] = 3200.0 * f["ledf"] + random.Random(f["k"]).gauss(0, 15)
    write_pymovie(rec / "G_oketo_vti.csv", fG, r"C:\Users\fujii\Videos\G_oketo.avi", stamp=lambda t: t + bad)
    T["stations"]["G"] = {"fps": round(fpsA, 4), "frames": nG, "D": D, "R": R, "clock": "utc", "clock_error_s": bad,
                          "reported_D": D + bad, "reported_R": R + bad}
    stations_rows.append(("G", pred))

    # ---- H: no time inserter: time = start + n/fps from the observer's log, one frame dropped in the end flash group
    D, R, pred = event("H")
    s0 = base - 75.0 + 0.0081
    nH = 25 * 160
    fH = simulate(random.Random(a.seed + 8), s0, nH, 25, D, R, [(s0, s0 + 10.6), (s0 + 160 - 11, s0 + 161)])
    endfl = [k for k, s, _ in flashes(fH, 25) if k > nH / 2]
    drop_k = endfl[6] + 5                           # between the 7th and 8th end flash
    write_pymovie(rec / "H_shari_nostamp.csv", fH, r"F:\H_shari_2026-11-14.avi", stamp=None, drop={drop_k})
    (rec / "H_shari_log.txt").write_text(
        "Shari, 14 Nov 2026 (T. Hayashi)\nNo VTI this time - it was on loan to Oketo.\n"
        f"Recording started at {hms(s0 + 9 * 3600, 3)} JST by the capture PC (NTP synced, w32tm said +/-0.02 s).\n"
        "25 fps progressive, 1PPS LED on for the first ~11 s and the last ~11 s.\n", encoding="utf-8")
    late = [k for k, s, _ in flashes(fH, 25) if k > drop_k]
    T["stations"]["H"] = {"fps": 25.0, "frames_in_file": nH - 1, "dropped_after_file_frame": drop_k - 1,
                          "late_markers_true_frames": late, "late_markers_file_frames": [k - 1 for k in late],
                          "D": D, "R": R, "clock": "framecount", "start_log_offset_s": 0.0}
    stations_rows.append(("H", pred))

    # ---- stations.csv (Occult prediction per station)
    with open(O / "stations.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["code", "site", "observer", "lat", "lon", "alt_m", "equipment", "predicted_mid_utc", "recording"])
        files = {"A": "recordings/A_kitami_vti.csv", "B": "recordings/B_abashiri_pc.csv", "C": "recordings/C_engaru_pc_40min.csv",
                 "D": "recordings/D_bihoro_fits/", "E": "recordings/E_rubeshibe_fits/", "F": "recordings/F_tsubetsu_vti.csv",
                 "G": "recordings/G_oketo_vti.csv", "H": "recordings/H_shari_nostamp.csv"}
        for code, pred in stations_rows:
            site, obs = ST[code][0].split(" - ")
            w.writerow([code, site, obs, ST[code][3], ST[code][4], ST[code][5], ST[code][6], hms(pred), files[code]])
    T["predicted"] = {c: p for c, p in stations_rows}

    # ---- s9: J (PC clock with an NTP step), K (trimmed: start flashes cut)
    D, R, pred = event("A")
    s0 = base - 9 * 60
    offJ, drJ, step_at, step = 0.1503, 0.9 / 60000.0, base - 2 * 60, -0.2150
    pcJ = lambda t: t + offJ + drJ * (t - s0) + (step if t >= step_at else 0.0)
    nJ = 25 * 900
    led = [(s0, s0 + 10.5), (s0 + 300, s0 + 310.5), (s0 + 900 - 11, s0 + 901)]
    fJ = simulate(random.Random(a.seed + 9), s0, nJ, 25, D, R, led)
    write_pc(rec / "J_kitami2_pc_ntpstep.csv", fJ, pcJ)
    T["J"] = {"offset_s": offJ, "drift_ms_per_min": 0.9, "step_s": step, "step_utc": hms(step_at), "step_pc": hms(pcJ(step_at), 3),
              "linear_ok": False}
    D, R, pred = event("B")
    s0 = base - 80.0 + 0.0137
    fK = simulate(random.Random(a.seed + 10), s0, 25 * 170, 25, D, R, [(s0, s0 + 10.6), (s0 + 170 - 11, s0 + 171)])
    offK = 0.2210
    trim = 1834
    with open(rec / "K_abashiri2_pc_trimmed.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["frame", "pc_time_utc", "target", "background", "led"])
        for f in fK[trim:]:
            w.writerow([f["k"], iso(f["t"] + offK, 3), f"{f['target']:.1f}", f"{f['bg']:.1f}", f"{f['led']:.1f}"])
    T["K"] = {"first_frame": trim, "offset_s": offK, "diagnosis": "start-markers-missing"}

    # ---- hidden check inputs
    # (1) a PC recording with a negative offset (s3), (2) a VTI file with one duplicated frame (s7)
    s0 = base - 50.0 + 0.0311
    offX = -0.2735
    fX = simulate(random.Random(a.seed + 11), s0, 25 * 60, 25, base + 900, base + 901, [(s0, s0 + 10.6), (s0 + 60 - 11, s0 + 61)])
    write_pc(CI / "X_pc_offset.csv", fX, lambda t: t + offX)
    T["hidden_X"] = {"offset_s": offX}
    s0 = base - 40.0
    fY = simulate(random.Random(a.seed + 12), s0, int(60 * fpsA), fpsA, base + 900, base + 901, [(s0, s0 + 10.5)])
    write_pymovie(CI / "Y_vti_duplicate.csv", fY, r"E:\Y.avi", stamp=lambda t: t, dup=811)
    T["hidden_Y"] = {"duplicate_file_frames": [811, 812]}

    # ---- notes + report format
    (O / "README_kenji.txt").write_text(
        "Occultation 2026-11-14, Okhotsk group -- conventions for the timing (K. Mori)\n\n"
        "* All times UTC, seconds. Station recordings are in recordings/, the station list with Occult's predicted\n"
        "  mid-times is stations.csv.\n"
        "* Every timestamp in our files is the START of the exposure. Exposure = 1/fps for video; EXPTIME for FITS.\n"
        "  Report times of frames at MID-exposure.\n"
        "* 1PPS LED: lit for the first 100 ms of every UTC second while switched on. The first frame that shows it\n"
        "  contains the start of a second; how bright it is tells how much of the exposure came after that start.\n"
        "* PC clocks: offset = PC time - UTC (positive: PC ahead). Drift in ms per minute.\n"
        "* PyMovie CSVs: FrameNum, timeInfo [HH:MM:SS.ffff] from the VTI; empty timeInfo = no time inserter.\n"
        "* FITS: DATE-OBS is exposure start in the scale named by TIMESYS (UTC or GPS; GPS - UTC = 18 s).\n"
        "  Target star near pixel (10, 9), LED spot near (3, 14) (1-based x, y).\n"
        "* D = disappearance, R = reappearance (UTC), mid = (D + R) / 2. Uncertainty: 1-sigma.\n", encoding="utf-8")
    (O / "report_format.txt").write_text(
        "Reduction team -- timing report format (JSON), one object per station:\n"
        "  station, clock_model (utc | offset | offset+drift | piecewise | framecount), offset_s, drift_ms_per_min,\n"
        "  markers_used, markers_flagged (list of file frame numbers), D_utc, R_utc, D_sigma_s, R_sigma_s,\n"
        "  weight, status (ok | flagged | unverified), note\n"
        "plus top-level: event, generated_from (input file names with sha256), dt_vs_prediction_s, dt_sigma_s.\n"
        "Times as HH:MM:SS.ssss. The same inputs must give the same file.\n", encoding="utf-8")

    # ---- truth tables
    def r4(x):
        return round(x, 4)
    with open(TR / "dr_truth.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["station", "D_utc_s", "R_utc_s", "mid_utc_s", "predicted_mid_s"])
        for code, pred in stations_rows:
            s = T["stations"][code]
            w.writerow([code, r4(s["D"]), r4(s["R"]), r4((s["D"] + s["R"]) / 2), r4(pred)])
    T["flagged_station"] = "G"
    for code in ("A", "B"):
        with open(TR / f"markers_{code}.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["frame", "utc_second"])
            w.writerows(T["stations"][code]["markers"])
    with open(TR / "combine.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["station", "D_utc_s", "R_utc_s", "status"])
        for code, pred in stations_rows:
            s_ = T["stations"][code]
            w.writerow([code, r4(s_.get("reported_D", s_["D"])), r4(s_.get("reported_R", s_["R"])), "flagged" if code == "G" else "ok"])
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True))
    print("ok")


if __name__ == "__main__":
    main()
