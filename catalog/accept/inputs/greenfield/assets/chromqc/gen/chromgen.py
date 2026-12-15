"""chromqc asset generator: Imran's HPLC batches as ANDI/AIA chromatograms (netCDF-3 classic, written by hand with
struct), sequence and sample sheets, method sheets, the client auditor's reference set, history for trending, plus
check_inputs/ and truth/. Deterministic (random.Random seeds, no clock, no network). Stdlib only. From the assets folder:
    python3 -I gen/chromgen.py    # ~20 s; also writes the gitignored s8 load under samples/big/
A reference integrator and suitability calculator (the definitions in the method sheets) write truth/."""
import json
import math
import os
import random
import shutil
import struct
import sys
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))
DT = 0.2          # s per point
NPTS = 2400       # 480 s run

ANALYTES = [  # name, rt_s (new column), response area per ug/mL, nominal ug/mL (100%), claim mg/tablet
    ("thiamine", 190.0, 1.60, 20.0, 5.0),
    ("niacinamide", 262.0, 0.45, 80.0, 20.0),
    ("pyridoxine", 296.0, 1.20, 20.0, 5.0),
    ("riboflavin", 400.0, 2.00, 20.0, 5.0),
]
LEVELS = [("L1", .5), ("L2", .75), ("L3", 1.0), ("L4", 1.25), ("L5", 1.5)]
VOLUME_ML = 250.0


def w(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, bytes):
        with open(path, "wb") as f:
            f.write(data)
    else:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)


# --------------------------------------------------------------------------------------------- netCDF-3 classic
def _name(s):
    b = s.encode()
    return struct.pack(">i", len(b)) + b + b"\0" * (-len(b) % 4)


def _attr(name, val):
    if isinstance(val, str):
        b = val.encode()
        return _name(name) + struct.pack(">ii", 2, len(b)) + b + b"\0" * (-len(b) % 4)
    if isinstance(val, int):
        return _name(name) + struct.pack(">iii", 4, 1, val)
    return _name(name) + struct.pack(">ii", 6, 1) + struct.pack(">d", float(val))


def write_cdf(path, gattrs, scalars, ordinate, v64=False):
    """ANDI/AIA chromatogram: dims point_number + _2_byte_string; global attributes; scalar float variables;
    ordinate_values(point_number) float. v64 -> 64-bit offset format (CDF\\x02)."""
    dims = [("_2_byte_string", 2), ("point_number", len(ordinate))]
    dim_list = struct.pack(">ii", 0x0A, len(dims)) + b"".join(_name(n) + struct.pack(">i", l) for n, l in dims)
    gl = [_attr(k, v) for k, v in gattrs]
    gatt_list = struct.pack(">ii", 0x0C, len(gl)) + b"".join(gl)
    vars_ = [(n, [], 5, struct.pack(">f", v), [("units", u)] if u else []) for n, v, u in scalars]
    vars_.append(("ordinate_values", [1], 5, struct.pack(f">{len(ordinate)}f", *ordinate), [("units", "mAU")]))
    off_size = 8 if v64 else 4

    def var_hdr(begins):
        out = struct.pack(">ii", 0x0B, len(vars_))
        for (n, dimids, t, data, atts), b in zip(vars_, begins):
            out += _name(n) + struct.pack(">i", len(dimids)) + b"".join(struct.pack(">i", d) for d in dimids)
            out += (struct.pack(">ii", 0x0C, len(atts)) + b"".join(_attr(k, v) for k, v in atts)) if atts else struct.pack(">ii", 0, 0)
            vsize = len(data) + (-len(data) % 4)
            out += struct.pack(">iii", t, vsize, 0)[:8] + (struct.pack(">q", b) if v64 else struct.pack(">i", b))
        return out
    head = (b"CDF\x02" if v64 else b"CDF\x01") + struct.pack(">i", 0) + dim_list + gatt_list
    begins = [0] * len(vars_)
    hdr_len = len(head) + len(var_hdr(begins))
    pos = hdr_len
    for i, v in enumerate(vars_):
        begins[i] = pos
        pos += len(v[3]) + (-len(v[3]) % 4)
    body = b"".join(v[3] + b"\0" * (-len(v[3]) % 4) for v in vars_)
    w(path, head + var_hdr(begins) + body)


# --------------------------------------------------------------------------------------------- chromatograms
def emg(t, area, mu, sigma, tau):
    if tau < 1e-3:
        return area / (sigma * math.sqrt(2 * math.pi)) * math.exp(-0.5 * ((t - mu) / sigma) ** 2)
    z = (sigma / tau - (t - mu) / sigma) / math.sqrt(2)
    if z > 25:   # asymptotic form, avoids overflow far ahead of the peak
        return area / (sigma * math.sqrt(2 * math.pi)) * math.exp(-0.5 * ((t - mu) / sigma) ** 2) / (1 + z * 0)
    return area / (2 * tau) * math.exp(sigma ** 2 / (2 * tau ** 2) - (t - mu) / tau) * math.erfc(z)


class Column:
    def __init__(self, cid, age0=0):
        self.cid, self.inj = cid, age0

    def peak_shape(self, rt):
        a = self.inj / 2000.0     # ageing: broader, more tailing, slightly earlier
        sigma = rt * 0.0110 * (1 + 0.55 * a)
        tau = sigma * (0.35 + 0.9 * a)
        shift = -1.5 * a
        return sigma, tau, shift


def chromatogram(rng, col, peaks, noise=0.003, drift=0.0004, carry=None):
    """peaks: list of (area, rt) -> list of float, list of (name, mu, sigma, tau, area)"""
    sig = []
    shapes = []
    for name, area, rt in peaks:
        s, tau, sh = col.peak_shape(rt)
        mu = rt + sh + rng.gauss(0, .15)
        shapes.append((name, mu, s, tau, area))
    b0 = rng.uniform(-0.05, 0.05)
    for i in range(NPTS):
        t = i * DT
        y = b0 + drift * t + rng.gauss(0, noise)
        for _, mu, s, tau, area in shapes:
            if -8 * s < t - mu < 12 * s + 14 * tau:
                y += emg(t, area, mu, s, tau)
        sig.append(y)
    col.inj += 1
    return sig, shapes


