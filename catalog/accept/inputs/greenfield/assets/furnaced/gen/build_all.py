#!/usr/bin/env python3
"""Build every furnaced fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic: python3 -I gen/build_all.py

Recorder captures are synthetic but recorder-shaped: a header block, a sample interval, channel columns, gaps (missing
rows), open-thermocouple markers. Temperatures are drawn from simple lag curves towards the recipe's setpoints; there
is no plant model or controller in the product, and truth (band entry, soak start and end, excursions, uniformity) is
read off the generated rows by the same rules Kerstin's notes state. Classes and tolerances are generic, set by the
persona (the aerospace pyrometry standard is a paid document and is not used). The fastener company, its customers,
furnaces, instruments, loads and part numbers are fictional.
"""
import sys
sys.dont_write_bytecode = True
import json, math, random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
DT = 10  # s


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def ts(t):
    return t.strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- recipes (Kerstin's draft language)
LANG = """Recipe language - draft (K. Albrecht). One statement per line, # starts a comment.
  recipe <NAME>
  version <n>
  approved <initials> <yyyy-mm-dd>
  furnace_class <A|B|C>             survey class the furnace must hold (see register/furnace_classes.txt)
  requires <role> [x<n>]            instruments by role: control_tc, load_tc, recorder
  ramp to <T> C at <rate> C/h | max
  holdback <dT> C                   a ramp waits while the furnace TC is more than dT ahead of the coldest load TC
  soak <T> C for <min> min band -<lo> +<hi> on load_tc
                                    guaranteed soak: the time counts while the load TCs are inside the band
  end <quench oil|quench water|cool air|cool furnace>
A recipe has exactly one soak per temperature step, versions only go up, and nothing runs without an approval line.
"""
R_Q4140_V2 = """recipe Q-4140-HARDEN
version 2
approved KH 2024-11-02
furnace_class A
requires control_tc, load_tc x3, recorder
ramp to 860 C at max
holdback 15 C
soak 860 C for 50 min band -6 +6 on load_tc
end quench oil
"""
R_Q4140_V3 = """recipe Q-4140-HARDEN
version 3
approved KH 2025-04-14
furnace_class A
requires control_tc, load_tc x3, recorder
ramp to 845 C at max
holdback 15 C
soak 845 C for 60 min band -6 +6 on load_tc
end quench oil
"""
R_Q1045 = """recipe Q-1045-HARDEN
version 1
approved KH 2025-02-20
furnace_class B
requires control_tc, load_tc x3, recorder
ramp to 830 C at max
soak 830 C for 45 min band -8 +8 on load_tc
end quench water
"""
R_T4140 = """recipe T-4140-TEMPER
version 1
approved KH 2025-01-09
furnace_class C
requires control_tc, load_tc x2, recorder
ramp to 540 C at 400 C/h
soak 540 C for 90 min band -10 +10 on load_tc
end cool air
"""
BAD = """recipe BROKEN-1
# no version, no approval
furnace_class Z
requires load_tc x0
ramp to 845 C at fast
soak 845 C for -10 min band +6 -6 on load_tc
soak 845 C for 30 min band -6 +6 on load_tc
end quench lava
"""


# ---------------------------------------------------------------- recorder traces
def trace(t0, setpoint, start_temp, ramp_rate_cph, taus, soak_min, extra_hold_min, excursion=None, n_load=3, seed=1,
          gaps=(), open_ch=None, cool_to=None):
    """furnace TC follows the setpoint ramp (max rate ~ 900 C/h); load TCs lag with time constants taus (min).
    Returns header fields and rows of (time, ctrl, furn, loads...)."""
    rng = random.Random(seed)
    rows = []
    furn = start_temp
    loads = [start_temp] * n_load
    rate = (ramp_rate_cph or 900) / 3600 * DT
    total = int((150 + soak_min + extra_hold_min) * 60 / DT)
    for k in range(total):
        t = t0 + timedelta(seconds=k * DT)
        furn = min(setpoint, furn + rate) if furn < setpoint else setpoint
        f_eff = furn
        if excursion and excursion[0] <= t < excursion[1]:
            f_eff = furn - excursion[2]
        for i in range(n_load):
            a = 1 - math.exp(-DT / (taus[i] * 60))
            loads[i] += (f_eff - loads[i]) * a
        noise = lambda: rng.gauss(0, 0.15)
        rows.append((t, round(furn + noise(), 1), round(f_eff + 1.0 + noise(), 1), [round(x + noise(), 1) for x in loads]))
    return [r for r in rows if not any(g0 <= r[0] < g1 for g0, g1 in gaps)]


def recorder_csv(furnace, recorder, rows, channels, open_ch=None):
    s = f"# {recorder} export\n# furnace {furnace}\n# interval_s {DT}\n# units C\n"
    s += "timestamp," + ",".join(channels) + "\n"
    for t, ctrl, furn, loads in rows:
        vals = [ctrl, furn] + loads
        cells = [f"{v:.1f}" for v in vals]
        if open_ch is not None:
            cells.insert(open_ch, "----")
        s += ts(t) + "," + ",".join(cells) + "\n"
    return s


def soak_eval(rows, T, lo, hi, minutes, rule="coldest", extend=False):
    """coldest rule: soak starts at the first sample where every load TC is >= T-lo (the coldest one has entered);
    in-band = every load TC within [T-lo, T+hi]. Without extension the soak ends at start + minutes; an excursion is
    any run of samples after the start with a load TC out of band before the end. With extension the end moves by
    the excursion time (first out-of-band sample to first in-band sample again)."""
    band = (T - lo, T + hi)
    start = None
    for t, c, f, L in rows:
        if rule == "coldest" and min(L) >= band[0]:
            start = t
            break
        if rule == "first" and max(L) >= band[0]:
            start = t
            break
    end = start + timedelta(minutes=minutes)
    exc, cur = [], None
    k = 0
    for t, c, f, L in rows:
        if t <= start:
            continue
        if t >= end and cur is None:
            break
        inb = band[0] <= min(L) and max(L) <= band[1]
        if not inb and cur is None:
            cur = t
        if inb and cur is not None:
            exc.append((cur, t))
            if extend:
                end += t - cur
            cur = None
    return start, end, exc


def main():
    t = {}
    w("notes/recipe_language.txt", LANG)
    w("recipes/Q-4140-HARDEN_v2.rcp", R_Q4140_V2)
    w("recipes/Q-4140-HARDEN_v3.rcp", R_Q4140_V3)
    w("recipes/Q-1045-HARDEN_v1.rcp", R_Q1045)
    w("recipes/T-4140-TEMPER_v1.rcp", R_T4140)
    w("bad_recipe.rcp", BAD, base=C)
    w("bad_recorder.csv", "# RX-210 export\n# interval_s ten\ntimestamp,CH1,CH2\n2025-05-06 06:00:00,25.0\nnot,a,row,at,all\n"
      "2025-05-06 06:00:20,26.0,abc\n2025-05-06 05:59:50,25.5,25.4\n\x00\x00\x00", base=C)
    t["s1"] = {"valid": ["Q-4140-HARDEN", "Q-1045-HARDEN", "T-4140-TEMPER"],
               "bad_problems": ["version", "approv", "band", "class"],
               "diff": {"from": 2, "to": 3, "changed": {"setpoint": ["860", "845"], "soak_min": ["50", "60"]}}}
    CH3 = ["CH1_CTRL", "CH2_FURN", "CH3_LOAD1", "CH4_LOAD2", "CH5_LOAD3"]
    # ---- s2: F2 light load, Q-4140 v3 (all load TCs close together), a 2-minute recorder gap during the ramp
    t0 = datetime(2025, 5, 6, 6, 0, 0)
    rows = trace(t0, 845, 40, None, [6.0, 6.1, 6.2], 60, 20, seed=2,
                 gaps=[(t0 + timedelta(minutes=20), t0 + timedelta(minutes=22))])
    w("recorder/F2/RX210_F2_2025-05-06_L25-0412.csv", recorder_csv("F2", "RX-210 paperless recorder SN 4471-22", rows, CH3))
    st, en, ex = soak_eval(rows, 845, 6, 6, 60)
    st_f, _, _ = soak_eval(rows, 845, 6, 6, 60, rule="first")
    t["s2"] = {"furnace": "F2", "load": "L25-0412", "recipe": "Q-4140-HARDEN", "version": 3, "soak_start": ts(st),
               "soak_end": ts(en), "first_tc_entry": ts(st_f), "excursions": len(ex), "gap": [ts(t0 + timedelta(minutes=20)), ts(t0 + timedelta(minutes=22))]}
    assert (st - st_f) <= timedelta(minutes=1), (st, st_f)
    # ---- s3: F3, instrument register; LT-F3-2 overdue on the run date
    t3 = datetime(2025, 5, 6, 13, 0, 0)
    rows3 = trace(t3, 830, 35, None, [7.0, 7.5, 8.0], 45, 15, seed=3)
    w("recorder/F3/RX210_F3_2025-05-06_L25-0415.csv", recorder_csv("F3", "RX-210 paperless recorder SN 4471-31", rows3, CH3))
    w("register/instruments.csv", INSTRUMENTS)
    t["s3"] = {"furnace": "F3", "load": "L25-0415", "overdue": "LT-F3-2", "overdue_due": "2025-04-30",
               "run_date": "2025-05-06", "ok_furnace_load": "L25-0412"}
    # ---- s4: F1 dense load: LOAD3 lags ~40 min
    t4 = datetime(2025, 5, 7, 5, 30, 0)
    rows4 = trace(t4, 830, 30, None, [8.0, 9.0, 19.0], 45, 60, seed=4)
    w("recorder/F1/RX210_F1_2025-05-07_L25-0431.csv", recorder_csv("F1", "RX-210 paperless recorder SN 4471-15", rows4, CH3))
    st4, en4, _ = soak_eval(rows4, 830, 8, 8, 45)
    st4f, en4f, _ = soak_eval(rows4, 830, 8, 8, 45, rule="first")
    w("notes/F1_L25-0431_hardness.txt", HARDNESS.format(first=st4f.strftime("%H:%M"), end=en4f.strftime("%H:%M")))
    t["s4"] = {"furnace": "F1", "load": "L25-0431", "recipe": "Q-1045-HARDEN", "soak_start": ts(st4), "soak_end": ts(en4),
               "wrong_start_first_tc": ts(st4f), "wrong_end_first_tc": ts(en4f),
               "lag_min": round((st4 - st4f).total_seconds() / 60, 1)}
    assert (st4 - st4f) >= timedelta(minutes=35)
    # ---- s5 / s8: F2 run with a door excursion during soak
    t5 = datetime(2025, 5, 12, 6, 0, 0)
    pre = trace(t5, 845, 40, None, [6.0, 6.1, 6.2], 60, 30, seed=5)
    st5, _, _ = soak_eval(pre, 845, 6, 6, 60)
    exc = (st5 + timedelta(minutes=25), st5 + timedelta(minutes=29), 30)
    rows5 = trace(t5, 845, 40, None, [6.0, 6.1, 6.2], 60, 30, excursion=exc, seed=5)
    w("recorder/F2/RX210_F2_2025-05-12_L25-0477.csv", recorder_csv("F2", "RX-210 paperless recorder SN 4471-22", rows5, CH3))
    s5s, s5e, s5x = soak_eval(rows5, 845, 6, 6, 60, extend=True)
    _, s8e, s8x = soak_eval(rows5, 845, 6, 6, 60, extend=False)
    assert len(s5x) == 1
    xmin = (s5x[0][1] - s5x[0][0]).total_seconds() / 60
    t["s5"] = {"load": "L25-0477", "soak_start": ts(s5s), "soak_end_extended": ts(s5e), "excursion_start": ts(s5x[0][0]),
               "excursion_end": ts(s5x[0][1]), "excursion_min": xmin}
    t["s8"] = {"load": "L25-0477", "soak_end": ts(s8e), "status": "NONCONFORMING", "excursion_start": ts(s8x[0][0]),
               "excursion_min": xmin, "conforming_loads": ["L25-0412"]}
    w("notes/PO_clause_Arnholt_Rail.txt", PO_CLAUSE)
    # ---- s6: surveys and classes
    w("register/furnace_classes.txt", CLASSES)
    sv = {}
    for fur, dev, date, seed in (("F2", 4.1, "2025-03-18", 61), ("F4", 9.3, "2025-04-22", 62), ("F5", 5.2, "2024-12-03", 63)):
        txt, u = survey(fur, dev, date, seed)
        w(f"surveys/{fur}_survey_{date}.csv", txt)
        sv[fur] = {"date": date, "uniformity": u, "class": "A" if u <= 5 else "B" if u <= 8 else "C" if u <= 12 else "fail"}
    t["s6"] = {"surveys": sv, "run_date": "2025-05-14", "refused": {"F4": "Q-4140-HARDEN"}, "allowed": {"F4": "T-4140-TEMPER"},
               "overdue": "F5", "due_days": 90}
    t6 = datetime(2025, 5, 14, 8, 0, 0)
    rows6 = trace(t6, 540, 30, 400, [9.0, 10.0], 90, 20, n_load=2, seed=6)
    w("recorder/F4/RX210_F4_2025-05-14_L25-0502.csv", recorder_csv("F4", "RX-210 paperless recorder SN 4471-40", rows6, CH3[:4]))
    rows6b = trace(t6, 845, 40, None, [6.0, 6.1, 6.2], 60, 20, seed=66)
    w("recorder/F4/RX210_F4_2025-05-14_L25-0503.csv", recorder_csv("F4", "RX-210 paperless recorder SN 4471-40", rows6b, CH3))
    rows6c = trace(t6, 845, 40, None, [6.0, 6.1, 6.2], 60, 20, seed=67)
    w("recorder/F5/RX210_F5_2025-05-14_L25-0504.csv", recorder_csv("F5", "RX-210 paperless recorder SN 4471-52", rows6c, CH3))
    st6, en6, _ = soak_eval(rows6, 540, 10, 10, 90)
    t["s6"]["temper_soak_end"] = ts(en6)
    # ---- s7: old controller export
    w("legacy/F5_controller_programs.txt", LEGACY)
    t["s7"] = {"translated": ["P12", "P14"], "untranslatable": {"P12": ["SEG 5"], "P14": ["SEG 3", "SEG 6"]},
               "p12_soak": {"T": "850", "min": "40", "band": "5"}}
    # ---- s9: loads and certificate export
    w("register/loads.csv", LOADS)
    t["s9"] = {"by_instrument": {"LT-F2-1": ["L25-0412", "L25-0477"]}, "by_part": {"FB-M16-109": ["L25-0412", "L25-0477"]},
               "nonconforming": ["L25-0477"], "cert_load": "L25-0412", "cert": {"part": "FB-M16-109", "po": "AR-55120",
               "recipe": "Q-4140-HARDEN", "version": 3, "soak_start": t["s2"]["soak_start"], "soak_end": t["s2"]["soak_end"]}}
    sk = [r for r in rows if st <= r[0] <= en]
    t["s9"]["cert"]["min_load"] = min(min(r[3]) for r in sk)
    t["s9"]["cert"]["max_load"] = max(max(r[3]) for r in sk)
    # ---- s10: second site, other recorder brand
    t10 = datetime(2025, 6, 2, 7, 0, 0)
    rows10 = trace(t10, 845, 35, None, [6.5, 6.6, 6.7], 60, 20, seed=10)
    s = "LOGGER DLX-8;SITE=Bramford;FURNACE=B1\nDATE;TIME;K1;K2;K3;K4;K5;K6\n"
    for tt, ctrl, furn, L in rows10:
        s += f"{tt:%d.%m.%Y};{tt:%H:%M:%S};{L[2]:.1f};{furn:.1f};----;{L[0]:.1f};{ctrl:.1f};{L[1]:.1f}\n"
    w("siteB/B1/DLX8_B1_20250602.txt", s)
    w("siteB/B1_channel_map.txt", CHMAP)
    st10, en10, _ = soak_eval(rows10, 845, 6, 6, 60)
    t["s10"] = {"furnace": "B1", "load": "L25-B0611", "soak_start": ts(st10), "soak_end": ts(en10),
                "f2_unchanged": {"soak_start": t["s2"]["soak_start"], "soak_end": t["s2"]["soak_end"]}}
    w("furnaced.json", json.dumps(t, indent=1, sort_keys=True) + "\n", base=T)


def survey(fur, dev, date, seed):
    rng = random.Random(seed)
    t0 = datetime.fromisoformat(date + " 09:00:00")
    s = f"# survey logger SL-12 SN 0883, furnace {fur}, setpoint 845 C, 9 survey TCs\n"
    s += "timestamp," + ",".join(f"S{i}" for i in range(1, 10)) + "\n"
    offs = [rng.uniform(-dev * 0.7, dev * 0.7) for _ in range(9)]
    offs[rng.randrange(9)] = dev if seed % 2 else -dev
    worst = 0.0
    for k in range(0, 60 * 6):
        t = t0 + timedelta(seconds=k * 10)
        if k == 60:
            s += "# HOLD START\n"
        if k == 240:
            s += "# HOLD END\n"
        settle = 1 - math.exp(-k / 25)
        vals = [round(30 + (845 + o - 30) * settle + rng.gauss(0, 0.1), 1) for o in offs]
        if 60 <= k < 240:
            vals = [round(845 + o + rng.gauss(0, 0.1), 1) for o in offs]
            worst = max(worst, max(abs(v - 845) for v in vals))
        s += f"{t:%Y-%m-%d %H:%M:%S}," + ",".join(f"{v:.1f}" for v in vals) + "\n"
    return s, round(worst, 1)


INSTRUMENTS = """id,type,role,furnace,serial,cal_due,correction_c,recorder_channel
CT-F1,thermocouple type K,control_tc,F1,K-11872,2025-09-30,0.0,CH1_CTRL
LT-F1-1,thermocouple type K,load_tc,F1,K-12001,2025-08-15,0.0,CH3_LOAD1
LT-F1-2,thermocouple type K,load_tc,F1,K-12002,2025-08-15,0.0,CH4_LOAD2
LT-F1-3,thermocouple type K,load_tc,F1,K-12003,2025-08-15,0.0,CH5_LOAD3
REC-F1,recorder,recorder,F1,4471-15,2025-11-01,0.0,
CT-F2,thermocouple type N,control_tc,F2,N-20431,2025-10-31,0.0,CH1_CTRL
LT-F2-1,thermocouple type N,load_tc,F2,N-20510,2025-07-31,0.0,CH3_LOAD1
LT-F2-2,thermocouple type N,load_tc,F2,N-20511,2025-07-31,0.0,CH4_LOAD2
LT-F2-3,thermocouple type N,load_tc,F2,N-20512,2025-07-31,0.0,CH5_LOAD3
REC-F2,recorder,recorder,F2,4471-22,2025-11-01,0.0,
CT-F3,thermocouple type K,control_tc,F3,K-30177,2025-09-30,0.0,CH1_CTRL
LT-F3-1,thermocouple type K,load_tc,F3,K-30210,2025-06-30,-1.5,CH3_LOAD1
LT-F3-2,thermocouple type K,load_tc,F3,K-30211,2025-04-30,0.9,CH4_LOAD2
LT-F3-3,thermocouple type K,load_tc,F3,K-30212,2025-06-30,0.0,CH5_LOAD3
REC-F3,recorder,recorder,F3,4471-31,2025-11-01,0.0,
CT-F4,thermocouple type K,control_tc,F4,K-40020,2025-12-31,0.0,CH1_CTRL
LT-F4-1,thermocouple type K,load_tc,F4,K-40101,2025-12-31,0.0,CH3_LOAD1
LT-F4-2,thermocouple type K,load_tc,F4,K-40102,2025-12-31,0.0,CH4_LOAD2
LT-F4-3,thermocouple type K,load_tc,F4,K-40103,2025-12-31,0.0,CH5_LOAD3
REC-F4,recorder,recorder,F4,4471-40,2025-11-01,0.0,
CT-F5,thermocouple type N,control_tc,F5,N-50003,2025-12-31,0.0,CH1_CTRL
LT-F5-1,thermocouple type N,load_tc,F5,N-50110,2025-12-31,0.0,CH3_LOAD1
LT-F5-2,thermocouple type N,load_tc,F5,N-50111,2025-12-31,0.0,CH4_LOAD2
LT-F5-3,thermocouple type N,load_tc,F5,N-50112,2025-12-31,0.0,CH5_LOAD3
REC-F5,recorder,recorder,F5,4471-52,2025-11-01,0.0,
"""
HARDNESS = """F1 load L25-0431 (Q-1045-HARDEN, 2,400 M20 flange nuts, dense basket) - Kerstin, 8 May
F1's controller printout says GSOAK {first} to {end}: it times the soak from the first load TC in band. Hardness on
the basket centre: 18-21 HRC, should be 28-34. LOAD3 is the centre thermocouple; in the recorder file it was nowhere
near the band at {end}. Whatever the daemon does today, I want this written down and tested.
Rule (mine, should have been written down from the start): the soak starts when the coldest load thermocouple enters
the band. Every load TC counts.
"""
PO_CLAUSE = """Arnholt Rail - purchase order terms, rev 7 (effective 1 June 2025), clause 14.3 Heat treatment
"The guaranteed soak shall be continuous. A soak interrupted by any departure of a load thermocouple from the soak band
shall not be extended, resumed or restarted; the lot is nonconforming and shall be reported to Arnholt Rail Quality
with the recorder data within 2 working days."
Kerstin: this goes for every customer from now on - one rule on the shop floor. No more extending.
"""
CLASSES = """Furnace classes (K. Albrecht, our own - generic, not taken from any paid pyrometry standard)
class A   uniformity within +/- 5 C    hardening of alloy steel fasteners
class B   uniformity within +/- 8 C    hardening of carbon steel
class C   uniformity within +/- 12 C   tempering
Uniformity = the largest |reading - setpoint| of any survey TC between the HOLD START and HOLD END marks of the survey
file. A furnace holds the best class its last survey meets. A survey is due 90 days after the last one; a furnace with
an overdue survey cannot start a recipe that needs a class. A furnace with no survey on record yet is warned, not
blocked (we are still entering the old surveys).
"""
LEGACY = """PROGRAM LISTING  CONTROLLER F5  2025-05-20 07:12
PROG 12 NAME "4140 HARD 850"
 SEG 1 RAMP SP 850 RATE MAX
 SEG 2 GSOAK SP 850 TIME 00:40 BAND 5
 SEG 3 EVENT 1 OFF
 SEG 4 END QUENCH OIL
 SEG 5 JUMP PROG 13
PROG 14 NAME "1045 HARD 2STEP"
 SEG 1 RAMP SP 650 RATE 300
 SEG 2 DWELL TIME 00:20
 SEG 3 RAMP SP 830 RATE SLAVE
 SEG 4 GSOAK SP 830 TIME 00:45 BAND 8
 SEG 5 END QUENCH WATER
 SEG 6 CYCLE 2
"""
LOADS = """load,furnace,date,part_number,customer,po,quantity,recipe
L25-0412,F2,2025-05-06,FB-M16-109,Arnholt Rail,AR-55120,1800,Q-4140-HARDEN v3
L25-0415,F3,2025-05-06,FN-M12-220,Kessler Agri,KA-9912,3200,Q-1045-HARDEN v1
L25-0431,F1,2025-05-07,FN-M20-310,Kessler Agri,KA-9930,2400,Q-1045-HARDEN v1
L25-0477,F2,2025-05-12,FB-M16-109,Arnholt Rail,AR-55187,1750,Q-4140-HARDEN v3
L25-0502,F4,2025-05-14,FB-M16-109,Arnholt Rail,AR-55120,1800,T-4140-TEMPER v1
"""
CHMAP = """Bramford site, furnace B1 - DLX-8 logger channel map (from their maintenance lead)
K1 = load TC 3 (basket centre)
K2 = furnace TC
K3 = spare (open)
K4 = load TC 1
K5 = control TC
K6 = load TC 2
File: semicolon separated, DATE dd.mm.yyyy, TIME hh:mm:ss, decimal point, 10 s interval.
B1 runs Q-4140-HARDEN v3; next load L25-B0611.
"""


if __name__ == "__main__":
    main()
