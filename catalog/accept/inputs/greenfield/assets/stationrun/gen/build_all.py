#!/usr/bin/env python3
"""Build every stationrun fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic: python3 -I gen/build_all.py
The bench simulator (gen/simbench.py, copied to samples/bench/) plays the line's instruments on ptys. Boards are
described in profile CSVs; truth is computed here by walking the same plan and limits the station gets, under each
session's rules (no retest, auto-retest, recorded retests, fixed delays vs settle detection). The contract
manufacturer, its customers, products SB-200 / SB-200H, instruments and serials are fictional.
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, math, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))
    return p


# ---------------------------------------------------------------- plan and limits
PLAN = """# SB-200 rev C end-of-line test - station plan v3 (D. Sauer)
# step NAME  action; action; ...      actions run in order
#   psu <SCPI>          send to the bench supply (a query's reply is the step's reading)
#   fix <SCPI>          send to the fixture controller (TP n routes test point n to the DMM)
#   dmm volt | dmm res  take one DC volts / resistance reading (the driver knows the meter's dialect)
#   delay <ms>          wait
#   limit <NAME>        compare the step's reading to limit NAME of the limits file
# A unit stops at its first failing step; OFF always runs.
product SB-200
revision C
step POWER  psu VOLT 24.0; psu CURR 0.5; psu OUTP ON; delay 200
step V5     fix TP 1; delay 50; dmm volt; limit V5
step V3V3   fix TP 2; delay 50; dmm volt; limit V3V3
step VREF   fix TP 3; delay 50; dmm volt; limit VREF
step IQ     psu MEAS:CURR?; limit IQ
step RPU    fix TP 5; delay 20; dmm res; limit RPU
step OFF    psu OUTP OFF
"""
PLAN_H = PLAN.replace("SB-200 rev C", "SB-200H rev A").replace("product SB-200\nrevision C", "product SB-200H\nrevision A")
STEPS = [("V5", 1, "volt"), ("V3V3", 2, "volt"), ("VREF", 3, "volt"), ("IQ", 0, "curr"), ("RPU", 5, "res")]
LIM_A = {"V5": (4.90, 5.10, "V"), "V3V3": (3.25, 3.35, "V"), "VREF": (2.490, 2.510, "V"), "IQ": (0.040, 0.085, "A"),
         "RPU": (9000, 11000, "ohm")}
LIM_B = dict(LIM_A, V3V3=(3.27, 3.33, "V"), VREF=(2.495, 2.505, "V"))     # customer B (Norrvik), tighter
LIM_H = dict(LIM_A, IQ=(0.060, 0.140, "A"))
GOLDEN = {"V5": (5.000, 5.020, "V"), "V3V3": (3.295, 3.305, "V"), "VREF": (2.4985, 2.5015, "V"), "IQ": (0.058, 0.066, "A"),
          "RPU": (9950, 10050, "ohm")}


def limits_csv(product, rev, customer, lim):
    return "product,revision,customer,step,lo,hi,units\n" + "".join(
        f"{product},{rev},{customer},{k},{lo},{hi},{u}\n" for k, (lo, hi, u) in lim.items())


# ---------------------------------------------------------------- boards
def board(serial, product="SB-200", **over):
    base = {"V5": ("const", [5.012]), "V3V3": ("const", [3.301]), "VREF": ("const", [2.5003]),
            "IQ": ("const", [0.0621]), "RPU": ("const", [10020.0])}
    base.update(over)
    return serial, product, base


def nominal(i, salt=0):
    """small deterministic spread for good boards"""
    h = int(hashlib.sha256(f"{i}-{salt}".encode()).hexdigest()[:8], 16)
    f = lambda k, a: ((h >> k) % 1000 - 500) / 500 * a
    return {"V5": ("const", [round(5.006 + f(0, 0.03), 4)]), "V3V3": ("const", [round(3.300 + f(3, 0.02), 4)]),
            "VREF": ("const", [round(2.5001 + f(6, 0.003), 5)]), "IQ": ("const", [round(0.062 + f(9, 0.006), 4)]),
            "RPU": ("const", [round(10010 + f(12, 300), 1)])}


def lot(prefix, n, start, special, salt):
    out = []
    for i in range(n):
        sn = f"{prefix}{start + i:06d}"
        b = nominal(start + i, salt)
        b.update(special.get(i, {}))
        out.append((sn, "SB-200", b))
    return out


def profile_csv(boards):
    s = "serial,product,tp,func,mode,values\n"
    tpmap = {k: (tp, fn) for k, tp, fn in STEPS}
    for sn, prod, b in boards:
        for k, (mode, vals) in b.items():
            tp, fn = tpmap[k]
            s += f"{sn},{prod},{tp},{fn},{mode},{';'.join(repr(v) if isinstance(v, float) else str(v) for v in vals)}\n"
    return s


# ---------------------------------------------------------------- truth model
def read(spec, k, t):
    mode, vals = spec
    if mode == "const":
        return vals[0]
    if mode == "seq":
        return vals[min(k, len(vals) - 1)]
    if mode == "settle":
        return vals[0] * (1 - math.exp(-t / vals[1]))
    if mode == "drift":
        return None
    raise ValueError(mode)


def run_unit(b, lim, counts, sn, auto_retest=False, settle=False, repeatable=("V5", "V3V3", "VREF", "RPU")):
    """returns (result, failing step, readings). Fixed-delay timing: reading times after OUTP ON."""
    t_fixed = {"V5": 0.27, "V3V3": 0.33, "VREF": 0.39, "IQ": 0.40, "RPU": 0.42}
    readings, fail = {}, None
    for name, tp, fn in STEPS:
        spec = b[name]
        tries = 3 if (auto_retest and name in repeatable) else 1
        ok = False
        for a in range(tries):
            k = counts.get((sn, name), 0)
            counts[(sn, name)] = k + 1
            if spec[0] == "settle" and settle:
                v = spec[1][0]                     # settled to the final value (within the settle tolerance)
            elif spec[0] == "drift":
                v = None if settle else spec[1][0] * (1 - math.exp(-t_fixed[name] / 0.2))
            else:
                v = read(spec, k, t_fixed[name])
            lo, hi, _ = lim[name]
            readings[name] = v
            if v is not None and lo <= v <= hi:
                ok = True
                break
        if not ok:
            fail = name
            break
    return ("PASS" if fail is None else "FAIL"), fail, readings


def run_queue(boards, queue, lim, **kw):
    bmap = {sn: b for sn, _, b in boards}
    counts, out, attempts = {}, [], {}
    for sn in queue:
        attempts[sn] = attempts.get(sn, 0) + 1
        res, fail, rd = run_unit(bmap[sn], lim, counts, sn, **kw)
        out.append({"serial": sn, "attempt": attempts[sn], "result": res, "fail_step": fail, "readings": rd})
    return out


# ---------------------------------------------------------------- build
def main():
    t = {}
    shutil.copyfile(ROOT / "gen" / "simbench.py", (S / "bench").mkdir(parents=True, exist_ok=True) or S / "bench" / "simbench.py")
    w("bench/README.txt", BENCH_README)
    w("plans/SB-200_revC.plan", PLAN)
    w("limits/SB-200_revC_ALL.csv", limits_csv("SB-200", "C", "ALL", LIM_A))
    w("config/station_A.ini", STATION.format(name="EOL-A", fam="A"))
    # ---- s1: lot 1, 12 boards, 3 failures
    L1 = lot("SB2-25-", 12, 4101, {3: {"V3V3": ("const", [3.382])}, 7: {"RPU": ("const", [9.9e37])},
                                    10: {"VREF": ("const", [2.4862])}}, 1)
    w("bench/boards_lot2511.csv", profile_csv(L1))
    q1 = [sn for sn, _, _ in L1]
    w("queues/lot2511.txt", "\n".join(q1) + "\n")
    r1 = run_queue(L1, q1, LIM_A)
    t["s1"] = {"results": {x["serial"]: x["result"] for x in r1}, "fail_steps": {x["serial"]: x["fail_step"] for x in r1 if x["fail_step"]},
               "pass": [x["serial"] for x in r1 if x["result"] == "PASS"], "fail": [x["serial"] for x in r1 if x["result"] == "FAIL"],
               "reading_probe": {"serial": q1[3], "step": "V3V3", "value": "3.382"}, "count": len(q1)}
    w("notes/RMA-2291_return.txt", RMA1)
    # ---- s2: lot 2 with contact bounce and a marginal VREF; auto-retest; history across stations; retest policy
    L2 = lot("SB2-25-", 10, 4201, {1: {"V5": ("seq", [9.9e37, 5.011])}, 4: {"RPU": ("seq", [9.9e37, 10044.0])},
                                    6: {"VREF": ("seq", [2.4885, 2.4893, 2.4902])}, 8: {"IQ": ("const", [0.0913])}}, 2)
    w("bench/boards_lot2512.csv", profile_csv(L2))
    q2 = [sn for sn, _, _ in L2]
    w("queues/lot2512.txt", "\n".join(q2) + "\n")
    w("config/station_B.ini", STATION.format(name="EOL-B", fam="A"))
    w("config/retest_policy.ini", POLICY)
    r2 = run_queue(L2, q2, LIM_A, auto_retest=True)
    bounce, marginal, iq = q2[1], q2[6], q2[8]
    # station hop: the marginal board fails on A when tested once without retest? (history check uses lot 1's V3V3 fail
    # board on A, then a reworked board on B under the same serial)
    rework = [board(q1[3])]
    w("bench/boards_lot2511_rework.csv", profile_csv(rework))
    w("queues/rework_one.txt", q1[3] + "\n")
    # retest limit: a failing board scanned four times
    q2b = [iq] * 4
    w("queues/lot2512_iq_rescans.txt", "\n".join(q2b) + "\n")
    t["s2"] = {"auto": {x["serial"]: x["result"] for x in r2}, "bounce": bounce, "bounce_rpu": q2[4], "marginal": marginal,
               "iq_fail": iq, "history_serial": q1[3], "history_stations": ["EOL-A", "EOL-B"], "history_results": ["FAIL", "PASS"],
               "max_attempts": 3}
    # ---- s3: operator screen keys
    w("notes/operator_screen.txt", SCREEN_NOTE)
    t["s3"] = {"serial": q1[0], "fail_serial": q1[3], "supervisor_pin": "4471"}
    # ---- s4: station C with the second DMM family; transcript from the real meter
    w("config/station_C.ini", STATION.format(name="EOL-C", fam="B"))
    w("transcripts/EOL-C_VX6500_2025-05-12.log", TRANSCRIPT)
    t["s4"] = {"results": t["s1"]["results"], "fail_steps": t["s1"]["fail_steps"]}
    # ---- s5: limits versions per customer
    w("limits/SB-200_revC_NORRVIK.csv", limits_csv("SB-200", "C", "NORRVIK", LIM_B))
    w("limits/SB-200_revC_KELBROOK.csv", limits_csv("SB-200", "C", "KELBROOK", LIM_A))
    L5 = lot("SB2-25-", 10, 4301, {2: {"V3V3": ("const", [3.334])}, 5: {"VREF": ("const", [2.4931])},
                                    8: {"VREF": ("const", [2.5071])}}, 5)
    w("bench/boards_lot2513.csv", profile_csv(L5))
    q5 = [sn for sn, _, _ in L5]
    w("queues/lot2513.txt", "\n".join(q5) + "\n")
    rA = run_queue(L5, q5, LIM_A)
    rB = run_queue(L5, q5, LIM_B)
    sha = lambda p: hashlib.sha256((S / p).read_bytes()).hexdigest()
    t["s5"] = {"kelbrook": {x["serial"]: x["result"] for x in rA}, "norrvik": {x["serial"]: x["result"] for x in rB},
               "differs": [x["serial"] for x, y in zip(rA, rB) if x["result"] != y["result"]],
               "kelbrook_pass": sum(x["result"] == "PASS" for x in rA), "norrvik_pass": sum(x["result"] == "PASS" for x in rB),
               "sha256": {"limits/SB-200_revC_NORRVIK.csv": sha("limits/SB-200_revC_NORRVIK.csv"),
                          "limits/SB-200_revC_KELBROOK.csv": sha("limits/SB-200_revC_KELBROOK.csv"),
                          "plans/SB-200_revC.plan": sha("plans/SB-200_revC.plan")}}
    # ---- s6: auto-retest removed; operator rescans recorded; the marginal board's return
    w("notes/NORRVIK_STR-0410_revE_retest.txt", RMA2)
    q6 = [q2[0], bounce, bounce, q2[2], q2[3], q2[4], q2[4], q2[5], marginal, marginal, marginal, q2[7], iq, q2[9]]
    w("queues/lot2512_rescans.txt", "\n".join(q6) + "\n")
    r6 = run_queue(L2, q6, LIM_A)
    t["s6"] = {"records": [{k: x[k] for k in ("serial", "attempt", "result", "fail_step")} for x in r6],
               "marginal": marginal, "marginal_attempts": [x["result"] for x in r6 if x["serial"] == marginal],
               "bounce_attempts": [x["result"] for x in r6 if x["serial"] == bounce], "record_count": len(r6)}
    # ---- s7: golden unit and fixture wear
    G = [board("GU-SB200-01")]
    Gd = [board("GU-SB200-01", VREF=("const", [2.5034]))]
    L7 = lot("SB2-25-", 6, 4401, {}, 7)
    w("bench/boards_golden_ok.csv", profile_csv(G + L7))
    w("bench/boards_golden_drifted.csv", profile_csv(Gd + L7))
    w("limits/SB-200_revC_GOLDEN.csv", limits_csv("SB-200", "C", "GOLDEN", GOLDEN))
    q7 = [sn for sn, _, _ in L7]
    w("queues/shift_start_golden.txt", "\n".join(["GU-SB200-01"] + q7) + "\n")
    w("queues/shift_start_no_golden.txt", "\n".join(q7) + "\n")
    w("config/station_A_fixture_F07.ini", STATION.format(name="EOL-A", fam="A") + FIXTURE)
    t["s7"] = {"golden": "GU-SB200-01", "units": q7, "tested_before_lock": q7[:4], "refused_by_wear": q7[4:],
               "service_limit": 20000, "cycles_start": 19995}
    # ---- s8: heavy variant, settle detection
    L8 = []
    for i in range(8):
        sn = f"SBH-25-{5101 + i:06d}"
        nb = nominal(5101 + i, 8)
        b = {k: ("settle", [v[1][0], 0.35]) if k in ("V5", "V3V3", "VREF") else v for k, v in nb.items()}
        b["IQ"] = ("const", [round(0.0981 + (i % 3) * 0.004, 4)])
        if i == 3:
            b["V5"] = ("settle", [5.162, 0.35])
        if i == 6:
            b["VREF"] = ("drift", [2.5004, 0.025])
        L8.append((sn, "SB-200H", b))
    w("plans/SB-200H_revA.plan", PLAN_H)
    w("limits/SB-200H_revA_ALL.csv", limits_csv("SB-200H", "A", "ALL", LIM_H))
    w("bench/boards_lot2520H.csv", profile_csv(L8))
    q8 = [sn for sn, _, _ in L8]
    w("queues/lot2520H.txt", "\n".join(q8) + "\n")
    w("notes/settle_spec.txt", SETTLE)
    w("logs/EOL-B_2025-06-03_line.log", LINE_LOG.format(*q8[:3]))
    r8f = run_queue(L8, q8, LIM_H)
    r8 = run_queue(L8, q8, LIM_H, settle=True)
    t["s8"] = {"fixed_delay": {x["serial"]: x["result"] for x in r8f}, "settled": {x["serial"]: x["result"] for x in r8},
               "pass": [x["serial"] for x in r8 if x["result"] == "PASS"], "fail_value": q8[3], "not_settled": q8[6]}
    # ---- s9: yield and Pareto over a day's lots (s6 rules: every attempt recorded)
    runs = [("EOL-A", "lot2511", r1), ("EOL-B", "lot2512_rescans", r6), ("EOL-A", "lot2513", rA)]
    rep = {}
    for st, name, rr in runs:
        d = rep.setdefault(st, {"units": set(), "first_pass": set(), "final_pass": set(), "fails": {}})
        for x in rr:
            d["units"].add(x["serial"])
            if x["attempt"] == 1 and x["result"] == "PASS":
                d["first_pass"].add(x["serial"])
            if x["result"] == "PASS":
                d["final_pass"].add(x["serial"])
            if x["fail_step"]:
                d["fails"][x["fail_step"]] = d["fails"].get(x["fail_step"], 0) + 1
    t["s9"] = {st: {"units": len(d["units"]), "first_pass": len(d["first_pass"]), "final_pass": len(d["final_pass"]),
                    "fpy_pct": round(100 * len(d["first_pass"]) / len(d["units"]), 1),
                    "final_pct": round(100 * len(d["final_pass"]) / len(d["units"]), 1),
                    "pareto": sorted(d["fails"].items(), key=lambda kv: (-kv[1], kv[0]))} for st, d in rep.items()}
    # ---- s10: unchanged single-station behaviour
    t["s10"] = {"results_lot2511": t["s1"]["results"], "results_lot2520H": t["s8"]["settled"]}
    # check-only: a plan with an unknown action and a truncated limits file
    w("bad_plan.plan", PLAN.replace("step RPU    fix TP 5; delay 20; dmm res; limit RPU",
                                    "step RPU    fix TP 5; frobnicate 3; dmm res; limit NOPE\nstep\nstep X delay -5"), base=C)
    w("bad_limits.csv", "product,revision,customer,step,lo,hi,units\nSB-200,C,ALL,V5,4.9\nSB-200,C,ALL,V3V3,abc,3.35,V\n", base=C)
    w("stationrun.json", json.dumps(t, indent=1, sort_keys=True) + "\n", base=T)


STATION = """# station config ({name})
[station]
name = {name}
line = SMT-2
[instruments]
psu = bench-links/psu
dmm = bench-links/dmm
dmm_family = {fam}
fixture = bench-links/fixture
"""
FIXTURE = """[fixture]
id = F07
pogo_cycles = 19995
service_limit = 20000
"""
POLICY = """# retest policy, SB-200 (agreed with production, Dominik)
[retest]
max_attempts = 3            # a serial may be tested at most 3 times in total, on any station
repeatable_steps = V5, V3V3, VREF, RPU
# IQ is never repeated: a high quiescent current is a real fault, not contact
"""
BENCH_README = """The offline bench (simbench.py) - test engineering, SMT-2
Run the station under the bench:
  python3 bench/simbench.py --profile bench/boards_lot2511.csv --queue queues/lot2511.txt [--dmm A|B] -- <station command>