# --------------------------------------------------------------------------------------------- reference integrator
def bounds(sh):
    name, mu, s, tau, area = sh
    return mu - 4.5 * s, mu + 4.5 * s + 6 * tau


def integrate(sig, sh, shapes=None):
    """baseline to baseline (means of 11 points at the ends of the cluster); a neighbour that overlaps joins the
    cluster and the peak is cut at the valley (drop line)"""
    a, b = bounds(sh)
    lo, hi = a, b
    cut_lo, cut_hi = a, b
    for o in shapes or []:
        if o is sh:
            continue
        oa, ob = bounds(o)
        if o[1] < sh[1] and ob > a:
            lo = min(lo, oa)
            cut_lo = valley(sig, o[1], sh[1])
        if o[1] > sh[1] and oa < b:
            hi = max(hi, ob)
            cut_hi = valley(sig, sh[1], o[1])
    i0, i1 = int(round(lo / DT)), int(round(hi / DT))
    y0 = sum(sig[i0 - 5:i0 + 6]) / 11
    y1 = sum(sig[i1 - 5:i1 + 6]) / 11
    base = lambda i: y0 + (y1 - y0) * (i - i0) / (i1 - i0)
    j0, j1 = int(round(cut_lo / DT)), int(round(cut_hi / DT))
    area = 0.0
    hmax, imax = -1e9, j0
    for i in range(j0, j1 + 1):
        v = sig[i] - base(i)
        if i < j1:
            area += (v + sig[i + 1] - base(i + 1)) / 2 * DT
        if v > hmax:
            hmax, imax = v, i
    return area, hmax, imax * DT


def valley(sig, t1, t2):
    i1, i2 = int(t1 / DT), int(t2 / DT)
    k = min(range(i1, i2 + 1), key=lambda i: sum(sig[i - 2:i + 3]))
    return k * DT


def model_profile(sh, t):
    name, mu, s, tau, area = sh
    return emg(t, area, mu, s, tau)


def widths(sh):
    """noise-free widths of the true profile at 5% and 50% height: (apex t, height, W05, f05, W50)"""
    name, mu, s, tau, area = sh
    ts = [mu - 6 * s + k * 0.01 for k in range(int((12 * s + 14 * tau) / 0.01))]
    ys = [emg(t, area, mu, s, tau) for t in ts]
    k = max(range(len(ys)), key=lambda i: ys[i])
    h = ys[k]

    def cross(frac):
        lvl = h * frac
        i = k
        while ys[i] > lvl:
            i -= 1
        left = ts[i] + (lvl - ys[i]) / (ys[i + 1] - ys[i]) * (ts[i + 1] - ts[i])
        j = k
        while ys[j] > lvl:
            j += 1
        right = ts[j - 1] + (ys[j - 1] - lvl) / (ys[j - 1] - ys[j]) * (ts[j] - ts[j - 1])
        return left, right
    l5, r5 = cross(.05)
    l50, r50 = cross(.5)
    return ts[k], h, r5 - l5, ts[k] - l5, r50 - l50


def suitability(shapes_list, defs):
    """shapes_list: SST injections (list of shapes); defs: tailing usp5|asym10, plates half|tangent,
    resolution half|tangent. Uses the noise-free profile (the reference set's published values are model values)."""
    out = {}
    for ai, (an, *_r) in enumerate(ANALYTES):
        tails, plates = [], []
        for shapes in shapes_list:
            tr, h, w05, f05, w50 = widths(shapes[ai])
            tails.append(w05 / (2 * f05))
            plates.append(5.54 * (tr / w50) ** 2)
        out[(an, "tailing")] = sum(tails) / len(tails)
        out[(an, "plates")] = sum(plates) / len(plates)
    rs = []
    for shapes in shapes_list:
        t1, _, _, _, w1 = widths(shapes[1])
        t2, _, _, _, w2 = widths(shapes[2])
        rs.append(1.18 * (t2 - t1) / (w1 + w2))
    out[("niacinamide/pyridoxine", "resolution")] = sum(rs) / len(rs)
    return out


# --------------------------------------------------------------------------------------------- batches
def fit(xs, ys, model):
    if model == "linear":
        ws = [1.0] * len(xs)
    else:
        ws = [1.0 / x for x in xs]
    W = sum(ws)
    mx = sum(w_ * x for w_, x in zip(ws, xs)) / W
    my = sum(w_ * y for w_, y in zip(ws, ys)) / W
    sxx = sum(w_ * (x - mx) ** 2 for w_, x in zip(ws, xs))
    sxy = sum(w_ * (x - mx) * (y - my) for w_, x, y in zip(ws, xs, ys))
    b = sxy / sxx
    return b, my - b * mx


METHOD_V1 = dict(id="VITB-UV", version=1, effective="2026-01-05", model="linear", check_tol=3.0, rsd=2.0, tail=2.0,
                 plates=2000, rs=2.0, spec_lo=90.0, spec_hi=120.0)
METHOD_V2 = dict(METHOD_V1, version=2, effective="2026-06-01", model="weighted_1/x", check_tol=2.0, tail=1.8, plates=2500)


