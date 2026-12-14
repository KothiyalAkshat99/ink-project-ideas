"""Generate Dana's ops/ folder (samples), check-only inputs and truth for harvestsim.

Deterministic: random.Random seeded per part (seeds below). Stdlib only. The weather file is a real NOAA extract made
by extract_weather.py and is only READ here (for the weather-rule truth).

usage (from the assets folder): python3 -I gen/harvestgen.py
"""
import copy
import csv
import io
import json
import math
import os
import random
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import refsim  # noqa: E402

ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "ops")
T = os.path.join(ROOT, "truth")
C = os.path.join(ROOT, "check_inputs")


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def wj(path, obj):
    w(path, json.dumps(obj, indent=2) + "\n")


def wcsv(path, header, rows, delim=","):
    buf = io.StringIO()
    cw = csv.writer(buf, delimiter=delim, lineterminator="\n")
    cw.writerow(header)
    cw.writerows(rows)
    w(path, buf.getvalue())


def kpi_csv(kpi):
    return "entity,metric,value\n" + "".join(f"{e},{m},{v}\n" for e, m, v in kpi)


# ------------------------------------------------------------------ fleet (shared by many files)
COMBINES = {
    "C1": dict(model="John Deere S780", display="S780 #1", acres_per_h=12, tank_bu=400, unload_bu_per_min=200),
    "C2": dict(model="John Deere S780", display="S780 #2", acres_per_h=12, tank_bu=400, unload_bu_per_min=200),
    "C3": dict(model="Case IH Axial-Flow 8250", display="AF8250-03", acres_per_h=14, tank_bu=410, unload_bu_per_min=230),
    "C4": dict(model="Case IH Axial-Flow 8250", display="AF8250-04", acres_per_h=14, tank_bu=410, unload_bu_per_min=230),
    "C5": dict(model="John Deere S770", display="S770 #5", acres_per_h=11, tank_bu=400, unload_bu_per_min=200),
    "C6": dict(model="Case IH Axial-Flow 7250", display="AF7250-06", acres_per_h=11, tank_bu=380, unload_bu_per_min=200),
}


def combine(cid, **over):
    c = COMBINES[cid]
    d = dict(id=cid, model=c["model"], acres_per_h=c["acres_per_h"], tank_bu=c["tank_bu"],
             unload_bu_per_min=c["unload_bu_per_min"])
    d.update(over)
    return d


def scenarios():
    sc = {}
    # s1 ---------------------------------------------------------------
    a = dict(name="Unruh home quarter, one semi", field=dict(id="UNR-3", acres=96, yield_bu_ac=50),
             combines=[combine("C1")],
             trucks=[dict(id="T1", model="Peterbilt 389 + Timpte hopper", capacity_bu=1200, to_elevator_min=30,
                           from_elevator_min=30)],
             elevator=dict(id="SPV", name="Spearville", service_min=15, pits=1), seed=1)
    sc["unruh-one-truck"] = a
    b = copy.deepcopy(a)
    b["name"] = "Unruh home quarter, two semis"
    b["trucks"].append(dict(id="T2", model="Kenworth W900 + Wilson hopper", capacity_bu=1200, to_elevator_min=30,
                            from_elevator_min=30))
    sc["unruh-two-trucks"] = b
    c = dict(name="Brandt west half, Kingsdown line", field=dict(id="BRA-1", acres=160, yield_bu_ac=45),
             combines=[combine("C1"), combine("C5")],
             trucks=[dict(id=f"T{i}", capacity_bu=1000, to_elevator_min=18, from_elevator_min=18) for i in (1, 2, 3)],
             elevator=dict(id="KDN", name="Kingsdown", service_min=28, pits=1), seed=1)
    sc["brandt-elevator-line"] = c
    # s2 ---------------------------------------------------------------
    d = copy.deepcopy(b)
    d["name"] = "Unruh home quarter, cart and two semis"
    d["combines"][0]["call_at_pct"] = 70
    d["combines"][0]["unload_bu_per_min"] = 210
    d["carts"] = [dict(id="K1", model="Kinze 1050", capacity_bu=1000, travel_min=4, unload_bu_per_min=500)]
    d["map"] = dict(field_label="UNR-3", road_cells=30, elevator_label="SPV")
    sc["unruh-cart"] = d
    fleet = dict(name="Crew A on Wiens west half, Bucklin haul",
                 field=dict(id="WIE-1", acres=320, yield_bu_ac=48),
                 combines=[combine("C1", call_at_pct=70), combine("C2", call_at_pct=70), combine("C5", call_at_pct=70)],
                 carts=[dict(id="K1", model="Kinze 1050", capacity_bu=1000, travel_min={"tri": [3, 5, 9]},
                             unload_bu_per_min=500)],
                 trucks=[dict(id=f"T{i}", capacity_bu=1000, to_elevator_min={"tri": [24, 27, 36]},
                              from_elevator_min={"tri": [22, 25, 32]}) for i in (1, 2, 3)],
                 elevator=dict(id="BUC", name="Bucklin", service_min={"tri": [8, 12, 30]}, pits=1),
                 map=dict(field_label="WIE-1", road_cells=40, elevator_label="BUC"), seed=2024, replications=200)
    sc["fleet-base"] = fleet
    f2 = copy.deepcopy(fleet)
    f2["name"] = "Crew A, Bucklin haul, fourth semi"
    f2["trucks"].append(dict(id="T4", capacity_bu=1000, to_elevator_min={"tri": [24, 27, 36]},
                             from_elevator_min={"tri": [22, 25, 32]}))
    sc["fleet-plus-truck"] = f2
    f3 = copy.deepcopy(fleet)
    f3["name"] = "Crew A, Bucklin haul, second cart"
    f3["carts"].append(dict(id="K3", model="Brent 1196", capacity_bu=1100, travel_min={"tri": [3, 5, 9]},
                            unload_bu_per_min=550))
    sc["fleet-plus-cart"] = f3
    # s5 ---------------------------------------------------------------
    o = dict(name="Ostrander 2, trucks on the county road (2024-06-24)",
             field=dict(id="OST-2", acres=200, yield_bu_ac=62, length_ft=5280, staging_offset_ft=3168),
             combines=[combine("C3", call_at_pct=70, ground_mph=4.5), combine("C4", call_at_pct=70, ground_mph=4.5)],
             carts=[dict(id="K2", model="Brent 1196", capacity_bu=1100, travel_min=4, unload_bu_per_min=550,
                         empty_mph=12, loaded_mph=5)],
             trucks=[dict(id=f"T{i}", capacity_bu=1000, to_elevator_min=22, from_elevator_min=22) for i in (4, 5, 6)],
             elevator=dict(id="SPV", name="Spearville", service_min=12, pits=1), seed=1)
    sc["ostrander-long-field"] = o
    # s6 ---------------------------------------------------------------
    h = copy.deepcopy(a)
    h["name"] = "Unruh home quarter, one semi + hired straight truck at noon"
    h["trucks"].append(dict(id="H1", type="straight", model="International 4900 grain body (hired)",
                            capacity_bu=400, to_elevator_min=30, from_elevator_min=30, start_min=120, end_min=360))
    for t in h["trucks"]:
        t.setdefault("type", "semi")
    sc["unruh-hired-truck"] = h
    p = copy.deepcopy(fleet)
    p["name"] = "Crew A, Bucklin haul, hired truck parked all day"
    for t in p["trucks"]:
        t["type"] = "semi"
    p["trucks"].append(dict(id="H2", type="straight", capacity_bu=400, to_elevator_min={"tri": [24, 27, 36]},
                            from_elevator_min={"tri": [22, 25, 32]}, start_min=2000, end_min=2400))
    sc["fleet-parked-hired"] = p
    return sc


