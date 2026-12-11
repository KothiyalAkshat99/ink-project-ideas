#!/usr/bin/env python3
"""stakeflow asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Writes Ingrid's survey/ folder (three Emlid Flow-style CSV exports of ~30 ablation stakes and two bedrock benchmarks,
benchmark coordinates, rename log, field notes, her uncertainty rules, covariance.toml, a coordinate correction) and
truth/ by processing the exported (rounded) numbers with a pure-Python ETRS89 -> UTM 33N (EPSG:25833) transverse
Mercator (Krueger series, order n^6, as PROJ's etmerc) and the propagation rules written in the notes."""
import json, math, os, random
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "survey")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 2016

# ---- GRS80 / UTM zone 33 ----
A_ = 6378137.0
F_ = 1 / 298.257222101
K0, E0, LON0 = 0.9996, 500000.0, math.radians(15.0)
n = F_ / (2 - F_)
AA = A_ / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64 + n ** 6 / 256)
ECC = math.sqrt(F_ * (2 - F_))
ALPHA = [n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16 + 41 * n ** 4 / 180 - 127 * n ** 5 / 288 + 7891 * n ** 6 / 37800,
         13 * n ** 2 / 48 - 3 * n ** 3 / 5 + 557 * n ** 4 / 1440 + 281 * n ** 5 / 630 - 1983433 * n ** 6 / 1935360,
         61 * n ** 3 / 240 - 103 * n ** 4 / 140 + 15061 * n ** 5 / 26880 + 167603 * n ** 6 / 181440,
         49561 * n ** 4 / 161280 - 179 * n ** 5 / 168 + 6601661 * n ** 6 / 7257600,
         34729 * n ** 5 / 80640 - 3418889 * n ** 6 / 1995840,
         212378941 * n ** 6 / 319334400]
BETA = [n / 2 - 2 * n ** 2 / 3 + 37 * n ** 3 / 96 - n ** 4 / 360 - 81 * n ** 5 / 512 + 96199 * n ** 6 / 604800,
        n ** 2 / 48 + n ** 3 / 15 - 437 * n ** 4 / 1440 + 46 * n ** 5 / 105 - 1118711 * n ** 6 / 3870720,
        17 * n ** 3 / 480 - 37 * n ** 4 / 840 - 209 * n ** 5 / 4480 + 5569 * n ** 6 / 90720,
        4397 * n ** 4 / 161280 - 11 * n ** 5 / 504 - 830251 * n ** 6 / 7257600,
        4583 * n ** 5 / 161280 - 108847 * n ** 6 / 3991680,
        20648693 * n ** 6 / 638668800]
DELTA = [2 * n - 2 * n ** 2 / 3 - 2 * n ** 3 + 116 * n ** 4 / 45 + 26 * n ** 5 / 45 - 2854 * n ** 6 / 675,
         7 * n ** 2 / 3 - 8 * n ** 3 / 5 - 227 * n ** 4 / 45 + 2704 * n ** 5 / 315 + 2323 * n ** 6 / 945,
         56 * n ** 3 / 15 - 136 * n ** 4 / 35 - 1262 * n ** 5 / 105 + 73814 * n ** 6 / 2835,
         4279 * n ** 4 / 630 - 332 * n ** 5 / 35 - 399572 * n ** 6 / 14175,
         4174 * n ** 5 / 315 - 144838 * n ** 6 / 6237,
         601676 * n ** 6 / 22275]


def fwd(lat, lon):
    phi, lam = math.radians(lat), math.radians(lon) - LON0
    t = math.sinh(math.atanh(math.sin(phi)) - ECC * math.atanh(ECC * math.sin(phi)))
    xi_ = math.atan2(t, math.cos(lam))
    eta_ = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    xi = xi_ + sum(a * math.sin(2 * (j + 1) * xi_) * math.cosh(2 * (j + 1) * eta_) for j, a in enumerate(ALPHA))
    eta = eta_ + sum(a * math.cos(2 * (j + 1) * xi_) * math.sinh(2 * (j + 1) * eta_) for j, a in enumerate(ALPHA))
    return E0 + K0 * AA * eta, K0 * AA * xi