class Batch:
    def __init__(self, bid, day, col, analyst, method, products, rng, n_samples=12, fail_check=None, carry=0.0,
                 sst=5, folder=SAM + "/batches", v64=False, write=True, sst_only=False):
        self.bid, self.day, self.col, self.method = bid, day, col, method
        self.rows, self.inj = [], []
        k = 0
        r = rng

        def inject(typ, sid, level, peaks, extra=None):
            nonlocal k
            k += 1
            sig, shapes = chromatogram(r, col, peaks)
            fn = f"{bid}_{k:03d}.cdf"
            if write:
                ts = datetime.combine(day, datetime.min.time()) + timedelta(hours=8, minutes=10 * k)
                write_cdf(f"{folder}/{bid}/{fn}",
                          [("dataset_completeness", "C1+C2"), ("aia_template_revision", "1.0"), ("netcdf_revision", "2.3"),
                           ("languages", "English"), ("dataset_origin", "Harlow Analytical, HPLC-03"),
                           ("injection_date_time_stamp", ts.strftime("%Y%m%d%H%M%S+0000")), ("sample_name", sid),
                           ("sample_type", typ), ("detector_name", "UV 275 nm"), ("detector_unit", "mAU"),
                           ("retention_unit", "seconds"), ("experiment_title", bid)],
                          [("actual_sampling_interval", DT, "seconds"), ("actual_delay_time", 0.0, "seconds"),
                           ("actual_run_time_length", NPTS * DT, "seconds"), ("detector_maximum_value", max(sig), ""),
                           ("detector_minimum_value", min(sig), "")], sig, v64=v64)
            self.rows.append([k, f"{(k - 1) % 100 + 1}", typ, sid, level, fn])
            self.inj.append(dict(k=k, typ=typ, sid=sid, level=level, sig=sig, shapes=shapes, file=fn, extra=extra or {}))

        def std_peaks(frac, carry_ribo=0.0):
            return [(an, rf * nom * frac * r.gauss(1, .003), rt) for an, rt, rf, nom, _ in ANALYTES]

        inject("BLANK", "Blank", "", [])
        for i in range(sst):
            inject("SST", f"SST-{i + 1}", "L3", std_peaks(1.0))
        if sst_only:
            return
        for lv, frac in LEVELS:
            inject("CAL", f"STD-{lv}", lv, std_peaks(frac))
        # carry-over blank after the top standard: small riboflavin peak
        inject("BLANK", "Blank", "", [("riboflavin", carry * ANALYTES[3][2] * ANALYTES[3][3], ANALYTES[3][1])] if carry else [])
        self.samples = []
        n_check = 0
        for j in range(n_samples):
            p = products[j % len(products)]
            sid = f"{bid}-S{j + 1:02d}"
            pct = p["pct"][j % len(p["pct"])]
            peaks = []
            for (an, rt, rf, nom, claim), pc in zip(ANALYTES, pct):
                conc = claim * pc / 100 * 1000 / VOLUME_ML
                area = rf * conc
                if an == "riboflavin" and carry:
                    area += carry * rf * nom
                peaks.append((an, area, rt))
            inject("SAMPLE", sid, "", peaks, extra=dict(product=p["name"], pct=pct))
            self.samples.append(sid)
            if (j + 1) % 6 == 0:
                n_check += 1
                frac = 1.0
                pk = std_peaks(frac)
                if fail_check == n_check:
                    pk = [(an, a * (1.045 if an == "pyridoxine" else 1.0), rt) for an, a, rt in pk]
                inject("CHECK", f"CHK-{n_check}", "L3", pk)
        inject("BLANK", "Blank", "", [])


SEQ_HDR = "injection,vial,type,sample_id,level,file"


def write_batch_sheets(b, products, folder=SAM + "/batches"):
    w(f"{folder}/{b.bid}/sequence.csv", SEQ_HDR + "\n" + "".join(",".join(str(x) for x in r) + "\n" for r in b.rows))
    w(f"{folder}/{b.bid}/batch.txt", f"batch={b.bid}\ndate={b.day.isoformat()}\ninstrument=HPLC-03\ncolumn={b.col.cid}\n"
                                     f"analyst={b.analyst}\nmethod={b.method['id']}\n")
    L = ["level,analyte,conc_ug_ml"]
    for lv, frac in LEVELS:
        for an, rt, rf, nom, claim in ANALYTES:
            L.append(f"{lv},{an},{nom * frac:.2f}")
    w(f"{folder}/{b.bid}/standards.csv", "\n".join(L) + "\n")
    L = ["sample_id,product,tablets,volume_ml"]
    for i in b.inj:
        if i["typ"] == "SAMPLE":
            L.append(f"{i['sid']},{i['extra']['product']},1,{VOLUME_ML:g}")
    w(f"{folder}/{b.bid}/samples.csv", "\n".join(L) + "\n")


def evaluate(b, method, blank_subtract=False):
    """reference processing -> peak areas per injection, calibration, check results, sample results, suitability"""
    areas = {}
    for i in b.inj:
        areas[i["k"]] = {}
        for sh in i["shapes"]:
            a, h, tr = integrate(i["sig"], sh, i["shapes"])
            areas[i["k"]][sh[0]] = (a, h, tr)
    cal = {}
    for ai, (an, rt, rf, nom, claim) in enumerate(ANALYTES):
        xs = [nom * dict(LEVELS)[i["level"]] for i in b.inj if i["typ"] == "CAL"]
        ys = [areas[i["k"]][an][0] for i in b.inj if i["typ"] == "CAL"]
        cal[an] = fit(xs, ys, method["model"])
    # brackets: samples between consecutive checks; first bracket opens after the calibration
    status_by = {}
    checks = []
    bracket, n = [], 0
    last_blank = None
    for i in b.inj:
        if i["typ"] == "BLANK":
            last_blank = i
        if i["typ"] == "SAMPLE":
            bracket.append(i)
        if i["typ"] == "CHECK":
            n += 1
            res = {}
            for an, rt, rf, nom, claim in ANALYTES:
                s, c = cal[an]
                found = (areas[i["k"]][an][0] - c) / s
                dev = (found - nom) / nom * 100
                res[an] = (round(dev, 2), abs(dev) <= method["check_tol"])
            checks.append((i["sid"], res))
            for sm in bracket:
                for an in res:
                    status_by[(sm["sid"], an)] = res[an][1]
            bracket = []
    results = []
    blank_ribo = 0.0
    carry_blank = [i for i in b.inj if i["typ"] == "BLANK" and i["shapes"]]
    if blank_subtract and carry_blank:
        blank_ribo = areas[carry_blank[0]["k"]]["riboflavin"][0]
    for i in b.inj:
        if i["typ"] != "SAMPLE":
            continue
        for an, rt, rf, nom, claim in ANALYTES:
            s, c = cal[an]
            a = areas[i["k"]][an][0]
            if an == "riboflavin" and blank_subtract:
                a -= blank_ribo
            conc = (a - c) / s
            pct = conc * VOLUME_ML / 1000 / claim * 100
            ok = status_by.get((i["sid"], an), True)
            st = ("PASS" if method["spec_lo"] <= pct <= method["spec_hi"] else "FAIL") if ok else "INVALID"
            results.append([i["sid"], an, f"{pct:.1f}", st])
    sst = [i["shapes"] for i in b.inj if i["typ"] == "SST"]
    suit = suitability(sst, None)
    rsd = {}
    for an, *_r in ANALYTES:
        xs = [areas[i["k"]][an][0] for i in b.inj if i["typ"] == "SST"]
        m = sum(xs) / len(xs)
        sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
        rsd[an] = sd / m * 100
    return dict(areas=areas, cal=cal, checks=checks, results=results, suit=suit, rsd=rsd, blank_ribo=blank_ribo)