def stoch_mean(sc, reps, seed):
    acc = {}
    for r in range(reps):
        k = refsim.simulate(sc, random.Random(seed * 1000 + r))
        for e, m, v in k:
            acc.setdefault((e, m), []).append(v)
    return {k: sum(v) / len(v) for k, v in acc.items()}


# ------------------------------------------------------------------ world: farms, fields, roads, crews
SURN = ["Unruh", "Brandt", "Wiens", "Ostrander", "Penner", "Friesen", "Dyck", "Koehn", "Schmidt", "Regier", "Hiebert",
        "Toews", "Voth", "Janzen", "Klassen", "Nightengale", "Ediger", "Goering", "Stucky", "Kaufman", "Harder",
        "Boese", "Decker", "Albers", "Hornbaker", "Leiker", "Wedel", "Ratzlaff", "Esau", "Funk", "Neufeld", "Thiessen",
        "Becker", "Holdeman", "Lohrenz", "McCabe", "Ochs", "Gering", "Wollenberg", "Siebert"]
ELEVATORS = {"SPV": ("Spearville", 22.0, 6.0), "BUC": ("Bucklin", -12.0, -14.0), "FRD": ("Ford", 8.0, -10.0),
             "KDN": ("Kingsdown", -4.0, -24.0)}
SEASON0 = date(2024, 6, 15)


def world():
    rng = random.Random(4301)
    farms, fields = [], []
    for i, name in enumerate(SURN):
        fid = name[:3].upper()
        if any(f["farm"] == fid for f in farms):
            fid = name[:2].upper() + name[-1].upper()
        x = round(rng.uniform(-20, 26), 1)
        y = round(rng.uniform(-26, 10), 1)
        prio = 1 if i % 7 == 3 else 2
        farms.append(dict(farm=fid, name=f"{name} Farms" if i % 3 else f"{name} Family Farm", x=x, y=y,
                          priority=prio))
        n = rng.choice([1, 1, 2, 2, 2, 3])
        base_ready = SEASON0 + timedelta(days=int(round((y + 26) / 36 * 9)) - 1)
        for j in range(n):
            ac = rng.choice([80, 80, 120, 155, 160, 160, 160, 200, 240, 320])
            yld = rng.choice([38, 42, 45, 48, 50, 52, 55, 58, 62])
            rd = base_ready + timedelta(days=rng.choice([0, 0, 0, 1, 2, 4]))
            fields.append(dict(field=f"{fid}-{j + 1}", farm=fid, acres=ac, yield_bu_ac=yld, ready=rd.isoformat(),
                               length_ft=rng.choice([2640, 2640, 5280])))
    # Ostrander: make sure OST-2 is the 200-acre mile-long field of the field report
    for f in fields:
        if f["field"] == "OST-2":
            f.update(acres=200, yield_bu_ac=62, length_ft=5280)
    if not any(f["field"] == "OST-2" for f in fields):
        fields.append(dict(field="OST-2", farm="OST", acres=200, yield_bu_ac=62,
                           ready=(SEASON0 + timedelta(days=5)).isoformat(), length_ft=5280))
    fields.sort(key=lambda f: f["field"])
    roads = {}
    pts = {f["farm"]: (f["x"], f["y"]) for f in farms}
    for e, (_, x, y) in ELEVATORS.items():
        pts[e] = (x, y)
    keys = sorted(pts)
    for a_ in keys:
        for b_ in keys:
            if a_ != b_:
                (x1, y1), (x2, y2) = pts[a_], pts[b_]
                roads[(a_, b_)] = round(abs(x1 - x2) + abs(y1 - y2) + 0.6, 1)
    crews = [
        dict(id="A", lead="Crew A (Dana's brother)", combines=["C1", "C2"], carts=["K1"], trucks=["T1", "T2", "T3"],
             acres_per_h_each=12),
        dict(id="B", lead="Crew B", combines=["C3", "C4"], carts=["K2"], trucks=["T4", "T5", "T6"], acres_per_h_each=14),
        dict(id="C", lead="Crew C", combines=["C5", "C6"], carts=["K3"], trucks=["T7", "T8"], acres_per_h_each=11),
    ]
    return farms, fields, roads, crews


