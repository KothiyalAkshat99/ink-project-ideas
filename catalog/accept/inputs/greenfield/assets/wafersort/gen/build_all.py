#!/usr/bin/env python3
"""Build every wafersort fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:
  python3 -I gen/build_all.py             committed samples (s1-s3, s5 pattern lot), check_inputs, truth (~4 MB)
  python3 -I gen/build_all.py --history   + samples/history/ (34 lots x 25 wafers, ~85 MB, not committed)
  python3 -I gen/build_all.py --bulk      + samples/bulk/ (one 25-wafer lot of the 1,200-test program, ~190 MB)

STDF V4 written from the public specification (Teradyne, STDF V4, 1997): FAR, MIR, WIR, PIR, PTR, PRR, WRR, HBR, SBR,
PCR, MRR with correct REC_LEN and either byte order (FAR CPU_TYPE 1 = big-endian, 2 = little-endian). Everything is
fictional: the company, product MXA210 (a mixed-signal sensor front end), the test house, tester names and lot ids.
Spatial patterns (edge ring, centre cluster, scratch, reticle repeat) and lot-to-lot drift are injected and recorded
as truth. A small decoder at the end re-reads every committed file and checks its record structure and part counts.
"""
import sys
sys.dont_write_bytecode = True
import json, math, random, struct
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
TRUTH = {}
R = 13                       # wafer radius in die
RET_W, RET_H = 4, 3          # reticle shot in die
TESTS = [  # num, name, units, lo, hi, mean, sd, soft bin, hard bin
    (1000, "CONT_VDD", "V", -0.9, -0.2, -0.55, 0.04, 2, 3),
    (1001, "IDDQ", "uA", 0.0, 12.0, 4.0, 1.2, 3, 4),
    (1002, "VREF_1V2", "V", 1.188, 1.212, 1.2, 0.0025, 4, 2),
    (1003, "VOS_AMP1", "mV", -2.0, 2.0, 0.0, 0.5, 5, 2),
    (1004, "GAIN_ERR", "%", -0.5, 0.5, 0.0, 0.12, 6, 2),
    (1005, "INL_LSB", "LSB", -1.5, 1.5, 0.2, 0.3, 7, 2),
    (1006, "DNL_LSB", "LSB", -0.9, 0.9, 0.0, 0.2, 8, 2),
    (1007, "OSC_FREQ", "MHz", 31.6, 32.4, 32.0, 0.08, 9, 2),
    (1008, "LDO_DROP", "mV", 0.0, 180.0, 120.0, 12.0, 10, 2),
    (1009, "IQ_SLEEP", "nA", 0.0, 900.0, 400.0, 90.0, 11, 2),
    (1010, "PSRR_1K", "dB", 60.0, 999.0, 72.0, 3.0, 12, 2),
    (1011, "THD_1K", "dB", -999.0, -70.0, -82.0, 2.5, 13, 2),
]
SB_NAMES = {1: "PASS", 2: "CONT_FAIL", 3: "IDDQ_FAIL", 4: "VREF_FAIL", 5: "VOS_FAIL", 6: "GAIN_FAIL", 7: "INL_FAIL",
            8: "DNL_FAIL", 9: "OSC_FAIL", 10: "LDO_FAIL", 11: "IQ_FAIL", 12: "PSRR_FAIL", 13: "THD_FAIL"}
HB_NAMES = {1: "GOOD", 2: "PARAM", 3: "OPEN_SHORT", 4: "LEAKAGE"}
REVB_MAP = {1002: (2002, "VREF_BG"), 1003: (2010, "VOS_TRIM_A1"), 1005: (2005, "INL")}   # rev B renumbers/renames


def dies():
    out = []
    for y in range(-R, R):
        for x in range(-R, R):
            if (x + 0.5) ** 2 + (y + 0.5) ** 2 <= (R - 0.3) ** 2:
                out.append((x + R, y + R))
    return out


DIES = dies()