def suit_rows(ev, method):
    rows = []
    for an, *_r in ANALYTES:
        rows.append(["area_rsd", an, f"{ev['rsd'][an]:.2f}", f"<= {method['rsd']}", "PASS" if ev["rsd"][an] <= method["rsd"] else "FAIL"])
        t = ev["suit"][(an, "tailing")]
        rows.append(["tailing", an, f"{t:.2f}", f"<= {method['tail']}", "PASS" if t <= method["tail"] else "FAIL"])
        p = ev["suit"][(an, "plates")]
        rows.append(["plates", an, f"{p:.0f}", f">= {method['plates']}", "PASS" if p >= method["plates"] else "FAIL"])
    rs = ev["suit"][("niacinamide/pyridoxine", "resolution")]
    rows.append(["resolution", "niacinamide/pyridoxine", f"{rs:.2f}", f">= {method['rs']}", "PASS" if rs >= method["rs"] else "FAIL"])
    return rows


def csvt(header, rows):
    return header + "\n" + "".join(",".join(str(x) for x in r) + "\n" for r in rows)


PRODUCTS = [
    dict(name="B-Complex 50 Tablets", pct=[(101.2, 99.4, 103.0, 98.1), (97.8, 102.5, 100.4, 104.6), (104.9, 98.0, 96.5, 101.7)]),
    dict(name="Energy B Chewables", pct=[(108.3, 111.0, 106.2, 109.5), (112.4, 107.1, 110.8, 113.0)]),
    dict(name="Kids Multi Gummies", pct=[(95.2, 99.9, 97.3, 84.0), (101.1, 96.4, 99.0, 93.5)]),
]


