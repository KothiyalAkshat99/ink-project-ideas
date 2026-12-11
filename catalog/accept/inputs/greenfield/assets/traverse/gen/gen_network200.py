"""s10 speed check: a 200-station network (directions + distances) in the same CSV layout as jobs/s6.

Usage: <python> -I gen_network200.py --out net200/ [--n 200 --seed 200]
Writes dispute_network.csv + fixed.csv + fixed_revised.csv (s10) + _true_coords.csv (QA side). < 1 MB; generated at session time.
2026-12-07 (additive): --qa-reference FILE also writes the reference least-squares adjustment (QA side, keep it out of
the project) on fixed.csv and on fixed_revised.csv: sigma0^2, dof, worst standardised residual, largest error
ellipse, coordinates. Computed from the WRITTEN csv files; no extra random draws, earlier files byte-identical.
"""
import argparse
import csv
import math
import os

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--n", type=int, default=200)
ap.add_argument("--seed", type=int, default=200)
ap.add_argument("--qa-reference", default=None, help="write the reference adjustment JSON here (QA side)")
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
os.makedirs(a.out, exist_ok=True)
side = int(math.ceil(math.sqrt(a.n)))
pts = {}
for i in range(a.n):
    pts[f"S{i + 1:03d}"] = (530000 + (i % side) * 180 + rng.normal(0, 30), 676000 + (i // side) * 160 + rng.normal(0, 30))
ids = list(pts)


def brg(p, q):
    return math.atan2(q[0] - p[0], q[1] - p[1]) % (2 * math.pi)


with open(os.path.join(a.out, "dispute_network.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["type", "from", "to", "value", "unit", "sigma"])
    done = set()
    for s in ids:
        near = sorted(ids, key=lambda t: math.dist(pts[s], pts[t]))[1:5]
        o = rng.uniform(0, 2 * math.pi)
        for t in near:
            dd = math.degrees((brg(pts[s], pts[t]) - o + rng.normal(0, 1.5) / 206264.8) % (2 * math.pi))
            tenths = round(dd * 36000)
            d_, rem = divmod(tenths, 36000)
            m_, st10 = divmod(rem, 600)
            w.writerow(["DIR", s, t, f"{d_:03d}.{m_:02d}{st10:03d}", "ddd.mmsss", "1.5 sec"])
            key = tuple(sorted((s, t)))
            if key not in done:
                done.add(key)
                d = math.dist(pts[s], pts[t])
                w.writerow(["DIST", s, t, f"{d + rng.normal(0, 0.001 + 1.5e-6 * d):.4f}", "m", "1mm+1.5ppm"])
with open(os.path.join(a.out, "fixed.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["point", "E", "N"])
    for p in (ids[0], ids[-1]):
        w.writerow([p, f"{pts[p][0]:.3f}", f"{pts[p][1]:.3f}"])
with open(os.path.join(a.out, "fixed_revised.csv"), "w", newline="") as f:   # s10: OSi revision, a few cm
    w = csv.writer(f)
    w.writerow(["point", "E", "N", "revision"])
    for p, (dE, dN) in ((ids[0], (0.031, -0.018)), (ids[-1], (-0.012, 0.027))):
        w.writerow([p, f"{pts[p][0] + dE:.3f}", f"{pts[p][1] + dN:.3f}", "revised"])
with open(os.path.join(a.out, "_true_coords.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["point", "E", "N"])
    for p in ids:
        w.writerow([p, f"{pts[p][0]:.4f}", f"{pts[p][1]:.4f}"])
print(a.n, "stations")


def reference(out_dir, path):
    """direction + distance LSA (one orientation unknown per station), weights 1.5" and 1 mm + 1.5 ppm."""
    import json
    rho = 180 / math.pi * 3600
    sd = 1.5 / rho
    dirs, dists = [], []
    for r in list(csv.reader(open(os.path.join(out_dir, "dispute_network.csv"))))[1:]:
        if r[0] == "DIR":
            dd, rest = r[3].split(".")
            dirs.append((r[1], r[2], math.radians(int(dd) + int(rest[:2]) / 60 + int(rest[2:]) / 36000)))
        else:
            v = float(r[3])
            dists.append((r[1], r[2], v, 0.001 + 1.5e-6 * v))
    X0 = {r[0]: [float(r[1]), float(r[2])] for r in list(csv.reader(open(os.path.join(out_dir, "_true_coords.csv"))))[1:]}
    res = {}
    for tag, fname in (("control_original", "fixed.csv"), ("control_revised", "fixed_revised.csv")):
        fixed = {r[0]: (float(r[1]), float(r[2])) for r in list(csv.reader(open(os.path.join(out_dir, fname))))[1:]}
        X = {p: list(fixed.get(p, c)) for p, c in X0.items()}
        unk = [p for p in X if p not in fixed]
        sts = sorted({d[0] for d in dirs})
        col = {p: 2 * i for i, p in enumerate(unk)}
        ocol = {s_: 2 * len(unk) + i for i, s_ in enumerate(sts)}
        nU = 2 * len(unk) + len(sts)
        for it in range(15):
            ori = {}
            for s_ in sts:
                vals = [brg(X[s_], X[t]) - v for (s2, t, v) in dirs if s2 == s_]
                ori[s_] = math.atan2(sum(math.sin(x) for x in vals), sum(math.cos(x) for x in vals))
            A = np.zeros((len(dirs) + len(dists), nU))
            l = np.zeros(len(dirs) + len(dists))
            w = np.zeros(len(dirs) + len(dists))
            lab = []
            for k, (s_, t, v) in enumerate(dirs):
                dE, dN = X[t][0] - X[s_][0], X[t][1] - X[s_][1]
                d2 = dE * dE + dN * dN
                if s_ in col:
                    A[k, col[s_]] += -dN / d2
                    A[k, col[s_] + 1] += dE / d2
                if t in col:
                    A[k, col[t]] += dN / d2
                    A[k, col[t] + 1] += -dE / d2
                A[k, ocol[s_]] = -1
                l[k] = ((v - (brg(X[s_], X[t]) - ori[s_]) + math.pi) % (2 * math.pi)) - math.pi
                w[k] = 1 / sd ** 2
                lab.append(["DIR", s_, t])
            for j, (p, q, v, sg) in enumerate(dists):
                k = len(dirs) + j
                dE, dN = X[q][0] - X[p][0], X[q][1] - X[p][1]
                d = math.hypot(dE, dN)
                if p in col:
                    A[k, col[p]] -= dE / d
                    A[k, col[p] + 1] -= dN / d
                if q in col:
                    A[k, col[q]] += dE / d
                    A[k, col[q] + 1] += dN / d
                l[k] = v - d
                w[k] = 1 / sg ** 2
                lab.append(["DIST", p, q])
            N = A.T @ (w[:, None] * A)
            x = np.linalg.solve(N, A.T @ (w * l))
            for p in unk:
                X[p][0] += x[col[p]]
                X[p][1] += x[col[p] + 1]
            if np.max(np.abs(x[:2 * len(unk)])) < 1e-9 and it > 0:
                break
        v_ = A @ x - l
        dof = len(l) - nU
        s02 = float(v_ @ (w * v_) / dof)
        Q = np.linalg.inv(N)
        qvv = 1 / w - np.einsum("ij,jk,ik->i", A, Q, A)
        sr = np.abs(v_) / np.sqrt(qvv)
        imax = int(np.argmax(sr))
        ell = {}
        for p in unk:
            i = col[p]
            qee, qnn, qen = Q[i, i], Q[i + 1, i + 1], Q[i, i + 1]
            tmp = math.sqrt((qee - qnn) ** 2 / 4 + qen ** 2)
            ell[p] = (math.sqrt((qee + qnn) / 2 + tmp), math.sqrt(max((qee + qnn) / 2 - tmp, 0)),
                      math.degrees(0.5 * math.atan2(2 * qen, qnn - qee)) % 180)
        big = max(ell, key=lambda p: ell[p][0])
        res[tag] = dict(fixed=fixed, sigma0_sq=round(s02, 4), dof=dof, n_directions=len(dirs), n_distances=len(dists),
                        worst_std_residual=dict(observation=lab[imax], value=round(float(sr[imax]), 3)),
                        largest_ellipse_1sigma_a_priori=dict(station=big, a_mm=round(ell[big][0] * 1000, 3),
                                                             b_mm=round(ell[big][1] * 1000, 3),
                                                             theta_deg_from_N=round(ell[big][2], 2)),
                        largest_a_a_posteriori_mm=round(ell[big][0] * 1000 * math.sqrt(s02), 3),
                        coords={p: [round(c[0], 4), round(c[1], 4)] for p, c in X.items()})
    o, r_ = res["control_original"]["coords"], res["control_revised"]["coords"]
    res["coordinate_shift_revised_minus_original_mm"] = {
        "max_radial": round(max(math.dist(o[p], r_[p]) for p in o) * 1000, 2),
        "rule": "only the two fixed points were revised; every other station moves with them"}
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")


if a.qa_reference:
    reference(a.out, a.qa_reference)
    print("reference written:", a.qa_reference)