def inv(E, N):
    xi, eta = N / (K0 * AA), (E - E0) / (K0 * AA)
    xi_ = xi - sum(b * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * eta) for j, b in enumerate(BETA))
    eta_ = eta - sum(b * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * eta) for j, b in enumerate(BETA))
    chi = math.asin(math.sin(xi_) / math.cosh(eta_))
    phi = chi + sum(d * math.sin(2 * (j + 1) * chi) for j, d in enumerate(DELTA))
    lam = LON0 + math.atan2(math.sinh(eta_), math.cos(xi_))
    return math.degrees(phi), math.degrees(lam)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


HDR = ("Name,Code,Code description,Easting,Northing,Elevation,Description,Longitude,Latitude,Ellipsoidal height,Origin,"
       "Tilt angle,Easting RMS,Northing RMS,Elevation RMS,Lateral RMS,Antenna height,Antenna height units,Solution status,"
       "Correction type,Averaging start,Averaging end,Samples,PDOP,GDOP,Base easting,Base northing,Base elevation,"
       "Base longitude,Base latitude,Base ellipsoidal height,Baseline,CS name")


def emlid_row(name, code, desc, lat, lon, h, rms_e, rms_n, rms_h, status, t_start, rng):
    t_end = t_start + timedelta(seconds=60)
    return ",".join([name, code, desc, "", "", "", "", "%.9f" % lon, "%.9f" % lat, "%.3f" % h, "Global", "",
                     "%.3f" % rms_e, "%.3f" % rms_n, "%.3f" % rms_h, "%.3f" % math.hypot(rms_e, rms_n), "1.800", "m", status,
                     "NTRIP", t_start.strftime("%Y-%m-%d %H:%M:%S.0 UTC"), t_end.strftime("%Y-%m-%d %H:%M:%S.0 UTC"), "60",
                     "%.1f" % rng.uniform(1.1, 2.2), "%.1f" % rng.uniform(1.5, 2.9), "", "", "", "", "", "", "", "ETRS89"])


def parse(path):
    rows = {}
    lines = open(path, encoding="utf-8").read().splitlines()
    hdr = lines[0].split(",")
    for ln in lines[1:]:
        c = dict(zip(hdr, ln.split(",")))
        lat, lon = float(c["Latitude"]), float(c["Longitude"])
        E, N = fwd(lat, lon)
        st = datetime.strptime(c["Averaging start"], "%Y-%m-%d %H:%M:%S.0 UTC")
        en = datetime.strptime(c["Averaging end"], "%Y-%m-%d %H:%M:%S.0 UTC")
        rows[c["Name"]] = {"E": E, "N": N, "se": float(c["Easting RMS"]), "sn": float(c["Northing RMS"]),
                           "status": c["Solution status"], "t": st + (en - st) / 2, "code": c["Code"]}
    return rows


FLOOR = 0.010


def sig(r):
    return max(r["se"], FLOOR) ** 2, max(r["sn"], FLOOR) ** 2


def tie(rows, known, use):
    K = len(use)
    dE = sum(known[b][0] - rows[b]["E"] for b in use) / K
    dN = sum(known[b][1] - rows[b]["N"] for b in use) / K
    vE = sum(sig(rows[b])[0] for b in use) / K ** 2
    vN = sum(sig(rows[b])[1] for b in use) / K ** 2
    return dE, dN, vE, vN