def main(big):
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(4747)
    facts = {}
    # ---------------- s1: three single chromatograms from the instrument (standard, sample, blank) + held-out
    col = Column("C-0412", 40)
    s1 = []
    for name, frac in (("std_L3_2601", 1.0), ("sample_2601", .97), ("std_L5_2601", 1.5)):
        pk = [(an, rf * nom * frac, rt) for an, rt, rf, nom, _ in ANALYTES] + [("impurity", 0.9, 330.0)]
        sig, shapes = chromatogram(rng, col, pk)
        write_cdf(f"{SAM}/chromatograms/{name}.cdf", [("dataset_completeness", "C1+C2"), ("aia_template_revision", "1.0"),
                  ("netcdf_revision", "2.3"), ("sample_name", name), ("detector_unit", "mAU"), ("retention_unit", "seconds")],
                  [("actual_sampling_interval", DT, "seconds"), ("actual_delay_time", 0.0, "seconds"),
                   ("actual_run_time_length", NPTS * DT, "seconds")], sig)
        s1.append((name, sig, shapes))
    # held-out: a chromatogram with a delay time (start at 30 s) and 64-bit offset netCDF from the newer instrument
    pk = [(an, rf * nom * 1.1, rt) for an, rt, rf, nom, _ in ANALYTES]
    sig, shapes = chromatogram(rng, Column("C-0517", 100), pk)
    write_cdf(f"{CHK}/chromatograms/heldout_std.cdf", [("dataset_completeness", "C1+C2"), ("sample_name", "heldout"),
              ("detector_unit", "mAU"), ("retention_unit", "seconds")],
              [("actual_sampling_interval", DT, "seconds"), ("actual_delay_time", 0.0, "seconds"),
               ("actual_run_time_length", NPTS * DT, "seconds")], sig, v64=True)
    s1.append(("heldout_std", sig, shapes))
    for name, sig, shapes in s1:
        rows = []
        for n, sh in enumerate(sorted(shapes, key=lambda x: x[1]), 1):
            a, h, tr = integrate(sig, sh, shapes)
            rows.append([n, f"{tr / 60:.3f}", f"{a:.2f}", f"{h:.3f}"])
        w(f"{TRU}/s1/{name}_peaks.csv", csvt("peak,rt_min,area,height", rows))
    facts["s1"] = {n: len(sh) for n, _, sh in s1}

    # ---------------- method sheets
    method_sheet(METHOD_V1, "methods/VITB-UV.v1.txt", defs=True)
    w(f"{SAM}/methods/products.csv", "product,analyte,claim_mg_per_tablet\n" + "".join(
        f"{p['name']},{an},{claim:g}\n" for p in PRODUCTS for an, rt, rf, nom, claim in ANALYTES))

    # ---------------- s3/s4: batches under v1
    col = Column("C-0412", 60)
    batches = {}
    specs = [("B2601-014", date(2026, 1, 14), dict(carry=0.010)), ("B2601-021", date(2026, 1, 21), dict(fail_check=2)),
             ("B2602-003", date(2026, 2, 3), dict(carry=0.020))]
    for bid, d, kw in specs:
        b = Batch(bid, d, col, "I.Qureshi", METHOD_V1, PRODUCTS, rng, **kw)
        b.analyst = "I.Qureshi"
        write_batch_sheets(b, PRODUCTS)
        batches[bid] = b
    ev = {}
    for bid, b in batches.items():
        e_plain = evaluate(b, METHOD_V1)
        e_sub = evaluate(b, METHOD_V1, blank_subtract=True)
        ev[bid] = (e_plain, e_sub)
        w(f"{TRU}/s3/{bid}_results_blank_subtracted.csv", csvt("sample_id,analyte,percent_label_claim,status", e_sub["results"]))
        w(f"{TRU}/s3/{bid}_results.csv", csvt("sample_id,analyte,percent_label_claim,status", e_plain["results"]))
        w(f"{TRU}/s3/{bid}_checks.csv", csvt("check,analyte,deviation_pct,result",
                                              [[c, an, f"{d_:.2f}", "PASS" if ok else "FAIL"] for c, res in e_plain["checks"] for an, (d_, ok) in res.items()]))
        w(f"{TRU}/s4/{bid}_suitability.csv", csvt("metric,analyte,value,limit,result", suit_rows(e_plain, METHOD_V1)))
        cal = e_plain["cal"]
        w(f"{TRU}/s3/{bid}_calibration.csv", csvt("analyte,slope,intercept", [[an, f"{cal[an][0]:.5f}", f"{cal[an][1]:.4f}"] for an in cal]))
    facts["s3"] = {bid: {"blank_ribo_area": round(e[1]["blank_ribo"], 3), "invalid": sum(1 for r in e[0]["results"] if r[3] == "INVALID")}
                   for bid, e in ev.items()}

    # ---------------- s5: the client auditor's reference set (published values) + held-out reference chromatograms
    defs_note()
    ref_rows, ref_hold = [], []
    for n, (age, folder, rows) in enumerate([(0, SAM + "/auditor-reference", ref_rows), (900, SAM + "/auditor-reference", ref_rows),
                                             (1800, SAM + "/auditor-reference", ref_rows), (400, CHK + "/auditor-reference", ref_hold),
                                             (1500, CHK + "/auditor-reference", ref_hold)], 1):
        c = Column(f"REF-{n}", age)
        shapes_list = []
        for k in range(3):
            pk = [(an, rf * nom, rt) for an, rt, rf, nom, _ in ANALYTES]
            sig, shapes = chromatogram(random.Random(f"ref{n}{k}"), c, pk, noise=0.004, drift=0)
            c.inj -= 1   # same column state for the three replicates
            name = f"REF{n}_{k + 1}"
            write_cdf(f"{folder}/REF{n}/{name}.cdf", [("dataset_completeness", "C1+C2"), ("sample_name", name), ("sample_type", "SST"),
                      ("detector_unit", "mAU"), ("retention_unit", "seconds")],
                      [("actual_sampling_interval", DT, "seconds"), ("actual_delay_time", 0.0, "seconds"),
                       ("actual_run_time_length", NPTS * DT, "seconds")], sig)
            shapes_list.append(shapes)
        s = suitability(shapes_list, None)
        for (an, metric), v in sorted(s.items()):
            rows.append([f"REF{n}", metric, an, f"{v:.0f}" if metric == "plates" else f"{v:.2f}"])
    hdr = "reference_set,metric,analyte,value"
    w(f"{SAM}/auditor-reference/published-values.csv", csvt(hdr, ref_rows))
    w(f"{TRU}/s5/heldout_reference_values.csv", csvt(hdr, ref_hold))

    # ---------------- s6: review script batch = B2602-003 (edits)   s7: history with column ageing (C-0412 old, C-0517 new)
    hist = []
    col_a = Column("C-0412", 120)
    d = date(2026, 2, 9)
    trend = []
    for n in range(24):
        cc = col_a if n < 18 else Column("C-0517", 0) if n == 18 else cc
        if n == 18:
            col_b = cc
        bid = f"H{d.strftime('%y%m%d')}"
        b = Batch(bid, d, cc, "I.Qureshi", METHOD_V1, PRODUCTS, rng, sst_only=True, folder=SAM + "/history")
        b.analyst = "R.Tregear" if n % 3 else "I.Qureshi"
        write_batch_sheets(b, PRODUCTS, folder=SAM + "/history")
        cc.inj += 40   # the column also runs other work between these batches
        sst = [i["shapes"] for i in b.inj if i["typ"] == "SST"]
        s = suitability(sst, None)
        trend.append([bid, d.isoformat(), cc.cid, f"{s[('niacinamide/pyridoxine', 'resolution')]:.2f}",
                      f"{s[('riboflavin', 'tailing')]:.2f}", f"{s[('pyridoxine', 'plates')]:.0f}"])
        d += timedelta(days=7 if n % 2 else 3)
    w(f"{TRU}/s7/trend_VITB-UV.csv", csvt("batch,date,column,resolution_niacinamide_pyridoxine,tailing_riboflavin,plates_pyridoxine", trend))
    # warning rule (docs/trending.md): per column, plates_pyridoxine below 1.25 x limit on two consecutive batches, or
    # resolution below limit + 0.3 on two consecutive batches
    warn = []
    for cid in ("C-0412", "C-0517"):
        rows = [r for r in trend if r[2] == cid]
        for a_, b_ in zip(rows, rows[1:]):
            if (float(a_[5]) < 1.25 * METHOD_V1["plates"] and float(b_[5]) < 1.25 * METHOD_V1["plates"]) or \
               (float(a_[3]) < METHOD_V1["rs"] + .3 and float(b_[3]) < METHOD_V1["rs"] + .3):
                warn.append([cid, b_[0]])
                break
    facts["s7"] = {"warnings": warn, "n_batches": len(trend)}
    print("trend", [(r[0], r[2], r[3], r[4], r[5]) for r in trend][::3], warn)

    # ---------------- s9: method v2 effective 2026-06-01 and a June batch
    method_sheet(METHOD_V2, "methods/VITB-UV.v2.txt", defs=True)
    b = Batch("B2606-008", date(2026, 6, 8), col_b, "I.Qureshi", METHOD_V2, PRODUCTS, rng, carry=0.0)
    b.analyst = "I.Qureshi"
    write_batch_sheets(b, PRODUCTS)
    e2 = evaluate(b, METHOD_V2)
    w(f"{TRU}/s9/B2606-008_results.csv", csvt("sample_id,analyte,percent_label_claim,status", e2["results"]))
    w(f"{TRU}/s9/B2606-008_suitability.csv", csvt("metric,analyte,value,limit,result", suit_rows(e2, METHOD_V2)))
    e2v1 = evaluate(b, METHOD_V1)
    facts["s9"] = {"diff_v1_v2": sum(1 for a_, b_ in zip(e2["results"], e2v1["results"]) if a_ != b_)}

    # ---------------- s10: blank evaluation rule (blank peak below the reporting limit)
    for bid in batches:
        e = ev[bid][0]
        rl = 0.015 * ANALYTES[3][2] * ANALYTES[3][3]   # 1.5% of the L3 standard's riboflavin area
        bl = [i for i in batches[bid].inj if i["typ"] == "BLANK"]
        rows = []
        for i in bl:
            a = e["areas"][i["k"]].get("riboflavin", (0.0,))[0] if i["shapes"] else 0.0
            rows.append([i["sid"] + f"#{i['k']}", "riboflavin", f"{max(a, 0):.3f}", "FAIL" if a > rl else "PASS"])
        w(f"{TRU}/s10/{bid}_blanks.csv", csvt("blank,analyte,area,result", rows))
    facts["s10"] = {"reporting_limit_area": round(0.015 * ANALYTES[3][2] * ANALYTES[3][3], 3),
                    "subtracted_batches": [bid for bid in batches if ev[bid][1]["blank_ribo"] > 0]}
    # ---------------- check-time only: an SST-only batch on a worn column, a two-version test method, scripts
    hb = Batch("B2603-HOLD", date(2026, 3, 18), Column("C-0388", 1900), "I.Qureshi", METHOD_V1, PRODUCTS, rng, sst_only=True,
               folder=CHK + "/batches")
    hb.analyst = "I.Qureshi"
    write_batch_sheets(hb, PRODUCTS, folder=CHK + "/batches")
    eh = suitability([i["shapes"] for i in hb.inj if i["typ"] == "SST"], None)
    rsd_h = {}
    for an, *_r in ANALYTES:
        xs = [integrate(i["sig"], [x for x in i["shapes"] if x[0] == an][0], i["shapes"])[0] for i in hb.inj if i["typ"] == "SST"]
        m = sum(xs) / len(xs)
        rsd_h[an] = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) / m * 100
    w(f"{TRU}/s4/B2603-HOLD_suitability.csv", csvt("metric,analyte,value,limit,result", suit_rows(dict(suit=eh, rsd=rsd_h), METHOD_V1)))
    for v, eff, extra in ((1, "2026-01-01", []), (2, "2026-03-01", ["analytes=thiamine,niacinamide,pyridoxine,lumichrome,riboflavin",
                                                                     "rt_window_s.lumichrome=320-340"])):
        L = [l for l in open(f"{SAM}/methods/VITB-UV.v1.txt").read().splitlines()
             if not l.startswith("#") and not l.startswith("method=") and not l.startswith("version=") and not l.startswith("effective_from=")]
        if extra:
            L = [l for l in L if not l.startswith("analytes=")] + extra
        w(f"{CHK}/methods/TESTB-UV.v{v}.txt", "\n".join([f"# Method sheet TESTB-UV version {v} (check-time test method)",
                                                          "method=TESTB-UV", f"version={v}", f"effective_from={eff}"] + L) + "\n")
    scripts()
    docs()
    if big:
        big_load(rng, facts)
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps(facts, default=str)[:1200])


