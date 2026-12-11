"""Reference transect geometry and DSAS-style statistics for the shoreshift truth (numpy; independent of the tool).

Rules (as stated in the asks):
- stations every `spacing` m along the baseline from its first vertex (s = 0, 25, ...), ids T001, T002, ...
- land lies on the RIGHT of the baseline walked in vertex order; transects run landward for `length` m
- s2 (no smoothing): direction = right-hand normal of the baseline segment holding the station
- s5 (smoothing D): direction = right-hand normal of the chord from the baseline point at s - D/2 to s + D/2
  (both clamped to [0, L])
- distance = from the station along the transect to the crossing; several crossings -> the seaward-most (smallest)
- dates -> decimal years: year + (day_of_year - 1) / days_in_year
- NSM = -(d_newest - d_oldest) (negative = retreat); EPR = NSM / (t_newest - t_oldest)
- ECI = sqrt(U_oldest^2 + U_newest^2) / (t_newest - t_oldest)
- LRR = slope of -d on t by least squares; LCI95 = t(0.975, n-2) * SE(slope); LR2 = r^2
- WLR = weighted slope with w = 1 / U^2; WCI95 = t(0.975, n-2) * sqrt(s_w^2 / sum(w (t - tbar_w)^2)),
  s_w^2 = sum(w e^2) / (n - 2)
- significant at 95 %: |LRR| > LCI95
"""
import datetime
import math

import numpy as np


def cumlen(pl):
    pl = np.asarray(pl, float)
    seg = np.hypot(*np.diff(pl, axis=0).T)
    return np.concatenate([[0.0], np.cumsum(seg)])


def point_at(pl, s):
    pl = np.asarray(pl, float)
    c = cumlen(pl)
    s = min(max(s, 0.0), c[-1])
    i = min(int(np.searchsorted(c, s, side="right")) - 1, len(pl) - 2)
    f = (s - c[i]) / (c[i + 1] - c[i])
    return pl[i] + f * (pl[i + 1] - pl[i]), i


def right_normal(v):
    v = np.asarray(v, float)
    v = v / np.hypot(*v)
    return np.array([v[1], -v[0]])


def transects(base, spacing=25.0, length=600.0, smoothing=None):
    base = np.asarray(base, float)
    L = cumlen(base)[-1]
    out = []
    k = 0
    while k * spacing <= L + 1e-9:
        s = k * spacing
        p, i = point_at(base, s)
        if smoothing:
            a, _ = point_at(base, s - smoothing / 2)
            b, _ = point_at(base, s + smoothing / 2)
            n = right_normal(b - a)
        else:
            n = right_normal(base[i + 1] - base[i])
        out.append(("T%03d" % (k + 1), s, p, p + length * n))
        k += 1
    return out


def crossings(p0, p1, line):
    """distances from p0 along p0->p1 where the segment meets the polyline"""
    line = np.asarray(line, float)
    d = p1 - p0
    L = np.hypot(*d)
    res = []
    for a, b in zip(line[:-1], line[1:]):
        e = b - a
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        w = a - p0
        t = (w[0] * e[1] - w[1] * e[0]) / den
        u = (w[0] * d[1] - w[1] * d[0]) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            res.append(t * L)
    return sorted(set(round(x, 9) for x in res))


def decimal_year(iso):
    d = datetime.date.fromisoformat(iso)
    n = 366 if (d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)) else 365
    return d.year + (d.timetuple().tm_yday - 1) / n


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c
        c = c if abs(c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c
        c = c if abs(c) > 1e-300 else 1e-300
        de = d * c
        h *= de
        if abs(de - 1) < 1e-15:
            break
    return h


def _ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_ppf975(df):
    """two-sided 95 % critical value of Student's t"""
    cdf = lambda t: 1 - 0.5 * _ibeta(df / 2, 0.5, df / (df + t * t))
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) < 0.975:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def rates(obs, tvals=None):
    """obs: list of (t_decimal_year, distance_m, U_m) for one transect -> dict of DSAS-style statistics"""
    obs = sorted(obs)
    n = len(obs)
    out = {"n": n}
    if n < 2:
        return out
    t = np.array([o[0] for o in obs])
    y = -np.array([o[1] for o in obs])
    U = np.array([o[2] for o in obs])
    dt = t[-1] - t[0]
    out["NSM"] = y[-1] - y[0]
    out["EPR"] = out["NSM"] / dt
    out["ECI"] = math.sqrt(U[0] ** 2 + U[-1] ** 2) / dt
    if n >= 3:
        tq = (tvals or {}).get(n - 2) or t_ppf975(n - 2)
        tb = t.mean()
        sxx = ((t - tb) ** 2).sum()
        b = ((t - tb) * (y - y.mean())).sum() / sxx
        a = y.mean() - b * tb
        e = y - (a + b * t)
        se = math.sqrt((e ** 2).sum() / (n - 2) / sxx)
        out["LRR"], out["LCI95"] = b, tq * se
        sst = ((y - y.mean()) ** 2).sum()
        out["LR2"] = 1 - (e ** 2).sum() / sst
        w = 1 / U ** 2
        tw = (w * t).sum() / w.sum()
        yw = (w * y).sum() / w.sum()
        bw = (w * (t - tw) * (y - yw)).sum() / (w * (t - tw) ** 2).sum()
        aw = yw - bw * tw
        ew = y - (aw + bw * t)
        s2 = (w * ew ** 2).sum() / (n - 2)
        out["WLR"], out["WCI95"] = bw, tq * math.sqrt(s2 / (w * (t - tw) ** 2).sum())
    return out