# ---------------------------------------------------------------- STDF writer
class Writer:
    def __init__(self, big):
        self.e = ">" if big else "<"
        self.buf = bytearray()
        self.cpu = 1 if big else 2

    def rec(self, typ, sub, body):
        self.buf += struct.pack(self.e + "HBB", len(body), typ, sub) + body

    def u1(self, v): return struct.pack("B", v)
    def u2(self, v): return struct.pack(self.e + "H", v)
    def u4(self, v): return struct.pack(self.e + "I", v)
    def i1(self, v): return struct.pack("b", v)
    def i2(self, v): return struct.pack(self.e + "h", v)
    def r4(self, v): return struct.pack(self.e + "f", v)

    @staticmethod
    def cn(s):
        b = s.encode("ascii")
        return bytes([len(b)]) + b

    @staticmethod
    def c1(s):
        return s.encode("ascii")[:1]

    def far(self):
        self.rec(0, 10, bytes([self.cpu, 4]))

    def mir(self, t, lot, part, node, tstr, job, rev, sblot, oper, temp, facil, flow):
        b = (self.u4(t) + self.u4(t) + self.u1(1) + self.c1("P") + self.c1(" ") + self.c1(" ") + self.u2(65535)
             + self.c1(" ") + self.cn(lot) + self.cn(part) + self.cn(node) + self.cn(tstr) + self.cn(job)
             + self.cn(rev) + self.cn(sblot) + self.cn(oper) + self.cn("IG-XL") + self.cn("9.0") + self.cn("WS1")
             + self.cn(temp) + self.cn("") + self.cn("") + self.cn("QFN32") + self.cn("MXA") + self.cn("")
             + self.cn(facil) + self.cn("F2") + self.cn("C35-MS") + self.cn("") + self.cn("MXA210-DS")
             + self.cn("C") + self.cn(flow))
        self.rec(1, 10, b)

    def wir(self, t, wafer):
        self.rec(2, 10, self.u1(1) + self.u1(255) + self.u4(t) + self.cn(wafer))

    def pir(self, site):
        self.rec(5, 10, self.u1(1) + self.u1(site))

    def ptr(self, num, site, result, fail, full, name="", units="", lo=0.0, hi=0.0):
        flg = 0x80 if fail else 0x00
        b = self.u4(num) + self.u1(1) + self.u1(site) + self.u1(flg) + self.u1(0) + self.r4(result)
        if full:
            opt = 0x0E   # bits 1-3 set: no LO_SPEC/HI_SPEC; limits valid
            b += (self.cn(name) + self.cn("") + self.u1(opt) + self.i1(0) + self.i1(0) + self.i1(0) + self.r4(lo)
                  + self.r4(hi) + self.cn(units) + self.cn("%9.4f") + self.cn("%9.4f") + self.cn("%9.4f"))
        self.rec(15, 10, b)

    def prr(self, site, failed, ntest, hb, sb, x, y, ttime, pid, retest=False):
        flg = (0x08 if failed else 0) | (0x02 if retest else 0)
        self.rec(5, 20, self.u1(1) + self.u1(site) + self.u1(flg) + self.u2(ntest) + self.u2(hb) + self.u2(sb)
                 + self.i2(x) + self.i2(y) + self.u4(ttime) + self.cn(pid) + self.cn("") + bytes([0]))

    def wrr(self, t, wafer, n, rt, good):
        self.rec(2, 20, self.u1(1) + self.u1(255) + self.u4(t) + self.u4(n) + self.u4(rt) + self.u4(0) + self.u4(good)
                 + self.u4(4294967295) + self.cn(wafer) + self.cn("") + self.cn("") + self.cn("") + self.cn("")
                 + self.cn(""))

    def bins(self, hb_counts, sb_counts):
        for typ, counts, names, pfmap in ((40, hb_counts, HB_NAMES, None), (50, sb_counts, SB_NAMES, None)):
            for b in sorted(counts):
                self.rec(1, typ, self.u1(255) + self.u1(0) + self.u2(b) + self.u4(counts[b])
                         + self.c1("P" if b == 1 else "F") + self.cn(names[b]))

    def pcr(self, n, rt, good):
        self.rec(1, 30, self.u1(255) + self.u1(0) + self.u4(n) + self.u4(rt) + self.u4(0) + self.u4(good)
                 + self.u4(4294967295))

    def mrr(self, t):
        self.rec(1, 20, self.u4(t) + self.c1(" ") + self.cn("") + self.cn(""))