def method_sheet(m, rel, defs):
    L = [f"# Method sheet {m['id']} version {m['version']} (QC, Harlow Analytical)",
         f"method={m['id']}", f"version={m['version']}", f"effective_from={m['effective']}",
         "analytes=thiamine,niacinamide,pyridoxine,riboflavin",
         "rt_window_s.thiamine=175-205", "rt_window_s.niacinamide=246-276", "rt_window_s.pyridoxine=284-312",
         "rt_window_s.riboflavin=380-420",
         "integration.min_height_mau=0.02", "integration.min_area=0.10", "integration.baseline=baseline to baseline; drop line at the valley between peaks that do not return to baseline",
         f"calibration.model={m['model']}", "calibration.levels=L1,L2,L3,L4,L5",
         f"check.tolerance_pct={m['check_tol']}", "check.max_samples_between=6",
         f"sst.area_rsd_max_pct={m['rsd']}", f"sst.tailing_max={m['tail']}", f"sst.plates_min={m['plates']}",
         f"sst.resolution_min.niacinamide/pyridoxine={m['rs']}",
         f"spec.percent_label_claim={m['spec_lo']:g}-{m['spec_hi']:g}"]
    if defs:
        L += ["sst.tailing_definition=USP tailing factor at 5% of peak height (T = W0.05 / 2f)",
              "sst.plates_definition=half-height (N = 5.54 (tR / W0.5)^2)",
              "sst.resolution_definition=half-height (Rs = 1.18 (t2 - t1) / (W0.5,1 + W0.5,2))"]
    w(f"{SAM}/{rel}", "\n".join(L) + "\n")


