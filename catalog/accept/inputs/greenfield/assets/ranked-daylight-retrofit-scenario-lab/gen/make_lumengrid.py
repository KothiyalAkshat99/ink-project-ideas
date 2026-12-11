#!/usr/bin/env python3
"""lumengrid assets: an office room (Room 2.14) in a fictional university estates department, its site, a SketchUp
style OBJ of a partition and a cabinet (mm, Y up), two own-made IES LM-63-2002 LED panel files, layouts, HOBO-style
lux logger exports, a rooftop sensor log, workstations, and truth from a reference implementation of the house method
(METHOD.txt). Python 3 stdlib only. Seeded, deterministic.
Usage: python3 -I gen/make_lumengrid.py
"""
import csv
import datetime as dt
import io
import json
import math
import random
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 6214
TAU = 0.70
ROOM = dict(name="Room 2.14", width_x=8.0, depth_y=6.0, height_z=3.0,
            windows=[dict(id="W1", wall="south", x0=1.0, x1=3.0, z0=0.9, z1=2.4),
                     dict(id="W2", wall="south", x0=5.0, x1=7.0, z0=0.9, z1=2.4)],
            glazing_transmittance=TAU, workplane=dict(height=0.75, spacing=0.5))
SITE = dict(name="Heslow campus, Estates Building", latitude=53.948, longitude=-1.052, timezone="Europe/London",
            design_overcast_lux=10000)
PATCH = 0.05


# ------------------------------------------------------------------ geometry
def grid():
    pts = []
    for j in range(12):
        for i in range(16):
            pts.append((0.25 + 0.5 * i, 0.25 + 0.5 * j, 0.75))
    return pts


def box(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, q


FURN = {"partition": (3.6, 5.6, 1.8, 1.9, 0.0, 1.4), "cabinet": (0.6, 1.6, 1.2, 1.7, 0.0, 1.3)}


def tris(furn):
    out = []
    for name, b in furn.items():
        v, q = box(*b)
        for a, b_, c, d in q:
            out.append((v[a], v[b_], v[c]))
            out.append((v[a], v[c], v[d]))
    return out


def obj_text(furn):
    """SketchUp-style export: millimetres, Y up (model z -> obj y, model y -> obj -z)."""
    lines = ["# Exported from SketchUp 2024 (OBJ exporter), units: millimeters, Y axis up",
             "# Room 2.14 furniture proposal, origin at the room's south-west floor corner", "mtllib furniture.mtl"]
    base = 1
    for name, b in furn.items():
        v, q = box(*b)
        lines.append(f"o {name}")
        for x, y, z in v:
            lines.append(f"v {x * 1000:.1f} {z * 1000:.1f} {-y * 1000:.1f}")
        lines.append(f"usemtl {name}_grey")
        for f in q:
            lines.append("f " + " ".join(str(base + k) for k in f))
        base += 8
    return "\n".join(lines) + "\n"


def ray_tri(o, d, tri, tmax):
    e1 = [tri[1][k] - tri[0][k] for k in range(3)]
    e2 = [tri[2][k] - tri[0][k] for k in range(3)]
    p = (d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0])
    det = sum(e1[k] * p[k] for k in range(3))
    if abs(det) < 1e-12:
        return False
    inv = 1 / det
    s = [o[k] - tri[0][k] for k in range(3)]
    u = sum(s[k] * p[k] for k in range(3)) * inv
    if u < 0 or u > 1:
        return False
    qv = (s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0])
    v = sum(d[k] * qv[k] for k in range(3)) * inv
    if v < 0 or u + v > 1:
        return False
    t = sum(e2[k] * qv[k] for k in range(3)) * inv
    return 1e-9 < t < tmax


def blocked(o, d, tmax, tl):
    for tri in tl:
        if ray_tri(o, d, tri, tmax):
            return True
    return False