# ---------------------------------------------------------------- die simulation
def pattern_fail(pat, x, y, rng, params):
    """returns soft bin forced by the pattern, or None"""
    cx, cy = x - R + 0.5, y - R + 0.5
    r = math.hypot(cx, cy)
    if pat == "edge" and r > R - params.get("ring", 2.2) and rng.random() < params.get("p", 0.65):
        return 3
    if pat == "centre":
        ox, oy = params.get("at", (0, 0))
        if math.hypot(cx - ox, cy - oy) < 3.2 and rng.random() < 0.75:
            return 4
    if pat == "scratch":
        (x0, y0), (dx, dy) = params["from"], params["dir"]
        # distance from the line through (x0,y0) with direction (dx,dy)
        n = math.hypot(dx, dy)
        dist = abs((x - x0) * dy - (y - y0) * dx) / n
        t = ((x - x0) * dx + (y - y0) * dy) / n
        if dist < 0.6 and 0 <= t <= params.get("len", 14) and rng.random() < 0.9:
            return 2
    if pat == "reticle":
        if (x % RET_W, y % RET_H) == params.get("pos", (1, 2)) and rng.random() < 0.85:
            return 7
    return None


def simulate(rng, pats, shift=None, base_fail=0.025):
    """returns list of die dicts: x, y, sb, hb, results[list of (testnum, value, fail)]"""
    shift = shift or {}
    out = []
    for (x, y) in DIES:
        forced = None
        for pat, params in pats:
            forced = forced or pattern_fail(pat, x, y, rng, params)
        if forced is None and rng.random() < base_fail:
            forced = rng.choice([3, 4, 5, 6, 8, 9, 10, 11, 12, 13])
        res, sb, hb = [], 1, 1
        for (num, name, units, lo, hi, mean, sd, fsb, fhb) in TESTS:
            mu = mean + shift.get(num, 0.0) * sd
            v = rng.gauss(mu, sd)
            v = min(max(v, lo + (hi - lo) * 0.02), hi - (hi - lo) * 0.02) if fsb != forced else (
                hi + abs(rng.gauss(0, sd)) + sd if name not in ("CONT_VDD", "THD_1K") else
                (lo - abs(rng.gauss(0, sd)) - sd if name == "CONT_VDD" else hi + abs(rng.gauss(0, sd)) + sd))
            fail = fsb == forced
            res.append((num, round(v, 6), fail))
            if fail:
                sb, hb = fsb, fhb
                break
        out.append(dict(x=x, y=y, sb=sb, hb=hb, res=res))
    return out


def write_wafer(path, lot, wafer, part_dies, big, tester, node, rev, t0, sites=1, full_every=False, retest=False,
                job="MXA210_WS1", test_map=None, ntests=None):
    """part_dies: list of die dicts; sites>1 interleaves PIR/PTR/PRR across sites (touchdowns of `sites` dies)."""
    W = Writer(big)
    W.far()
    W.mir(t0, lot, "MXA210", node, tester, job, rev, lot + "." + wafer.split("-")[-1], "OPS07", "25C",
          "PENANG-TH2", "RT1" if retest else "P1")
    W.wir(t0 + 5, wafer)
    seen = set()
    hb, sb, good = {}, {}, 0
    t = t0 + 10
    tests = TESTS if ntests is None else ntests
    tinfo = {tn: (n, u, l, h) for (tn, n, u, l, h, *_) in tests}

    def ptr_for(site, num, v, fail):
        name, units, lo, hi = tinfo[num]
        if test_map and num in test_map:
            num, name = test_map[num]
        first = num not in seen
        seen.add(num)
        W.ptr(num, site, v, fail, first or full_every, name, units, lo, hi)

    for k in range(0, len(part_dies), sites):
        group = part_dies[k:k + sites]
        for s, d in enumerate(group, 1):
            W.pir(s)
        if sites == 1:
            for s, d in enumerate(group, 1):
                for num, v, fail in d["res"]:
                    ptr_for(s, num, v, fail)
        else:     # multi-site: tests interleaved site by site, test by test
            depth = max(len(d["res"]) for d in group)
            for i in range(depth):
                for s, d in enumerate(group, 1):
                    if i < len(d["res"]):
                        ptr_for(s, *d["res"][i])
        for s, d in enumerate(group, 1):
            t += 1
            W.prr(s, d["sb"] != 1, len(d["res"]), d["hb"], d["sb"], d["x"], d["y"], 180 + len(d["res"]) * 9,
                  f"{d['x']:02d}{d['y']:02d}", retest=retest)
            hb[d["hb"]] = hb.get(d["hb"], 0) + 1
            sb[d["sb"]] = sb.get(d["sb"], 0) + 1
            good += d["sb"] == 1
    W.wrr(t + 2, wafer, len(part_dies), len(part_dies) if retest else 0, good)
    W.bins(hb, sb)
    W.pcr(len(part_dies), len(part_dies) if retest else 0, good)
    W.mrr(t + 5)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(W.buf))
    return {"n": len(part_dies), "good": good, "hb": hb, "sb": sb}