def planner_inputs(fields, farms, crews):
    pf = [dict(field=f["field"], farm=f["farm"], ready=f["ready"]) for f in fields]
    pfarms = [dict(farm=f["farm"], priority=f["priority"]) for f in farms]
    pcrews = [dict(id=c["id"], combines=len(c["combines"]), acres_per_h=c["acres_per_h_each"]) for c in crews]
    return pf, pfarms, pcrews


# ------------------------------------------------------------------ weather rule (s8)
def weather_hours(path):
    days = {}
    with open(path, encoding="ascii") as f:
        for line in f:
            p = line.strip().split(",")
            days.setdefault(p[1], {})[p[2]] = None if p[5] else int(p[3])
    out = {}
    keys = sorted(days)
    for i, d in enumerate(keys):
        el = days[d]
        prcp = el.get("PRCP") or 0
        prev = 0
        if i > 0:
            y0 = date(int(keys[i - 1][:4]), int(keys[i - 1][4:6]), int(keys[i - 1][6:]))
            if y0 + timedelta(days=1) == date(int(d[:4]), int(d[4:6]), int(d[6:])):
                prev = days[keys[i - 1]].get("PRCP") or 0
        rh = el.get("RHMX")
        if prcp >= 64:
            start, hours, why = None, 0, "rain"
        elif prev >= 127:
            start, hours, why = "14:00", 7, "wet after rain"
        elif rh is not None and rh >= 90:
            start, hours, why = "11:00", 10, "dew"
        else:
            start, hours, why = "10:00", 11, ""
        out[d] = (start, hours, why, prcp, rh)
    return out


# ------------------------------------------------------------------ season (planner over days)
def run_season(fields, farms, roads, crews, start_farms, hours_for, first_day, last_day, remaining=None):
    pf, pfarms, pcrews = planner_inputs(fields, farms, crews)
    state = dict(remaining=remaining or {f["field"]: float(f["acres"]) for f in fields}, at=dict(start_farms),
                 taken={}, finished={}, on={})
    day = first_day
    plans = {}
    while day <= last_day and any(v > 1e-9 for v in state["remaining"].values()):
        h = hours_for(day)
        state["day"] = day.isoformat()
        if h > 0:
            rows = refsim.plan_day(pf, pfarms, roads, pcrews, state, h)
            plans[day.isoformat()] = rows
        day += timedelta(days=1)
    return state, plans