It makes bench-links/psu, bench-links/dmm and bench-links/fixture (pseudo-terminals) for as long as the command runs.
Station configs point at those links. Boards come off the queue file in order on each FIX:CLAMP. Read the docstring at
the top of simbench.py for the instrument commands.
"""
RMA1 = """RMA-2291 - Kelbrook Controls - SB-200 rev C, serial SB2-25-003877, returned 2025-04-22
Customer finding: VREF 2.481 V at incoming inspection (spec 2.490-2.510).
Our record: PASS on EOL-A, 2025-03-18 14:02.
Finding: someone had widened VREF on EOL-A's limits file (2.470-2.530) during a material shortage in March and set it
back at the end of the week. The record does not say which limits it was tested against. We cannot prove which units
were affected.
Action (D. Sauer): new station software. Every result must say exactly which plan and which limits it ran under.
"""
RMA2 = """NORRVIK AB - Supplier Test Requirements, document STR-0410 revision E (excerpt), effective 2025-06-16
Distributed to contract manufacturers building Norrvik product. Changes from rev D are marked |.

6.3 Retest
| 6.3.1 Automatic repetition of a failed measurement within one test insertion is not permitted. A unit that fails
|       any step fails the insertion.
| 6.3.2 Every insertion shall be recorded as its own attempt with all measured values, the attempt number and the
|       limits revision, and shall be counted in first-pass yield.
| 6.3.3 A unit may be re-inserted only after an operator disposition (re-seat, clean contacts, rework). Maximum three
|       insertions per serial unless a deviation is approved in writing.
6.4 Records shall be retained for 10 years and supplied on request within five working days.

