"""Generate shutdownboard assets: a CMMS work-order export for a 48-hour dairy-plant shutdown, the LOTO isolation
register, the production run-down times, crew roster, buffer rules, a contractor lock, a late-job status note, and
truth from gen/sbref.py.

python3 -I gen/make_assets.py --out .      (stdlib only; deterministic)
"""
import argparse
import csv
import datetime as dt
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbref  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)
T0 = dt.datetime(2026, 5, 16, 0, 0)


def ts(m):
    return (T0 + dt.timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M")


def mins(s):
    return int((dt.datetime.strptime(s, "%Y-%m-%d %H:%M") - T0).total_seconds() // 60)


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def wcsv(path, header, rows, pre=None, nl="\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        for line in pre or []:
            f.write(line + nl)
        cw = csv.writer(f, lineterminator=nl)
        cw.writerow(header)
        cw.writerows(rows)


# ------------------------------------------------------------------ the plant's shutdown scope
AREAS = {"RMR": "Raw milk reception", "PAST1": "Pasteuriser 1", "EVAP": "Evaporator", "DRY": "Spray dryer",
         "FL2": "Filling line 2", "BOIL": "Boiler house", "UTIL": "Utilities / ammonia plant", "CIP": "CIP kitchen"}
# key, area, description, skill, hours, preds(keys), isolations, entry(confined/hot-area entry)
SCOPE = [
    ("past_drain", "PAST1", "Drain and flush pasteuriser balance tank and plate pack", "MECH", 1.5, [], ["ISO-E-PAST1"], False),
    ("past_open", "PAST1", "Open plate heat exchanger, inspect plates and gaskets", "MECH", 3, ["past_drain"], ["ISO-STM-01", "ISO-E-PAST1"], True),
    ("past_regasket", "PAST1", "Regasket plate pack section 2 (heating)", "MECH", 6, ["past_open"], ["ISO-STM-01"], True),
    ("past_ptest", "PAST1", "Close up and pressure test PHE", "MECH", 2, ["past_regasket"], ["ISO-STM-01"], False),
    ("past_cal", "PAST1", "Calibrate holding tube RTD and recorder", "INST", 1.5, [], ["ISO-E-PAST1"], False),
    ("past_fdv", "PAST1", "Service flow diversion valve actuator", "MECH", 2, ["past_drain"], ["ISO-STM-01"], False),
    ("past_fdvtest", "PAST1", "FDV function test with QA witness", "INST", 1, ["past_fdv", "past_cal", "past_ptest"], [], False),
    ("evap_drain", "EVAP", "Drain evaporator calandria and separators", "MECH", 2, [], [], False),
    ("evap_isolate", "EVAP", "Blank CIP and product lines to evaporator", "MECH", 1, ["evap_drain"], ["ISO-STM-01"], False),
    ("evap_tubes", "EVAP", "Internal tube inspection effect 1-3", "MECH", 4, ["evap_isolate"], ["ISO-STM-01", "ISO-CW-02"], True),
    ("evap_ndt", "EVAP", "Ultrasonic thickness survey, effect 1 shell", "NDT", 3, ["evap_tubes"], [], True),
    ("evap_vac", "EVAP", "Overhaul liquid ring vacuum pump P-412", "MECH", 5, ["evap_isolate"], ["ISO-E-EVAP"], False),
    ("evap_mvr", "EVAP", "Change MVR fan drive-end bearing", "MECH", 4, ["evap_isolate"], ["ISO-E-EVAP"], False),
    ("evap_align", "EVAP", "Laser align MVR fan to motor", "MECH", 2, ["evap_mvr"], ["ISO-E-EVAP"], False),
    ("evap_vib", "EVAP", "Vibration baseline MVR fan after restart", "INST", 1, ["evap_align"], [], False),
    ("dry_entry", "DRY", "Dryer chamber entry, inspect atomiser and walls", "MECH", 3, [], ["ISO-E-DRY", "ISO-STM-01"], True),
    ("dry_atom", "DRY", "Change atomiser wheel and bearing cartridge", "MECH", 4, ["dry_entry"], ["ISO-E-DRY"], True),
    ("dry_bags", "DRY", "Replace bag filter row 3 (84 bags)", "MECH", 5, [], ["ISO-E-DRY"], True),
    ("dry_vent", "DRY", "Test explosion vent panels and suppression", "INST", 2, ["dry_entry"], [], False),
    ("fl2_guards", "FL2", "Remove filler guards and conveyor sections", "MECH", 2, [], ["ISO-E-FL2"], False),
    ("fl2_grind", "FL2", "Grind and prime floor under filler", "COAT", 4, ["fl2_guards"], [], False),
    ("fl2_coat", "FL2", "Lay polyurethane screed floor coating", "COAT", 6, ["fl2_grind"], [], False),
    ("fl2_refit", "FL2", "Refit filler guards and conveyors", "MECH", 2, ["fl2_coat"], ["ISO-E-FL2"], False),
    ("fl2_comm", "FL2", "Recommission filler, check fill weights", "INST", 2, ["fl2_refit"], [], False),
    ("fl2_mcc", "FL2", "Thermography and torque check MCC-FL2", "ELEC", 2, [], ["ISO-E-FL2"], False),
    ("boil_traps", "BOIL", "Replace steam traps on main header (12 off)", "MECH", 3, [], ["ISO-STM-01"], False),
    ("boil_valve", "BOIL", "Replace main steam stop valve V-101", "BOIL", 6, [], ["ISO-STM-01"], False),
    ("boil_hydro", "BOIL", "Hydrotest main header", "BOIL", 3, ["boil_valve", "boil_traps"], ["ISO-STM-01"], False),
    ("boil_fire", "BOIL", "Boiler fire-up and steam main warm-through", "BOIL", 2,
     ["boil_hydro", "past_ptest", "evap_ndt", "dry_entry", "past_fdv", "evap_tubes", "evap_isolate", "past_open", "past_regasket"], [], False),
    ("util_amm", "UTIL", "Ammonia compressor C2 oil and filter change", "MECH", 3, [], ["ISO-AMM-01"], False),
    ("util_valve", "UTIL", "Replace ammonia king valve on receiver", "MECH", 4, ["util_amm"], ["ISO-AMM-01", "ISO-CW-02"], False),
    ("util_cw", "UTIL", "Chilled water pump P-207 seal", "MECH", 3, [], ["ISO-CW-02"], False),
    ("util_trip", "UTIL", "Test HP trips and gas detection, ammonia plant", "INST", 2, ["util_valve"], [], False),
    ("rmr_drain", "RMR", "Drain and clean silo 3", "MECH", 2, [], ["ISO-E-RMR"], True),
    ("rmr_reline", "RMR", "Silo 3 internal reline (food-grade epoxy)", "COAT", 8, ["rmr_drain"], ["ISO-E-RMR"], True),
    ("rmr_pump", "RMR", "Reception pump seal change P-101", "MECH", 2, [], ["ISO-E-RMR"], False),
    ("rmr_flow", "RMR", "Verify reception flow meter FT-101", "INST", 1.5, ["rmr_pump"], [], False),
    ("cip_valves", "CIP", "Replace CIP return valve cluster seats", "MECH", 4, [], ["ISO-STM-01"], False),
    ("cip_cond", "CIP", "Calibrate CIP conductivity probes (6)", "INST", 2, [], [], False),
    ("cip_test", "CIP", "CIP set function test", "INST", 1.5, ["cip_valves", "cip_cond", "boil_fire"], [], False),
    ("elec_hv", "UTIL", "HV switchboard inspection and relay tests", "ELEC", 4, [], ["ISO-E-HV"], False),
    ("elec_ups", "UTIL", "UPS battery replacement, control room", "ELEC", 3, [], [], False),
]
r = random.Random(7)
nums = r.sample(range(104510, 104990), len(SCOPE) + 2)
# WO numbers follow the order the jobs were raised: area by area, in the planner's walk-down order
RAISED = ["RMR", "FL2", "BOIL", "PAST1", "EVAP", "DRY", "UTIL", "CIP"]
_order = sorted(SCOPE, key=lambda s: RAISED.index(s[1]))
WO = {k[0]: f"WO-{n}" for k, n in zip(_order, sorted(nums[:len(SCOPE)]))}
boil_fire_preds = ["boil_hydro"] + [k for k, *_ in SCOPE if "ISO-STM-01" in dict((s[0], s[6]) for s in SCOPE)[k]
                                    and k not in ("boil_hydro",)]
JOBS = {}
for key, area, desc, skill, hrs, preds, iso, entry in SCOPE:
    if key == "boil_fire":
        preds = sorted(set(boil_fire_preds))
    JOBS[WO[key]] = dict(key=key, area=area, desc=desc, skill=skill, dur=int(hrs * 60), preds=[WO[p] for p in preds],
                         iso=iso, entry=entry)
canc_wo, comp_wo = f"WO-{nums[-2]}", f"WO-{nums[-1]}"

# ------------------------------------------------------------------ CMMS export (with its habits)
rows = []
for j in sorted(JOBS, key=lambda x: (JOBS[x]["area"], x)):
    jb = JOBS[j]
    hrs = jb["dur"] / 60
    hs = (f"{hrs:.2f}".rstrip("0").rstrip(".")) if hrs != int(hrs) else str(int(hrs))
    rows.append([j, AREAS[jb["area"]], jb["area"], jb["desc"], jb["skill"], hs, "; ".join(jb["preds"]),
                 ";".join(i if n % 3 else i.lower() for n, i in enumerate(jb["iso"])), "Y" if jb["entry"] else "",
                 "APPR", "SD-2026-05"])
rows.append([canc_wo, AREAS["DRY"], "DRY", "Replace dryer inlet damper (superseded)", "MECH", "3", "", "ISO-E-DRY", "",
             "CANC", "SD-2026-05"])
rows.append([comp_wo, AREAS["RMR"], "RMR", "Pre-shutdown: order silo 3 epoxy kit", "MECH", "0.5", "", "", "",
             "COMP", "SD-2026-05"])
# a predecessor that is already complete counts as done
JOBS[WO["rmr_reline"]]["preds"].append(comp_wo)
for row in rows:
    if row[0] == WO["rmr_reline"]:
        row[6] = "; ".join(JOBS[WO["rmr_reline"]]["preds"])
r.shuffle(rows)
HEAD = ["WO Number", "Location", "Area Code", "Description", "Craft", "Est Hrs", "Predecessors", "Isolations",
        "Confined/Entry", "Status", "Shutdown"]
wcsv(S / "cmms" / "workorders_SD-2026-05.csv", HEAD, rows,
     pre=["CMMS export: Work Orders for shutdown SD-2026-05", "Exported 2026-05-11 14:02 by skerr"], nl="\r\n")
for j in (canc_wo, comp_wo):
    JOBS.pop(j, None)
JOBS[WO["rmr_reline"]]["preds"] = [p for p in JOBS[WO["rmr_reline"]]["preds"] if p != comp_wo]

ISO = [("ISO-STM-01", "Steam main downstream of V-101, all users", "Steam"),
       ("ISO-E-PAST1", "MCC-2 feeders, pasteuriser 1", "Electrical"),
       ("ISO-E-EVAP", "MCC-3 feeders, evaporator", "Electrical"),
       ("ISO-E-DRY", "MCC-4 feeders, dryer and fans", "Electrical"),
       ("ISO-E-FL2", "MCC-FL2 incomer", "Electrical"),
       ("ISO-E-RMR", "MCC-1 feeders, reception", "Electrical"),
       ("ISO-E-HV", "HV switchboard SB-1 (site incomer stays live)", "Electrical"),
       ("ISO-AMM-01", "Ammonia receiver and compressor C2", "Ammonia"),
       ("ISO-CW-02", "Chilled water loop 2", "Chilled water"),
       ("ISO-AIR-01", "Instrument air ring main (spare isolation)", "Compressed air")]
wcsv(S / "cmms" / "isolation_register.csv", ["Isolation Point", "Description", "Energy", "Lock Box", "Isolating Authority"],
     [[a, b, c, f"LB-{i + 1:02d}", "Shift electrician" if c == "Electrical" else "Utilities supervisor"]
      for i, (a, b, c) in enumerate(ISO)])

pairs = sorted((i, j) for j in JOBS for i in JOBS[j]["iso"])
wcsv(T / "s1_isolation_jobs.csv", ["isolation", "job"], [list(p) for p in pairs])
area_rows = []
for a in sorted(AREAS):
    js = [j for j in JOBS if JOBS[j]["area"] == a]
    area_rows.append([a, len(js), round(sum(JOBS[j]["dur"] for j in js) / 60, 2)])
wcsv(T / "s1_area_hours.csv", ["area", "jobs", "hours"], area_rows)

# ------------------------------------------------------------------ s2 precedence only
es, ef = sbref.earliest(JOBS)
wcsv(T / "s2_earliest.csv", ["job", "start", "finish"], [[j, ts(es[j]), ts(ef[j])] for j in sorted(JOBS)])
TRUTH = {"s2_finish": ts(max(ef.values())), "s2_finish_hours": max(ef.values()) / 60}


def check_set(seed, n, cycle):
    rr = random.Random(seed)
    ks = [f"WO-{x}" for x in sorted(rr.sample(range(200100, 200999), n))]
    js = {}
    for i, k in enumerate(ks):
        preds = sorted(rr.sample(ks[:i], min(i, rr.choice([0, 1, 1, 2])))) if i else []
        js[k] = dict(area=rr.choice(list(AREAS)), desc=f"Check job {i + 1}", skill=rr.choice(["MECH", "ELEC", "INST"]),
                     dur=rr.choice([60, 90, 120, 180, 240]), preds=preds, iso=[], entry=False)
    if cycle:
        a, b, c = ks[3], ks[7], ks[11]
        js[a]["preds"] = sorted(set(js[a]["preds"] + [c]))
        js[c]["preds"] = sorted(set(js[c]["preds"] + [b]))
        js[b]["preds"] = sorted(set(js[b]["preds"] + [a]))
    rows = [[k, AREAS[v["area"]], v["area"], v["desc"], v["skill"], str(v["dur"] / 60).rstrip("0").rstrip("."),
             "; ".join(v["preds"]), "", "", "APPR", "SD-2026-11"] for k, v in js.items()]
    return js, rows


cj, crow = check_set(11, 18, False)
wcsv(C / "workorders_check.csv", HEAD, crow, pre=["CMMS export: Work Orders for shutdown SD-2026-11",
                                                  "Exported 2026-11-02 09:12 by skerr"], nl="\r\n")
ces, cef = sbref.earliest(cj)
wcsv(T / "s2_earliest_check.csv", ["job", "start", "finish"], [[j, ts(ces[j]), ts(cef[j])] for j in sorted(cj)])
yj, yrow = check_set(12, 14, True)
wcsv(C / "workorders_cycle.csv", HEAD, yrow, pre=["CMMS export: Work Orders for shutdown SD-2026-11",
                                                  "Exported 2026-11-03 08:40 by skerr"], nl="\r\n")
try:
    sbref.topo(yj)
    raise SystemExit("cycle not found")
except ValueError as e:
    TRUTH["s2_cycle"] = sorted(e.args[0])

# ------------------------------------------------------------------ s3 production run-down
RUN = {"FL2": "2026-05-16 02:00", "DRY": "2026-05-16 06:00", "EVAP": "2026-05-16 04:00", "PAST1": "2026-05-16 03:00",
       "RMR": "2026-05-16 00:00", "CIP": "2026-05-16 05:00", "BOIL": "2026-05-16 00:00", "UTIL": "2026-05-16 00:00"}
wcsv(S / "production" / "production_rundown.csv", ["Line / area", "Area Code", "Last product off", "Final CIP done",
                                                   "Handed to maintenance"],
     [[AREAS[a], a, ts(mins(RUN[a]) - 180), ts(mins(RUN[a]) - 30), RUN[a]] for a in ["FL2", "DRY", "EVAP", "PAST1", "RMR", "CIP", "BOIL", "UTIL"]])
REL = {a: mins(v) for a, v in RUN.items()}
es3, ef3 = sbref.earliest(JOBS, REL)
wcsv(T / "s3_earliest.csv", ["job", "start", "finish"], [[j, ts(es3[j]), ts(ef3[j])] for j in sorted(JOBS)])
TRUTH["s3_finish"] = ts(max(ef3.values()))
assert ts(max(ef3.values())) != TRUTH["s2_finish"] or any(es3[j] != es[j] for j in JOBS)
holds = []
for p, *_ in ISO:
    h = sbref.hold(JOBS, es3, ef3, p)
    if h:
        holds.append([p, ts(h[0]), ts(h[1])])
wcsv(T / "s4_isolation_holds.csv", ["isolation", "from", "to"], holds)
wcsv(T / "s4_bars.csv", ["area", "job", "start", "finish"],
     sorted([JOBS[j]["area"], j, ts(es3[j]), ts(ef3[j])] for j in JOBS))

# ------------------------------------------------------------------ s5 crews
def shifts(spec):
    return [(mins(a), mins(b)) for a, b in spec]


DAY = [("2026-05-16 06:00", "2026-05-16 18:00"), ("2026-05-17 06:00", "2026-05-17 18:00")]
NIGHT = [("2026-05-15 18:00", "2026-05-16 06:00"), ("2026-05-16 18:00", "2026-05-17 06:00"),
         ("2026-05-17 18:00", "2026-05-18 06:00")]
CREWS_SPEC = [
    ("C1", "Mechanical day (in-house)", ["MECH"], DAY),
    ("C2", "Mechanical night (in-house)", ["MECH"], NIGHT),
    ("C3", "E&I day (in-house)", ["ELEC", "INST"], DAY),
    ("C4", "Kerrigan Floors & Linings (contractor)", ["COAT"], [("2026-05-16 07:00", "2026-05-16 19:00"),
                                                                ("2026-05-17 07:00", "2026-05-17 19:00")]),
    ("C5", "Ardmore Boiler Services (contractor)", ["BOIL", "MECH"], [("2026-05-16 06:00", "2026-05-16 22:00"),
                                                                      ("2026-05-17 06:00", "2026-05-17 20:00")]),
    ("C6", "E&I night (in-house, on call)", ["ELEC", "INST"], [("2026-05-16 18:00", "2026-05-17 06:00")]),
    ("C7", "Byrne Mechanical (contractor) A", ["MECH"], DAY),
    ("C8", "Byrne Mechanical (contractor) B", ["MECH"], [("2026-05-16 18:00", "2026-05-17 06:00")]),
]
CREWS = {c: dict(name=n, skills=s, shifts=shifts(sh)) for c, n, s, sh in CREWS_SPEC}
rows = []
for c, n, s, sh in CREWS_SPEC:
    for a, b in sh:
        rows.append([c, n, " ".join(s), a, b])
wcsv(S / "crews" / "crew_roster.csv", ["Crew", "Name", "Skills", "Shift start", "Shift end"], rows)
HORIZON = mins("2026-05-18 00:00") + 6 * 60


def plan_rows(st, fi, cr, js=JOBS):
    return [[j, js[j]["area"], cr[j], ts(st[j]), ts(fi[j])] for j in sorted(st)]


s5 = sbref.plan(JOBS, CREWS, REL, horizon=HORIZON)
wcsv(T / "s5_plan.csv", ["job", "area", "crew", "start", "finish"], plan_rows(*s5[:3]))
wcsv(T / "s5_unresolved.csv", ["job", "reason"], [[j, v] for j, v in sorted(s5[3].items())])
assert list(s5[3]) == [WO["evap_ndt"]] or WO["evap_ndt"] in s5[3], s5[3]

# ------------------------------------------------------------------ s6 buffers
wcsv(S / "planning" / "buffers.csv", ["Kind", "Applies to", "Hours", "Rule", "Source"], [
    ["cooldown", "PAST1", "4", "after hand-over, before any job with Confined/Entry = Y", "HSE permit note 12 May"],
    ["cooldown", "DRY", "6", "after hand-over, before any job with Confined/Entry = Y (chamber at 90 C)", "HSE permit note 12 May"],
    ["cure", WO["fl2_coat"], "12", "after the job finishes, before anything that follows it", "Coating supplier datasheet"],
    ["cure", WO["rmr_reline"], "16", "after the job finishes, before anything that follows it", "Lining supplier datasheet"],
])
BUF = {("cooldown", "PAST1"): 240, ("cooldown", "DRY"): 360, ("cure", WO["fl2_coat"]): 720, ("cure", WO["rmr_reline"]): 960}
s6 = sbref.plan(JOBS, CREWS, REL, BUF, horizon=HORIZON)
wcsv(T / "s6_plan.csv", ["job", "area", "crew", "start", "finish"], plan_rows(*s6[:3]))
wcsv(T / "s6_unresolved.csv", ["job", "reason"], [[j, v] for j, v in sorted(s6[3].items())])
assert s6[0] != s5[0]

# ------------------------------------------------------------------ s7 two plans
STEAM = "ISO-STM-01"


def steam_first(j):
    return (0 if STEAM in JOBS[j]["iso"] else 1, j)


s7b = sbref.plan(JOBS, CREWS, REL, BUF, priority=steam_first, horizon=HORIZON)
cmp = []
for name, p in (("A", s6), ("B", s7b)):
    h = sbref.hold(JOBS, p[0], p[1], STEAM)
    cmp.append([name, ts(max(p[1].values())), (h[1] - h[0]) // 1, len(p[3])])
wcsv(T / "s7_compare.csv", ["plan", "finish", "steam_hold_minutes", "unresolved"], cmp)
TRUTH["s7"] = cmp
w(S / "planning" / "plan_options_note.txt", f"""From Siobhan's notebook (13 May)

Plan A = the normal rule (lowest WO number first among jobs that can go).
Plan B = same, but any job on the steam main isolation ({STEAM}) goes before jobs that are not on it, then lowest WO
number. Production wants steam back early so the boiler can warm through; engineering wants everything finished early.
I need both side by side: when everything is finished, and how long {STEAM} stays locked (first job on it starts to
last job on it finishes), in minutes.
""")

# ------------------------------------------------------------------ s8 lock
LOCK_T = mins("2026-05-17 07:00")
LOCKS = {WO["rmr_reline"]: (LOCK_T, "C4")}
w(S / "planning" / "contractor_confirmation.txt", f"""From: bookings@kerrigan-floors.example
Subject: RE: SD-2026-05 silo 3 reline

Siobhan,
Confirming our two-man lining crew for the silo 3 reline ({WO['rmr_reline']}) on Sunday 17 May, on site 07:00, 8 hours.
Saturday we can only do the FL2 floor. Silo must be drained, cleaned and dry before we arrive.
Regards, Dara (Kerrigan Floors & Linings)
""")
s8 = sbref.plan(JOBS, CREWS, REL, BUF, locks=LOCKS, horizon=HORIZON)
wcsv(T / "s8_plan.csv", ["job", "area", "crew", "start", "finish"], plan_rows(*s8[:3]))
wcsv(T / "s8_unresolved.csv", ["job", "reason"], [[j, v] for j, v in sorted(s8[3].items())])
assert not s8[4], s8[4]
assert s8[0][WO["rmr_reline"]] == LOCK_T and s6[0][WO["rmr_reline"]] < LOCK_T and len(s8[3]) < len(s6[3])

# ------------------------------------------------------------------ s9 late drain
late = WO["past_drain"]
NOW = s8[0][late] + 45
w(S / "planning" / f"status_{ts(NOW)[11:].replace(':', '')}.txt", f"""Radio log, {ts(NOW)} (Byrne Mechanical supervisor)
{late} pasteuriser drain started on time but the balance tank outlet is blocked with product.
Running about an hour late - say 60 min on top of the plan. Everything else this morning is on time.
""")
ns, nf, conf = sbref.push_late(JOBS, CREWS, s8[0], s8[1], s8[2], late, 60, NOW, REL, BUF, LOCKS)
aff = [[j, JOBS[j]["area"], s8[2][j], ts(s8[0][j]), ts(ns[j])] for j in sorted(s8[0], key=lambda x: (s8[0][x], x))
       if ns[j] != s8[0][j]]
wcsv(T / "s9_affected.csv", ["job", "area", "crew", "old_start", "new_start"], sorted(aff))
wcsv(T / "s9_conflicts.csv", ["job", "needs_start"], [[j, ts(t) if t is not None else "no slot"] for j, t in conf])
assert len(aff) >= 8 and len(conf) == 2, (aff, conf)
TRUTH["s9_now"] = ts(NOW)
TRUTH["s9_late_job"] = late

# s10: export = s8 plan; unresolved list
wcsv(T / "s10_export.csv", ["job", "start", "finish"], [[j, ts(s8[0][j]), ts(s8[1][j])] for j in sorted(s8[0])])

w(S / "planning" / "PLANNING_RULES.md", """# Shutdown planning rules (Siobhan)

- Only work orders with Status APPR are planned. CANC rows are ignored; a COMP predecessor counts as done.
- A job may start when all its predecessors have finished. Nothing in an area starts before the area is handed to
  maintenance (production_rundown.csv).
- Crews: a job needs a crew with its Craft as a skill, free for the whole job, and the job must fit inside one of
  that crew's shifts (no job is split across shifts).
- Planning order: take the lowest WO number among the jobs whose predecessors are all planned; put it at the earliest
  quarter hour where every rule holds; if two crews could take it then, the lower crew id. A job nobody can do, and
  anything waiting on it, is unresolved with a reason.
- An isolation point is locked from the first start to the last finish of the jobs that list it.
""")
w(T / "truth.json", json.dumps(TRUTH, indent=1) + "\n")
print("ok", TRUTH, "unres", s5[3], "aff", len(aff), "conf", conf)