# ---------------------------------------------------------------- decoder (self-check)
def decode(path):
    b = path.read_bytes()
    cpu = b[4 + 0]
    e = ">" if cpu == 1 else "<"
    i, recs, parts, ptr_short = 0, {}, 0, 0
    while i < len(b):
        ln, typ, sub = struct.unpack(e + "HBB", b[i:i + 4])
        recs[(typ, sub)] = recs.get((typ, sub), 0) + 1
        if (typ, sub) == (5, 20):
            parts += 1
        if (typ, sub) == (15, 10) and ln == 12:
            ptr_short += 1
        i += 4 + ln
    assert i == len(b), path
    return recs, parts, ptr_short


# ---------------------------------------------------------------- builds
def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def epoch(y, m, d, h=8):
    return int(datetime(y, m, d, h, tzinfo=timezone.utc).timestamp())


def yields(ds):
    return sum(1 for d in ds if d["sb"] == 1), len(ds)


def merge(first, retest, policy):
    """first/retest: die lists. 'last' = retest result replaces the first one (test house default);
    'company' = a retest only counts if the first fail was continuity (SB2) or IDDQ (SB3), then best bin wins."""
    rt = {(d["x"], d["y"]): d for d in retest}
    out = []
    for d in first:
        r = rt.get((d["x"], d["y"]))
        if r is None:
            out.append(d)
        elif policy == "last":
            out.append(r)
        else:
            out.append(r if d["sb"] in (2, 3) and r["sb"] == 1 else d)
    return out


