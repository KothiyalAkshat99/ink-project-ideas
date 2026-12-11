#!/usr/bin/env python3
"""Generator for lashmeter (ranked-actuator-backlash-visualization): Rafael's cal/ folder + QA truth.

Stdlib only, deterministic (random.Random seeded per sweep). Usage:
    python3 -I gen/lashgen.py --out samples --truth truth --check-inputs check_inputs

Physical model of the X ball-screw axis of a gantry pick-and-place cell:
  * commanded position c(t): trapezoidal moves 0 -> 50 -> 0 -> 50 -> 0 mm with 0.2 s dwells (3 interior reversals),
    simulated at 1 kHz, logged by the motion controller every 4 ms (TwinCAT Scope-style CSV, Y axis parked at 120 mm);
  * tool position p: a play operator of half-width L/2 (screw backlash + load/feed dependent windup) with a 12 um elastic transient that
    decays over ~0.5 mm of travel once the slack is taken up, plus a 10 mm-pitch lead error of 4 um;
  * backlash compensation (validation run): the drive adds -v to the motor position on reverse (-X) legs, the
    controller still logs the uncompensated SetPos;
  * a laser displacement sensor head fixed at the +X end reads ZERO - x (decreasing as X increases), 200 Hz, 1.7 ms
    phase offset, sigma 1.5 um noise, 4 decimals (LK-Navigator-style CSV).
The QA reference (same file) applies the rules stated in the idea file to the generated logs, so truth is what a
correct implementation of those rules computes from the files the persona has.
"""
import argparse, json, math, random
from pathlib import Path

LAMBDA = 0.15
WINDUP = 0.012    # mm, decays over ~0.5 mm of travel after the slack is taken up
PITCH_AMP, PITCH_MM = 0.004, 10.0
NOISE = 0.0015
ZERO = 87.3500
CTRL_DT, SENS_DT, PHASE = 0.004, 0.005, 0.0017
APP_WIN = (0.5, 5.0)     # approach window: commanded 5 mm .. 0.5 mm before the reversal point
DEP_WIN = (1.0, 6.0)     # departure window: commanded 1 mm .. 6 mm past the reversal point
OUTLIER_MM = 0.020
COVER_MIN = 0.80


def lost_motion(load_kg, feed_mm_s):
    return 0.128 + 2 * (0.004 + 0.0018 * load_kg + 0.00015 * (feed_mm_s - 20.0))


def profile(v, a, path, dwell=0.2, pre=0.3, post=0.3, holds=()):
    """Commanded position at 1 ms. path: list of target positions; holds: (leg index, position, seconds) feed holds."""
    pts = [path[0]] * int(pre * 1000)
    pos = path[0]
    for leg, tgt in enumerate(path[1:]):
        stops = [(p, s) for (l, p, s) in holds if l == leg]
        segs = [(p, s) for p, s in stops] + [(tgt, dwell)]
        for end, wait in segs:
            d = end - pos
            dist = abs(d)
            sgn = 1 if d > 0 else -1
            ta = v / a
            if dist < v * ta:
                ta = math.sqrt(dist / a); vp = a * ta; tc = 0.0
            else:
                vp = v; tc = (dist - v * ta) / v
            T = 2 * ta + tc
            n = int(round(T * 1000))
            for k in range(1, n + 1):
                t = k / 1000 * T / (n / 1000) if n else 0
                if t < ta:
                    s = 0.5 * a * t * t
                elif t < ta + tc:
                    s = 0.5 * a * ta * ta + vp * (t - ta)
                else:
                    tt = T - t
                    s = dist - 0.5 * a * tt * tt
                pts.append(pos + sgn * s)
            pos = end
            pts += [pos] * int(wait * 1000)
    pts += [pos] * int(post * 1000)
    return pts


def tool(cmd, L, comp=0.0):
    """Tool position at 1 ms from commanded positions (play operator + a short elastic transient after the slack is
    taken up + lead error), with backlash compensation added to the motor on -X legs."""
    h = L / 2
    play = cmd[0] - h       # homed coming in the + direction
    prev_c = cmd[0]
    direction, pdir, since = 1, 1, 10.0
    out = []
    for c in cmd:
        dc = c - prev_c
        if dc > 1e-12:
            direction = 1
        elif dc < -1e-12:
            direction = -1
        motor = c - (comp if direction < 0 else 0.0)
        before = play
        if motor - play > h:
            play = motor - h
        elif motor - play < -h:
            play = motor + h
        moved = play - before
        if abs(moved) > 1e-12:
            d = 1 if moved > 0 else -1
            if d != pdir:
                since = 0.0
                pdir = d
            since += abs(moved)
        p = play - pdir * WINDUP * math.exp(-since / LAMBDA)
        out.append(p + PITCH_AMP * math.sin(2 * math.pi * c / PITCH_MM))
        prev_c = c
    return out