Note from the quality manager (SMT-2), 2025-06-11:
We run one retest policy on SMT-2 for every customer, so rev E applies to all lines from the 16th, not only Norrvik
lots. Dominik: the station's step-level auto-retest has to go; re-scans by the operator are the retest. Use the lot
2512 re-scan list from this week's audit run to show it working.
"""
SCREEN_NOTE = """Operator screen - what the line wants (from the SMT-2 shift leads)
- Big PASS / FAIL, readable from two metres.
- Scan the serial (the scanner types it and presses Enter); then the steps tick through with their readings.
- Operator notes: N, type, Enter.
- Abort only with the supervisor key: Ctrl-A then the supervisor PIN (4471 on the line, change it in config).
- Q quits between units.
The kiosk script pipes the scanner into the program, so the screen has to work with keys arriving on stdin.
"""
TRANSCRIPT = """# EOL-C bench session with the new meter (VOLTRIX VX-6500), D. Sauer 2025-05-12
dmm > *IDN?
dmm < VOLTRIX,VX-6500,VX190044,3.10
dmm > MEAS:VOLT:DC?
# (no reply - waited 2 s)
dmm > SYST:ERR?
dmm < -113,"Undefined header"
dmm > CONF:VOLT:DC
dmm > READ?
dmm < +5.00872E+00
dmm > READ?
dmm < +5.00869E+00
dmm > CONF:RES
dmm > READ?
dmm < +1.00213E+04
dmm > READ?
# board unclamped:
dmm < +9.90000E+37
dmm > SYST:ERR?
dmm < +0,"No error"
"""
SETTLE = """Settling - SB-200H (heavier board: 4,700 uF bulk capacitance on the 24 V input)
Line log from EOL-B on 3 June: every SB-200H failed V5, V3V3 and VREF low. Scope on TP1: V5 rises with a time constant
of about 0.35 s after OUTP ON; the plan reads after 200 + 50 ms.
Rule for voltage steps: read every 100 ms until two consecutive readings agree within 0.05 % of the reading or 1 mV,
whichever is larger; the step's reading is the last one. Give up after 5 s and fail the step as NOT SETTLED.
Other steps unchanged. SB-200 timing must not get slower than it is now by more than a reading or two.
"""
LINE_LOG = """2025-06-03 07:41:12 EOL-B SB-200H rev A lot 2520H start
2025-06-03 07:41:15 {0} FAIL V5 reading 2.5517 V (4.90..5.10)
2025-06-03 07:41:19 {1} FAIL V5 reading 2.5490 V (4.90..5.10)
2025-06-03 07:41:23 {2} FAIL V5 reading 2.5562 V (4.90..5.10)
2025-06-03 07:41:24 supervisor abort: lot held
"""


if __name__ == "__main__":
    main()