def main(history=False, bulk=False):
    rng = random.Random(20250412)
    t = {}
    # ---- s1: lot L2501 from tester T1 (big-endian legacy workstation), 3 wafers
    lot1 = "L2501"
    pats1 = {"01": [], "02": [("edge", {"p": 0.45})], "03": []}
    w1 = {}
    for wn, pats in pats1.items():
        ds = simulate(rng, pats)
        info = write_wafer(S / f"stdf/T1/MXA210_{lot1}_W{wn}.stdf", lot1, f"{lot1}-{wn}", ds, True, "J750-02",
                           "J750-02", "A", epoch(2025, 3, 3, 1 + int(wn)), full_every=True)
        w1[wn] = (ds, info)
    t["s1"] = {"lot": lot1, "wafers": {wn: {"tested": i["n"], "good": i["good"], "sbins": {str(k): v for k, v in sorted(i["sb"].items())},
                                            "hbins": {str(k): v for k, v in sorted(i["hb"].items())}} for wn, (ds, i) in w1.items()},
               "lot_tested": sum(i["n"] for ds, i in w1.values()), "lot_good": sum(i["good"] for ds, i in w1.values()),
               "die_per_wafer": len(DIES), "byte_order": "big-endian (FAR CPU_TYPE 1)", "job": "MXA210_WS1", "rev": "A",
               "tester": "J750-02"}
    # per-test statistics for wafer 01 (all results, fails included)
    st = {}
    for d in w1["01"][0]:
        for num, v, f in d["res"]:
            st.setdefault(num, []).append(v)
    t["s1"]["w01_test_stats"] = {str(n): {"n": len(v), "mean": round(sum(v) / len(v), 6), "min": round(min(v), 4),
                                          "max": round(max(v), 4)} for n, v in sorted(st.items())}
    # ---- s2: retest files for L2501 wafers 01 and 02 (failing dies only); contact bounce recovers some
    t["s2"] = {"wafers": {}}
    for wn in ("01", "02"):
        first = w1[wn][0]
        fails = [d for d in first if d["sb"] != 1]
        rt = []
        for d in fails:
            p_recover = 0.7 if d["sb"] in (2, 3) else 0.25
            if rng.random() < p_recover:
                nd = dict(d, sb=1, hb=1, res=[(num, round(rng.gauss(m, s), 6), False) for (num, n_, u, lo, hi, m, s, *_ ) in TESTS])
                nd["res"] = [(num, min(max(v, TESTS[i][3] + 1e-3), TESTS[i][4] - 1e-3), f) for i, (num, v, f) in enumerate(nd["res"])]
            else:
                nd = dict(d)
            rt.append(nd)
        write_wafer(S / f"stdf/T1/MXA210_{lot1}_W{wn}_RT1.stdf", lot1, f"{lot1}-{wn}", rt, True, "J750-02", "J750-02",
                    "A", epoch(2025, 3, 3, 6 + int(wn)), retest=True, full_every=True)
        last = merge(first, rt, "last")
        comp = merge(first, rt, "company")
        g0, n0 = yields(first)
        gl, _ = yields(last)
        gc, _ = yields(comp)
        rec_xy = sorted([(d["x"], d["y"]) for d in rt if d["sb"] == 1])
        stay = sorted([(d["x"], d["y"]) for d in last if d["sb"] != 1])
        sbmap = {(d["x"], d["y"]): d["sb"] for d in first}
        t["s2"]["wafers"][wn] = {"tested": n0, "first_pass_good": g0, "merged_good_last": gl, "merged_good_company": gc,
                                 "retested": len(rt), "recovered_sample": [list(x) for x in rec_xy[:5]],
                                 "still_failing_sample": [[x, y, sbmap[(x, y)]] for x, y in stay[:5]],
                                 "recovered_from_param_sample": [list(xy) for xy in rec_xy if sbmap[xy] not in (2, 3)][:3]}
    t["s2"]["grid"] = {"x_min": min(x for x, y in DIES), "x_max": max(x for x, y in DIES),
                       "y_min": min(y for x, y in DIES), "y_max": max(y for x, y in DIES)}
    # ---- s3: tester T2 (x86, multi-site x4, PTR fields omitted after the first occurrence), lot L2502, 2 wafers
    lot2 = "L2502"
    t["s3"] = {"lot": lot2, "wafers": {}}
    for wn in ("01", "02"):
        ds = simulate(rng, [("reticle", {"pos": (1, 2)})] if wn == "02" else [])
        info = write_wafer(S / f"stdf/T2/MXA210_{lot2}_W{wn}.stdf", lot2, f"{lot2}-{wn}", ds, False, "UFLEX-11",
                           "UFLEX-11", "A", epoch(2025, 3, 10, 2 + int(wn)), sites=4)
        vref = [v for d in ds for num, v, f in d["res"] if num == 1002]
        t["s3"]["wafers"][wn] = {"tested": info["n"], "good": info["good"],
                                 "sbins": {str(k): v for k, v in sorted(info["sb"].items())},
                                 "vref_mean": round(sum(vref) / len(vref), 5), "vref_n": len(vref),
                                 "vref_fail_count": sum(1 for d in ds for num, v, f in d["res"] if num == 1002 and f)}
        # a die at a known location and its bin (site interleave must not swap dies)
        d = ds[123]
        t["s3"]["wafers"][wn]["probe_die"] = {"x": d["x"], "y": d["y"], "sb": d["sb"], "hb": d["hb"]}
        # a die tested on site 2 of a 4-site touchdown, all 12 tests run: its own VREF and IDDQ results
        k = next(i for i in range(1, len(ds), 4) if len(ds[i]["res"]) == len(TESTS) and i > 200)
        sd = ds[k]
        res = {num: v for num, v, f in sd["res"]}
        t["s3"]["wafers"][wn]["site2_die"] = {"x": sd["x"], "y": sd["y"], "vref": res[1002], "iddq": res[1001],
                                              "site1_vref": dict((num, v) for num, v, f in ds[k - 1]["res"]).get(1002)}
    # ---- s5: pattern review lot L2503, 6 wafers: edge, centre, scratch, reticle, clean x2
    lot3 = "L2503"
    pl = {"01": [("edge", {"p": 0.7})], "02": [("centre", {"at": (2, -1)})],
          "03": [("scratch", {"from": (4, 6), "dir": (1, 1), "len": 17})], "04": [("reticle", {"pos": (1, 2)})],
          "05": [], "06": []}
    t["s5"] = {"lot": lot3, "patterns": {}}
    for wn, pats in pl.items():
        ds = simulate(rng, pats)
        info = write_wafer(S / f"stdf/T1/MXA210_{lot3}_W{wn}.stdf", lot3, f"{lot3}-{wn}", ds, True, "J750-02",
                           "J750-02", "A", epoch(2025, 3, 17, 1 + int(wn)), full_every=True)
        t["s5"]["patterns"][wn] = [p for p, _ in pats] or ["none"]
        t["s5"].setdefault("good", {})[wn] = info["good"]
    t["s5"]["flagged"] = {f"{lot3}-{wn}": p[0] for wn, p in t["s5"]["patterns"].items() if p != ["none"]}
    t["s5"]["clean"] = [f"{lot3}-05", f"{lot3}-06"]
    # ---- s6 / s4 / s10: lot history (34 lots); per-lot means and excursions from the generator's own numbers
    hist = history_plan()
    t["s4"] = {"lots": [h["lot"] for h in hist[:30]], "lot_count_revA": 30, "wafers_per_lot": 25,
               "lot_yield": {h["lot"]: h["yield"] for h in hist[:30]}, "vref_lot_mean": {h["lot"]: h["vref"] for h in hist[:30]}}
    t["s6"] = excursions(hist[:30])
    t["s10"] = {"revB_lots": [h["lot"] for h in hist[30:]], "vref_lot_mean_revB": {h["lot"]: h["vref"] for h in hist[30:]},
                "map": {str(k): {"num": v[0], "name": v[1]} for k, v in REVB_MAP.items()}}
    t["s7"] = {"policies": ["testhouse", "company"], "default": "testhouse",
               "wafers": {wn: {"testhouse": x["merged_good_last"], "company": x["merged_good_company"]}
                          for wn, x in t["s2"]["wafers"].items()}}
    t["s8"] = {"atdf_removed": True}
    t["s9"] = {"lot": "L2533", "wafers": 25, "tests_per_die": 1200, "die_per_wafer": len(DIES),
               "good_per_wafer": BULK_GOOD, "lot_good": sum(BULK_GOOD), "lot_tested": 25 * len(DIES), "max_seconds": 120}
    TRUTH.update(t)
    w("wafersort.json", json.dumps(TRUTH, indent=1, sort_keys=True) + "\n", base=T)
    # programme description and notes
    w("programs/MXA210_WS1_revA_tests.csv", "test_num,name,units,lo_limit,hi_limit,soft_bin,hard_bin\n" + "".join(
        f"{n},{nm},{u},{lo},{hi},{sbn},{hbn}\n" for (n, nm, u, lo, hi, m, s, sbn, hbn) in TESTS))
    w("programs/MXA210_WS1_revB_test_map.csv", "rev_a_num,rev_a_name,rev_b_num,rev_b_name\n" + "".join(
        f"{a},{next(x[1] for x in TESTS if x[0] == a)},{b},{nm}\n" for a, (b, nm) in REVB_MAP.items()))
    w("notes/bins_and_retest.txt", BINS_NOTE)
    w("notes/excursion_rules.txt", RULES_NOTE)
    w("notes/patterns.txt", PATTERN_NOTE)
    w("config/policies_testhouse_vs_company.txt", POLICY_NOTE)
    # check-only: truncated file, garbage
    raw = (S / f"stdf/T1/MXA210_{lot1}_W01.stdf").read_bytes()
    (C / "truncated.stdf").parent.mkdir(parents=True, exist_ok=True)
    (C / "truncated.stdf").write_bytes(raw[:40000])
    (C / "not_stdf.bin").write_bytes(b"PK\x03\x04" + bytes(range(256)) * 4)
    for p in sorted(S.glob("stdf/*/*.stdf")):
        recs, parts, short = decode(p)
        assert parts == len(DIES) or "_RT" in p.name, (p, parts)
        assert (short > 0) == ("/T2/" in str(p)), p
    if history:
        build_history(hist)
    if bulk:
        build_bulk()