def sky_factor(p, tl):
    """Sky component per lux of unobstructed horizontal overcast illuminance (CIE overcast, no reflections)."""
    tot = 0.0
    for w in ROOM["windows"]:
        nx = round((w["x1"] - w["x0"]) / PATCH)
        nz = round((w["z1"] - w["z0"]) / PATCH)
        for i in range(nx):
            for k in range(nz):
                c = (w["x0"] + (i + 0.5) * PATCH, 0.0, w["z0"] + (k + 0.5) * PATCH)
                v = (c[0] - p[0], c[1] - p[1], c[2] - p[2])
                d = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
                if v[2] <= 0:
                    continue
                if tl and blocked(p, (v[0] / d, v[1] / d, v[2] / d), d, tl):
                    continue
                sin_g = v[2] / d
                lum = 9 / (7 * math.pi) * (1 + 2 * sin_g) / 3        # per lux of Eh
                domega = PATCH * PATCH * abs(v[1]) / d ** 3
                tot += TAU * lum * sin_g * domega
    return tot


# ------------------------------------------------------------------ sun
def utc_of(local, tzname):
    """Europe/London: BST from last Sunday of March 01:00 UTC to last Sunday of October 01:00 UTC."""
    y = local.year

    def last_sunday(m):
        d = dt.date(y, m, 31)
        return d - dt.timedelta(days=(d.weekday() + 1) % 7)
    start = dt.datetime.combine(last_sunday(3), dt.time(1))
    end = dt.datetime.combine(last_sunday(10), dt.time(1))
    off = 1 if start + dt.timedelta(hours=1) <= local < end + dt.timedelta(hours=1) else 0
    return local - dt.timedelta(hours=off), off


def sun(local):
    u, off = utc_of(local, SITE["timezone"])
    doy = u.timetuple().tm_yday
    hour = u.hour + u.minute / 60
    g = 2 * math.pi / 365 * (doy - 1 + (hour - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    tst = hour * 60 + eqt + 4 * SITE["longitude"]
    ha = math.radians(tst / 4 - 180)
    lat = math.radians(SITE["latitude"])
    cz = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)
    alt = math.degrees(math.asin(max(-1, min(1, cz))))
    az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(lat) - math.tan(decl) * math.cos(lat))) + 180) % 360
    return alt, az, off


def direct_normal(alt):
    if alt <= 0:
        return 0.0
    am = 1 / math.sin(math.radians(alt))
    return 100000 * 0.7 ** (am ** 0.678)


def direct(p, alt, az, tl):
    if alt <= 0:
        return 0.0, False
    a, z = math.radians(alt), math.radians(az)
    s = (math.cos(a) * math.sin(z), math.cos(a) * math.cos(z), math.sin(a))
    if s[1] >= 0:
        return 0.0, False
    t = -p[1] / s[1]
    hx, hz = p[0] + t * s[0], p[2] + t * s[2]
    if not any(w["x0"] <= hx <= w["x1"] and w["z0"] <= hz <= w["z1"] for w in ROOM["windows"]):
        return 0.0, False
    if tl and blocked(p, s, t, tl):
        return 0.0, True
    return TAU * direct_normal(alt) * math.sin(a), False


# ------------------------------------------------------------------ IES
VANG = [i * 5.0 for i in range(19)]


def panel_a(th, ph):
    return 1000 * math.cos(math.radians(th))


def panel_b(th, ph):
    t, p = math.radians(th), math.radians(ph)
    return 560 * math.cos(t) + 520 * math.sin(2 * t) * (0.55 + 0.45 * math.cos(2 * p)) * math.cos(t) ** 0.3 + 1e-9


def ies_text(name, cat, fn, hang, mult, bf, watts, size):
    lines = ["IESNA:LM-63-2002", f"[TEST] BW-{cat}-2025-118", "[TESTLAB] Brightwell photometry lab",
             "[ISSUEDATE] 2025-11-04", "[MANUFAC] Brightwell Lighting", f"[LUMCAT] {cat}", f"[LUMINAIRE] {name}",
             "[LAMP] LED module, 4000 K", "[OTHER] Absolute photometry; lumens per lamp = -1", "TILT=NONE",
             f"1 -1 {mult} {len(VANG)} {len(hang)} 1 2 {size[0]} {size[1]} 0.0", f"{bf} 1.0 {watts}"]

    def wrap(vals):
        out, row = [], []
        for v in vals:
            row.append(v)
            if len(row) == 10:
                out.append(" ".join(row))
                row = []
        if row:
            out.append(" ".join(row))
        return out
    lines += wrap([f"{v:g}" for v in VANG])
    lines += wrap([f"{h:g}" for h in hang])
    for h in hang:
        lines += wrap([f"{fn(v, h) / mult:.1f}" for v in VANG])
    return "\n".join(lines) + "\n"