def main():
    rng = random.Random(SEED)
    truth = {}
    # benchmarks (2016 static campaign), bedrock beside the tongue
    bm_true = {"BM1": inv(*fwd(67.9312, 15.9805)), "BM2": inv(*fwd(67.9221, 16.0302))}
    bmE = {b: fwd(*bm_true[b]) for b in bm_true}
    known_txt = ["# benchmark coordinates, ETRS89 (EUREF89), from the 2016 static GNSS campaign; sigmas 1-sigma in metres",
                 "name,latitude,longitude,ellipsoidal_height,sigma_e,sigma_n,sigma_h,set_in"]
    for b, (la, lo) in bm_true.items():
        known_txt.append("%s,%.9f,%.9f,%.3f,0.003,0.003,0.006,bolt in bedrock 2016" % (b, la, lo, 742.311 if b == "BM1" else 801.947))
    w(os.path.join(S, "benchmarks.csv"), "\n".join(known_txt) + "\n")
    known = {}
    for ln in known_txt[2:]:
        c = ln.split(",")
        known[c[0]] = fwd(float(c[1]), float(c[2]))
    # stakes: three transverse lines of ten across the tongue, flow towards azimuth 215 deg
    az = math.radians(215)
    ux, uy = math.sin(az), math.cos(az)
    cE, cN = fwd(67.9268, 16.0051)
    stakes = {}
    k = 1
    for line in range(3):
        for j in range(10):
            along = (line - 1) * 420.0 + rng.uniform(-15, 15)
            across = (j - 4.5) * 85.0 + rng.uniform(-10, 10)
            E = cE + along * ux + across * uy
            N = cN + along * uy - across * ux
            frac = 1 - (across / 430.0) ** 2
            w_day = (0.070 + 0.035 * (1 - line) * 0.5) * max(frac, 0.15)   # winter m/day
            stakes["S%02d" % k] = {"E": E, "N": N, "wd": w_day, "h": 860 - 60 * line - 3 * abs(j - 4.5)}
            k += 1
    visits = {"2025-09": datetime(2025, 9, 17, 7, 40), "2026-04": datetime(2026, 4, 22, 7, 55), "2026-09": datetime(2026, 9, 15, 7, 35)}
    bias = {"2025-09": (0.031, -0.022), "2026-04": (-0.018, 0.041), "2026-09": (0.027, 0.012)}
    bm2_move = {"2025-09": (0, 0), "2026-04": (0.0, 0.0), "2026-09": (0.024, -0.037)}
    # true position at time t: winter rate before 2026-05-15, summer 1.30 x after
    t0 = visits["2025-09"]
    spring = datetime(2026, 5, 15)

    def pos(s, t):
        d1 = (min(t, spring) - t0).total_seconds() / 86400
        d2 = max(0.0, (t - spring).total_seconds() / 86400)
        dist = s["wd"] * (d1 + 1.30 * d2)
        return s["E"] + dist * ux, s["N"] + dist * uy, s["h"] - 0.012 * (d1 + d2)
    files = {}
    for v, start in visits.items():
        out = [HDR]
        tt = start
        for b in ("BM1", "BM2"):
            se, sn = rng.uniform(0.005, 0.009), rng.uniform(0.005, 0.009)
            E = bmE[b][0] + bias[v][0] + (bm2_move[v][0] if b == "BM2" else 0) + rng.gauss(0, se)
            N = bmE[b][1] + bias[v][1] + (bm2_move[v][1] if b == "BM2" else 0) + rng.gauss(0, sn)
            la, lo = inv(E, N)
            out.append(emlid_row(b, "BM", "benchmark", la, lo, 742.311 if b == "BM1" else 801.947, se * 0.9, sn * 0.9, 0.012, "FIX", tt, rng))
            tt += timedelta(minutes=9)
        names = sorted(stakes)
        day2 = start + timedelta(days=1)
        for i, nm in enumerate(names):
            if v == "2026-09" and nm == "S07":
                continue
            t = (start if i < 16 else day2) + timedelta(minutes=35 + 14 * (i % 16) + rng.randint(0, 6))
            E, N, h = pos(stakes[nm], t)
            status = "FIX"
            se, sn = rng.uniform(0.006, 0.014), rng.uniform(0.006, 0.014)
            if v == "2026-09" and nm == "S25":
                status, se, sn = "FLOAT", 0.21, 0.17
            E += bias[v][0] + rng.gauss(0, se)
            N += bias[v][1] + rng.gauss(0, sn)
            la, lo = inv(E, N)
            label = nm
            if v == "2026-09" and nm == "S12":
                label = "S12b"
            if v == "2026-09" and nm == "S22":
                label = "S22A"
            out.append(emlid_row(label, "stake", "ablation stake", la, lo, h, se * rng.uniform(0.7, 1.05), sn * rng.uniform(0.7, 1.05), 0.02, status, t, rng))
            if v == "2026-09" and nm == "S24":
                # S31: replacement for S07, drilled 2026-06-20 4.1 m up-glacier of where S07 lay
                s7 = stakes["S07"]
                d_jun = pos(s7, datetime(2026, 6, 20))
                E31 = d_jun[0] - 4.1 * ux + s7["wd"] * 1.3 * ((t - datetime(2026, 6, 20)).total_seconds() / 86400) * ux
                N31 = d_jun[1] - 4.1 * uy + s7["wd"] * 1.3 * ((t - datetime(2026, 6, 20)).total_seconds() / 86400) * uy
                la, lo = inv(E31 + bias[v][0] + rng.gauss(0, 0.009), N31 + bias[v][1] + rng.gauss(0, 0.009))
                out.append(emlid_row("S31", "stake", "ablation stake", la, lo, d_jun[2], 0.008, 0.009, 0.02, "FIX", t + timedelta(minutes=7), rng))
        files[v] = out
    # S19 typo in the September export (two digits of the latitude swapped when the notebook value was typed in)
    rows = files["2026-09"]
    for i, ln in enumerate(rows):
        if ln.startswith("S19,"):
            c = ln.split(",")
            good = c[8]
            dec = good.split(".")[1]
            bad = good.split(".")[0] + "." + dec[:4] + dec[5] + dec[4] + dec[6:]
            if bad == good:
                bad = good.split(".")[0] + "." + dec[:3] + dec[4] + dec[3] + dec[5:]
            c[8] = bad
            c[6] = "rover lost fix - typed from notebook p.14"
            rows[i] = ",".join(c)
            s19 = (good, bad)
    for v, out in files.items():
        w(os.path.join(S, "exports", "%s_stakes.csv" % v), "\n".join(out) + "\n")
    w(os.path.join(S, "corrections_2026-09.csv"), "name,field,wrong,correct,source\nS19,Latitude,%s,%s,field notebook p.14 (re-read by HL)\n" % (s19[1], s19[0]))
    w(os.path.join(S, "renames.csv"), "old_name,new_name,date,reason\nS12,S12b,2026-06-19,re-drilled in the same hole after melt-out (stake reset vertically)\n"
      "S22,S22A,2026-06-20,tag lost; new aluminium tag, same stake\n")
    w(os.path.join(S, "fieldnotes_2026-09.csv"), "date,stake,note\n2026-06-19,S12,melted out to 0.4 m; re-drilled in the same hole; now S12b\n"
      "2026-06-20,S07,found lying on the surface; not re-drilled\n2026-06-20,S31,new stake 4.1 m up-glacier of where S07 lay (replaces S07 on the line)\n"
      "2026-09-16,S25,rover only reached FLOAT under the serac wall; measured anyway\n")
    w(os.path.join(S, "notes", "bm2_2026-09.txt"), """\
Sept 2026 visit (HL): BM2 bolt has frost heave cracks around it, the rock flake it sits on moves when you push it.
Measured it anyway. Don't trust BM2 for this visit until we re-survey it statically next summer.
""")
    w(os.path.join(S, "notes", "uncertainty_rules.md"), """\
# How we state uncertainty (agreed with the PI, for the funder report)

- Everything is 1-sigma unless a line says otherwise.
- Emlid's Easting/Northing RMS are taken as 1-sigma, but never below 0.010 m per axis (the rover is optimistic).
- The frame tie of a visit is a shift: the mean over the benchmarks used of (known - measured), easting and northing
  separately. Its variance per axis is the sum of the benchmarks' measured variances divided by (number used)^2.
  (The benchmark coordinates' own error is ignored here; covariance.toml says how to treat it.)
- Displacement of a stake = (later point + later tie) - (earlier point + earlier tie). Its variance per axis = the two
  point variances + the two tie variances. Distance = horizontal length of the displacement; its sigma is the
  displacement covariance projected on the direction of motion.
- Time of a point = middle of its averaging window (Averaging start/end, UTC). Days between the two points of the
  stake; a year is 365.25 days.
- A point whose Solution status is not FIX is kept and flagged, but left out of every glacier mean.
- Error ellipses on maps: 95 % (scale the 1-sigma ellipse by 2.4477).
""")
    w(os.path.join(S, "covariance.toml"), """\
# Benchmark coordinate covariance from the 2016 static adjustment (metres^2), ETRS89 / UTM 33N.
# The same benchmark coordinates are used in every visit, so their error is shared between visits.
[benchmarks]
order = ["BM1_E", "BM1_N", "BM2_E", "BM2_N"]
cov = [
  [9.0e-6, 2.0e-6, 6.0e-6, 1.0e-6],
  [2.0e-6, 9.0e-6, 1.0e-6, 6.0e-6],
  [6.0e-6, 1.0e-6, 9.0e-6, 2.0e-6],
  [1.0e-6, 6.0e-6, 2.0e-6, 9.0e-6],
]
shared_between_visits = true

[rover]
rms_is = "1-sigma"
floor_m = 0.010
""")
    KC = [[9.0e-6, 2.0e-6, 6.0e-6, 1.0e-6], [2.0e-6, 9.0e-6, 1.0e-6, 6.0e-6], [6.0e-6, 1.0e-6, 9.0e-6, 2.0e-6], [1.0e-6, 6.0e-6, 2.0e-6, 9.0e-6]]
    corrected = os.path.join(ROOT, "_tmp_corr.csv")
    # ---- processing (from the files as written) ----
    P = {v: parse(os.path.join(S, "exports", "%s_stakes.csv" % v)) for v in visits}
    txt = open(os.path.join(S, "exports", "2026-09_stakes.csv")).read().replace(s19[1], s19[0])
    w(corrected, txt)
    P["2026-09c"] = parse(corrected)
    os.remove(corrected)
    ren = {"S12": "S12b", "S22": "S22A"}

    def pairs(a, b, renames):
        out = []
        for nm in sorted(P[a]):
            if P[a][nm]["code"] != "stake":
                continue
            nb = renames.get(nm, nm)
            if nb in P[b]:
                out.append((nm, nb))
        return out

    def disp(a, b, use_a, use_b, renames):
        ta, tb = tie(P[a], known, use_a), tie(P[b], known, use_b)
        res = {}
        for nm, nb in pairs(a, b, renames):
            p, q = P[a][nm], P[b][nb]
            dE = (q["E"] + tb[0]) - (p["E"] + ta[0])
            dN = (q["N"] + tb[1]) - (p["N"] + ta[1])
            days = (q["t"] - p["t"]).total_seconds() / 86400
            d = math.hypot(dE, dN)
            vE = sig(p)[0] + sig(q)[0] + ta[2] + tb[2]
            vN = sig(p)[1] + sig(q)[1] + ta[3] + tb[3]
            gE, gN = dE / d, dN / d
            sd = math.sqrt(gE * gE * vE + gN * gN * vN)
            res[nm] = {"dE": dE, "dN": dN, "dist": d, "days": days, "m_per_day": d / days, "m_per_yr": d / days * 365.25,
                       "sE": math.sqrt(vE), "sN": math.sqrt(vN), "s_dist": sd, "s_m_per_day": sd / days,
                       "fix": p["status"] == "FIX" and q["status"] == "FIX", "vE": vE, "vN": vN}
        return res, ta, tb

    R = lambda x, k=4: round(x, k)
    a4 = P["2026-04"]
    t_apr = tie(a4, known, ["BM1", "BM2"])
    truth["s1"] = {"S01_E": R(a4["S01"]["E"]), "S01_N": R(a4["S01"]["N"]), "S30_E": R(a4["S30"]["E"]), "S30_N": R(a4["S30"]["N"]),
                   "tie_dE": R(t_apr[0]), "tie_dN": R(t_apr[1]), "stakes": sum(1 for r in a4.values() if r["code"] == "stake"),
                   "BM2_resid_E": R(a4["BM2"]["E"] + t_apr[0] - known["BM2"][0]), "BM2_resid_N": R(a4["BM2"]["N"] + t_apr[1] - known["BM2"][1])}
    pr = pairs("2026-04", "2026-09", ren)
    truth["s2"] = {"pairs": len(pr), "unmatched_april": [a for a in sorted(a4) if a4[a]["code"] == "stake" and a not in dict(pr)],
                   "new_september": sorted(nb for nb in P["2026-09"] if P["2026-09"][nb]["code"] == "stake" and nb not in [y for _, y in pr])}
    d3, ta, tb = disp("2026-04", "2026-09", ["BM1", "BM2"], ["BM1", "BM2"], ren)
    truth["s3"] = {nm: {"dE": R(d3[nm]["dE"]), "dN": R(d3[nm]["dN"]), "dist": R(d3[nm]["dist"]), "days": R(d3[nm]["days"], 4),
                        "m_per_day": R(d3[nm]["m_per_day"], 5)} for nm in ("S03", "S12", "S17", "S22", "S28")}
    truth["s4"] = {nm: {"sE": R(d3[nm]["sE"], 5), "sN": R(d3[nm]["sN"], 5), "s_dist": R(d3[nm]["s_dist"], 5)} for nm in ("S03", "S17", "S25")}
    d5, ta5, tb5 = disp("2026-04", "2026-09", ["BM1", "BM2"], ["BM1"], ren)
    tb_both = tie(P["2026-09"], known, ["BM1", "BM2"])
    tb_one = tie(P["2026-09"], known, ["BM1"])
    fixed = [nm for nm in d5 if d5[nm]["fix"]]
    truth["s5"] = {"bias_E": R(tb_both[0] - tb_one[0]), "bias_N": R(tb_both[1] - tb_one[1]),
                   "bias_mm": R(1000 * math.hypot(tb_both[0] - tb_one[0], tb_both[1] - tb_one[1]), 1),
                   "BM2_resid_mm": R(1000 * math.hypot(P["2026-09"]["BM2"]["E"] + tb_one[0] - known["BM2"][0], P["2026-09"]["BM2"]["N"] + tb_one[1] - known["BM2"][1]), 1),
                   "S03_dist": R(d5["S03"]["dist"]), "S17_dist": R(d5["S17"]["dist"]),
                   "mean_m_per_day_both": R(sum(d3[x]["m_per_day"] for x in fixed) / len(fixed), 5),
                   "mean_m_per_day_bm1": R(sum(d5[x]["m_per_day"] for x in fixed) / len(fixed), 5)}
    truth["s6"] = {"unmatched_april": truth["s2"]["unmatched_april"], "new_september": truth["s2"]["new_september"], "pairs": len(d5)}
    dw, _, _ = disp("2025-09", "2026-04", ["BM1", "BM2"], ["BM1", "BM2"], {})
    fw = [x for x in dw if dw[x]["fix"]]
    fs = [x for x in d5 if d5[x]["fix"]]
    truth["s7"] = {"winter_mean_m_per_yr": R(sum(dw[x]["m_per_yr"] for x in fw) / len(fw), 3), "summer_mean_m_per_yr": R(sum(d5[x]["m_per_yr"] for x in fs) / len(fs), 3),
                   "winter_n": len(fw), "summer_n": len(fs), "S17_winter": R(dw["S17"]["m_per_yr"], 3), "S17_summer": R(d5["S17"]["m_per_yr"], 3),
                   "S12_winter": R(dw["S12"]["m_per_yr"], 3), "S12_summer": R(d5["S12"]["m_per_yr"], 3),
                   "winter_days_S01": R(dw["S01"]["days"], 4), "summer_days_S01": R(d5["S01"]["days"], 4)}
    # s8: glacier-mean summer velocity vector, proper covariance
    N_ = len(fs)
    mE = sum(d5[x]["dE"] / d5[x]["days"] * 365.25 for x in fs) / N_
    mN = sum(d5[x]["dN"] / d5[x]["days"] * 365.25 for x in fs) / N_
    Sinv = sum(365.25 / d5[x]["days"] for x in fs) / N_
    a, b = P["2026-04"], P["2026-09"]
    pt = lambda i: sum((sig(a[x])[i] + sig(b[renames_(x)])[i]) * (365.25 / d5[x]["days"]) ** 2 for x in fs) / N_ ** 2
    renames_ = lambda x: ren.get(x, x)
    tie_meas = [ta5[2] + tb5[2], ta5[3] + tb5[3]]
    # known-coordinate part: t2 - t1 = k1 - (k1 + k2)/2 = (k1 - k2)/2
    kv = [(KC[0][0] - 2 * KC[0][2] + KC[2][2]) / 4, (KC[1][1] - 2 * KC[1][3] + KC[3][3]) / 4]
    kc_en = (KC[0][1] - KC[0][3] - KC[2][1] + KC[2][3]) / 4
    vE = pt(0) + Sinv ** 2 * (tie_meas[0] + kv[0])
    vN = pt(1) + Sinv ** 2 * (tie_meas[1] + kv[1])
    cEN = Sinv ** 2 * kc_en
    rssE = math.sqrt(sum((d5[x]["vE"]) * (365.25 / d5[x]["days"]) ** 2 for x in fs)) / N_
    rssN = math.sqrt(sum((d5[x]["vN"]) * (365.25 / d5[x]["days"]) ** 2 for x in fs)) / N_
    sp = math.hypot(mE, mN)
    s_sp = math.sqrt((mE * mE * vE + mN * mN * vN + 2 * mE * mN * cEN)) / sp
    truth["s8"] = {"mean_vE": R(mE, 4), "mean_vN": R(mN, 4), "mean_speed": R(sp, 4), "sigma_vE": R(math.sqrt(vE), 5), "sigma_vN": R(math.sqrt(vN), 5),
                   "sigma_speed": R(s_sp, 5), "rss_sigma_vE": R(rssE, 5), "rss_sigma_vN": R(rssN, 5), "n": N_}
    # s9: corrected S19
    P_bad = P["2026-09"]
    P["2026-09"] = P["2026-09c"]
    d9, _, _ = disp("2026-04", "2026-09", ["BM1", "BM2"], ["BM1"], ren)
    f9 = [x for x in d9 if d9[x]["fix"]]
    truth["s9"] = {"S19_before": R(d5["S19"]["m_per_yr"], 3), "S19_after": R(d9["S19"]["m_per_yr"], 3), "S03_after": R(d9["S03"]["m_per_yr"], 3),
                   "S03_before": R(d5["S03"]["m_per_yr"], 3), "summer_mean_after": R(sum(d9[x]["m_per_yr"] for x in f9) / len(f9), 3),
                   "changed": sorted(x for x in d9 if abs(d9[x]["m_per_yr"] - d5[x]["m_per_yr"]) > 1e-9)}
    truth["s10"] = {"features_vectors": len(d9), "S17_lon": R(inv(*(lambda r: (r["E"], r["N"]))(P["2026-04"]["S17"]))[1], 6)}
    os.makedirs(T, exist_ok=True)
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    flat = {}
    for s_, v in truth.items():
        flat[s_] = {k: v2 for k, v2 in v.items() if not isinstance(v2, list)}
    json.dump(flat, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    # check inputs: an export with a duplicated stake name
    lines = files["2026-04"]
    w(os.path.join(CI, "2026-04_duplicate.csv"), "\n".join(lines + [lines[5].replace(lines[5].split(",")[0], "S03", 1)]) + "\n")


if __name__ == "__main__":
    main()