BINS_NOTE = """Bins on MXA210 WS1 (MLT, from the test programme)
Soft bin 1 PASS -> hard bin 1. Soft 2 continuity -> hard 3 (open/short). Soft 3 IDDQ -> hard 4 (leakage).
Soft 4..13 one per parametric test (VREF, VOS, GAIN, INL, DNL, OSC, LDO, IQ, PSRR, THD) -> hard 2.
The programme stops a die at its first failing test.

Retest: the test house retests every failing die once at the end of the wafer (file ..._RT1.stdf). Their rule is
"the last result counts". We have never agreed that in writing.
"""
RULES_NOTE = """Excursion rules (MLT, after the edge-yield mess)
Baseline: the first 20 lots of a product on a programme revision (lot mean of each test; lot % of each soft bin).
Flag a lot when, against the baseline mean and (sample) standard deviation of the 20 lot values:
  R1  the lot value is beyond 3 sigma;
  R2  two of three consecutive lots beyond 2 sigma on the same side (flag the second);
  R4  six lots in a row each higher than the one before, or each lower (flag the sixth).
Watch: VREF_1V2 mean, IDDQ mean, and soft bin 3 (IDDQ) and 4 (VREF) percentages per lot.
"""
PATTERN_NOTE = """Spatial patterns we care about (MLT)
- edge ring: yield in the outer two die rows far below the inner wafer
- centre cluster: a blob of fails near the centre (VREF, probably the implant)
- scratch: fails along a straight line, usually continuity
- reticle repeat: the same position in every 4 x 3 reticle shot failing (mask defect)
Map orientation: X to the right, Y up, as on the prober (notch down).
"""
POLICY_NOTE = """Retest and binning: the test house and we disagree (MLT)
testhouse (their default): the last result of a die counts, whatever it failed first.
company (ours): a retest only counts when the first fail was continuity (soft bin 2) or IDDQ (soft bin 3), i.e. contact
or leakage that a second touchdown can explain; any other first fail stands.
"""