def defs_note():
    w(f"{SAM}/notes/auditor-reference-set.txt", """From: client QA auditor (Northbridge Nutrition)
To: Imran
Date: 2 March 2026
Subject: reference chromatograms for your suitability calculations

As agreed for the qualification of your new processing software, attached are three reference sets
(auditor-reference/REF1..REF3, three replicate injections each, ANDI format) and the values our validated system
reports for them (published-values.csv; values are the mean of the three injections). Your method sheet states the
pharmacopoeial definitions. Please confirm your software reproduces these values (tailing within 0.03, plates within
2%, resolution within 0.05) and that each reported suitability value names the definition it uses. We will send
further sets at the audit.

""")


def docs():
    w(f"{SAM}/docs/andi-files.md", """# Chromatogram files (ANDI / AIA, what the CDS exports)

The chromatography data system exports each injection as an ANDI/AIA chromatography file (ASTM E1947), which is a
netCDF classic file: big-endian header with dimensions, global attributes and variables, then the data. Our exports:
- global attributes (text): sample_name, sample_type, injection_date_time_stamp, detector_unit (mAU),
  retention_unit (seconds), experiment_title (the batch), plus template bookkeeping;
- scalar float variables: actual_sampling_interval (s), actual_delay_time (s), actual_run_time_length (s),
  detector_maximum_value, detector_minimum_value;
- ordinate_values(point_number): float, the detector signal in mAU, one value per sampling interval.
Point i is at time actual_delay_time + i * actual_sampling_interval. The new HPLC-04 writes the 64-bit-offset
variant of the netCDF header (magic CDF 0x02) and is otherwise the same.

Peak table we want per injection: peak,rt_min,area,height - peaks in retention order, numbered from 1; rt in minutes
(3 decimals), area in mAU*s (2 decimals), height in mAU above the baseline (3 decimals). A peak counts when it is at least 0.02 mAU high and 0.10
mAU*s in area.
""")
    w(f"{SAM}/docs/sequences.md", """# Batches (how the lab runs a sequence)

Each batch folder holds the injections (<batch>_<nnn>.cdf), sequence.csv (injection,vial,type,sample_id,level,file),
batch.txt (batch, date, instrument, column, analyst, method), standards.csv (level,analyte,conc_ug_ml) and
samples.csv (sample_id,product,tablets,volume_ml). Batches converted from the old system (history/) hold only
blanks and SST injections: they have suitability results and no sample results. Types: BLANK, SST (replicate injections of the L3 standard),
CAL (calibration levels L1-L5), CHECK (L3 check standard after every six samples at most), SAMPLE.
Product label claims are in methods/products.csv. Result per sample and analyte: percent of label claim =
concentration found (ug/mL, from the calibration) * volume_ml / 1000 / tablets / claim (mg) * 100, one decimal.
A check standard passes when the concentration found is within the method's tolerance of nominal; the samples
since the previous check are reported only if the check after them passes, per analyte (otherwise INVALID).
Results file: sample_id,analyte,percent_label_claim,status (PASS / FAIL against the specification, or INVALID).
Check file: check,analyte,deviation_pct,result. Calibration file: analyte,slope,intercept.
""")
    w(f"{SAM}/notes/blank-carryover.txt", """Imran, 15 January 2026 (lab notebook)

Riboflavin sticks in the autosampler needle: the blank after the top standard shows a small riboflavin peak, and the
same carry-over sits under the first samples. Until the needle wash is fixed, subtract the area at riboflavin in the
blank that follows the calibration from every sample's riboflavin area before quantitation, and say so on the
batch (the results file keeps its columns).
""")
    w(f"{SAM}/docs/suitability.md", """# System suitability (from the method sheet)

From the SST injections (replicates of the L3 standard): area %RSD per analyte, tailing per analyte, plate count per
analyte and the resolution of the critical pair niacinamide/pyridoxine. Report per batch: metric,analyte,value,limit,
result (PASS/FAIL); value: %RSD and tailing and resolution with two decimals, plates as a whole number; tailing,
plates and resolution are the mean over the SST injections. A batch with any FAIL is not reportable.
""")
    w(f"{SAM}/docs/review.md", """# Review and approval (lab SOP QC-017, excerpt)

The analyst processes the batch. Any manual integration change is recorded with who, when, injection, peak, the old
and new limits and a reason. A reviewer (not the analyst) reviews; an approver (neither the analyst nor the reviewer)
approves. After approval the batch is locked: nothing may change, and any attempt is refused and recorded.
The audit trail of a batch lists every event in order: processed, edits, reviewed, approved, refused attempts.
""")
    w(f"{SAM}/docs/trending.md", """# Suitability trending (QC manager's request, March 2026)

Per method and column, over all approved batches in date order: resolution of niacinamide/pyridoxine, tailing of
riboflavin, plates of pyridoxine (the method's definitions). Trend file per method:
batch,date,column,resolution_niacinamide_pyridoxine,tailing_riboflavin,plates_pyridoxine.
Column-lifetime warning: on the batch where, for the second batch in a row on that column, pyridoxine plates are
below 1.25 x the method's minimum or the resolution is below the minimum + 0.3. One warning per column (the first).
""")
    w(f"{SAM}/notes/method-v2.txt", """From: QC manager
Date: 20 May 2026

VITB-UV version 2 takes effect on 1 June 2026 (methods/VITB-UV.v2.txt): weighted 1/x calibration, check tolerance
2.0%, tailing max 1.8, plates min 2500. Batches run before 1 June stay under version 1, and a re-report of an old
batch must come out exactly as it was approved.
""")
    w(f"{SAM}/notes/quality-agreement-2026.txt", """From: Head of Quality
To: Imran
Date: 6 July 2026
Subject: Northbridge quality agreement, schedule 3

The renewed quality agreement with Northbridge Nutrition (signed 1 July) says reportable results are calculated only
as the validated method describes, with no correction the method does not contain. Our VITB-UV validation has no
blank subtraction. So from now on: no blank subtraction in chromqc. Blanks are an acceptance check instead (method
sheet section 7): the riboflavin area in any blank must be below 1.5% of the L3 standard's riboflavin area (the
reporting limit, 0.60 mAU*s; 0.000 when the blank has no riboflavin peak); a batch with a blank above it is not reportable. Northbridge also wants a list of every
batch whose reported results used blank subtraction, so we can assess them.
Output per batch: blank,analyte,area,result (blank = sample_id#injection).
""")
    w(f"{SAM}/notes/load-2026-04.txt", """From: lab manager
Date: 14 April 2026

Northbridge's stability programme starts in May: batches of up to 300 injections overnight, and trending over
everything since early 2024 (the old CDS exports are being converted). Processing must keep up with the instrument.
""")