def hhmmss(t0, t):
    s = t0 + t
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s - h * 3600 - m * 60
    return f"{h:02d}:{m:02d}:{sec:07.4f}"


class Sweep:
    def __init__(self, name, seed, load, feed, start, comp_units=0, true_comp_units=None, holds=(), bump=None,
                 dropout=None, overrange=(), zero=ZERO, folder=""):
        self.name, self.load, self.feed, self.start = name, load, feed, start
        self.comp_units, self.zero, self.folder = comp_units, zero, folder
        rng = random.Random(seed)
        v = feed; a = 10.0 * feed
        self.cmd = profile(v, a, [0.0, 50.0, 0.0, 50.0, 0.0], holds=holds)
        L = lost_motion(load, feed)
        self.L_true = L
        comp = (true_comp_units if true_comp_units is not None else comp_units) * 0.0001
        self.pos = tool(self.cmd, L, comp)
        n = len(self.cmd)
        # controller log
        self.ctrl = []
        for k in range(0, n, 4):
            self.ctrl.append((k / 1000, round(self.cmd[k], 4)))
        # sensor log
        self.sens = []
        t = PHASE
        while t < (n - 2) / 1000:
            i = int(t * 1000); f = t * 1000 - i
            x = self.pos[i] * (1 - f) + self.pos[i + 1] * f + rng.gauss(0, NOISE)
            if bump and t >= bump[0]:
                x += bump[1]
            reading = round(zero - x, 4)
            self.sens.append([t, reading])
            t = round(t + SENS_DT, 6)
        if dropout:
            self.sens = [r for r in self.sens if not (dropout[0] <= r[0] < dropout[1])]
        for t_or in overrange:
            for r in self.sens:
                if abs(r[0] - t_or) < 0.0026:
                    r[1] = None

    def write(self, d):
        d.mkdir(parents=True, exist_ok=True)
        L = [f"Name;{self.name}", f"StartTime;2027-03-04 {hhmmss(self.start, 0)[:-1]}",
             "Source;TwinCAT Scope View export (cell 3 IPC)", "SampleTime [ms];4",
             f"Feed [mm/min];{int(self.feed * 60)}", f"Accel [mm/s2];{int(self.feed * 10)}",
             f"Load;{self.load} kg gripper", f"BACKLASH_X [0.1um];{self.comp_units}", "",
             "Time [ms];MAIN.Axis_X.NcToPlc.SetPos;MAIN.Axis_Y.NcToPlc.SetPos"]
        for t, c in self.ctrl:
            L.append(f"{int(round(t * 1000))};{c:.4f};120.0000")
        (d / f"ctrl_{self.name}.csv").write_text("\r\n".join(L) + "\r\n")
        S = ["LK-Navigator 2 data export", "Head;LK-H057 (controller LK-G5001)", "Sampling cycle;5ms", "",
             "Date,Time,OUT1[mm]"]
        for t, r in self.sens:
            S.append(f"2027/03/04,{hhmmss(self.start, t)},{'+FFFFFFF' if r is None else f'{r:.4f}'}")
        (d / f"lk_{self.name}.csv").write_text("\r\n".join(S) + "\r\n")

    # ------------------------------------------------------------------ QA reference (the stated rules)
    def aligned(self):
        """controller samples inside the sensor coverage: (t, commanded, measured axis position or None)."""
        st = [r[0] for r in self.sens]
        out = []
        j = 0
        for t, c in self.ctrl:
            if t < st[0] or t > st[-1]:
                continue
            while j + 1 < len(st) and st[j + 1] < t:
                j += 1
            a, b = self.sens[j], self.sens[min(j + 1, len(st) - 1)]
            if a[1] is None or b[1] is None or (b[0] - a[0]) > SENS_DT * 1.5:
                out.append((t, c, None)); continue
            f = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            r = a[1] * (1 - f) + b[1] * f
            out.append((t, c, self.zero - r))
        return out

    def directions(self):
        d, prev = [], None
        for i, (t, c) in enumerate(self.ctrl):
            if i == 0:
                d.append(0); continue
            dc = c - self.ctrl[i - 1][1]
            d.append(1 if dc > 1e-9 else -1 if dc < -1e-9 else 0)
        return d

    def reversals(self):
        """(index, time, position, new direction): first controller sample at the turning point, where the
        direction of travel (ignoring stops) flips."""
        dirs = self.directions()
        out, last_dir, last_move_idx = [], 0, None
        for i, dv in enumerate(dirs):
            if dv != 0:
                if last_dir != 0 and dv != last_dir:
                    # turning point = first sample where the command reached its extreme
                    k = last_move_idx
                    out.append((k, self.ctrl[k][0], self.ctrl[k][1], dv))
                last_dir = dv
                last_move_idx = i
            # track where the last movement ended
            if dv != 0:
                last_move_idx = i
        return out

    def deadbands(self):
        al = self.aligned()
        tmap = {round(t, 3): (c, m) for t, c, m in al}
        dirs = self.directions()
        revs = self.reversals()
        res = []
        for n, (k, t, crev, ndir) in enumerate(revs):
            odir = -ndir
            # approach leg: samples before k moving odir with commanded in window
            app, dep, app_exp, dep_exp = [], [], 0, 0
            prev_rev = revs[n - 1][0] if n else 0
            next_rev = revs[n + 1][0] if n + 1 < len(revs) else len(self.ctrl)
            for i in range(prev_rev, k):
                c = self.ctrl[i][1]
                dist = (crev - c) * odir
                if dirs[i] == odir and APP_WIN[0] <= dist <= APP_WIN[1]:
                    app_exp += 1
                    v = tmap.get(round(self.ctrl[i][0], 3))
                    if v and v[1] is not None:
                        app.append(v[1] - c)
            for i in range(k, next_rev):
                c = self.ctrl[i][1]
                dist = (c - crev) * ndir
                if dirs[i] == ndir and DEP_WIN[0] <= dist <= DEP_WIN[1]:
                    dep_exp += 1
                    v = tmap.get(round(self.ctrl[i][0], 3))
                    if v and v[1] is not None:
                        dep.append(v[1] - c)
            cover = min(len(app) / app_exp, len(dep) / dep_exp)
            if cover < COVER_MIN:
                res.append(dict(n=n + 1, time=round(t, 3), position=crev, value=None, coverage=round(cover, 3)))
            else:
                val = abs(sum(dep) / len(dep) - sum(app) / len(app))
                res.append(dict(n=n + 1, time=round(t, 3), position=crev, value=round(val, 4), coverage=round(cover, 3)))
        return res


