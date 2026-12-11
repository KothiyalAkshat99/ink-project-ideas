#!/usr/bin/env python3
"""landreg assets: mouse-skull landmark sets from a fictional preclinical micro-CT lab (3D Slicer .mrk.json and .fcsv
markups with a per-point "sd=<mm>" description, detached NRRD headers), a phantom pair with a known transform, a pair
with unpaired / duplicated labels, an old-scanner IJK export with a RAS, left-handed header, a one-sided landmark set,
a 200-pair overnight batch with planted bad points, a small 64^3 volume for the preview, and truth from a reference
implementation (weighted Horn / Umeyama / affine least squares, Fitzpatrick TRE, Monte Carlo, robust refit).
Python 3 stdlib only. Seeded, deterministic.
Usage: python3 -I gen/make_landreg.py
"""
import json
import math
import random
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
S, T, C = HERE / "samples", HERE / "truth", HERE / "check_inputs"
SEED = 3912


# ------------------------------------------------------------------ small linear algebra
def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def mv(A, v):
    return [sum(A[i][k] * v[k] for k in range(len(v))) for i in range(len(A))]


def tr(A):
    return [list(r) for r in zip(*A)]


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def norm(a):
    return math.sqrt(sum(x * x for x in a))


def jacobi(A, n):
    A = [list(r) for r in A]
    V = [[float(i == j) for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(A[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off < 1e-26:
            break
        for p in range(n):
            for q in range(p + 1, n):
                if abs(A[p][q]) < 1e-30:
                    continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q])
                t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    akp, akq = A[k][p], A[k][q]
                    A[k][p], A[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = A[p][k], A[q][k]
                    A[p][k], A[q][k] = c * apk - s * aqk, s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = V[k][p], V[k][q]
                    V[k][p], V[k][q] = c * vkp - s * vkq, s * vkp + c * vkq
    vals = [A[i][i] for i in range(n)]
    vecs = [[V[k][i] for k in range(n)] for i in range(n)]
    return vals, vecs


def solve(M, b):
    n = len(b)
    A = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(n):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[i][n] / A[i][i] for i in range(n)]


def rot(axis, deg):
    a = [x / norm(axis) for x in axis]
    th = math.radians(deg)
    c, s, C_ = math.cos(th), math.sin(th), 1 - math.cos(th)
    x, y, z = a
    return [[c + x * x * C_, x * y * C_ - z * s, x * z * C_ + y * s],
            [y * x * C_ + z * s, c + y * y * C_, y * z * C_ - x * s],
            [z * x * C_ - y * s, z * y * C_ + x * s, c + z * z * C_]]


def angle_of(R):
    return math.degrees(math.acos(max(-1, min(1, (R[0][0] + R[1][1] + R[2][2] - 1) / 2))))


# ------------------------------------------------------------------ fits (moving -> fixed: f ~ R m + t)
def centroid(P, w):
    W = sum(w)
    return [sum(wi * p[k] for wi, p in zip(w, P)) / W for k in range(3)]


def fit_rigid(M, F, w=None, scale=False):
    w = w or [1.0] * len(M)
    cm, cf = centroid(M, w), centroid(F, w)
    Mc = [sub(p, cm) for p in M]
    Fc = [sub(p, cf) for p in F]
    S_ = [[sum(wi * m[i] * f[j] for wi, m, f in zip(w, Mc, Fc)) for j in range(3)] for i in range(3)]
    Sxx, Sxy, Sxz = S_[0]
    Syx, Syy, Syz = S_[1]
    Szx, Szy, Szz = S_[2]
    N = [[Sxx + Syy + Szz, Syz - Szy, Szx - Sxz, Sxy - Syx],
         [Syz - Szy, Sxx - Syy - Szz, Sxy + Syx, Szx + Sxz],
         [Szx - Sxz, Sxy + Syx, -Sxx + Syy - Szz, Syz + Szy],
         [Sxy - Syx, Szx + Sxz, Syz + Szy, -Sxx - Syy + Szz]]
    vals, vecs = jacobi(N, 4)
    q0, qx, qy, qz = vecs[max(range(4), key=lambda i: vals[i])]
    R = [[q0 * q0 + qx * qx - qy * qy - qz * qz, 2 * (qx * qy - q0 * qz), 2 * (qx * qz + q0 * qy)],
         [2 * (qy * qx + q0 * qz), q0 * q0 - qx * qx + qy * qy - qz * qz, 2 * (qy * qz - q0 * qx)],
         [2 * (qz * qx - q0 * qy), 2 * (qz * qy + q0 * qx), q0 * q0 - qx * qx - qy * qy + qz * qz]]
    s = 1.0
    if scale:
        num = sum(wi * sum(a * b for a, b in zip(mv(R, m), f)) for wi, m, f in zip(w, Mc, Fc))
        den = sum(wi * sum(a * a for a in m) for wi, m in zip(w, Mc))
        s = num / den
    A = [[s * R[i][j] for j in range(3)] for i in range(3)]
    t = sub(cf, mv(A, cm))
    return A, t


def fit_affine(M, F, w=None):
    w = w or [1.0] * len(M)
    X = [m + [1.0] for m in M]
    NtN = [[sum(wi * x[i] * x[j] for wi, x in zip(w, X)) for j in range(4)] for i in range(4)]
    A, t = [], []
    for k in range(3):
        rhs = [sum(wi * x[i] * f[k] for wi, x, f in zip(w, X, F)) for i in range(4)]
        sol = solve(NtN, rhs)
        A.append(sol[:3])
        t.append(sol[3])
    return A, t


def apply(A, t, p):
    return add(mv(A, p), t)


def residuals(A, t, M, F):
    return [norm(sub(apply(A, t, m), f)) for m, f in zip(M, F)]


def rms(v):
    return math.sqrt(sum(x * x for x in v) / len(v))


def inverse_rigid(A, t):
    Ri = tr(A)
    return Ri, [-x for x in mv(Ri, t)]


# ------------------------------------------------------------------ anatomy (mm, LPS, skull frame)
LM = {"nasale": (0.0, -11.0, 1.2), "nasion": (0.0, -6.5, 2.6), "bregma": (0.0, -1.0, 3.4), "lambda": (0.0, 3.2, 3.0),
      "opisthion": (0.0, 6.8, -0.6), "zygoma_L": (5.2, -3.0, 0.2), "zygoma_R": (-5.2, -3.0, 0.2),
      "condylion_L": (3.6, 3.0, -1.6), "condylion_R": (-3.6, 3.0, -1.6), "incisor_alveolar": (0.0, -9.6, -2.4)}
SD = {"nasale": 0.03, "nasion": 0.03, "bregma": 0.03, "lambda": 0.03, "opisthion": 0.05, "zygoma_L": 0.08,
      "zygoma_R": 0.08, "condylion_L": 0.35, "condylion_R": 0.30, "incisor_alveolar": 0.05}
TARGETS = {"M1_cusp_L": (1.3, -2.8, -2.6), "M1_cusp_R": (-1.3, -2.8, -2.6), "incisor_tip": (0.0, -12.4, -3.6),
           "occiput": (0.0, 7.5, 1.5), "condyle_head_R": (-3.8, 3.4, -2.0)}
LEFT = {"zygoma_L": (5.2, -3.0, 0.2), "orbit_L": (4.4, -4.6, 0.4), "frontal_L": (3.8, -4.2, 1.6),
        "parietal_L": (4.6, -1.2, 2.0), "squamosal_L": (5.0, -0.8, -0.3), "coronoid_L": (4.2, -2.0, -1.2)}
SCAN0 = [12.4, 10.6, 8.2]       # skull origin in scanner w0 LPS


def place(pts, R, t):
    return {k: apply(R, t, list(v)) for k, v in pts.items()}


def noisy(pts, sd, rng, extra=None):
    out = {}
    for k, p in pts.items():
        s = sd[k] if isinstance(sd, dict) else sd
        q = [x + rng.gauss(0, s) for x in p]
        if extra and k in extra:
            q = add(q, extra[k])
        out[k] = [round(x, 4) for x in q]
    return out


# ------------------------------------------------------------------ writers
SCHEMA = "https://raw.githubusercontent.com/slicer/slicer/master/Modules/Loadable/Markups/Resources/Schema/markups-schema-v1.0.3.json#"


def mrk_json(pts, sds, coord="LPS", vol="vtkMRMLScalarVolumeNode1"):
    cps = []
    for i, (k, p) in enumerate(pts.items()):
        cps.append({"id": str(i + 1), "label": k, "description": f"sd={sds[k]:.2f}" if sds else "",
                    "associatedNodeID": vol, "position": [round(x, 4) for x in p],
                    "orientation": [-1.0, -0.0, -0.0, -0.0, -1.0, -0.0, 0.0, 0.0, 1.0], "selected": True,
                    "locked": False, "visibility": True, "positionStatus": "defined"})
    d = {"@schema": SCHEMA, "markups": [{"type": "Fiducial", "coordinateSystem": coord, "coordinateUnits": "mm",
                                         "locked": False, "fixedNumberOfControlPoints": False, "labelFormat": "%N-%d",
                                         "lastUsedControlPointNumber": len(cps), "controlPoints": cps,
                                         "measurements": [], "display": {"visibility": True, "opacity": 1.0,
                                                                         "color": [0.4, 1.0, 1.0],
                                                                         "selectedColor": [1.0, 0.5, 0.5],
                                                                         "glyphType": "Sphere3D", "glyphScale": 1.0,
                                                                         "textScale": 3.0}}]}
    return json.dumps(d, indent=4) + "\n"


def fcsv(pts, sds, coord="LPS", version="4.11"):
    if coord is None:
        head = [f"# Markups fiducial file version = {version}"]
    else:
        cs = {"RAS0": "0", "LPS": "LPS", "RAS": "RAS"}[coord]
        head = [f"# Markups fiducial file version = {version}", f"# CoordinateSystem = {cs}"]
    head.append("# columns = id,x,y,z,ow,ox,oy,oz,vis,sel,lock,label,desc,associatedNodeID")
    rows = []
    for i, (k, p) in enumerate(pts.items()):
        q = p if coord in ("LPS", None) else [-p[0], -p[1], p[2]]
        rows.append(f"vtkMRMLMarkupsFiducialNode_{i},{q[0]:.4f},{q[1]:.4f},{q[2]:.4f},0,0,0,1,1,1,0,{k},"
                    f"{('sd=%.2f' % sds[k]) if sds else ''},vtkMRMLScalarVolumeNode2")
    return "\n".join(head + rows) + "\n"


def nhdr(space, dirs, origin, sizes, datafile, typ="unsigned short", enc="gzip"):
    f = lambda v: "(" + ",".join(f"{x:g}" for x in v) + ")"
    return "\n".join(["NRRD0004", "# Complete NRRD file format specification at:",
                      "# http://teem.sourceforge.net/nrrd/format.html", f"type: {typ}", "dimension: 3", f"space: {space}",
                      f"sizes: {' '.join(map(str, sizes))}", "space directions: " + " ".join(f(d) for d in dirs),
                      "kinds: domain domain domain", "endian: little", f"encoding: {enc}", f"space origin: {f(origin)}",
                      f"data file: {datafile}", ""]) + "\n"


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(text, bytes):
        p.write_bytes(text)
    else:
        p.write_text(text, encoding="utf-8", newline="")


def r4(v):
    return [round(x, 4) for x in v]


def rnd(x, n=6):
    return round(x, n)


def fitz_tre(P, target, fle_rms):
    """Fitzpatrick, West & Maurer 1998: TRE^2 = FLE^2/N (1 + 1/3 sum d_k^2 / f_k^2)."""
    n = len(P)
    c = centroid(P, [1.0] * n)
    Q = [sub(p, c) for p in P]
    Cov = [[sum(q[i] * q[j] for q in Q) / n for j in range(3)] for i in range(3)]
    _, vecs = jacobi(Cov, 3)
    r = sub(target, c)
    acc = 0.0
    for u in vecs:
        f2 = sum(norm(q) ** 2 - sum(a * b for a, b in zip(q, u)) ** 2 for q in Q) / n
        d2 = norm(r) ** 2 - sum(a * b for a, b in zip(r, u)) ** 2
        acc += d2 / f2
    return math.sqrt(fle_rms ** 2 / n * (1 + acc / 3))


# ------------------------------------------------------------------ main
def main():
    for d in (S, T, C):
        shutil.rmtree(d, ignore_errors=True)
    T.mkdir(parents=True)
    truth = {}
    rng = random.Random(SEED)
    I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    # M12 week 0 (fixed) and week 4 (moving): true pose change, placement noise, a sloppy condylion
    true0 = place(LM, I3, SCAN0)
    Rp, tp = rot([0.3, 0.2, 0.93], 6.5), [0.82, -0.45, 1.37]
    true4 = {k: apply(Rp, tp, v) for k, v in true0.items()}     # week-4 scanner coordinates (moving)
    w0 = noisy(true0, {k: SD[k] / 2 for k in SD}, rng)
    w4 = noisy(true4, {k: SD[k] / 2 for k in SD}, rng, extra={"condylion_L": [0.31, -0.22, 0.18]})
    write(S / "s1" / "landmarks" / "M12_w0_aiko.mrk.json", mrk_json(w0, SD))
    write(S / "s1" / "landmarks" / "M12_w4_ren.fcsv", fcsv(w4, SD, coord="RAS0", version="4.10"))
    org0, org4, sp = [2.1, -1.4, 0.5], [1.7, -2.2, 1.2], 0.018
    write(S / "s1" / "volumes" / "M12_w0.nhdr", nhdr("left-posterior-superior", [[sp, 0, 0], [0, sp, 0], [0, 0, sp]],
                                                     org0, [1024, 1024, 900], "M12_w0.raw.gz"))
    write(S / "s1" / "volumes" / "M12_w4.nhdr", nhdr("left-posterior-superior", [[sp, 0, 0], [0, sp, 0], [0, 0, sp]],
                                                     org4, [1024, 1024, 900], "M12_w4.raw.gz"))
    write(S / "s1" / "volumes" / "README.txt", "Volume data (.raw.gz, ~1.8 GB each) stays on the lab NAS; the headers are "
          "enough for coordinates.\n")
    ijk = lambda p, o: [(p[k] - o[k]) / sp for k in range(3)]
    truth["s1"] = dict(w4_bregma_lps=r4(w4["bregma"]), w4_bregma_file=r4([-w4["bregma"][0], -w4["bregma"][1], w4["bregma"][2]]),
                       w0_bregma_lps=r4(w0["bregma"]), w0_bregma_ijk=[round(x, 2) for x in ijk(w0["bregma"], org0)],
                       w4_bregma_ijk=[round(x, 2) for x in ijk(w4["bregma"], org4)], points=10,
                       note="M12_w4_ren.fcsv is a Slicer 4.10 file with CoordinateSystem = 0 (RAS)")
    labels = list(LM)
    M = [w4[k] for k in labels]
    F = [w0[k] for k in labels]
    # s2 rigid fit (unweighted) + phantom
    A, t = fit_rigid(M, F)
    res = residuals(A, t, M, F)
    Ai, ti = inverse_rigid(A, t)
    ph = {f"bead_{i + 1:02d}": [round(rng.uniform(-8, 8), 4), round(rng.uniform(-8, 8), 4), round(rng.uniform(-5, 5), 4)] for i in range(8)}
    Rph, tph = rot([1, -2, 0.5], 7.5), [1.25, -0.6, 2.4]
    phb = {k: [round(x, 4) for x in apply(Rph, tph, v)] for k, v in ph.items()}
    write(S / "s2" / "phantom" / "bead_phantom_a.fcsv", fcsv(ph, None))
    write(S / "s2" / "phantom" / "bead_phantom_b.fcsv", fcsv(phb, None))
    write(S / "s2" / "phantom" / "README.txt", "Bead phantom scanned twice; b was moved by a calibrated stage: "
          "7.5 degrees about the stage axis and a 1.25 / -0.60 / 2.40 mm shift. Use it to check the fit.\n")
    Pa, Pb = list(ph.values()), list(phb.values())
    Aph, tph_fit = fit_rigid(Pb, Pa)        # moving b -> fixed a
    truth["s2"] = dict(M12=dict(R=[r4(r) for r in A], t=r4(t), angle_deg=rnd(angle_of(A), 4), rms=rnd(rms(res), 5),
                                max_residual_label=labels[max(range(10), key=lambda i: res[i])],
                                residual={k: rnd(v, 4) for k, v in zip(labels, res)},
                                tfm_fixed_to_moving=dict(R=[r4(r) for r in Ai], t=r4(ti))),
                       phantom=dict(angle_deg=rnd(angle_of(Aph), 5), t_b_to_a=r4(tph_fit), rms=rnd(rms(residuals(Aph, tph_fit, Pb, Pa)), 8),
                                    tfm_t=r4(mv(tr(Aph), [-x for x in tph_fit]))))
    # s3 weighted
    wts = [1 / SD[k] ** 2 for k in labels]
    Aw, tw = fit_rigid(M, F, wts)
    resw = residuals(Aw, tw, M, F)
    tgt4 = {k: r4(apply(Rp, tp, add(list(v), SCAN0))) for k, v in TARGETS.items()}   # targets in w4 space (true)
    m1 = tgt4["M1_cusp_L"]
    truth["s3"] = dict(t=r4(tw), angle_deg=rnd(angle_of(Aw), 4), rms=rnd(rms(resw), 5),
                       weighted_rms=rnd(math.sqrt(sum(w * r * r for w, r in zip(wts, resw)) / sum(wts)), 5),
                       residual={k: rnd(v, 4) for k, v in zip(labels, resw)},
                       M1_cusp_L_unweighted=r4(apply(A, t, m1)), M1_cusp_L_weighted=r4(apply(Aw, tw, m1)),
                       M1_shift_mm=rnd(norm(sub(apply(A, t, m1), apply(Aw, tw, m1))), 4),
                       condylion_L_weight=rnd(1 / SD["condylion_L"] ** 2, 3), bregma_weight=rnd(1 / SD["bregma"] ** 2, 3))
    # s4 unpaired labels: M12 week 4 re-done by a second student (Saki): extra lower incisor, lambda missing, condylion_L twice
    w4b = {k: v for k, v in w4.items() if k != "lambda"}
    w4b_rows = list(w4b.items()) + [("incisor_tip_lower", r4(apply(Rp, tp, add([0.0, -11.8, -4.4], SCAN0))))]
    sds_b = dict(SD, incisor_tip_lower=0.05)
    text = fcsv(dict(w4b_rows), sds_b)
    lines = text.splitlines()
    dup = next(l for l in lines if ",condylion_L," in l)
    parts = dup.split(",")
    parts[0] = "vtkMRMLMarkupsFiducialNode_10"
    parts[1] = f"{float(parts[1]) + 0.21:.4f}"
    lines.append(",".join(parts))
    write(S / "s4" / "landmarks" / "M12_w4_saki.fcsv", "\n".join(lines) + "\n")
    paired = [k for k in labels if k not in ("lambda", "condylion_L")]
    Ab, tb = fit_rigid([w4[k] for k in paired], [w0[k] for k in paired], [1 / SD[k] ** 2 for k in paired])
    truth["s4"] = dict(paired=len(paired), only_fixed=["lambda"], only_moving=["incisor_tip_lower"], ambiguous=["condylion_L"],
                       t=r4(tb), rms=rnd(rms(residuals(Ab, tb, [w4[k] for k in paired], [w0[k] for k in paired])), 5))
    # s5 rigid / similarity / affine (unweighted, all 10)
    fits = {}
    n = 10
    for name, (AA, tt), k in (("rigid", (A, t), 6), ("similarity", fit_rigid(M, F, scale=True), 7), ("affine", fit_affine(M, F), 12)):
        rr = residuals(AA, tt, M, F)
        rss = sum(x * x for x in rr)
        aic = 3 * n * math.log(rss / (3 * n)) + 2 * k + 2 * k * (k + 1) / (3 * n - k - 1)
        loo = []
        for i in range(n):
            Mi = M[:i] + M[i + 1:]
            Fi = F[:i] + F[i + 1:]
            if name == "rigid":
                A2, t2 = fit_rigid(Mi, Fi)
            elif name == "similarity":
                A2, t2 = fit_rigid(Mi, Fi, scale=True)
            else:
                A2, t2 = fit_affine(Mi, Fi)
            loo.append(norm(sub(apply(A2, t2, M[i]), F[i])))
        fits[name] = dict(params=k, rms=rnd(rms(rr), 5), aic=rnd(aic, 3), loo_rms=rnd(rms(loo), 5))
    fits["similarity"]["scale"] = rnd(norm(fit_rigid(M, F, scale=True)[0][0]), 6)
    best = min(fits, key=lambda k: fits[k]["aic"])
    truth["s5"] = dict(fits=fits, best_aic=best, worst_loo=max(fits, key=lambda k: fits[k]["loo_rms"]),
                       aic_formula="AICc = 3n ln(RSS/3n) + 2k + 2k(k+1)/(3n-k-1), n = 10 landmarks, k = 6/7/12")
    # s6 uncertainty: Fitzpatrick TRE at targets (fixed space) + Monte Carlo of the weighted fit
    write(S / "s6" / "landmarks" / "M12_targets_w4.mrk.json", mrk_json({k: v for k, v in tgt4.items()}, None))
    fle = math.sqrt(sum(3 * SD[k] ** 2 for k in labels) / len(labels))
    tre = {k: rnd(fitz_tre(M, v, fle), 4) for k, v in tgt4.items()}
    mrng = random.Random(SEED + 6)
    base = apply(Aw, tw, m1)
    acc = []
    for _ in range(4000):
        Mp = [[x + mrng.gauss(0, SD[k]) for x in w4[k]] for k in labels]
        Fp = [[x + mrng.gauss(0, SD[k]) for x in w0[k]] for k in labels]
        A2, t2 = fit_rigid(Mp, Fp, wts)
        acc.append(norm(sub(apply(A2, t2, m1), base)) ** 2)
    mc = math.sqrt(sum(acc) / len(acc))
    brng = random.Random(SEED + 66)
    bacc = []
    for _ in range(2000):
        idx = [brng.randrange(10) for _ in range(10)]
        if len(set(idx)) < 4:
            continue
        A2, t2 = fit_rigid([M[i] for i in idx], [F[i] for i in idx], [wts[i] for i in idx])
        bacc.append(apply(A2, t2, m1))
    bc = centroid(bacc, [1.0] * len(bacc))
    bsd = math.sqrt(sum(norm(sub(p, bc)) ** 2 for p in bacc) / (len(bacc) - 1))
    truth["s6"] = dict(fle_rms=rnd(fle, 4), tre_fitzpatrick=tre, tre_M1_mc_weighted=rnd(mc, 4),
                       bootstrap_M1_sd=rnd(bsd, 4), note="FLE_rms^2 = mean over landmarks of 3 sd^2; sd is per axis")
    # s7 old scanner: RAS header with a left-handed z, landmarks exported as voxel indices
    true7_0 = place(LM, rot([0, 0, 1], 3.0), [10.9, 11.8, 7.7])
    R7, t7 = rot([-0.4, 0.8, 0.45], 4.2), [-0.66, 0.38, -1.05]
    true7_4 = {k: apply(R7, t7, v) for k, v in true7_0.items()}
    m07_0 = noisy(true7_0, 0.02, rng)
    m07_4 = noisy(true7_4, 0.02, rng)
    write(S / "s7" / "landmarks" / "M07_w0.mrk.json", mrk_json(m07_0, {k: 0.04 for k in LM}))
    o7, d7 = [-14.0, -15.5, 12.6], [[0.02, 0, 0], [0, 0.02, 0], [0, 0, -0.02]]   # RAS, z axis flipped (left-handed)
    write(S / "s7" / "volumes" / "M07_w4_oldscanner.nhdr", nhdr("right-anterior-superior", d7, o7, [800, 800, 700],
                                                                 "M07_w4.raw.gz"))
    rows = ["# SkyLab CT Analyser 1.9 landmark export (voxel indices, 0-based) for M07_w4_oldscanner.nhdr", "label,i,j,k,sd_mm"]
    for k, p in m07_4.items():
        ras = [-p[0], -p[1], p[2]]
        ij = [(ras[0] - o7[0]) / 0.02, (ras[1] - o7[1]) / 0.02, (ras[2] - o7[2]) / -0.02]
        rows.append(f"{k},{ij[0]:.2f},{ij[1]:.2f},{ij[2]:.2f},0.04")
    write(S / "s7" / "landmarks" / "M07_w4_ijk.csv", "\n".join(rows) + "\n")
    back = {}
    for line in rows[2:]:
        k, i, j, kk, _ = line.split(",")
        ras = [o7[0] + 0.02 * float(i), o7[1] + 0.02 * float(j), o7[2] - 0.02 * float(kk)]
        back[k] = [-ras[0], -ras[1], ras[2]]
    A7, t7f = fit_rigid([back[k] for k in labels], [m07_0[k] for k in labels])
    wrong = {}
    for line in rows[2:]:
        k, i, j, kk, _ = line.split(",")
        ras = [o7[0] + 0.02 * float(i), o7[1] + 0.02 * float(j), o7[2] + 0.02 * float(kk)]
        wrong[k] = [-ras[0], -ras[1], ras[2]]
    A7w, t7w = fit_rigid([wrong[k] for k in labels], [m07_0[k] for k in labels])
    truth["s7"] = dict(bregma_lps=r4(back["bregma"]), rms=rnd(rms(residuals(A7, t7f, [back[k] for k in labels], [m07_0[k] for k in labels])), 5),
                       rms_if_z_flip_ignored=rnd(rms(residuals(A7w, t7w, [wrong[k] for k in labels], [m07_0[k] for k in labels])), 3),
                       angle_deg=rnd(angle_of(A7), 3), determinant=-8e-6)
    write(C / "no-coordsys.fcsv", fcsv(m07_0, None, coord=None, version="4.6"))
    # s8 one-sided landmarks
    true8_0 = place(LEFT, I3, [11.6, 9.9, 8.8])
    R8, t8 = rot([0.1, 1, 0.2], 5.0), [0.4, 0.9, -0.3]
    true8_4 = {k: apply(R8, t8, v) for k, v in true8_0.items()}
    m31_0 = noisy(true8_0, 0.03, rng)
    m31_4 = noisy(true8_4, 0.03, rng)
    write(S / "s8" / "landmarks" / "M31_w0.mrk.json", mrk_json(m31_0, {k: 0.05 for k in LEFT}))
    write(S / "s8" / "landmarks" / "M31_w4.mrk.json", mrk_json(m31_4, {k: 0.05 for k in LEFT}))
    t8w4 = {k: r4(apply(R8, t8, add(list(v), [11.6, 9.9, 8.8]))) for k, v in TARGETS.items()}
    write(S / "s8" / "landmarks" / "M31_targets_w4.mrk.json", mrk_json(t8w4, None))
    P8 = [m31_4[k] for k in LEFT]
    fle8 = math.sqrt(3) * 0.05
    tre8 = {k: rnd(fitz_tre(P8, v, fle8), 4) for k, v in t8w4.items()}
    lo = min(tre8.values())
    weak = sorted(k for k, v in tre8.items() if v > 2 * lo)
    truth["s8"] = dict(tre=tre8, weak=weak, strong=sorted(set(tre8) - set(weak)), rule="TRE > 2 x the smallest target TRE")
    # s9 batch: 200 pairs, fcsv LPS, planted bad points + noisy-but-fine decoys; small volume for the preview
    brng9 = random.Random(SEED + 9)
    bad, decoys, lines = [], [], ["pair,fixed,moving"]
    bad_pairs = sorted(brng9.sample(range(1, 201), 11))
    two_bad = bad_pairs[:2]
    decoy_pairs = sorted(brng9.sample([i for i in range(1, 201) if i not in bad_pairs], 3))
    for i in range(1, 201):
        pid = f"P{i:03d}"
        base0 = place(LM, rot([brng9.uniform(-1, 1), brng9.uniform(-1, 1), 1], brng9.uniform(-8, 8)),
                      [brng9.uniform(9, 14), brng9.uniform(8, 12), brng9.uniform(6, 10)])
        Rr, tt_ = rot([brng9.uniform(-1, 1), brng9.uniform(-1, 1), brng9.uniform(-1, 1)], brng9.uniform(1, 9)), \
            [brng9.uniform(-1.5, 1.5) for _ in range(3)]
        p4 = {k: apply(Rr, tt_, v) for k, v in base0.items()}
        a0 = noisy(base0, 0.02, brng9)
        a4 = noisy(p4, 0.02, brng9)
        if i in bad_pairs:
            for lab in brng9.sample(labels, 2 if i in two_bad else 1):
                d = [brng9.gauss(0, 1) for _ in range(3)]
                mag = brng9.uniform(0.9, 2.0)
                a4[lab] = r4(add(a4[lab], [x / norm(d) * mag for x in d]))
                bad.append(f"{pid}:{lab}")
        if i in decoy_pairs:
            lab = brng9.choice(labels)
            d = [brng9.gauss(0, 1) for _ in range(3)]
            a4[lab] = r4(add(a4[lab], [x / norm(d) * 0.14 for x in d]))
            decoys.append(f"{pid}:{lab}")
        write(S / "s9" / "batch" / "pairs" / f"{pid}_w0.fcsv", fcsv(a0, {k: 0.04 for k in LM}))
        write(S / "s9" / "batch" / "pairs" / f"{pid}_w4.fcsv", fcsv(a4, {k: 0.04 for k in LM}))
        lines.append(f"{pid},pairs/{pid}_w0.fcsv,pairs/{pid}_w4.fcsv")
        # reference check: robust = drop points with residual > 0.5 after an iterated fit
        keep = list(labels)
        for _ in range(4):
            A9, t9 = fit_rigid([a4[k] for k in keep], [a0[k] for k in keep])
            r9 = {k: norm(sub(apply(A9, t9, a4[k]), a0[k])) for k in labels}
            worst = max(keep, key=lambda k: r9[k])
            if r9[worst] > 0.5:
                keep.remove(worst)
            else:
                break
        found = sorted(f"{pid}:{k}" for k in labels if r9[k] > 0.5)
        assert found == sorted(x for x in bad if x.startswith(pid + ":")), (pid, found)
    write(S / "s9" / "batch" / "pairs.csv", "\n".join(lines) + "\n")
    bad.sort()
    # small volume (64^3 uint8, 0.4 mm) for the PNG preview: an ellipsoidal shell
    vb = bytearray()
    for k in range(64):
        for j in range(64):
            for i in range(64):
                x, y, z = (i - 31.5) / 14, (j - 31.5) / 26, (k - 31.5) / 10
                r = math.sqrt(x * x + y * y + z * z)
                vb.append(220 if 0.8 < r < 1.0 else (60 if r <= 0.8 else 0))
    write(S / "s9" / "volumes" / "M12_w4_preview.nhdr",
          nhdr("left-posterior-superior", [[0.4, 0, 0], [0, 0.4, 0], [0, 0, 0.4]], [1.0, -2.6, -4.6], [64, 64, 64],
               "M12_w4_preview.raw", typ="unsigned char", enc="raw"))
    write(S / "s9" / "volumes" / "M12_w4_preview.raw", bytes(vb))
    truth["s9"] = dict(pairs=200, bad_points=bad, bad_count=len(bad), pairs_with_bad=len(bad_pairs), decoys=decoys,
                       rule="bad = residual > 0.5 mm after a robust refit", preview_size=[64, 64])
    truth["s10"] = dict(rigid_weighted_t=truth["s3"]["t"], bregma_residual=truth["s3"]["residual"]["bregma"],
                        condylion_L_residual=truth["s3"]["residual"]["condylion_L"])
    write(C / "combined.csv", "label,x0,y0,z0,x4,y4,z4\n" + "".join(
        f"{k},{w0[k][0]:.4f},{w0[k][1]:.4f},{w0[k][2]:.4f},{w4[k][0]:.4f},{w4[k][1]:.4f},{w4[k][2]:.4f}\n" for k in labels))
    for k, v in truth.items():
        (T / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