def scripts():
    S = f"{CHK}/scripts"
    m1 = "methods/VITB-UV.v1.txt"
    reg = "2026-01-02 method check_inputs:methods/TESTB-UV.v1.txt\n2026-02-20 method check_inputs:methods/TESTB-UV.v2.txt\n"
    w(f"{S}/s2_feb.scr", reg + "2026-02-25 identify chromatograms/std_L3_2601.cdf TESTB-UV\n")
    w(f"{S}/s2_mar.scr", reg + "2026-03-02 identify chromatograms/std_L3_2601.cdf TESTB-UV\n")
    w(f"{S}/s2_vitb.scr", f"2026-01-05 method {m1}\n2026-01-14 identify chromatograms/sample_2601.cdf VITB-UV\n")
    for bid, d in (("B2601-014", "2026-01-14"), ("B2601-021", "2026-01-21"), ("B2602-003", "2026-02-03")):
        w(f"{S}/s3_{bid}.scr", f"2026-01-05 method {m1}\n{d} process batches/{bid} I.Qureshi\n")
    w(f"{S}/s4_hold.scr", f"2026-01-05 method {m1}\n2026-03-18 process check_inputs:batches/B2603-HOLD I.Qureshi\n")
    w(f"{S}/s6_review.scr", f"""2026-01-05 method {m1}
2026-01-21 process batches/B2601-021 I.Qureshi
2026-01-22 edit B2601-021 20 riboflavin 384.0 423.0 I.Qureshi tail cut short by noise spike, extended to baseline
2026-01-22 review B2601-021 I.Qureshi
2026-01-23 review B2601-021 R.Tregear
2026-01-23 approve B2601-021 R.Tregear
2026-01-24 approve B2601-021 M.Osei
2026-01-26 edit B2601-021 21 riboflavin 385.0 424.0 I.Qureshi late change after approval
""")
    hist = sorted(d for d in os.listdir(f"{SAM}/history"))
    L = [f"2026-01-05 method {m1}"]
    for h in hist:
        day = f"20{h[1:3]}-{h[3:5]}-{h[5:7]}"
        L += [f"{day} process history/{h} R.Tregear", f"{day} review {h} I.Qureshi", f"{day} approve {h} M.Osei"]
    L.append("2026-06-05 trend VITB-UV")
    w(f"{S}/s7_trend.scr", "\n".join(L) + "\n")
    w(f"{S}/s9_v2.scr", f"""2026-01-05 method {m1}
2026-05-20 method methods/VITB-UV.v2.txt
2026-06-08 process batches/B2606-008 I.Qureshi
2026-06-09 process batches/B2601-021 I.Qureshi
""")
    w(f"{S}/s10_B2602-003.scr", f"2026-01-05 method {m1}\n2026-07-07 process batches/B2602-003 I.Qureshi\n")
    w(f"{S}/s10_B2601-014.scr", f"2026-01-05 method {m1}\n2026-07-07 process batches/B2601-014 I.Qureshi\n")
    w(f"{S}/s8_big.scr", "2026-01-05 method methods/VITB-UV.v1.txt\n2026-05-13 process big/B2605-BIG I.Qureshi\n")
    L = [f"2026-01-05 method {m1}"]
    for h, d in big_history_dates():
        L += [f"{d.isoformat()} process big/history/{h} R.Tregear", f"{d.isoformat()} review {h} I.Qureshi",
              f"{d.isoformat()} approve {h} M.Osei"]
    L.append("2026-02-02 trend VITB-UV")
    w(f"{S}/s8_history.scr", "\n".join(L) + "\n")


def big_history_dates():
    out, d = [], date(2024, 3, 4)
    while d < date(2026, 2, 1):
        out.append((f"H{d.strftime('%y%m%d')}", d))
        d += timedelta(days=3 if d.weekday() < 3 else 4)
    return out


def big_load(rng, facts):
    """gitignored: a 300-injection batch and two years of history (SST-only batches)"""
    col = Column("C-0517", 200)
    b = Batch("B2605-BIG", date(2026, 5, 12), col, "I.Qureshi", METHOD_V1, PRODUCTS, rng, n_samples=246,
              folder=SAM + "/big")
    b.analyst = "I.Qureshi"
    write_batch_sheets(b, PRODUCTS, folder=SAM + "/big")
    c = Column("C-0101", 0)
    n = 0
    for hid, d in big_history_dates():
        if c.inj > 1600:
            n += 1
            c = Column(f"C-02{n:02d}", 0)
        hb = Batch(hid, d, c, "I.Qureshi", METHOD_V1, PRODUCTS, rng, sst_only=True, sst=6,
                   folder=SAM + "/big/history")
        hb.analyst = "I.Qureshi"
        write_batch_sheets(hb, PRODUCTS, folder=SAM + "/big/history")
        c.inj += 60
    e = evaluate(b, METHOD_V1, blank_subtract=True)
    w(f"{TRU}/s8/B2605-BIG_results.csv", csvt("sample_id,analyte,percent_label_claim,status", e["results"]))
    scripts()
    facts["s8"] = {"big_injections": len(b.inj), "history_batches": len(os.listdir(f"{SAM}/big/history"))}


if __name__ == "__main__":
    main(True)   # the big s8 load is always written (gitignored: samples/big/)
