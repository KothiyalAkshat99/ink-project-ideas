#!/usr/bin/env python3
"""floodcore asset generator (stdlib only, deterministic): python3 -I gen/build_all.py

Writes the research group's legacy material (network configs in the old kernel's keyword format, the C header and
C driver source, the students' ctypes script, legacy kernel outputs for 2022 and 2023), boundary hydrographs for
monsoon and flash-flood events, rating tables with danger levels, the ensemble inflows, and truth/.

Truth: `route()` below is variable-parameter Muskingum-Cunge exactly as notes/routing_method.txt states it, in
float64 for the new kernel and with every operation rounded to float32 for the legacy kernel's outputs (the old
kernel was REAL*4 Fortran). Hydrographs are generated (gamma-shaped monsoon waves, seeded); river and station names
are real places, every number is fictional.
"""
import csv
import io
import json
import math
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SM, CI, TR = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))
TRUTH = {}
CUSEC = 0.028316846592     # m3/s per ft3/s
FOOT = 0.3048


def put(rel, text, base=SM):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


# ------------------------------------------------------------------------------------------------ network
# reach: id, downstream id ("" at the outlet), length m, slope, manning n, width m, gauge station (or "")
NETWORK = [
    ("JAM-1", "JAM-2", 62000, 7.5e-5, 0.028, 3200, "Bahadurabad"),
    ("TEE-1", "JAM-2", 48000, 2.1e-4, 0.030, 900, "Kaunia"),
    ("JAM-2", "JAM-3", 71000, 7.0e-5, 0.028, 3600, "Sirajganj"),
    ("JAM-3", "PAD-2", 54000, 6.5e-5, 0.027, 4000, "Aricha"),
    ("GAN-1", "PAD-1", 66000, 5.5e-5, 0.026, 2200, "Hardinge Bridge"),
    ("PAD-1", "PAD-2", 58000, 5.2e-5, 0.026, 2600, "Goalundo"),
    ("PAD-2", "PAD-3", 69000, 4.8e-5, 0.025, 4500, "Bhagyakul"),
    ("MEG-1", "MEG-2", 52000, 4.0e-5, 0.031, 800, "Bhairab Bazar"),
    ("MEG-2", "PAD-3", 47000, 3.6e-5, 0.030, 1500, ""),
    ("PAD-3", "", 60000, 3.0e-5, 0.025, 6000, "Chandpur"),
]
BOUNDARY = {"JAM-1": "Brahmaputra at the border", "TEE-1": "Teesta at Dalia", "GAN-1": "Ganges at the border",
            "MEG-1": "Upper Meghna (Surma-Kushiyara)"}
LATERAL = {"JAM-2": 0.04, "PAD-2": 0.03, "MEG-2": 0.08, "PAD-3": 0.02}      # share of the reach's inflow, monsoon rain
# rating: Q = a (h - h0)^b, h in mPWD; danger level mPWD
RATING = {
    "Bahadurabad": (1650.0, 12.10, 1.62, 19.50), "Kaunia": (520.0, 24.80, 1.55, 29.00),
    "Sirajganj": (1580.0, 7.90, 1.65, 13.35), "Aricha": (1720.0, 3.60, 1.66, 9.40),
    "Hardinge Bridge": (1310.0, 6.20, 1.70, 14.25), "Goalundo": (1490.0, 3.10, 1.68, 8.65),
    "Bhagyakul": (2150.0, 0.90, 1.64, 6.30), "Bhairab Bazar": (610.0, 0.80, 1.58, 6.25),
    "Chandpur": (2600.0, -0.40, 1.60, 4.00),
}
FLASH_NETWORK = [   # the north-east haor rivers: short, steep reaches (Courant > 1 at 1 h steps in a flash flood)
    ("SUR-1", "SUR-2", 3000, 6.0e-4, 0.032, 180, "Sunamganj"),
    ("SUR-2", "KUS-2", 2500, 5.5e-4, 0.032, 200, ""),
    ("KUS-1", "KUS-2", 3000, 5.0e-4, 0.033, 160, "Sheola"),
    ("KUS-2", "", 3750, 3.0e-4, 0.032, 260, "Markuli"),
]
FLASH_RATING = {"Sunamganj": (95.0, 2.40, 1.55, 7.80), "Sheola": (80.0, 6.90, 1.50, 13.50), "Markuli": (120.0, 3.10, 1.55, 8.50)}


def order(net):
    ids = [r[0] for r in net]
    up = {i: [r[0] for r in net if r[1] == i] for i in ids}
    done, out = set(), []
    while len(out) < len(ids):
        for i in ids:
            if i not in done and all(u in done for u in up[i]):
                done.add(i)
                out.append(i)
    return out, up


# ------------------------------------------------------------------------------------------------ routing
def mc_coeffs(qref, L, S, n, B, dt, R):
    qref = R(max(qref, 1.0))
    y = R(R(R(qref * n) / R(B * R(math.sqrt(S)))) ** R(0.6))
    v = R(qref / R(B * y))
    c = R(R(5.0 / 3.0) * v)
    K = R(L / c)
    X = R(0.5 * R(1.0 - R(qref / R(R(R(B * S) * c) * L))))
    X = min(max(X, 0.0), 0.5)
    D = R(R(K * R(1.0 - X)) + R(0.5 * dt))
    C0 = R(R(R(-K) * X + R(0.5 * dt)) / D)
    C1 = R(R(R(K * X) + R(0.5 * dt)) / D)
    C2 = R(R(R(K * R(1.0 - X)) - R(0.5 * dt)) / D)
    return C0, C1, C2, c