# ---------------------------------------------------------------- history (s4, s6, s10)
def history_plan():
    """34 lots: L2401..L2430 on rev A (VREF drift from lot 21 to 26, IDDQ edge ring growing lots 22-27, an SB4
    excursion lot 28), L2431..L2434 on rev B (renumbered tests). Lot-level numbers come from a seeded simulation of
    the lot means and are what the files are generated around."""
    rng = random.Random(4401)
    out = []
    for i in range(34):
        lot = f"L24{i + 1:02d}"
        shift = 0.0
        if 20 <= i <= 25:
            shift = 0.12 * (i - 19)        # 0.12 .. 0.72 sigma of the die distribution
        edge_p = 0.0 if i < 21 or i > 26 else 0.05 * (i - 20)
        vref_sd_lot = 0.15
        lot_shift = shift + rng.gauss(0, vref_sd_lot)
        out.append({"lot": lot, "rev": "A" if i < 30 else "B", "vref_shift": round(lot_shift, 4), "edge_p": edge_p,
                    "sb4_extra": 0.06 if i == 27 else 0.0, "seed": 9000 + i})
    # compute each lot's numbers by simulating its 25 wafers (same code that writes the files)
    for h in out:
        r = random.Random(h["seed"])
        vals, good, n, sb = [], 0, 0, {}
        for wn in range(25):
            ds = lot_wafer(r, h)
            for d in ds:
                n += 1
                good += d["sb"] == 1
                sb[d["sb"]] = sb.get(d["sb"], 0) + 1
                vals += [v for num, v, f in d["res"] if num == 1002]
        h["vref"] = round(sum(vals) / len(vals), 6)
        h["yield"] = round(good / n, 4)
        h["sb3_pct"] = round(100 * sb.get(3, 0) / n, 3)
        h["sb4_pct"] = round(100 * sb.get(4, 0) / n, 3)
        h["n"] = n
    return out


def lot_wafer(r, h):
    pats = [("edge", {"p": h["edge_p"], "ring": 2.2})] if h["edge_p"] > 0 else []
    ds = simulate(r, pats, shift={1002: h["vref_shift"]}, base_fail=0.02)
    if h["sb4_extra"]:
        for d in ds:
            if d["sb"] == 1 and r.random() < h["sb4_extra"]:
                d["sb"], d["hb"] = 4, 2
                d["res"] = d["res"][:2] + [(1002, 1.2135, True)]
    return ds