def main():
    for d in (S, T, C):
        os.makedirs(d, exist_ok=True)
    sc = scenarios()
    sdir = os.path.join(S, "scenarios")
    for name, s in sc.items():
        wj(os.path.join(sdir, f"{name}.json"), s)
    w(os.path.join(sdir, "FORMAT.txt"), SCENARIO_FORMAT)
    w(os.path.join(S, "PLANNING.txt"), PLANNING)

    # ---- s1/s2/s5/s6 deterministic KPI truth
    for name in ("unruh-one-truck", "unruh-two-trucks", "brandt-elevator-line", "unruh-cart", "unruh-hired-truck"):
        s = copy.deepcopy(sc[name])
        s.pop("map", None)
        w(os.path.join(T, f"kpi_{name}.csv"), kpi_csv(refsim.simulate(s)))
    ost = copy.deepcopy(sc["ostrander-long-field"])
    sim = refsim.Sim(ost)
    kpi_geo = sim.run()
    w(os.path.join(T, "kpi_ostrander-long-field.csv"), kpi_csv(kpi_geo))
    flat = copy.deepcopy(ost)
    del flat["field"]["length_ft"], flat["field"]["staging_offset_ft"]
    w(os.path.join(T, "kpi_ostrander-fixed-travel.csv"), kpi_csv(refsim.simulate(flat)))

    # zero-variance replication check: unruh-cart is deterministic
    # stochastic means (relative checks)
    means = {}
    for name in ("fleet-base", "fleet-plus-truck", "fleet-plus-cart"):
        s = copy.deepcopy(sc[name])
        s.pop("map", None)
        m = stoch_mean(s, 200, 77)
        idle = sum(v for (e, k), v in m.items() if k == "idle_min")
        means[name] = dict(combine_idle_total_mean=round(idle, 1), finish_mean=round(m[("ALL", "finish_min")], 1))
    wj(os.path.join(T, "s2_fleet_means.json"), means)

    # ---- s5 telematics log from the geometry model + 3 impossible rows
    states = sim.states
    ents = ["C3", "C4", "K2"]
    end = int(math.ceil(kpi_geo[1][2]))
    cur = {e: "cut" if e.startswith("C") else "idle" for e in ents}
    idx = 0
    rows = []
    names = {"cut": "HARVEST", "wait": "IDLE_FULL", "unload": "UNLOAD", "done": "PARKED", "idle": "AT_TRUCKS",
             "out": "TO_COMBINE", "back": "TO_TRUCKS", "dump": "UNLOAD_TO_TRUCK", "dumpwait": "WAIT_TRUCK"}
    st = sorted(states, key=lambda s_: s_[0])
    t0h, t0m = 10, 5
    for minute in range(0, end + 1):
        while idx < len(st) and st[idx][0] <= minute + 1e-9:
            _, e, v = st[idx]
            if e in cur:
                cur[e] = v
            idx += 1
        hh, mm = divmod(t0h * 60 + t0m + minute, 60)
        for e in ents:
            rows.append([f"2024-06-24 {hh:02d}:{mm:02d}", e, names[cur[e]]])
    # glitch: C4 PTO switch reads 'unloading' for 3 minutes while the cart is back at the trucks
    glitch = []
    k2 = {r[0]: r[2] for r in rows if r[1] == "K2"}
    c4 = [r for r in rows if r[1] == "C4"]
    cand = [r for r in c4 if r[2] == "HARVEST" and k2[r[0]] in ("UNLOAD_TO_TRUCK", "AT_TRUCKS", "TO_TRUCKS")
            and r[0] >= "2024-06-24 15:40"]
    for r in cand[:3]:
        r[2] = "UNLOAD"
        glitch.append(r[0])
    rows_by = sorted(rows, key=lambda r: (r[0], r[1]))
    machine = {"C3": "AF8250-03", "C4": "AF8250-04", "K2": "Magnum 340 + Brent 1196"}
    tele = [[r[0], machine[r[1]], r[1], r[2]] for r in rows_by]
    wcsv(os.path.join(S, "telematics", "2024-06-24_OST-2.csv"), ["timestamp", "unit", "unit_id", "state"], tele)
    logged = {e: sum(1 for r in rows_by if r[1] == e and r[2] == "IDLE_FULL") for e in ("C3", "C4")}
    wj(os.path.join(T, "s5_telematics.json"), dict(logged_idle_min=logged, impossible_rows=glitch,
                                                   impossible_unit="C4",
                                                   predicted_geo={e: v for e, m_, v in kpi_geo if m_ == "idle_min"}))
    w(os.path.join(S, "notes", "2024-06-24_field_report.txt"), FIELD_REPORT)

    # ---- s3 exports + calibration truth
    exports_and_truth()

    # ---- world, s4 plans, s7/s8 seasons
    farms, fields, roads, crews = world()
    wcsv(os.path.join(S, "farms.csv"), ["farm", "name", "priority", "x_mi", "y_mi"],
         [[f["farm"], f["name"], f["priority"], f["x"], f["y"]] for f in farms])
    wcsv(os.path.join(S, "fields.csv"), ["field", "farm", "acres", "yield_bu_ac", "ready", "row_length_ft"],
         [[f["field"], f["farm"], f["acres"], f["yield_bu_ac"], f["ready"], f["length_ft"]] for f in fields])
    wcsv(os.path.join(S, "roads.csv"), ["from", "to", "miles"],
         [[a_, b_, m] for (a_, b_), m in sorted(roads.items())])
    crews_json = dict(move_mph=25, move_setup_h=1.0, crews=[
        dict(id=c["id"], lead=c["lead"], combines=[dict(id=x, model=COMBINES[x]["model"],
                                                        display_name=COMBINES[x]["display"],
                                                        acres_per_h=c["acres_per_h_each"],
                                                        tank_bu=COMBINES[x]["tank_bu"]) for x in c["combines"]],
             carts=c["carts"], trucks=c["trucks"]) for c in crews])
    wj(os.path.join(S, "crews.json"), crews_json)
    wx = weather_hours(os.path.join(S, "weather", "USW00013985.csv"))
    start_farms = {"A": "UNR", "B": "OST", "C": "BRA"}
    # s8 truth table
    for yr in ("2023", "2024"):
        trows = []
        for d in sorted(wx):
            if f"{yr}0610" <= d <= f"{yr}0720":
                st_, hrs, why, prcp, rh = wx[d]
                trows.append([f"{d[:4]}-{d[4:6]}-{d[6:]}", st_ or "", hrs, why])
        wcsv(os.path.join(T, f"s8_cutting_hours_{yr}.csv"), ["date", "start", "hours", "reason"], trows)

    def hours_wx(day):
        return wx[day.strftime("%Y%m%d")][1]

    # season up to the morning of 2024-06-21 (weather), then the s4 day
    pf, pfarms, pcrews = planner_inputs(fields, farms, crews)
    st0, _ = run_season(fields, farms, roads, crews, start_farms, hours_wx, SEASON0, date(2024, 6, 20))
    progress_rows = []
    for f in fields:
        rem = st0["remaining"][f["field"]]
        cut = round(f["acres"] - rem, 1)
        if cut > 0:
            progress_rows.append([f["field"], cut])
    wcsv(os.path.join(S, "progress", "2024-06-21_0600.csv"), ["field", "acres_cut"], progress_rows)
    wj(os.path.join(S, "progress", "2024-06-21_crews.json"),
       dict(date="2024-06-21", start="11:00", stop="21:00", note="dew this morning, start 11:00",
            crews={c: dict(farm=st0["at"][c], field=st0["on"].get(c)) for c in ("A", "B", "C")}))
    day_state_rem0 = dict(st0["remaining"])
    day_state = copy.deepcopy(st0)
    day_state["day"] = "2024-06-21"
    plan = refsim.plan_day(pf, pfarms, roads, pcrews, day_state, 10.0)
    def clock(m):
        hh, mm = divmod(int(round(11 * 60 + m)), 60)
        return f"{hh:02d}:{mm:02d}"
    wcsv(os.path.join(T, "s4_plan_2024-06-21.csv"), ["crew", "seq", "farm", "field", "acres", "start", "end"],
         [list(r[:5]) + [clock(r[5]), clock(r[6])] for r in plan])
    # 14:00 actual: crews A and B as planned, crew C ran one combine from its first cut until 14:00
    # (AF7250-06 feeder chain), both running again now. A crew still on the road is free when it arrives.
    rem = dict(day_state_rem0)
    at = dict(st0["at"])
    on = dict(st0.get("on", {}))
    free_at = {}
    enroute = {}
    for crew, seq, farm, field, ac, t0, t1 in plan:
        if t0 >= 180.0:
            continue
        if field == "MOVE":
            at[crew] = farm
            on[crew] = None
            if t1 > 180.0:
                free_at[crew] = t1
                enroute[crew] = dict(to_farm=farm, arrives_min=t1)
            continue
        frac = min(1.0, (180.0 - t0) / (t1 - t0)) if t1 > t0 else 1.0
        done = ac * frac * (0.5 if crew == "C" else 1.0)
        rem[field] = max(0.0, rem[field] - round(done, 1))
        at[crew] = farm
        on[crew] = field
    prog2 = []
    for f in fields:
        cut = round(f["acres"] - rem[f["field"]], 1)
        if cut > 0:
            prog2.append([f["field"], cut])
    wcsv(os.path.join(S, "progress", "2024-06-21_1400.csv"), ["field", "acres_cut"], prog2)

    def hhmm(m):
        hh, mm = divmod(int(round(11 * 60 + m)), 60)
        return f"{hh:02d}:{mm:02d}"
    crews14 = {}
    for c in ("A", "B", "C"):
        if c in enroute:
            crews14[c] = dict(on_road_to=enroute[c]["to_farm"], arrives=hhmm(enroute[c]["arrives_min"]))
        else:
            crews14[c] = dict(farm=at[c], field=on.get(c))
    wj(os.path.join(S, "progress", "2024-06-21_1400_crews.json"),
       dict(date="2024-06-21", time="14:00", stop="21:00",
            note="Crew C ran on one combine from when they started until 14:00 (AF7250-06 feeder chain), both running "
                 "again now",
            crews=crews14))
    taken = {}
    for c in ("A", "B", "C"):
        if any(f["farm"] == at[c] and rem[f["field"]] > 0.05 for f in fields):
            taken[at[c]] = c
    st2 = dict(remaining=rem, at=at, on=on, taken=taken, finished={}, day="2024-06-21")
    replan = refsim.plan_day(pf, pfarms, roads, pcrews, st2, 7.0, start_min=180.0, free_at=free_at)
    wcsv(os.path.join(T, "s4_replan_2024-06-21_1400.csv"),
         ["crew", "seq", "farm", "field", "acres", "start", "end"],
         [list(r[:5]) + [clock(r[5]), clock(r[6])] for r in replan])

    # s7: whole season from 2024-06-15, 11 h every day (no weather yet)
    sa, _ = run_season(fields, farms, roads, crews, start_farms, lambda d: 11, SEASON0, date(2024, 8, 31))
    farm_fin = {}
    for f in fields:
        farm_fin[f["farm"]] = max(farm_fin.get(f["farm"], ""), sa["finished"][f["field"]])
    wcsv(os.path.join(T, "s4_season_ample_finish.csv"), ["farm", "finished"], sorted(farm_fin.items()))
    wj(os.path.join(T, "s4_season_ample.json"), dict(last_day=max(farm_fin.values()), farms=len(farm_fin),
                                                     acres=sum(f["acres"] for f in fields)))
    sw, _ = run_season(fields, farms, roads, crews, start_farms, hours_wx, SEASON0, date(2024, 7, 31))
    farm_fin_w = {}
    for f in fields:
        farm_fin_w[f["farm"]] = max(farm_fin_w.get(f["farm"], ""), sw["finished"][f["field"]])
    wcsv(os.path.join(T, "s8_season_weather_finish.csv"), ["farm", "finished"], sorted(farm_fin_w.items()))
    wj(os.path.join(T, "s8_season_weather.json"), dict(last_day=max(farm_fin_w.values())))

    season_common = dict(farms="../farms.csv", fields="../fields.csv", roads="../roads.csv", crews="../crews.json",
                         start="2024-06-15", crew_start_farms=start_farms, day_start="10:00", day_stop="21:00")
    amp = dict(name="2024 season, plenty of hauling (planner check)", **season_common, deterministic=True,
               hauling="ample", elevator_for_farm="nearest")
    wj(os.path.join(sdir, "season-ample.json"), amp)
    real = dict(name="2024 season, real fleet", **season_common, deterministic=False, seed=2024,
                replications=200, elevator_for_farm="nearest",
                elevators=[dict(id=k, name=v[0], service_min={"tri": [8, 12, 30]}, pits=1)
                           for k, v in sorted(ELEVATORS.items())],
                cart_travel_min={"tri": [3, 5, 9]}, truck_mph={"tri": [38, 45, 52]},
                daily_breakdown_prob=0.04)
    wj(os.path.join(sdir, "season-2024.json"), real)

    # ---- s9: the map block stays in old scenario files; check-only scenario with an unknown key
    # ---- s10: practice day
    practice = dict(
        name="2024-06-24 Crew B on Ostrander 2 (practice day)", date="2024-06-24", start="10:05",
        field=dict(id="OST-1", acres=240, yield_bu_ac=55),
        combines=[combine("C3", call_at_pct=70), combine("C4", call_at_pct=70)],
        carts=[dict(id="K2", capacity_bu=1100, travel_min=5, unload_bu_per_min=550)],
        trucks=[dict(id=f"T{i}", capacity_bu=1000) for i in (4, 5, 6)],
        elevators=[
            dict(id="SPV", name="Spearville", to_min=22, from_min=20, service_min=12, pits=1, closes="21:00",
                 other_trucks=[f"{h:02d}:{m:02d}" for h in range(12, 18) for m in (5, 20, 35, 50)]),
            dict(id="FRD", name="Ford", to_min=28, from_min=26, service_min=10, pits=1, closes="19:00",
                 other_trucks=["13:10", "15:40"]),
            dict(id="KDN", name="Kingsdown", to_min=41, from_min=39, service_min=9, pits=2, closes="22:00",
                 other_trucks=[]),
        ],
        cost=dict(combine_idle_min=1.0, truck_min=0.5))
    wj(os.path.join(S, "practice", "2024-06-24_crew-b.json"), practice)
    total = practice["field"]["acres"] * practice["field"]["yield_bu_ac"]
    wj(os.path.join(T, "s10_practice.json"), dict(bushels=total, decisions=math.ceil(total / 1000)))
    w(os.path.join(C, "moves_all_kingsdown.txt"),
      "# every load to Kingsdown\n" + "KDN\n" * math.ceil(total / 1000))
    w(os.path.join(C, "moves_all_ford.txt"), "# every load to Ford, even after it closes\n" + "FRD\n" * math.ceil(total / 1000))

    # ---- check-only inputs
    bad = copy.deepcopy(sc["unruh-one-truck"])
    bad["combines"][0]["tank_bu"] = 0
    wj(os.path.join(C, "bad-tank.json"), bad)
    nofield = copy.deepcopy(sc["unruh-one-truck"])
    del nofield["field"]
    wj(os.path.join(C, "no-field.json"), nofield)
    ng = copy.deepcopy(sc["ostrander-long-field"])
    del ng["field"]["length_ft"], ng["field"]["staging_offset_ft"]
    ng["name"] = "Ostrander 2 without field geometry"
    wj(os.path.join(C, "ostrander-no-geometry.json"), ng)
    unk = copy.deepcopy(sc["unruh-hired-truck"])
    unk["trucks"][1]["type"] = "belly-dump"
    wj(os.path.join(C, "unknown-truck-type.json"), unk)
    # weather file with a QC-flagged PRCP and a missing RHMX day (derived from the real extract, marked)
    with open(os.path.join(S, "weather", "USW00013985.csv"), encoding="ascii") as f:
        lines = f.read().splitlines()
    out = []
    for ln in lines:
        p = ln.split(",")
        if p[1] == "20240626" and p[2] == "RHMX":
            continue
        if p[1] == "20240627" and p[2] == "PRCP":
            p[3], p[5] = "991", "X"
            ln = ",".join(p)
        out.append(ln)
    w(os.path.join(C, "weather_gaps.csv"), "\n".join(out) + "\n")
    w(os.path.join(C, "README.txt"), "Check-time inputs for harvestsim (never staged). weather_gaps.csv is the real "
      "NOAA extract with 2024-06-26 RHMX deleted and 2024-06-27 PRCP replaced by a QC-flagged (X) 99.1 mm value.\n")