def route(net, inflow, dt=3600.0, legacy=False, substep=False, lateral=None, q0=None):
    """inflow: {boundary reach: [Q per step]}; returns {reach: [outflow per step]} (m3/s)"""
    R = f32 if legacy else float
    lateral = lateral or {}
    ids, up = order(net)
    P = {r[0]: r for r in net}
    nt = len(next(iter(inflow.values())))
    out = {}
    for i in ids:
        _, _, L, S, n, B, _ = P[i]
        I = [R(sum(out[u][t] for u in up[i]) if up[i] else 0.0) for t in range(nt)]
        if i in inflow:
            I = [R(I[t] + R(inflow[i][t])) for t in range(nt)]
        if i in lateral:
            I = [R(I[t] * R(1.0 + lateral[i])) for t in range(nt)]
        m = 1
        if substep:
            peak = max(I)
            _, _, _, c = mc_coeffs(peak, L, S, n, B, dt, R)
            m = max(1, math.ceil(c * dt / L))
        Ls = L / m
        cur = I
        for _ in range(m):
            O = [R(cur[0] if q0 is None else q0[i])]
            for t in range(nt - 1):
                qref = R(R(R(cur[t] + cur[t + 1]) + O[t]) / R(3.0))
                C0, C1, C2, _ = mc_coeffs(qref, Ls, S, n, B, dt, R)
                O.append(R(R(R(C0 * cur[t + 1]) + R(C1 * cur[t])) + R(C2 * O[t])))
            cur = O
        out[i] = cur
    return out


def fixed_in(net, inflow, rid):
    """the inflow hydrograph of reach rid when the network is routed with sub-stepping"""
    ids, up = order(net)
    o = route(net, inflow, substep=True)
    I = [sum(o[u][t] for u in up[rid]) for t in range(len(next(iter(inflow.values()))))]
    if rid in inflow:
        I = [I[t] + inflow[rid][t] for t in range(len(I))]
    return I


def courant(net, q):
    res = {}
    for i, _, L, S, n, B, _ in net:
        _, _, _, c = mc_coeffs(q, L, S, n, B, 3600.0, float)
        res[i] = c * 3600.0 / L
    return res


MARGIN = {"Bahadurabad": 0.85, "Kaunia": 0.40, "Sirajganj": 1.10, "Aricha": 0.55, "Hardinge Bridge": 0.30,
          "Goalundo": -0.35, "Bhagyakul": 0.70, "Bhairab Bazar": 0.25, "Chandpur": 0.45,
          "Sunamganj": 1.20, "Sheola": 0.60, "Markuli": 0.90}


def fit_ratings(net, out, rating):
    """set a and h0 of each station so that the event's lowest flow sits 2.5-3.5 m under danger and the peak at
    danger + margin (keeps each station's b and danger level); rounded as the hydrology circle publishes them"""
    for i, _, _, _, _, _, st in net:
        if not st:
            continue
        _, _, b, dl = rating[st]
        qb, qp = min(out[i]), max(out[i])
        span = 3.0 + MARGIN[st]
        a = round(((qp ** (1 / b) - qb ** (1 / b)) / span) ** b, 1)
        h0 = round(dl - 3.0 - (qb / a) ** (1 / b), 2)
        rating[st] = (a, h0, b, dl)


def stage(st, q, rating=RATING):
    a, h0, b, _ = rating[st]
    return h0 + (max(q, 0.0) / a) ** (1.0 / b)


# ------------------------------------------------------------------------------------------------ hydrographs
def wave(nt, base, peaks, rng):
    """base flow plus gamma-shaped waves (start step, peak add, time to peak h), a little seeded noise"""
    q = []
    for t in range(nt):
        v = base
        for t0, add, tp in peaks:
            if t > t0:
                x = (t - t0) / tp
                v += add * (x * math.exp(1 - x)) ** 3.5
        q.append(round(v * (1 + rng.uniform(-0.004, 0.004)), 1))
    return q


def event(seed, nt, scale=1.0):
    rng = random.Random(seed)
    return {
        "JAM-1": wave(nt, 21000 * scale, [(30, 52000 * scale, 120 + rng.randint(-10, 10)), (260, 30000 * scale, 90)], rng),
        "TEE-1": wave(nt, 1500 * scale, [(20, 4800 * scale, 40), (200, 3000 * scale, 30)], rng),
        "GAN-1": wave(nt, 14000 * scale, [(80, 38000 * scale, 150)], rng),
        "MEG-1": wave(nt, 3500 * scale, [(10, 9000 * scale, 70), (300, 6000 * scale, 60)], rng),
    }


def bnd_names(inflow):
    return [r[0] for r in NETWORK + FLASH_NETWORK if r[0] in inflow]


def bnd_csv(inflow, nt, start, units="m3s", offset=0):
    names = bnd_names(inflow)
    k = 1 / CUSEC if units == "cusec" else 1.0
    rows = ["step,time," + ",".join(names)]
    for t in range(nt):
        rows.append(f"{t + offset},{stamp(start, t + offset)}," + ",".join(f"{inflow[n][t] * k:.1f}" for n in names))
    return "\n".join(rows) + "\n"