def excursions(hist):
    base = hist[:20]
    flags = []
    for metric in ("vref", "sb3_pct", "sb4_pct"):
        vals = [h[metric] for h in base]
        mu = sum(vals) / len(vals)
        sd = (sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5 or 1e-9
        seq = [h[metric] for h in hist]
        for i, v in enumerate(seq):
            z = (v - mu) / sd
            if abs(z) > 3:
                flags.append((hist[i]["lot"], metric, "R1"))
            if i >= 2:
                zs = [(seq[j] - mu) / sd for j in range(i - 2, i + 1)]
                for side in (1, -1):
                    if sum(1 for q in zs if q * side > 2) >= 2 and zs[-1] * side > 2:
                        flags.append((hist[i]["lot"], metric, "R2"))
            if i >= 5:
                win = seq[i - 5:i + 1]
                if all(b > a for a, b in zip(win, win[1:])) or all(b < a for a, b in zip(win, win[1:])):
                    flags.append((hist[i]["lot"], metric, "R4"))
    flags = sorted(set(flags))
    lots = sorted({f[0] for f in flags})
    return {"flags": [list(f) for f in flags], "flagged_lots": lots,
            "vref_flagged_lots": sorted({f[0] for f in flags if f[1] == "vref"}),
            "sb3_flagged_lots": sorted({f[0] for f in flags if f[1] == "sb3_pct"}),
            "sb4_flagged_lots": sorted({f[0] for f in flags if f[1] == "sb4_pct"}),
            "clean_lots": [h["lot"] for h in hist[:20] if h["lot"] not in lots][:8],
            "baseline_lots": [h["lot"] for h in base]}


def build_history(hist):
    for h in hist:
        r = random.Random(h["seed"])
        for wn in range(25):
            ds = lot_wafer(r, h)
            tm = REVB_MAP if h["rev"] == "B" else None
            write_wafer(S / f"history/{h['lot']}/MXA210_{h['lot']}_W{wn + 1:02d}.stdf", h["lot"],
                        f"{h['lot']}-{wn + 1:02d}", ds, False, "UFLEX-11", "UFLEX-11", h["rev"],
                        epoch(2024, 1, 1) + 86400 * (7 * int(h["lot"][-2:]) + 0) + wn * 1500, sites=4,
                        job="MXA210_WS1" if h["rev"] == "A" else "MXA210_WS1_B", test_map=tm)


# ---------------------------------------------------------------- bulk (s9): 1,200 tests per die
BULK_GOOD = []


def bulk_tests():
    r = random.Random(1200)
    tests = []
    for i in range(1200):
        mean = r.uniform(-1, 1)
        sd = r.uniform(0.01, 0.2)
        tests.append((3000 + i, f"T{3000 + i}_{r.choice(['DC', 'AC', 'TRIM', 'ADC', 'DAC'])}", "V",
                      mean - 6 * sd, mean + 6 * sd, mean, sd, 4 + i % 10, 2))
    return tests


def bulk_plan():
    r = random.Random(533)
    return [sum(1 for _ in DIES) - r.randint(8, 30) for _ in range(25)]


BULK_GOOD.extend(bulk_plan())


def build_bulk():
    tests = bulk_tests()
    goods = bulk_plan()
    r = random.Random(5330)
    for wn in range(25):
        fail_idx = set(r.sample(range(len(DIES)), len(DIES) - goods[wn]))
        ds = []
        for k, (x, y) in enumerate(DIES):
            failing_test = r.randrange(1200) if k in fail_idx else None
            res = []
            for i, (num, nm, u, lo, hi, m, s, sbn, hbn) in enumerate(tests):
                if failing_test == i:
                    res.append((num, hi + s, True))
                    break
                res.append((num, round(m + r.gauss(0, s) * 0.5, 5), False))
            sbv = 1 if failing_test is None else tests[failing_test][7]
            ds.append(dict(x=x, y=y, sb=sbv, hb=1 if sbv == 1 else 2, res=res))
        write_wafer(S / f"bulk/L2533/MXA310_L2533_W{wn + 1:02d}.stdf", "L2533", f"L2533-{wn + 1:02d}", ds, False,
                    "UFLEX-11", "UFLEX-11", "A", epoch(2025, 5, 5) + wn * 3600, sites=4, job="MXA310_WS1",
                    ntests=tests)


if __name__ == "__main__":
    main(history="--history" in sys.argv, bulk="--bulk" in sys.argv)