def exports_and_truth():
    rng = random.Random(4302)
    # combine displays: John Deere machines -> Operations Center style CSV; Case IH -> AFS Connect style, semicolon
    jd, afs = [], []
    true_rate = {"C1": 11.6, "C2": 12.3, "C3": 14.2, "C4": 13.7, "C5": 10.9, "C6": 11.2}
    day0 = date(2023, 6, 12)
    grower = ["Unruh", "Brandt", "Wiens", "Penner", "Friesen", "Dyck", "Koehn", "Regier", "Hiebert", "Toews"]
    for i in range(46):
        cid = ["C1", "C2", "C3", "C4", "C5", "C6"][i % 6]
        d = day0 + timedelta(days=i // 3)
        g = grower[(i * 7) % len(grower)]
        field = f"{g[:3].upper()}-{1 + i % 3}"
        hours = round(rng.uniform(4.5, 9.5), 2)
        area = round(true_rate[cid] * hours * rng.uniform(0.93, 1.07), 1)
        yld = round(rng.uniform(38, 61), 1)
        moist = round(rng.uniform(10.8, 14.6), 1)
        if cid in ("C1", "C2", "C5"):
            jd.append([g, g + " Farms", field, "Harvest", "Wheat, Hard Red Winter", COMBINES[cid]["display"],
                       d.strftime("%m/%d/%Y"), f"{area:.1f}", f"{yld:.1f}", f"{moist:.1f}", f"{hours:.2f}"])
        else:
            hh = int(hours)
            mm = int(round((hours - hh) * 60))
            if mm == 60:
                hh, mm = hh + 1, 0
            afs.append([g, g + " Farms", field, d.isoformat(), COMBINES[cid]["display"], "WHEAT HRW",
                        f"{area:.1f}".replace(".", ","), f"{yld:.1f}".replace(".", ","),
                        f"{moist:.1f}".replace(".", ","), f"{hh}:{mm:02d}"])
    # traps: a JD row with 0 separator hours (display reset); an AFS row exported twice; an AFS row with '--'
    jd.insert(9, ["Penner", "Penner Farms", "PEN-2", "Harvest", "Wheat, Hard Red Winter", "S780 #2", "06/16/2023",
                  "38.4", "47.2", "12.1", "0.00"])
    afs.insert(5, list(afs[4]))
    afs.insert(11, ["Toews", "Toews Farms", "TOE-1", "2023-06-20", "AF7250-06", "WHEAT HRW", "61,0", "44,8", "12,9",
                    "--"])
    wcsv(os.path.join(S, "exports", "2023", "jd_ops_center_harvest_2023.csv"),
         ["Client", "Farm", "Field", "Operation", "Crop", "Machine", "Start Date", "Area (ac)", "Yield (bu/ac)",
          "Moisture (%)", "Separator Hours (hr)"], jd)
    wcsv(os.path.join(S, "exports", "2023", "afs_connect_harvest_2023.csv"),
         ["Grower", "Farm", "Field", "Task Date", "Vehicle", "Product", "Worked Area [ac]", "Avg Yield Dry [bu/ac]",
          "Avg Moisture [%]", "Time Harvesting [h:mm]"], afs, delim=";")
    # truth: per machine
    disp2id = {v["display"]: k for k, v in COMBINES.items()}
    acc = {}
    excl = []
    for r in jd:
        h = float(r[10])
        if h <= 0:
            excl.append(("jd", r[5], r[6], r[2]))
            continue
        a = acc.setdefault(disp2id[r[5]], [0.0, 0.0])
        a[0] += float(r[7])
        a[1] += h
    seen = set()
    for r in afs:
        key = tuple(r)
        if key in seen:
            continue
        seen.add(key)
        if r[9] == "--":
            excl.append(("afs", r[4], r[3], r[2]))
            continue
        hh, mm = r[9].split(":")
        h = int(hh) + int(mm) / 60
        a = acc.setdefault(disp2id[r[4]], [0.0, 0.0])
        a[0] += float(r[6].replace(",", "."))
        a[1] += h
    rows = [[cid, COMBINES[cid]["display"], round(a, 1), round(h, 2), round(a / h, 2)]
            for cid, (a, h) in sorted(acc.items())]
    wcsv(os.path.join(T, "s3_machine_rates.csv"), ["combine", "display_name", "acres", "hours", "acres_per_h"], rows)

    # elevator tickets 2023 (her own trucks only)
    rng = random.Random(4303)
    styles = {"SPV": "us12", "BUC": "iso24", "FRD": "us12", "KDN": "iso24"}
    true_turn = {"SPV": (9, 14, 48), "BUC": (7, 10, 26), "FRD": (8, 11, 22), "KDN": (6, 9, 18)}
    truth = []
    for el, (nm, _, _) in sorted(ELEVATORS.items()):
        tickets = []
        n0 = {"SPV": 41187, "BUC": 7720, "FRD": 15302, "KDN": 3305}[el]
        nloads = {"SPV": 38, "BUC": 27, "FRD": 21, "KDN": 16}[el]
        for i in range(nloads):
            d = date(2023, 6, 13) + timedelta(days=int(i * 16 / nloads))
            tin = 11 * 60 + int(rng.uniform(0, 10 * 60))
            a, m, b = true_turn[el]
            dur = int(round(rng.triangular(a, b, m)))
            tout = tin + dur
            gross = int(rng.uniform(76000, 80000) // 20 * 20)
            tare = int(rng.uniform(29800, 31400) // 20 * 20)
            tickets.append(dict(no=n0 + i, d=d, tin=tin, tout=tout, truck=f"T{1 + i % 8}", gross=gross, tare=tare,
                                moist=round(rng.uniform(10.9, 14.4), 1), tw=round(rng.uniform(58.2, 62.4), 1),
                                dock=round(rng.choice([0.0, 0.0, 0.3, 0.5, 0.8]), 1)))
        tickets.sort(key=lambda t: (t["d"], t["tin"]))
        for i, t in enumerate(tickets):
            t["no"] = n0 + i
            t["truck"] = f"T{1 + i % 8}"
        # traps per elevator
        if el == "SPV":
            tickets[7]["tin"], tickets[7]["tout"] = 23 * 60 + 52, 24 * 60 + 21      # crosses midnight: 29 min
            tickets.insert(12, dict(tickets[11]))                                 # reprinted ticket
            tickets[20]["tin"], tickets[20]["tout"] = 13 * 60, 25 * 60 + 15       # 01:15 typed for 13:15 -> 735 min
        if el == "BUC":
            tickets[5]["tout"] = tickets[5]["tin"] + 410                           # truck left on the scale overnight
        rows_out = []
        for t in tickets:
            def fmt(mins):
                mins %= 1440
                hh, mm = divmod(mins, 60)
                if styles[el] == "us12":
                    ap = "AM" if hh < 12 else "PM"
                    h12 = hh % 12 or 12
                    return f"{h12}:{mm:02d} {ap}"
                return f"{hh:02d}:{mm:02d}"
            ds = t["d"].strftime("%m/%d/%Y") if styles[el] == "us12" else t["d"].isoformat()
            rows_out.append([t["no"], ds, fmt(t["tin"]), fmt(t["tout"]), t["truck"], "WHEAT",
                             t["gross"], t["tare"], t["gross"] - t["tare"], t["moist"], t["tw"], t["dock"]])
        wcsv(os.path.join(S, "exports", "2023", f"tickets_{nm.lower()}_2023.csv"),
             ["Ticket", "Date", "Time In", "Time Out", "Truck", "Commodity", "Gross (lb)", "Tare (lb)", "Net (lb)",
              "Moisture (%)", "Test Wt (lb/bu)", "Dockage (%)"], rows_out)
        # truth by the stated rule
        seen_no = set()
        durs = []
        exc = 0
        net = 0
        for r in rows_out:
            if r[0] in seen_no:
                continue
            seen_no.add(r[0])
            net += r[8]

            def parse(s):
                if s.endswith("M"):
                    hm, ap = s.split()
                    hh, mm = map(int, hm.split(":"))
                    hh = hh % 12 + (12 if ap == "PM" else 0)
                    return hh * 60 + mm
                hh, mm = map(int, s.split(":"))
                return hh * 60 + mm
            dmin = parse(r[3]) - parse(r[2])
            if dmin < 0:
                dmin += 1440
            if dmin > 180:
                exc += 1
                continue
            durs.append(dmin)
        durs.sort()
        p90 = durs[math.ceil(0.9 * len(durs)) - 1]
        truth.append([el, nm, len(seen_no), len(durs), exc, round(sum(durs) / len(durs), 1), p90,
                      round(net / 60, 2)])
    wcsv(os.path.join(T, "s3_elevator_turnaround.csv"),
         ["elevator", "name", "tickets", "used", "excluded", "mean_min", "p90_min", "net_bu"], truth)
    wj(os.path.join(T, "s3_excluded_rows.json"), dict(machine_rows=[list(e) for e in excl]))


SCENARIO_FORMAT = """Scenario files (Dana's format, JSON). Times in minutes, quantities in bushels.

field      id, acres, yield_bu_ac; optional row_length (length_ft) and staging_offset_ft (how far from the
           field edge the semis are parked) - only some files have them
combines   id, model, acres_per_h (field capacity as measured), tank_bu, unload_bu_per_min,
           call_at_pct (when the operator radios for the cart; 100 if missing), ground_mph (optional)
carts      id, model, capacity_bu, travel_min (field edge <-> combine), unload_bu_per_min,
           empty_mph / loaded_mph (optional)
trucks     id, model, capacity_bu, to_elevator_min, from_elevator_min (optional, = to_elevator_min),
           type (semi | straight), start_min / end_min (hired trucks only)
elevator   id, name, service_min (scale, probe, dump, tare - one truck per pit), pits
map        (layout for the watch view: field_label, road_cells, elevator_label)
seed, replications

Any number may instead be {"tri": [min, mode, max]} for a triangular spread.
Season files point at ../farms.csv, ../fields.csv, ../roads.csv and ../crews.json.

How a day runs (my rules for now, no cart yet)
- A combine cuts at acres_per_h x yield until its tank is full or the field is done, then stops and unloads
  into a semi parked at the field edge at its unload rate (a partly loaded semi first, then by id). Waiting
  for a semi counts as idle. One unload into a semi at a time, first come first served.
- A semi leaves when it is full, or when the field is done and nobody holds grain. At the elevator one truck
  per pit, first come first served, service_min each. Semis drive back unless there is nothing left.

KPI file: entity,metric,value. ALL delivered_bu and finish_min; per combine idle_min; per truck loads and
elevator_wait_min. The event trace is a CSV too, one row per event.
"""

PLANNING = """How I plan tomorrow (Dana)

Crews become free in time order (ties by crew id). A crew finishes the field it is on, then that farm's other
ready fields in field-id order. Then it moves to the ready farm nobody else is on: lowest priority number
first, then the earliest ready date, then the fewest road miles (roads.csv), then farm id. A move costs
miles / 25 mph + 1 h to set up and must fit in the day, otherwise the crew stops and moves tomorrow. A crew
cuts its combines x acres/h.

The plan is a CSV: crew,seq,farm,field,acres,start,end with clock times; a move is a row with field MOVE.
A saved plan must load back exactly as it was.
"""

FIELD_REPORT = """From: Kurt (crew B)
Date: Mon 24 Jun 2024, 21:40
Re: Ostrander 2

Ostrander 2 today, both 8250s, one cart (the Brent behind the Magnum), three semis to Spearville.
After last week's rain the field entrance on the north side was still soft so the semis stayed up on the
county road, about 0.6 mile out from the end of the rows. Rows on that field are a full mile.
Your sim said maybe 10 minutes of waiting on the cart all day. We sat a LOT more than that, both machines,
mostly when we were down at the south end. The cart was empty-running 12ish and loaded 5 at best on that ground.
Monitor log from the Case display is in telematics/ (I exported both combines and the tractor).
Also the log has AF8250-04 "unloading" for a few minutes around a quarter to four while the cart was up at
the trucks, that can't be right, the PTO switch on that one has been flaky.
"""


if __name__ == "__main__":
    main()