def stamp(start, t):
    y, m, d = start
    days = t // 24
    import datetime as _dt
    x = _dt.datetime(y, m, d, 6) + _dt.timedelta(hours=t)    # forecasts start 06:00 BST
    return x.strftime("%Y-%m-%d %H:%M")


def out_csv(net, out, nt, start, legacy=False, units="m3s"):
    ids = [r[0] for r in net]
    k = 1 / CUSEC if units == "cusec" else 1.0
    rows = ["step,time," + ",".join(ids)]
    for t in range(nt):
        if legacy:
            rows.append(f"{t},{stamp(start, t)}," + ",".join(f"{f32(out[i][t] * k):.2f}" for i in ids))
        else:
            rows.append(f"{t},{stamp(start, t)}," + ",".join(f"{out[i][t] * k:.3f}" for i in ids))
    return "\n".join(rows) + "\n"


def stage_csv(net, out, nt, start, rating=RATING):
    sts = [(r[0], r[6]) for r in net if r[6]]
    rows = ["step,time," + ",".join(s for _, s in sts)]
    for t in range(nt):
        rows.append(f"{t},{stamp(start, t)}," + ",".join(f"{stage(s, out[i][t], rating):.3f}" for i, s in sts))
    return "\n".join(rows) + "\n"


# ------------------------------------------------------------------------------------------------ config text
def cfg_text(net, name, units="SI", dt_h=1, extra=""):
    L = [f"* floodkern network file: {name}", f"UNITS = {units}", f"DT_HOURS = {dt_h}", ""]
    for i, dn, l, s, n, b, st in net:
        if units == "CUSEC":
            L.append(f"REACH {i} DOWN={dn or '-'} LENGTH_FT={l / FOOT:.1f} SLOPE={s:.2e} MANNING={n} WIDTH_FT={b / FOOT:.1f} GAUGE={st.replace(' ', '_') or '-'}")
        else:
            L.append(f"REACH {i} DOWN={dn or '-'} LENGTH_M={l} SLOPE={s:.2e} MANNING={n} WIDTH_M={b} GAUGE={st.replace(' ', '_') or '-'}")
    for i, f in LATERAL.items():
        if any(r[0] == i for r in net):
            L.append(f"LATERAL {i} FRACTION={f}")
    return "\n".join(L) + "\n" + extra


def rating_text(rating, units="SI"):
    rows = ["station,a,h0_mpwd,b,danger_mpwd"]
    for s, (a, h0, b, dl) in rating.items():
        rows.append(f"{s},{a},{h0:.2f},{b},{dl:.2f}")
    return "\n".join(rows) + "\n"


HEADER_V1 = r"""/* floodkern.h -- C interface of the flood routing kernel (v1, 2009). Used by ffdrive and the Python scripts. */
#ifndef FLOODKERN_H
#define FLOODKERN_H
#ifdef __cplusplus
extern "C" {
#endif

typedef struct fk_net fk_net;               /* opaque network handle */

#define FK_OK 0
#define FK_ERR_FILE 1
#define FK_ERR_PARSE 2
#define FK_ERR_ARG 3

/* load a network file (keyword format, see the manual); NULL on failure, *err set */
fk_net *fk_load(const char *path, int *err);
/* number of reaches, and the id of reach i (0-based, in file order); the string stays valid until fk_free */
int fk_nreach(const fk_net *net);
const char *fk_reach_id(const fk_net *net, int i);
/* route nt steps. inflow: nb x nt values, boundary reaches in file order, row-major (boundary 0 all steps, then
   boundary 1...). out: nreach x nt values, reaches in file order, row-major. Units as the network file says. */
int fk_route(fk_net *net, const double *inflow, int nb, int nt, double *out);
/* units: 0 = SI (m3/s, m), 1 = cusec and feet. Overrides the file. */
int fk_set_units(fk_net *net, int units);
void fk_free(fk_net *net);

#ifdef __cplusplus
}
#endif
#endif
"""

DRIVER_C = r"""/* ffdrive.c -- forecast driver (C89). Reads a network file and a boundary CSV, calls floodkern, writes outflows.
   Build: cc -O2 -o ffdrive ffdrive.c -I../include -L../lib -lfloodkern */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "floodkern.h"

#define MAXB 16
#define MAXT 4000

static double inflow[MAXB * MAXT];

int main(int argc, char **argv)
{
    FILE *f;
    char line[4096];
    int err = 0, nb = 0, nt = 0, i, t, n;
    fk_net *net;
    double *out;
    if (argc < 4) {
        fprintf(stderr, "usage: ffdrive NETWORK BOUNDARY.csv OUT.csv\n");
        return 2;
    }
    net = fk_load(argv[1], &err);
    if (!net) {
        fprintf(stderr, "fk_load failed: %d\n", err);
        return 1;
    }
    f = fopen(argv[2], "r");
    if (!f) { perror(argv[2]); return 1; }
    if (fgets(line, sizeof line, f)) {               /* header: step,time,b1,b2,... */
        char *p = line;
        for (; *p; p++) if (*p == ',') nb++;
        nb -= 1;
    }
    while (fgets(line, sizeof line, f) && nt < MAXT) {
        char *p = strchr(line, ',');
        if (!p) break;
        p = strchr(p + 1, ',');
        for (i = 0; i < nb && p; i++) {
            inflow[i * MAXT + nt] = atof(p + 1);
            p = strchr(p + 1, ',');
        }
        nt++;
    }
    fclose(f);
    {   /* compact to nb x nt */
        double *in = malloc(sizeof(double) * nb * nt);
        for (i = 0; i < nb; i++) for (t = 0; t < nt; t++) in[i * nt + t] = inflow[i * MAXT + t];
        n = fk_nreach(net);
        out = malloc(sizeof(double) * n * nt);
        err = fk_route(net, in, nb, nt, out);
        free(in);
    }
    if (err != FK_OK) { fprintf(stderr, "fk_route failed: %d\n", err); return 1; }
    f = fopen(argv[3], "w");
    fprintf(f, "step");
    for (i = 0; i < n; i++) fprintf(f, ",%s", fk_reach_id(net, i));
    fprintf(f, "\n");
    for (t = 0; t < nt; t++) {
        fprintf(f, "%d", t);
        for (i = 0; i < n; i++) fprintf(f, ",%.2f", out[i * nt + t]);
        fprintf(f, "\n");
    }
    fclose(f);
    free(out);
    fk_free(net);
    return 0;
}
"""