def parse_ies(text):
    lines = text.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("TILT="))
    nums = " ".join(lines[i + 1:]).split()
    vals = [float(x) for x in nums]
    n_lamp, lm, mult, nv, nh, ptype, units, w, l, h = vals[:10]
    bf, _, watts = vals[10:13]
    k = 13
    nv, nh = int(nv), int(nh)
    va = vals[k:k + nv]; k += nv
    ha = vals[k:k + nh]; k += nh
    cd = []
    for _ in range(nh):
        cd.append(vals[k:k + nv]); k += nv
    return dict(mult=mult, bf=bf, va=va, ha=ha, cd=cd)


def candela(ies, th, ph):
    va, ha, cd = ies["va"], ies["ha"], ies["cd"]
    if th > va[-1]:
        return 0.0
    if len(ha) == 1:
        row = cd[0]
        vals = [row]
        phs = [0.0]
    else:
        ph = ph % 360
        if ha[-1] == 90:
            ph = ph % 180
            ph = 180 - ph if ph > 90 else ph
        vals, phs = cd, ha
    def at_row(row):
        for k in range(len(va) - 1):
            if va[k] <= th <= va[k + 1]:
                f = (th - va[k]) / (va[k + 1] - va[k])
                return row[k] + f * (row[k + 1] - row[k])
        return row[-1]
    if len(phs) == 1:
        v = at_row(vals[0])
    else:
        for k in range(len(phs) - 1):
            if phs[k] <= ph <= phs[k + 1]:
                f = (ph - phs[k]) / (phs[k + 1] - phs[k])
                v = at_row(vals[k]) + f * (at_row(vals[k + 1]) - at_row(vals[k]))
                break
    return v * ies["mult"] * ies["bf"]


def electric(p, layout, ies_by):
    tot = 0.0
    for lum in layout["luminaires"]:
        ies = ies_by[lum["ies"]]
        dx, dy, dz = p[0] - lum["x"], p[1] - lum["y"], lum["z"] - p[2]
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        th = math.degrees(math.acos(dz / d))
        r = math.radians(lum.get("rotation_deg", 0))
        lx = dx * math.cos(r) + dy * math.sin(r)
        ly = -dx * math.sin(r) + dy * math.cos(r)
        ph = math.degrees(math.atan2(ly, lx)) if (lx or ly) else 0.0
        tot += candela(ies, th, ph) * (dz / d) / d ** 2
    return tot * layout["maintenance_factor"]


# ------------------------------------------------------------------ loggers
def hobo_csv(serial, title, rows, offset_h):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
    b.write(f'"Plot Title: {title}"\r\n')
    w.writerow(["#", f"Date Time, GMT+{offset_h:02d}:00", f"Light, lux (LGR S/N: {serial}, SEN S/N: {serial})",
                "Coupler Detached (LGR S/N: %s)" % serial, "Stopped (LGR S/N: %s)" % serial, "End Of File (LGR S/N: %s)" % serial])
    for k, (t, v) in enumerate(rows):
        w.writerow([k + 1, t.strftime("%m/%d/%y %I:%M:%S %p"), f"{v:.1f}", "", "", ""])
    w.writerow([len(rows) + 1, rows[-1][0].strftime("%m/%d/%y %I:%M:%S %p"), "", "", "Logged", "Logged"])
    return b.getvalue()


def eh_profile(t_utc, day_seed):
    """Overcast outdoor horizontal illuminance (lux) for a UTC time in mid-April."""
    rng = random.Random(f"{SEED}-eh-{day_seed}-{t_utc.isoformat()}")
    h = t_utc.hour + t_utc.minute / 60
    base = max(0.0, math.sin(math.pi * (h - 4.6) / 14.2)) ** 1.3
    scale = {0: 14000, 1: 9000, 2: 17000, 3: 11000, 4: 7000}[day_seed]
    return max(200.0, base * scale * (1 + rng.gauss(0, 0.05)))


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="")