def estimate(values):
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1)) if n > 1 else 0.0
    return dict(mean=round(m, 4), n=n, sd=round(sd, 4), tol=round(2 * sd / math.sqrt(n), 4) if n > 1 else None)


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def outliers(sweeps):
    allv = [r["value"] for s in sweeps for r in s.deadbands() if r["value"] is not None]
    med = median(allv)
    flagged = {}
    for s in sweeps:
        for r in s.deadbands():
            if r["value"] is not None and abs(r["value"] - med) > OUTLIER_MM:
                flagged.setdefault(s.name, []).append(dict(reversal=r["n"], value=r["value"], off=round(r["value"] - med, 4)))
    kept = [r["value"] for s in sweeps if s.name not in flagged for r in s.deadbands() if r["value"] is not None]
    return dict(median_all=round(med, 4), flagged=flagged, estimate=estimate(kept))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "cal", Path(o.truth), Path(o.check_inputs)
    T.mkdir(parents=True, exist_ok=True)
    t0 = 10 * 3600 + 15 * 60 + 2.12

    def tw(name, obj):
        (T / name).write_text(json.dumps(obj, indent=1) + "\n")

    # s1-s3: three 2 kg sweeps; sweep2 has a feed hold at 25 mm on the way back (leg 1)
    base = [Sweep(f"x_sweep{i}", 100 + i, 2, 20.0, t0 + 60 * i, holds=((1, 25.0, 0.4),) if i == 2 else ())
            for i in (1, 2, 3)]
    for s in base:
        s.write(S / "x_sweeps")
    (S / "x_sweeps" / "setup.txt").write_text(SETUP)
    # s1 truth: aligned rows + spot values
    s1 = {}
    for s in base:
        al = s.aligned(); dirs = s.directions()
        idx0 = s.ctrl.index(next(x for x in s.ctrl if x[0] >= al[0][0]))
        spots = {}
        for tms in (1000, 2400, 3712, 6000, 9000):
            row = next(r for r in al if abs(r[0] * 1000 - tms) < 0.5)
            spots[str(tms)] = dict(commanded=row[1], measured=round(row[2], 4),
                                   direction=dirs[s.ctrl.index(next(x for x in s.ctrl if abs(x[0] * 1000 - tms) < 0.5))])
        s1[s.name] = dict(rows=len(al), first_ms=round(al[0][0] * 1000), last_ms=round(al[-1][0] * 1000), spots=spots)
    tw("s1_align.json", s1)
    # s2 reversals + Rafael's eyeballed marks
    s2 = {s.name: [dict(time=round(r[1], 3), position=r[2]) for r in s.reversals()] for s in base}
    tw("s2_reversals.json", dict(reversals=s2, counts={k: len(v) for k, v in s2.items()}))
    marks = ["# Reversal marks, read off the scope by eye (Rafael, 4 March). Seconds from the start of each log.",
             "# Good to +-0.1 s at best."]
    for name, rv in s2.items():
        marks.append(f"{name}: " + ", ".join(f"{round(r['time'] + random.Random(name).choice([-0.04, 0.03, 0.05]), 1):.1f}" for r in rv))
    (S / "reversal_marks.txt").write_text("\n".join(marks) + "\n")
    # s3 deadband per reversal + estimate
    s3 = {s.name: s.deadbands() for s in base}
    allv = [r["value"] for v in s3.values() for r in v]
    tw("s3_deadband.json", dict(per_reversal=s3, estimate=estimate(allv), true_lost_motion=round(base[0].L_true, 4)))
    # s4 five repeat sweeps; sweep 4 bumped during the dwell of reversal 2
    rep = []
    for i in range(1, 6):
        s = Sweep(f"x_rep{i}", 200 + i, 2, 20.0, t0 + 900 + 60 * i)
        if i == 4:
            r2 = s.reversals()[1]
            s = Sweep(f"x_rep{i}", 200 + i, 2, 20.0, t0 + 900 + 60 * i, bump=(r2[1] + 0.1, -0.060))
        s.write(S / "x_repeat")
        rep.append(s)
    (S / "x_repeat" / "setup.txt").write_text(SETUP.replace("4 March", "4 March, afternoon"))
    s4 = outliers(rep)
    s4["per_reversal"] = {s.name: s.deadbands() for s in rep}
    tw("s4_outliers.json", s4)
    # s5 8 kg gripper
    heavy = [Sweep(f"x8_sweep{i}", 300 + i, 8, 20.0, t0 + 3600 + 60 * i) for i in (1, 2, 3)]
    for s in heavy:
        s.write(S / "x_sweeps_8kg")
    (S / "x_sweeps_8kg" / "setup.txt").write_text(SETUP.replace("2 kg vacuum gripper", "8 kg servo gripper"))
    h3 = {s.name: s.deadbands() for s in heavy}
    tw("s5_loads.json", dict(per_reversal=h3, estimate_8kg=estimate([r["value"] for v in h3.values() for r in v]),
                             estimate_2kg=s4["estimate"], true_8kg=round(heavy[0].L_true, 4)))
    # s6 dropout: 8 kg sweep, sensor rows missing from the dwell of reversal 2 into its departure window; 2 isolated
    # +FFFFFFF over-range samples inside reversal 1's approach window
    probe = Sweep("x8_gap", 401, 8, 20.0, t0 + 4000)
    r1, r2 = probe.reversals()[0], probe.reversals()[1]
    ov = [r1[1] - 0.12, r1[1] - 0.06]
    gap = Sweep("x8_gap", 401, 8, 20.0, t0 + 4000, dropout=(r2[1] - 0.10, r2[1] + 0.40), overrange=ov)
    gap.write(S / "x_dropout")
    (S / "x_dropout" / "setup.txt").write_text(SETUP.replace("2 kg vacuum gripper", "8 kg servo gripper") +
                                               "\nNote: the LK head lost the target for a moment (cable snagged on the drag chain).\n")
    g = gap.deadbands()
    tw("s6_gaps.json", dict(per_reversal=g, uncertain=[r["n"] for r in g if r["value"] is None],
                            estimate=estimate([r["value"] for r in g if r["value"] is not None]),
                            overrange_times=[round(x, 4) for x in ov]))
    # s7 compensation preview (from the s4 estimate, 2 kg)
    L2 = s4["estimate"]["mean"]
    (S / "cell_params_x.ini").write_text(PARAMS)
    tw("s7_predict.json", dict(estimate=L2, recommended_units=int(round(L2 / 0.0001)),
                               residual_at={"v120": round(L2 - 0.120, 4), "v130": round(L2 - 0.130, 4),
                                            "v200": round(L2 - 0.200, 4)}))
    # s8 held-out run with BACKLASH_X = 1300 (0.130 mm) active
    val = Sweep("x_val1", 501, 2, 20.0, t0 + 7200, comp_units=1300)
    val.write(S / "x_validation")
    (S / "x_validation" / "setup.txt").write_text(SETUP + "\nBACKLASH_X was set to 1300 before this run (value from the 2025 service visit).\n")
    vd = val.deadbands()
    meas = estimate([r["value"] for r in vd])
    pred = round(L2 - 0.130, 4)
    tw("s8_validate.json", dict(per_reversal=vd, measured_residual=meas["mean"], predicted_residual=pred,
                                diff=round(meas["mean"] - pred, 4), verdict="PASS" if abs(meas["mean"] - pred) <= 0.003 else "FAIL",
                                comp_mm=0.130))
    # s9 faster feed (40 mm/s), 2 kg
    fast = [Sweep(f"x_fast{i}", 600 + i, 2, 40.0, t0 + 10800 + 60 * i) for i in (1, 2, 3)]
    for s in fast:
        s.write(S / "x_sweeps_fast")
    (S / "x_sweeps_fast" / "setup.txt").write_text(SETUP.replace("20 mm/s", "40 mm/s"))
    fe = estimate([r["value"] for s in fast for r in s.deadbands()])
    tw("s9_calibs.json", dict(slow=dict(feed_mm_min=1200, load_kg=2, estimate=L2, predicted_residual=pred,
                                        measured_residual=meas["mean"]),
                              fast=dict(feed_mm_min=2400, load_kg=2, estimate=fe["mean"],
                                        predicted_residual_vs_val=round(fe["mean"] - 0.130, 4))))
    # s10: the plot/report summarise s8
    tw("s10_report.json", dict(estimate=L2, recommended_units=int(round(L2 / 0.0001)), measured_residual=meas["mean"],
                               verdict="PASS" if abs(meas["mean"] - pred) <= 0.003 else "FAIL", x_min=0, x_max=50))
    # check-time inputs: the sweep1 pair re-saved from LibreOffice with decimal commas and ';'
    C.mkdir(parents=True, exist_ok=True)
    src = (S / "x_sweeps" / "lk_x_sweep1.csv").read_text()
    lines = src.split("\r\n")
    out = []
    for ln in lines:
        if ln.startswith("2027/"):
            d, tm, v = ln.split(",")
            out.append(f"{d};{tm.replace('.', ',')};{v.replace('.', ',')}")
        else:
            out.append(ln.replace(",", ";"))
    (C / "lk_x_sweep1_libreoffice.csv").write_text("\r\n".join(out))
    (C / "ctrl_x_sweep1.csv").write_text((S / "x_sweeps" / "ctrl_x_sweep1.csv").read_text())
    (C / "setup.txt").write_text(SETUP)
    print("s3", tw and json.dumps(estimate(allv)), "s4", json.dumps(s4["flagged"]), s4["estimate"],
          "8kg", estimate([r["value"] for v in h3.values() for r in v]), "gap", [r["value"] for r in g],
          "val", meas, pred, "fast", fe)


SETUP = """Cell 3, X axis (ball screw, 10 mm lead), 2 kg vacuum gripper, sweeps 0-50-0-50-0 mm at 20 mm/s.

Laser: Keyence LK-H057 head on an LK-G5001 controller, logged with LK-Navigator 2 at 200 Hz.
Head is clamped to the frame at the +X end, target block on the carriage. With X homed at 0.000 the
reading is 87.350 mm; the reading goes DOWN as X goes up (X position = 87.350 - reading).

Controller: TwinCAT 3 NC on the cell IPC, Scope View logging SetPos every 4 ms.
Both PCs synced to the shop NTP box before the run, so the wall-clock times line up.
"""

PARAMS = """; cell 3 axis parameters, exported from the controller 2027-03-04
[AXIS_X]
LEAD_MM=10.0
MAX_FEED_MM_MIN=6000
; backlash compensation, unit 0.1 um, applied on reversal into -X
BACKLASH_X=1300
[AXIS_Y]
LEAD_MM=10.0
BACKLASH_Y=0
"""

if __name__ == "__main__":
    main()