V1_CALLER = r"""/* v1_caller.c -- an old caller of the v1 interface (from the 2019 student project), never recompiled against v2.
   Prints the outflow of every reach at steps 0, 100, 200, ... with 1 decimal. */
#include <stdio.h>
#include <stdlib.h>
#include "floodkern.h"

int main(int argc, char **argv)
{
    int err = 0, nb, nt, i, t, n;
    double *in, *out;
    FILE *f;
    fk_net *net;
    if (argc < 4) return 2;
    nb = atoi(argv[3]);
    net = fk_load(argv[1], &err);
    if (!net) { printf("load error %d\n", err); return 1; }
    f = fopen(argv[2], "rb");                 /* raw little-endian doubles, nb x nt */
    fseek(f, 0, SEEK_END);
    nt = (int)(ftell(f) / (long)sizeof(double)) / nb;
    fseek(f, 0, SEEK_SET);
    in = malloc(sizeof(double) * nb * nt);
    if (fread(in, sizeof(double), (size_t)(nb * nt), f) != (size_t)(nb * nt)) return 1;
    fclose(f);
    n = fk_nreach(net);
    out = malloc(sizeof(double) * n * nt);
    err = fk_route(net, in, nb, nt, out);
    if (err) { printf("route error %d\n", err); return 1; }
    for (t = 0; t < nt; t += 100)
        for (i = 0; i < n; i++)
            printf("%d %s %.1f\n", t, fk_reach_id(net, i), out[i * nt + t]);
    printf("bad path -> %s\n", fk_load("/nonexistent/net.cfg", &err) == NULL && err == FK_ERR_FILE ? "FK_ERR_FILE" : "WRONG");
    fk_free(net);
    free(in);
    free(out);
    return 0;
}
"""

PY_SCRIPT = r'''"""run_forecast.py -- the students' ctypes script (2021). python3 run_forecast.py LIB NETWORK BOUNDARY.csv"""
import csv
import ctypes
import sys

lib = ctypes.CDLL(sys.argv[1])
lib.fk_load.restype = ctypes.c_void_p
lib.fk_load.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]
lib.fk_nreach.argtypes = [ctypes.c_void_p]
lib.fk_reach_id.restype = ctypes.c_char_p
lib.fk_reach_id.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.fk_route.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_double)]
lib.fk_free.argtypes = [ctypes.c_void_p]

err = ctypes.c_int(0)
net = lib.fk_load(sys.argv[2].encode(), ctypes.byref(err))
rows = list(csv.reader(open(sys.argv[3])))
names = rows[0][2:]
nt, nb = len(rows) - 1, len(names)
flat = [float(rows[1 + t][2 + b]) for b in range(nb) for t in range(nt)]
inflow = (ctypes.c_double * len(flat))(*flat)
n = lib.fk_nreach(net)
out = (ctypes.c_double * (n * nt))()
lib.fk_route(net, inflow, nb, nt, out)
ids = [lib.fk_reach_id(net, i).decode() for i in range(n)]
peak = {ids[i]: max(out[i * nt:(i + 1) * nt]) for i in range(n)}
for k in ids:
    print(f"{k} peak {peak[k]:.0f}")
lib.fk_free(net)
'''

ROUTING_NOTES = r"""How the kernel routes (Nusrat, from the 2009 manual and reading floodkern.f line by line)

Variable-parameter Muskingum-Cunge per reach, reaches in upstream-to-downstream order (a reach's inflow is the sum
of the outflows of the reaches that drain into it, plus its boundary hydrograph if it has one; a LATERAL reach then
multiplies its inflow by 1 + FRACTION). Time step DT_HOURS (dt in seconds below).
For each step t -> t+1 of a reach with length L, slope S, Manning n, width B (wide rectangular channel):
  Qref = (I[t] + I[t+1] + O[t]) / 3, at least 1 m3/s
  y = (Qref n / (B sqrt(S)))^0.6        v = Qref / (B y)        c = 5/3 v
  K = L / c      X = 0.5 (1 - Qref / (B S c L)), clamped to [0, 0.5]
  D = K (1 - X) + dt/2
  C0 = (-K X + dt/2) / D   C1 = (K X + dt/2) / D   C2 = (K (1 - X) - dt/2) / D
  O[t+1] = C0 I[t+1] + C1 I[t] + C2 O[t]
O[0] = I[0] (the reach starts in steady state).
Gauge stage from the station's rating: Q = a (h - h0)^b, so h = h0 + (Q / a)^(1/b), metres PWD.
The old kernel is REAL*4 throughout and prints flows with 2 decimals; the rewrite computes in double.
Acceptance (agreed with Dr. Rahman): every outflow within 0.05% or 0.5 m3/s of the legacy output, whichever is
larger, for the whole event; stages within 1 cm.
"""