# ------------------------------------------------------------------ main
def main():
    for d in (S, T, C):
        shutil.rmtree(d, ignore_errors=True)
    T.mkdir(parents=True)
    truth = {}
    pts = grid()
    CTRL = {"P1": (1.75, 1.25, 0.75), "P2": (4.25, 2.75, 0.75), "P3": (6.25, 4.25, 0.75), "P4": (2.25, 3.25, 0.75),
            "P5": (5.75, 2.25, 0.75), "P6": (1.25, 2.25, 0.75)}
    write(S / "s1" / "room" / "room214.json", json.dumps(ROOM, indent=2) + "\n")
    write(S / "s1" / "room" / "METHOD.txt", METHOD)
    write(S / "s1" / "room" / "control-points.json", json.dumps({k: list(v) for k, v in CTRL.items()}, indent=2) + "\n")
    sf0 = {k: sky_factor(p, []) for k, p in CTRL.items()}
    truth["s1"] = dict(grid_points=len(pts), first=list(pts[0]), last=list(pts[-1]), x_count=16, y_count=12,
                       window_area_m2=6.0, floor_area_m2=48.0,
                       sky_component_design_lux={k: round(v * SITE["design_overcast_lux"], 1) for k, v in sf0.items()})
    # s2 sun and sky (no furniture yet)
    write(S / "s2" / "room" / "site.json", json.dumps(SITE, indent=2) + "\n")
    hours = []
    for h in range(7, 19):
        local = dt.datetime(2026, 3, 21, h, 0)
        alt, az, off = sun(local)
        row = dict(local=f"{h:02d}:00", utc_offset=off, altitude=round(alt, 2), azimuth=round(az, 2),
                   direct_normal_lux=round(direct_normal(alt), 0),
                   direct_lux={k: round(direct(p, alt, az, [])[0], 1) for k, p in CTRL.items()},
                   lit_points=sum(1 for p in pts if direct(p, alt, az, [])[0] > 0))
        hours.append(row)
    truth["s2"] = dict(date="2026-03-21", hours=hours, sky_component_design_lux=truth["s1"]["sky_component_design_lux"],
                       noon=next(r for r in hours if r["local"] == "12:00"))
    # s3 occlusion
    write(S / "s3" / "room" / "furniture.obj", obj_text(FURN))
    write(S / "s3" / "room" / "furniture.mtl", "newmtl partition_grey\nKd 0.6 0.6 0.6\nnewmtl cabinet_grey\nKd 0.4 0.4 0.4\n")
    tl = tris(FURN)
    alt12, az12, _ = sun(dt.datetime(2026, 3, 21, 12, 0))
    shaded = sorted(f"{p[0]:.2f},{p[1]:.2f}" for p in pts if direct(p, alt12, az12, tl)[1])
    sf = {k: sky_factor(p, tl) for k, p in CTRL.items()}
    truth["s3"] = dict(noon_shaded_points=len(shaded), noon_shaded=shaded,
                       noon_direct_lux={k: round(direct(p, alt12, az12, tl)[0], 1) for k, p in CTRL.items()},
                       sky_component_design_lux={k: round(v * SITE["design_overcast_lux"], 1) for k, v in sf.items()},
                       obj_units="mm, Y up", triangles=len(tl))
    # s4 electric
    ia = ies_text("600x600 LED panel, opal diffuser", "BW-PNL-600-36-840", panel_a, [0.0], 1.05, 1.0, 36, (0.6, 0.6))
    ib = ies_text("1200x300 LED panel, batwing lens", "BW-BAT-1230-34-840", panel_b, [0.0, 22.5, 45.0, 67.5, 90.0], 1.0, 0.95, 34,
                  (1.2, 0.3))
    write(S / "s4" / "lighting" / "BW-PNL-600-36-840.ies", ia.replace("\n", "\r\n"))
    write(S / "s4" / "lighting" / "BW-BAT-1230-34-840.ies", ib.replace("\n", "\r\n"))
    lay_a = dict(name="Layout A: 6 x 600x600 opal", maintenance_factor=0.8,
                 luminaires=[dict(id=f"A{k + 1}", ies="BW-PNL-600-36-840.ies", x=x, y=y, z=2.95, rotation_deg=0)
                             for k, (x, y) in enumerate([(2, 1.5), (4, 1.5), (6, 1.5), (2, 4.5), (4, 4.5), (6, 4.5)])])
    lay_b = dict(name="Layout B: 4 x 1200x300 batwing, long axis north-south", maintenance_factor=0.8,
                 luminaires=[dict(id=f"B{k + 1}", ies="BW-BAT-1230-34-840.ies", x=x, y=y, z=2.95, rotation_deg=90)
                             for k, (x, y) in enumerate([(2.0, 1.75), (6.0, 1.75), (2.0, 4.25), (6.0, 4.25)])])
    write(S / "s4" / "lighting" / "layout-A.json", json.dumps(lay_a, indent=2) + "\n")
    write(S / "s4" / "lighting" / "layout-B.json", json.dumps(lay_b, indent=2) + "\n")
    ies_by = {"BW-PNL-600-36-840.ies": parse_ies(ia), "BW-BAT-1230-34-840.ies": parse_ies(ib)}
    ea = {k: electric(p, lay_a, ies_by) for k, p in CTRL.items()}
    eb = {k: electric(p, lay_b, ies_by) for k, p in CTRL.items()}
    grid_a = [electric(p, lay_a, ies_by) for p in pts]
    grid_b = [electric(p, lay_b, ies_by) for p in pts]
    truth["s4"] = dict(layout_a={k: round(v, 1) for k, v in ea.items()}, layout_b={k: round(v, 1) for k, v in eb.items()},
                       rel_diff_b_vs_a={k: round((eb[k] - ea[k]) / ea[k], 4) for k in CTRL},
                       grid_mean_a=round(sum(grid_a) / len(grid_a), 1), grid_mean_b=round(sum(grid_b) / len(grid_b), 1),
                       grid_min_a=round(min(grid_a), 1), grid_min_b=round(min(grid_b), 1),
                       uniformity_a=round(min(grid_a) / (sum(grid_a) / len(grid_a)), 3),
                       uniformity_b=round(min(grid_b) / (sum(grid_b) / len(grid_b)), 3),
                       candela_a_0=round(1000 * 1.05, 1), candela_multiplier_a=1.05, ballast_factor_b=0.95)
    # s5 loggers (BST, mid-April), lights off; rooftop sensor in UTC
    LOG = {"LGR-1": (20391201, (2.25, 1.75)), "LGR-2": (20391202, (5.25, 1.25)), "LGR-3": (20391203, (3.25, 4.25)),
           "LGR-4": (20391204, (6.25, 3.25))}
    write(S / "s5" / "loggers" / "logger-positions.json",
          json.dumps({k: dict(serial=v[0], x=v[1][0], y=v[1][1], z=0.75) for k, v in LOG.items()}, indent=2) + "\n")
    k_true = 1.22
    roof = []
    t0 = dt.datetime(2026, 4, 13, 6, 0)   # UTC
    eh = {}
    for d in range(5):
        for m in range(0, 13 * 60, 10):
            t = t0 + dt.timedelta(days=d, minutes=m)
            eh[t] = eh_profile(t, d)
            roof.append((t, eh[t]))
    write(S / "s5" / "loggers" / "roof-sensor-2026-04-13_17.csv",
          "timestamp_utc,global_horizontal_lux,sky\n" + "".join(f"{t.strftime('%Y-%m-%dT%H:%M:%SZ')},{v:.0f},overcast\n" for t, v in roof))
    fit_m, fit_r = [], []
    per = {}
    lsf = {k: sky_factor((v[1][0], v[1][1], 0.75), tl) for k, v in LOG.items()}
    for k, (serial, (x, y)) in LOG.items():
        rng = random.Random(f"{SEED}-{k}")
        rows = []
        for t in sorted(eh):
            local = t + dt.timedelta(hours=1)
            if not (8 <= local.hour < 18):
                continue
            if k == "LGR-4" and local > dt.datetime(2026, 4, 13, 10, 20):
                break
            r = k_true * lsf[k] * eh[t] * (1 + rng.gauss(0, 0.04))
            rows.append((local, r))
        write(S / "s5" / "loggers" / f"{k}_{serial}.csv", hobo_csv(serial, f"Room 2.14 desk {k}", rows, 1))
        # reference re-reads its own rows, joins on UTC
        m = [lsf[k] * eh[lt - dt.timedelta(hours=1)] for lt, _ in rows]
        rr = [round(v, 1) for _, v in rows]
        per[k] = dict(readings=len(rows), k=round(sum(a * b for a, b in zip(m, rr)) / sum(a * a for a in m), 4),
                      mean_measured=round(sum(rr) / len(rr), 1), mean_modelled=round(sum(m) / len(m), 1),
                      trusted=len(rows) >= 30)
        if len(rows) >= 30:
            fit_m += m
            fit_r += rr
    k_fit = sum(a * b for a, b in zip(fit_m, fit_r)) / sum(a * a for a in fit_m)
    truth["s5"] = dict(k_overall=round(k_fit, 4), per_logger=per, untrusted=["LGR-4"], min_readings=30,
                       sky_factor={k: round(v * 10000, 1) for k, v in lsf.items()})
    # s6 move partition 1 m east
    moved = dict(FURN)
    x0, x1, y0, y1, z0, z1 = FURN["partition"]
    moved["partition"] = (x0 + 1.0, x1 + 1.0, y0, y1, z0, z1)
    tl6 = tris(moved)
    shaded6 = sorted(f"{p[0]:.2f},{p[1]:.2f}" for p in pts if direct(p, alt12, az12, tl6)[1])
    write(S / "s6" / "proposals" / "move-partition.json",
          json.dumps(dict(name="Partition 1 m east (proposal from the department)", base="room/furniture.obj",
                          move=[dict(object="partition", dx=1.0, dy=0.0, dz=0.0)]), indent=2) + "\n")
    truth["s6"] = dict(before=len(shaded), after=len(shaded6), newly_shaded=sorted(set(shaded6) - set(shaded)),
                       newly_sunlit=sorted(set(shaded) - set(shaded6)),
                       partition_after=[x0 + 1.0, x1 + 1.0], note="partition now spans x 4.6-6.6 m, more of window W2 (x 5-7) behind it")
    # s7 seasons
    seas = {}
    for date in ("2026-06-21", "2026-12-21"):
        y, mth, dd = map(int, date.split("-"))
        rows = []
        for h in range(9, 18):
            alt, az, off = sun(dt.datetime(y, mth, dd, h))
            rows.append(dict(local=f"{h:02d}:00", utc_offset=off, altitude=round(alt, 2), azimuth=round(az, 2),
                             lit_points=sum(1 for p in pts if direct(p, alt, az, tl)[0] > 0),
                             direct_P1=round(direct(CTRL["P1"], alt, az, tl)[0], 1)))
        seas[date] = rows
    truth["s7"] = dict(seasons=seas, sky_unchanged=True)
    # s8 coverage (eligible desks, occupied hours 09-17 local on the logger week, calibrated sky + layout A)
    ws = [dict(id="WS-1", x0=1.0, x1=2.6, y0=1.0, y1=1.8, eligible=True),
          dict(id="WS-2", x0=4.6, x1=6.2, y0=2.6, y1=3.4, eligible=True),
          dict(id="WS-3", x0=1.0, x1=2.6, y0=4.0, y1=4.8, eligible=True),
          dict(id="WS-4", x0=6.6, x1=7.8, y0=4.6, y1=5.8, eligible=False, note="printer and store, not a desk")]
    write(S / "s8" / "desks" / "workstations.json", json.dumps(dict(target_lux=300, workstations=ws), indent=2) + "\n")
    write(S / "s8" / "desks" / "occupancy.csv", "weekday,start,end\n" + "".join(f"{d},09:00,17:00\n" for d in
                                                                                ("Mon", "Tue", "Wed", "Thu", "Fri")))
    desk_pts = {w["id"]: [p for p in pts if w["x0"] <= p[0] <= w["x1"] and w["y0"] <= p[1] <= w["y1"]] for w in ws}
    desk_sf = {k: sum(sky_factor(p, tl) for p in v) / len(v) for k, v in desk_pts.items()}
    desk_ea = {k: sum(electric(p, lay_a, ies_by) for p in v) / len(v) for k, v in desk_pts.items()}
    cov_off = cov_on = n = 0
    per_desk = {}
    for w in ws:
        if not w["eligible"]:
            continue
        ok_off = ok_on = cnt = 0
        for d in range(5):
            for h in range(9, 17):
                t = dt.datetime(2026, 4, 13 + d, h - 1, 0)   # local h -> UTC h-1 (BST)
                e_sky = k_fit * desk_sf[w["id"]] * eh[t]
                ok_off += e_sky >= 300
                ok_on += e_sky + desk_ea[w["id"]] >= 300
                cnt += 1
        per_desk[w["id"]] = dict(points=len(desk_pts[w["id"]]), hours=cnt, met_lights_off=ok_off, met_layout_a=ok_on)
        cov_off += ok_off
        cov_on += ok_on
        n += cnt
    truth["s8"] = dict(eligible=["WS-1", "WS-2", "WS-3"], excluded=["WS-4"], hours_per_desk=40,
                       coverage_lights_off=round(cov_off / n, 4), coverage_layout_a=round(cov_on / n, 4),
                       per_desk=per_desk, desk_points={k: len(v) for k, v in desk_pts.items()},
                       rule="desk mean of its grid points >= 300 lx; hours 09:00-16:00 starts, 8 per day, 5 days")
    # s9 scenarios
    write(S / "s9" / "scenarios" / "approved-2025.json", json.dumps(dict(
        name="Approved refit (2025)", room="room/room214.json", site="room/site.json", furniture="room/furniture.obj",
        lighting="lighting/layout-A.json", calibration="loggers", date="2026-03-21", time="12:00"), indent=2) + "\n")
    write(S / "s9" / "scenarios" / "proposed-2026.json", json.dumps(dict(
        name="Proposed refit (2026)", room="room/room214.json", site="room/site.json", furniture="room/furniture.obj",
        furniture_moves="proposals/move-partition.json", lighting="lighting/layout-B.json", calibration="loggers",
        date="2026-03-21", time="12:00"), indent=2) + "\n")
    truth["s9"] = dict(approved_P2_electric=truth["s4"]["layout_a"]["P2"], proposed_P2_electric=truth["s4"]["layout_b"]["P2"],
                       proposed_noon_shaded=len(shaded6), approved_noon_shaded=len(shaded))
    truth["s10"] = dict(per_logger={k: dict(measured=v["mean_measured"], modelled=round(v["mean_modelled"], 1),
                                            ratio=round(v["mean_measured"] / v["mean_modelled"], 3)) for k, v in per.items()})
    # check inputs: an IES with TILT=INCLUDE (not supported) and a HOBO file with a gap
    write(C / "tilt-include.ies", ia.replace("TILT=NONE", "TILT=INCLUDE\n1\n3\n0 45 90\n1.0 0.98 0.95"))
    write(C / "room-no-windows.json", json.dumps(dict(ROOM, windows=[]), indent=2) + "\n")
    for k, v in truth.items():
        (T / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")


METHOD = """First-pass lighting method for small refits (Estates, building services) - what lumengrid computes

Coordinates: metres, origin at the room's south-west floor corner, x east, y north, z up.
Workplane: 0.75 m above the floor, grid points at the centres of 0.5 m cells (first point 0.25, 0.25).

Daylight, sky component only (no internally reflected component, no ground reflection; calibration with the
loggers absorbs the rest):
  - CIE standard overcast sky, L(g) = Lz (1 + 2 sin g) / 3, with Lz = 9 Eh / (7 pi), Eh = unobstructed horizontal
    illuminance (design value 10,000 lx from site.json, or the rooftop sensor reading).
  - Sky component at a point = glazing transmittance x integral over the visible window area of
    L(g) cos(incidence on the horizontal workplane) d(omega). Anything between the point and the window patch
    (partitions, cabinets) blocks that patch. Integrate finely enough that results settle (we use 5 cm patches).
Sun (clear-day scenarios only):
  - Sun position: NOAA general solar position equations (fractional-year form) for the site's latitude and
    longitude; clock times are local (Europe/London: GMT in winter, BST in summer).
  - Direct normal illuminance En = 100,000 x 0.7 ^ (AM ^ 0.678) lx, AM = 1 / sin(altitude).
  - Direct on the workplane = transmittance x En x sin(altitude) when the ray from the point to the sun passes
    through a window opening and hits no furniture; otherwise 0.
Electric light:
  - IES LM-63-2002 files, TILT=NONE only, type C photometry. Candela values x candela multiplier x ballast factor.
  - Point-source illuminance on the horizontal: E = I(theta, phi) cos(theta) / d^2, theta from the downward
    vertical, phi in the luminaire's own frame (rotation_deg in the layout turns the luminaire about z).
    Linear interpolation in theta and phi; horizontal angles 0-90 mean quadrant symmetry.
  - Furniture does not block electric light in this first pass. Results x the layout's maintenance factor.
"""

if __name__ == "__main__":
    main()