CLI_NOTE = """What the new command line should print (Nusrat)

floodcore route NETWORK BOUNDARY.csv  ->  CSV on stdout: step,time,<reach ids in network-file order>, flows in the
network's units with 3 decimals, one row per step. BOUNDARY.csv has step,time and one column per boundary reach,
matched to reaches by its header.
floodcore stage NETWORK BOUNDARY.csv --ratings RATINGS.csv -> step,time,<gauge stations in file order>, mPWD, 3 dec.
Times are BST (UTC+6), as in the boundary file.
"""

DANGER_NOTE = """Danger-level report for the morning bulletin (from the hydrology circle)

floodcore danger NETWORK BOUNDARY.csv --ratings RATINGS.csv
  station,peak_mpwd,danger_mpwd,first_above,hours_above
one row per gauge station in network-file order; stages in metres PWD with 2 decimals; first_above is the first
step's time (YYYY-MM-DD HH:MM, BST) with the stage strictly above danger, empty if never; hours_above counts steps
above danger (1 h steps).
"""

ABI_V2_H = r"""/* floodkern2.h -- v2 additions (Nusrat's draft, agreed with the driver maintainers). v1 (floodkern.h) stays
   exactly as it is: same symbols, same behaviour, so programs built against v1 keep working without recompiling. */
#ifndef FLOODKERN2_H
#define FLOODKERN2_H
#include "floodkern.h"
#ifdef __cplusplus
extern "C" {
#endif

#define FK_ABI_VERSION 2
#define FK_ERR_THREADS 5

/* "2.<minor>.<patch>" */
const char *fk2_version(void);
/* route nmem ensemble members at once. members: nmem x nb x nt (member, then boundary in file order, then step);
   out: nmem x nreach x nt. threads >= 1 (anything else: FK_ERR_THREADS); results must not depend on threads. */
int fk2_route_ensemble(fk_net *net, const double *members, int nmem, int nb, int nt, int threads, double *out);
/* text of the last error on this thread, "" if none */
const char *fk2_last_error(void);

#ifdef __cplusplus
}
#endif
#endif
"""

V2_CALLER = r"""/* v2_caller.c -- checks the v2 additions. Prints the version's major digit, then member/step/reach outflows. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "floodkern2.h"

int main(int argc, char **argv)
{
    int err = 0, nb, nt, nmem = 3, i, t, m, n;
    double *in, *out;
    FILE *f;
    fk_net *net;
    if (argc < 4) return 2;
    nb = atoi(argv[3]);
    printf("major %c\n", fk2_version()[0]);
    net = fk_load(argv[1], &err);
    f = fopen(argv[2], "rb");
    fseek(f, 0, SEEK_END);
    nt = (int)(ftell(f) / (long)sizeof(double)) / (nb * nmem);
    fseek(f, 0, SEEK_SET);
    in = malloc(sizeof(double) * nmem * nb * nt);
    if (fread(in, sizeof(double), (size_t)(nmem * nb * nt), f) != (size_t)(nmem * nb * nt)) return 1;
    fclose(f);
    n = fk_nreach(net);
    out = malloc(sizeof(double) * nmem * n * nt);
    err = fk2_route_ensemble(net, in, nmem, nb, nt, 2, out);
    if (err) { printf("ensemble error %d %s\n", err, fk2_last_error()); return 1; }
    for (m = 0; m < nmem; m++)
        for (t = 0; t < nt; t += 120)
            for (i = 0; i < n; i++)
                printf("%d %d %s %.1f\n", m, t, fk_reach_id(net, i), out[((size_t)m * n + i) * nt + t]);
    err = fk2_route_ensemble(net, in, nmem, nb, nt, 0, out);
    printf("threads=0 -> %d\n", err);
    fk_free(net);
    return 0;
}
"""

FLASH_REPORT = """From: Upazila flood monitoring team, Sunamganj -- field report, 4 April 2026

The pre-monsoon flash flood came down the Surma overnight on 3-4 April. Our hourly forecast from the new kernel had
the Markuli peak at about 4,130 m3/s and early; when Rafiq split the haor reaches into short pieces in his
spreadsheet the peak came out about 4,270. The reaches up here are 2.5-3.75 km long and the flood wave is fast, so
c dt / dx is well above 1 at hourly steps. Agreed with Nusrat: when c at a reach's highest inflow of the run, times
dt, is more than the reach length, split the reach into m = ceil(c dt / L) equal sub-reaches (same slope, width,
roughness) and route through them in turn. Reaches with c dt / L <= 1 must give exactly what they gave before.
Files: networks/haor_northeast.cfg, networks/ratings_haor_2026.csv, events/2026_flash/boundary.csv.
"""

ENSEMBLE_NOTE = """Ensemble forecasts (51 members from the weather centre's ensemble, routed through our network)

floodcore ensemble NETWORK MEMBERS.csv --ratings RATINGS.csv --threads N
MEMBERS.csv: member,step,<boundary reaches in file order>.
Output CSV: station,step,mean,p10,p50,p90,p_above_danger for every gauge station (file order) at steps 0, 6,
12, ... ; flows in m3/s with 3 decimals; p10/p50/p90 are the 6th, 26th and 46th smallest of the 51 member flows
(positions 5, 25, 45 from 0); p_above_danger is the share of members whose stage is strictly above danger, 4 decimals.
The output must be byte-for-byte the same for any --threads.
"""

BULLETIN_NOTE = """Bangla bulletin lines (for the district offices; template from the hydrology circle)

floodcore bulletin NETWORK BOUNDARY.csv --ratings RATINGS.csv --names config/station_names_bn.csv --at STEP
one line per gauge station in file order:
  <Bangla name>: <stage, 2 decimals, Bengali digits> মিটার, বিপদসীমার <|stage - danger| in cm, no decimals, Bengali digits> সেমি <উপরে|নিচে>
উপরে when the stage is strictly above danger, নিচে otherwise. Digits ০১২৩৪৫৬৭৮৯, decimal point ".".
"""

UNITS_MEMO = """Retiring the cusec mode (Nusrat, after the March methods meeting)

Nobody has produced a cusec forecast since 2011, and two students lost a week in February to a config that said
UNITS = CUSEC while the boundary file was in m3/s. The kernel will only run SI from now on.
- floodcore refuses a network file with UNITS = CUSEC and says to run `floodcore migrate`.
- floodcore migrate OLD.cfg -o NEW.cfg [--boundary OLD.csv --boundary-out NEW.csv] writes an SI network (and
  boundary) and prints one line per converted value:  REACH <id> LENGTH_FT=<old> -> LENGTH_M=<new, 2 decimals>
  (WIDTH_FT the same way), and for the boundary "BOUNDARY <n> values cusec -> m3/s".
  1 ft = 0.3048 m; 1 cusec = 0.028316846592 m3/s; converted values are used unrounded.
- fk_set_units stays in the library so old programs still link, but returns 4 (FK_ERR_REMOVED) for cusec.
"""

HOTSTART_NOTE = """Hot start (Nusrat)

The daily forecast should not re-route the whole season. floodcore route ... --save-state FILE writes the state after
the last step (every reach's outflow and inflow at that step); floodcore route NETWORK NEXT.csv --state FILE continues
from it, NEXT.csv starting at the step after the saved one (step numbers continue). The continued run must equal the
uninterrupted run exactly (same digits).
"""


def main():
    os.makedirs(TR, exist_ok=True)
    net_cfg = cfg_text(NETWORK, "Jamuna-Padma-Meghna, 2009 layout")
    put("networks/gbm_main.cfg", net_cfg)
    put("notes/routing_method.txt", ROUTING_NOTES)
    put("notes/cli_output.txt", CLI_NOTE)
    put("notes/danger_report.txt", DANGER_NOTE)
    put("notes/floodkern2_draft.h", ABI_V2_H)
    put("notes/field_report_sunamganj_2026-04-04.txt", FLASH_REPORT)
    put("notes/ensemble.txt", ENSEMBLE_NOTE)
    put("notes/bulletin_bn.txt", BULLETIN_NOTE)
    put("notes/retiring_cusec_mode.txt", UNITS_MEMO)
    put("notes/hot_start.txt", HOTSTART_NOTE)
    put("legacy/include/floodkern.h", HEADER_V1)
    put("legacy/driver/ffdrive.c", DRIVER_C)
    put("legacy/python/run_forecast.py", PY_SCRIPT)
    nt = 480
    # ---------------- s1/s2: one event, routed in double (the new kernel)
    ev = {2022: (event(2022, nt), (2022, 6, 15)), 2023: (event(2023, nt, 0.9), (2023, 7, 2)), 2024: (event(2024, nt, 1.12), (2024, 7, 1))}
    for y, (inf, start) in ev.items():
        put(f"events/{y}/boundary.csv", bnd_csv(inf, nt, start))
    inf24, st24 = ev[2024]
    o24 = route(NETWORK, inf24, lateral=LATERAL)
    fit_ratings(NETWORK, o24, RATING)
    put("networks/ratings_2024.csv", rating_text(RATING))
    put("route_2024.csv", out_csv(NETWORK, o24, nt, st24), TR)
    put("stage_2024.csv", stage_csv(NETWORK, o24, nt, st24), TR)
    single = {"JAM-1": inf24["JAM-1"]}
    put("networks/jamuna_one_reach.cfg", cfg_text([("JAM-1", "", 62000, 7.5e-5, 0.028, 3200, "Bahadurabad")], "Bahadurabad reach alone"), CI)
    put("events/jam1_2024.csv", bnd_csv(single, nt, st24), CI)
    o1 = route([NETWORK[0]], single)
    put("route_jam1_2024.csv", out_csv([NETWORK[0]], o1, nt, st24), TR)
    TRUTH["s1"] = dict(jam1_peak=round(max(o1["JAM-1"]), 3), jam1_peak_step=o1["JAM-1"].index(max(o1["JAM-1"])),
                       courant_peak={k: round(v, 3) for k, v in courant(NETWORK, 80000).items()})
    TRUTH["s2"] = dict(peaks={k: round(max(v), 1) for k, v in o24.items()})
    # ---------------- s3: legacy outputs (float32) -- 2022/2023 in samples, 2024 in truth
    for y, (inf, start) in ev.items():
        leg = route(NETWORK, inf, legacy=True, lateral=LATERAL)
        txt = out_csv(NETWORK, leg, nt, start, legacy=True)
        if y == 2024:
            put("legacy_2024.csv", txt, TR)
            dev = max(abs(leg[i][t] - o24[i][t]) / max(abs(leg[i][t]), 1.0) for i in o24 for t in range(nt))
            TRUTH["s3"] = dict(max_rel_dev_new_vs_legacy=dev, tol_rel=5e-4, tol_abs=0.5)
        else:
            put(f"legacy/outputs/{y}_outflow.csv", txt)
    # ---------------- s4: stages and danger levels
    rows = []
    sts = [(r[0], r[6]) for r in NETWORK if r[6]]
    for i, s in sts:
        dl = RATING[s][3]
        hs = [stage(s, q) for q in o24[i]]
        above = [t for t, h in enumerate(hs) if h > dl]
        rows.append(dict(station=s, peak=round(max(hs), 2), first_above=stamp(st24, above[0]) if above else "",
                         hours_above=len(above)))
    TRUTH["s4"] = {r["station"]: r for r in rows}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["station", "peak_mpwd", "danger_mpwd", "first_above", "hours_above"])
    for r in rows:
        w.writerow([r["station"], f"{r['peak']:.2f}", f"{RATING[r['station']][3]:.2f}", r["first_above"], r["hours_above"]])
    put("danger_2024.csv", buf.getvalue(), TR)
    # ---------------- s5: v1 callers (C program and Python) -- raw boundary file for the C caller
    b = bnd_names(inf24)
    raw = b"".join(struct.pack("<d", inf24[k][t]) for k in b for t in range(nt))
    with open(_mk(os.path.join(CI, "abi", "boundary_2024.f64")), "wb") as f:
        f.write(raw)
    put("abi/v1_caller.c", V1_CALLER, CI)
    order_file = [r[0] for r in NETWORK]
    lines = []
    for t in range(0, nt, 100):
        for i in order_file:
            lines.append(f"{t} {i} {o24[i][t]:.1f}")
    lines.append("bad path -> FK_ERR_FILE")
    put("v1_caller_2024.txt", "\n".join(lines) + "\n", TR)
    put("abi/v2_caller.c", V2_CALLER, CI)
    peaks = "".join(f"{i} peak {max(o24[i]):.0f}\n" for i in order_file)
    put("python_v1_2024.txt", peaks, TR)
    # boundary order note: the C ABI's boundary order is "boundary reaches in file order"
    TRUTH["s5"] = dict(boundary_file_order=[r[0] for r in NETWORK if r[0] in inf24], raw_order=b)
    # ---------------- s6: flash flood (Courant > 1)
    rng = random.Random(406)
    fnt = 240
    finf = {"SUR-1": wave(fnt, 120, [(12, 4000, 4), (90, 2800, 4)], rng), "KUS-1": wave(fnt, 90, [(20, 2800, 6)], rng)}
    put("networks/haor_northeast.cfg", cfg_text(FLASH_NETWORK, "north-east haor rivers, 2026"))
    put("events/2026_flash/boundary.csv", bnd_csv(finf, fnt, (2026, 4, 3)))
    naive = route(FLASH_NETWORK, finf)
    fixed = route(FLASH_NETWORK, finf, substep=True)
    fit_ratings(FLASH_NETWORK, fixed, FLASH_RATING)
    put("networks/ratings_haor_2026.csv", rating_text(FLASH_RATING))
    put("route_flash_2026.csv", out_csv(FLASH_NETWORK, fixed, fnt, (2026, 4, 3)), TR)
    TRUTH["s6"] = dict(naive_min={k: round(min(v), 1) for k, v in naive.items()}, fixed_min={k: round(min(v), 1) for k, v in fixed.items()},
                       courant={k: round(v, 2) for k, v in courant(FLASH_NETWORK, 2600).items()},
                       peak_markuli=round(max(fixed["KUS-2"]), 1), peak_markuli_naive=round(max(naive["KUS-2"]), 1),
                       substeps={i: max(1, math.ceil(mc_coeffs(max(fixed_in(FLASH_NETWORK, finf, i)), L, S, n, B, 3600.0, float)[3] * 3600.0 / L))
                                 for i, _, L, S, n, B, _ in FLASH_NETWORK})
    # legacy events must be untouched by sub-stepping
    assert route(NETWORK, inf24, lateral=LATERAL, substep=True) == o24
    # ---------------- s7: ensemble of 51 members
    ens_rows = ["member,step," + ",".join(bnd_names(inf24))]
    members = []
    for m in range(51):
        r = random.Random(5100 + m)
        f = {k: [round(q * (1 + 0.18 * (r.random() - 0.5) * min(1.0, t / 120.0)), 1) for t, q in enumerate(v)] for k, v in inf24.items()}
        if m == 0:
            f = {k: list(v) for k, v in inf24.items()}
        members.append(f)
        for t in range(nt):
            ens_rows.append(f"{m},{t}," + ",".join(f"{f[k][t]:.1f}" for k in bnd_names(inf24)))
    put("events/2024_ensemble/members.csv", "\n".join(ens_rows) + "\n")
    outs = [route(NETWORK, f, lateral=LATERAL) for f in members]
    b = bnd_names(inf24)
    raw3 = b"".join(struct.pack("<d", members[m][k][t]) for m in range(3) for k in b for t in range(nt))
    with open(_mk(os.path.join(CI, "abi", "members3_2024.f64")), "wb") as f:
        f.write(raw3)
    l2 = ["major 2"]
    for m in range(3):
        for t in range(0, nt, 120):
            for i in [r[0] for r in NETWORK]:
                l2.append(f"{m} {t} {i} {outs[m][i][t]:.1f}")
    l2.append("threads=0 -> 5")
    put("v2_caller_2024.txt", "\n".join(l2) + "\n", TR)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["station", "step", "mean", "p10", "p50", "p90", "p_above_danger"])
    for i, s in sts:
        dl = RATING[s][3]
        for t in range(0, nt, 6):
            qs = sorted(o[i][t] for o in outs)
            hs = [stage(s, q) for q in qs]
            mean = sum(qs) / 51.0
            w.writerow([s, t, f"{mean:.3f}", f"{qs[5]:.3f}", f"{qs[25]:.3f}", f"{qs[45]:.3f}", f"{sum(1 for h in hs if h > dl) / 51.0:.4f}"])
    put("ensemble_2024.csv", buf.getvalue(), TR)
    # ---------------- s8: Bangla bulletin (Bengali digits)
    BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    BN_NAME = {"Bahadurabad": "বাহাদুরাবাদ", "Kaunia": "কাউনিয়া", "Sirajganj": "সিরাজগঞ্জ", "Aricha": "আরিচা",
               "Hardinge Bridge": "হার্ডিঞ্জ ব্রিজ", "Goalundo": "গোয়ালন্দ", "Bhagyakul": "ভাগ্যকুল",
               "Bhairab Bazar": "ভৈরব বাজার", "Chandpur": "চাঁদপুর"}
    put("config/station_names_bn.csv", "station,name_bn\n" + "".join(f"{k},{v}\n" for k, v in BN_NAME.items()))
    t48 = 48 + 72
    bl = {}
    for i, s in sts:
        h = stage(s, o24[i][t48])
        bl[s] = dict(stage=f"{h:.2f}", bn=f"{h:.2f}".translate(BN), name=BN_NAME[s], above=h > RATING[s][3],
                     diff=f"{abs(h - RATING[s][3]) * 100:.0f}".translate(BN))
    TRUTH["s8"] = dict(step=t48, stations=bl)
    lines = []
    for i, s_ in sts:
        x = bl[s_]
        lines.append(f"{x['name']}: {x['bn']} মিটার, বিপদসীমার {x['diff']} সেমি {'উপরে' if x['above'] else 'নিচে'}")
    put("bulletin_step120.txt", "\n".join(lines) + "\n", TR)
    # ---------------- s9: legacy unit mode configs
    put("networks/legacy/gbm_main_1998_cusec.cfg", cfg_text(NETWORK, "Jamuna-Padma-Meghna, 1998 layout (cusec)", units="CUSEC"))
    put("events/1998/boundary_cusec.csv", bnd_csv(event(1998, 240, 1.25), 240, (1998, 8, 20), units="cusec"))
    put("networks/legacy/meghna_2004_cusec.cfg", cfg_text(NETWORK[7:], "Meghna only, 2004 (cusec)", units="CUSEC"))
    mig, net98 = [], []
    for i, dn, l, sl, n, b, st in NETWORK:
        lf, wf = round(l / FOOT, 1), round(b / FOOT, 1)
        mig.append(dict(reach=i, length_ft=f"{lf:.1f}", length_m=f"{lf * FOOT:.2f}", width_ft=f"{wf:.1f}", width_m=f"{wf * FOOT:.2f}"))
        net98.append((i, dn, lf * FOOT, sl, n, wf * FOOT, st))
    TRUTH["s9"] = dict(reaches={m["reach"]: m for m in mig}, n_reaches=len(NETWORK), meghna_reaches=3)
    e98 = event(1998, 240, 1.25)
    in98 = {k: [round(q / CUSEC, 1) * CUSEC for q in v] for k, v in e98.items()}
    o98 = route(net98, in98, lateral=LATERAL)
    put("route_1998_migrated.csv", out_csv(NETWORK, o98, 240, (1998, 8, 20)), TR)
    TRUTH["s9"]["peak_chandpur_m3s_1998"] = round(max(o98["PAD-3"]), 1)
    # ---------------- s10: hot start
    first = {k: v[:240] for k, v in inf24.items()}
    o_first = route(NETWORK, first, lateral=LATERAL)
    TRUTH["s10"] = dict(split_step=240, note="a run of steps 0-239, saved, then resumed for 240-479 equals the 480-step run",
                        out_239={k: round(v[239], 3) for k, v in o_first.items()}, out_400={k: round(o24[k][400], 3) for k in o24})
    put("events/2024/boundary_part1.csv", bnd_csv(first, 240, st24))
    second = {k: v[240:] for k, v in inf24.items()}
    put("events/2024/boundary_part2.csv", bnd_csv(second, 240, st24, offset=240))
    ids = [r[0] for r in NETWORK]
    rows2 = ["step,time," + ",".join(ids)] + [f"{t},{stamp(st24, t)}," + ",".join(f"{o24[i][t]:.3f}" for i in ids) for t in range(240, nt)]
    put("route_2024_part2.csv", "\n".join(rows2) + "\n", TR)
    with open(os.path.join(TR, "floodcore.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


def _mk(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


if __name__ == "__main__":
    main()
