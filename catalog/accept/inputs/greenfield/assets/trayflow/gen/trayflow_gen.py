#!/usr/bin/env python3
"""Generate Rhys's sterile/ folder, the check-only inputs and the truth for trayflow.

Deterministic (random.Random seeds below), Python stdlib only. Run from the assets folder:
    python3 -I gen/trayflow_gen.py --out samples --truth truth --check-inputs check_inputs
All sites, people, suppliers and sets are fictional. Planned lists hold scheduling data only (no patients).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim  # noqa: E402
from sim import fmt, tmin, day_min  # noqa: E402

D1, D0 = "2026-03-11", "2026-03-10"
D2, D2P = "2026-03-18", "2026-03-17"
DT = "2026-04-22"   # tender sample day
DTP = "2026-04-21"

# ----------------------------------------------------------------------------------------------- catalogue
# code, description, specialty, owner, owned, wash_units, steri_units, pack_minutes, mass_kg
TRAYS = [
    ("GEN-LAP-MAJ", "Major laparotomy set", "General surgery", "NGH", 8, 2, 2, 22, 9.6),
    ("GEN-LAP-MIN", "Minor general set", "General surgery", "NGH", 16, 1, 1, 12, 4.1),
    ("GEN-LAPAROSCOPY", "Laparoscopic cholecystectomy set", "General surgery", "NGH", 8, 1, 1, 18, 5.2),
    ("GEN-SCOPE-ACC", "Laparoscopic accessories tray", "General surgery", "NGH", 10, 1, 1, 10, 2.9),
    ("GEN-HERNIA", "Open hernia set", "General surgery", "NGH", 7, 1, 1, 12, 3.8),
    ("GEN-BOWEL", "Bowel resection supplementary", "General surgery", "NGH", 4, 1, 1, 15, 6.3),
    ("GEN-RETRACT", "Self-retaining retractor tray", "General surgery", "NGH", 6, 2, 1, 14, 8.4),
    ("GYN-HYST", "Abdominal hysterectomy set", "Gynaecology", "NGH", 5, 1, 1, 16, 6.1),
    ("GYN-DC", "Dilatation and curettage set", "Gynaecology", "NGH", 10, 1, 1, 8, 2.2),
    ("GYN-HSC", "Operative hysteroscopy set", "Gynaecology", "NGH", 6, 1, 1, 14, 3.0),
    ("URO-TURP", "Resectoscope set", "Urology", "NGH", 5, 1, 1, 20, 3.5),
    ("URO-CYSTO", "Rigid cystoscopy set", "Urology", "NGH", 8, 1, 1, 12, 2.6),
    ("ENT-TONS", "Tonsillectomy set", "ENT", "NGH", 8, 1, 1, 12, 2.8),
    ("ENT-SINUS", "Endoscopic sinus set", "ENT", "NGH", 4, 1, 1, 20, 3.9),
    ("OPH-CATARACT", "Phaco cataract set", "Ophthalmology", "NGH", 10, 1, 1, 18, 1.6),
    ("OPH-VR", "Vitreoretinal set", "Ophthalmology", "NGH", 3, 1, 1, 22, 2.0),
    ("OPH-OCULO", "Oculoplastics set", "Ophthalmology", "NGH", 4, 1, 1, 14, 1.9),
    ("ORTH-HIP-PRIM", "Primary hip instrument set", "Orthopaedics", "CVO", 6, 2, 2, 40, 11.8),
    ("ORTH-HIP-ACET", "Acetabular reamer set", "Orthopaedics", "CVO", 6, 2, 2, 30, 10.4),
    ("ORTH-KNEE-PRIM", "Primary knee instrument set", "Orthopaedics", "CVO", 6, 2, 2, 45, 12.6),
    ("ORTH-KNEE-TRIAL", "Knee trial components", "Orthopaedics", "CVO", 6, 1, 1, 25, 7.2),
    ("ORTH-BASIC", "Basic orthopaedic set", "Orthopaedics", "CVO", 14, 1, 1, 20, 6.0),
    ("ORTH-POWER", "Power tool tray", "Orthopaedics", "CVO", 9, 1, 1, 12, 5.5),
    ("ORTH-SMALLFRAG", "Small fragment set", "Orthopaedics", "CVO", 4, 2, 1, 35, 8.9),
    ("ORTH-HAND", "Hand surgery set", "Orthopaedics", "CVO", 5, 1, 1, 18, 3.4),
    ("ORTH-ARTHRO", "Arthroscopy set", "Orthopaedics", "CVO", 7, 1, 1, 20, 4.0),
    ("ORTH-SPINE", "Lumbar spine set", "Orthopaedics", "CVO", 3, 2, 2, 45, 13.1),
]
KESTREL_TRAYS = [
    ("KDS-CATARACT", "Phaco cataract set (Kestrel)", "Ophthalmology", "KDS", 6, 1, 1, 18, 1.6),
    ("KDS-MINOR", "Minor operations set (Kestrel)", "General surgery", "KDS", 6, 1, 1, 10, 2.4),
    ("KDS-HAND", "Hand surgery set (Kestrel)", "Orthopaedics", "KDS", 3, 1, 1, 16, 3.3),
    ("KDS-HERNIA", "Hernia set (Kestrel)", "General surgery", "KDS", 3, 1, 1, 12, 3.7),
]
GROUP = {"General surgery": "general", "Gynaecology": "general", "Urology": "general", "ENT": "general",
         "Ophthalmology": "ophthalmic", "Orthopaedics": "orthopaedic"}

# procedure code, name, minutes, [(tray, qty)]
PROCS = [
    ("LAP-CHOLE", "Laparoscopic cholecystectomy", 75, [("GEN-LAPAROSCOPY", 1), ("GEN-SCOPE-ACC", 1), ("GEN-LAP-MIN", 1)]),
    ("HERNIA-ING", "Open inguinal hernia repair", 60, [("GEN-HERNIA", 1)]),
    ("HERNIA-TEP", "Laparoscopic (TEP) hernia repair", 75, [("GEN-LAPAROSCOPY", 1), ("GEN-SCOPE-ACC", 1)]),
    ("LAPAROTOMY", "Laparotomy", 150, [("GEN-LAP-MAJ", 1), ("GEN-RETRACT", 1)]),
    ("HEMICOL-R", "Right hemicolectomy", 180, [("GEN-LAP-MAJ", 1), ("GEN-BOWEL", 1), ("GEN-RETRACT", 1)]),
    ("EXC-LESION", "Excision of skin lesion", 30, [("GEN-LAP-MIN", 1)]),
    ("TAH", "Total abdominal hysterectomy", 120, [("GYN-HYST", 1), ("GEN-RETRACT", 1), ("GEN-LAP-MIN", 1)]),
    ("ERPC", "Evacuation of retained products", 30, [("GYN-DC", 1)]),
    ("HSC-OP", "Operative hysteroscopy", 40, [("GYN-HSC", 1), ("GYN-DC", 1)]),
    ("TURP", "Transurethral resection of prostate", 75, [("URO-TURP", 1), ("URO-CYSTO", 1)]),
    ("CYSTO-RIG", "Rigid cystoscopy", 30, [("URO-CYSTO", 1)]),
    ("TONSIL", "Tonsillectomy", 45, [("ENT-TONS", 1)]),
    ("FESS", "Functional endoscopic sinus surgery", 90, [("ENT-SINUS", 1)]),
    ("PHACO", "Phacoemulsification of cataract", 25, [("OPH-CATARACT", 1)]),
    ("PPV", "Pars plana vitrectomy", 90, [("OPH-VR", 1), ("OPH-CATARACT", 1)]),
    ("BLEPH", "Upper lid blepharoplasty", 60, [("OPH-OCULO", 1)]),
    ("THR", "Primary total hip replacement", 100, [("ORTH-HIP-PRIM", 1), ("ORTH-HIP-ACET", 1), ("ORTH-BASIC", 1), ("ORTH-POWER", 1)]),
    ("TKR", "Primary total knee replacement", 110, [("ORTH-KNEE-PRIM", 1), ("ORTH-KNEE-TRIAL", 1), ("ORTH-BASIC", 1), ("ORTH-POWER", 1)]),
    ("ARTHRO-KNEE", "Knee arthroscopy", 45, [("ORTH-ARTHRO", 1)]),
    ("ACL", "ACL reconstruction", 90, [("ORTH-ARTHRO", 1), ("ORTH-BASIC", 1), ("ORTH-POWER", 1)]),
    ("CTD", "Carpal tunnel decompression", 25, [("ORTH-HAND", 1)]),
    ("ORIF-WRIST", "ORIF distal radius", 75, [("ORTH-SMALLFRAG", 1), ("ORTH-BASIC", 1), ("ORTH-POWER", 1)]),
    ("DECOMP-L", "Lumbar decompression", 150, [("ORTH-SPINE", 1), ("ORTH-BASIC", 2)]),
    ("REV-THR", "Revision total hip replacement", 180, [("ORTH-HIP-PRIM", 1), ("ORTH-BASIC", 1), ("ORTH-POWER", 1)]),
]
KESTREL_PROCS = [
    ("KDS-PHACO", "Phacoemulsification of cataract", 25, [("KDS-CATARACT", 1)]),
    ("KDS-LESION", "Excision of skin lesion", 30, [("KDS-MINOR", 1)]),
    ("KDS-CTD", "Carpal tunnel decompression", 25, [("KDS-HAND", 1)]),
    ("KDS-TRIGGER", "Trigger finger release", 20, [("KDS-HAND", 1)]),
    ("KDS-HERNIA", "Open inguinal hernia repair", 60, [("KDS-HERNIA", 1), ("KDS-MINOR", 1)]),
]

SITES_S1 = [("NGH", "Northgate General Hospital", 45, 30, "05:30 10:30 12:30", ""),
            ("CVO", "Calder Vale Orthopaedic Centre", 60, 20, "06:00 11:45", "")]
SITE_KDS = ("KDS", "Kestrel Day Surgery Unit", 30, 25, "06:45 16:00", "12:00 20:30")

WASHERS = [("WD1", "washer-disinfector", "Getinge 46-series", 8, 55, ""), ("WD2", "washer-disinfector", "Getinge 46-series", 8, 55, ""),
           ("WD3", "washer-disinfector", "Getinge 46-series", 8, 55, ""), ("WD4", "washer-disinfector", "Steelco DS 1000", 8, 55, "")]
STERIS = [("ST1", "steam steriliser", "Getinge GSS67 (10 STU)", 10, 70, ""),
          ("ST2", "steam steriliser", "Getinge GSS67 (10 STU)", 10, 70, ""),
          ("ST3", "steam steriliser", "Getinge GSS67 (10 STU), extended-dry program P7", 10, 70, "85")]

FIRST = ["Aled", "Bethan", "Callum", "Dawn", "Eilidh", "Femi", "Gareth", "Hannah", "Imran", "Jodie", "Kasia", "Lewis",
         "Marta", "Niall", "Oksana", "Priya", "Rory", "Sian", "Tomasz", "Una", "Vikram", "Wendy", "Yusuf", "Zara",
         "Bryony", "Ciaran", "Delyth", "Emeka", "Ffion", "Grzegorz", "Heledd", "Idris", "Joanna", "Kofi", "Lowri",
         "Mihai", "Nerys", "Osian", "Paulina", "Rhiannon", "Stefan", "Tegan", "Uzma", "Viktor", "Wiktoria"]
LAST = ["Ap Rhys", "Brennan", "Cadogan", "Dufek", "Evans-Roe", "Forde", "Gwilt", "Hask", "Ilunga", "Jarvie", "Kowal",
        "Lusk", "Maddox", "Nowicki", "Okoro", "Pryce", "Quayle", "Rudd", "Szabo", "Treharne", "Vass", "Wyn", "Yeates"]


def w_csv(path, header, rows, delim=",", crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    buf = io.StringIO()
    wr = csv.writer(buf, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
    wr.writerow(header)
    for r in rows:
        wr.writerow(r)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


def w_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def w_json(path, obj):
    w_text(path, json.dumps(obj, indent=1, sort_keys=True) + "\n")


def hhmm(m):
    return fmt(m)[11:]


# ----------------------------------------------------------------------------------------------- lists
NGH_SESSIONS = {  # theatre -> (AM procedures, PM procedures)
    "TH1": (["LAP-CHOLE", "LAP-CHOLE", "HERNIA-ING"], ["HEMICOL-R"]),
    "TH2": (["HERNIA-TEP", "LAP-CHOLE", "EXC-LESION", "EXC-LESION"], ["LAPAROTOMY", "HERNIA-ING"]),
    "TH3": (["TAH", "ERPC"], ["HSC-OP", "HSC-OP", "ERPC", "ERPC"]),
    "TH4": (["TURP", "CYSTO-RIG", "CYSTO-RIG"], ["TURP", "TURP"]),
    "TH5": (["TONSIL", "TONSIL", "TONSIL", "FESS"], ["FESS", "TONSIL", "TONSIL"]),
    "TH6": (["PHACO"] * 7, ["PHACO"] * 5 + ["BLEPH"]),
    "TH7": (["PPV", "PPV"], ["BLEPH", "BLEPH", "PHACO"]),
    "TH8": (["LAPAROTOMY", "EXC-LESION"], ["TAH", "ERPC"]),
}
CVO_SESSIONS = {  # all-day lists 08:30-17:30
    "A": ["THR", "THR", "THR", "TKR"],
    "B": ["TKR", "TKR", "TKR", "ACL"],
    "C": ["ARTHRO-KNEE", "ARTHRO-KNEE", "ACL", "ORIF-WRIST", "ARTHRO-KNEE", "ORIF-WRIST"],
    "D": ["THR", "DECOMP-L", "CTD", "CTD", "CTD"],
}
PMIN = {p[0]: p[2] for p in PROCS + KESTREL_PROCS}
PTRAYS = {p[0]: p[3] for p in PROCS + KESTREL_PROCS}


def ngh_cases(date, sessions, rng, ref0, extra_unknown=False):
    rows, cases = [], []
    ref = ref0
    for th, (am, pm) in sorted(sessions.items()):
        for sess, procs, start in (("AM", am, "08:00"), ("PM", pm, "13:30")):
            t = day_min(date, start)
            for i, p in enumerate(procs):
                ref += rng.randint(3, 17)
                cref = f"NG{ref:06d}"
                rows.append([date, th, sess, hhmm(t), i + 1, p, PROC_NAME[p], cref])
                cases.append(dict(case_ref=cref, site="NGH", start=t, end=None, trays=PTRAYS[p]))
                t += PMIN[p] + 20
    if extra_unknown:
        # a procedure code the mapping does not know yet (new sinus revision code) -> reported, not planned
        ref += 11
        pos = max(i for i, r in enumerate(rows) if r[1] == "TH5") + 1
        rows.insert(pos, [date, "TH5", "PM", hhmm(day_min(date, "16:40")), 4, "FESS-REV",
                         "Revision endoscopic sinus surgery", f"NG{ref:06d}"])
    return rows, cases


def cvo_cases(date, sessions, rng, ref0, cancelled_at=None):
    rows, cases = [], []
    ref = ref0
    d, m, y = date[8:10], date[5:7], date[0:4]
    for th, procs in sorted(sessions.items()):
        t = day_min(date, "08:30")
        for i, p in enumerate(procs):
            ref += rng.randint(2, 9)
            bno = f"CV-{ref:05d}"
            status = "Booked"
            if cancelled_at and (th, i) == cancelled_at:
                status = "CANCELLED"
            rows.append([f"{d}/{m}/{y}", f"Theatre {th}", hhmm(t).replace(":", ""), p + "  ", PROC_NAME[p].upper(), bno,
                         status])
            if status == "Booked":
                cases.append(dict(case_ref=bno, site="CVO", start=t, end=None, trays=PTRAYS[p]))
            t += PMIN[p] + 30
    return rows, cases


PROC_NAME = {p[0]: p[1] for p in PROCS + KESTREL_PROCS}


def kds_cases(date, rng, ref0):
    am = ["KDS-PHACO"] * 5 + ["KDS-LESION"]
    am2 = ["KDS-CTD", "KDS-TRIGGER", "KDS-CTD", "KDS-LESION"]
    pm = ["KDS-PHACO"] * 6 + ["KDS-LESION"]
    pm2 = ["KDS-CTD", "KDS-CTD", "KDS-TRIGGER", "KDS-HERNIA", "KDS-HERNIA"]
    rows, cases = [], []
    ref = ref0
    for room, sess, procs, start in (("Room 1", "AM", am, "08:00"), ("Room 2", "AM", am2, "08:15"),
                                     ("Room 1", "EVE", pm, "17:30"), ("Room 2", "EVE", pm2, "17:30")):
        t = day_min(date, start)
        for p in procs:
            ref += rng.randint(1, 5)
            cref = f"K{ref:05d}"
            end = t + PMIN[p]
            rows.append([cref, date, room, sess, hhmm(t), hhmm(end), p, PROC_NAME[p]])
            cases.append(dict(case_ref=cref, site="KDS", start=t, end=end, trays=PTRAYS[p]))
            t = end + 10
    return rows, cases


# ----------------------------------------------------------------------------------------------- sets
def set_id(code, n):
    return f"{code}/{n:02d}"


def returns_and_shelf(types_rows, day_prev, rng, collections, repair=(), heavy_use=None):
    """Sets in use on day_prev come back at the collection times; the rest are on the shelf at 12:00."""
    ret, shelf = [], []
    for code, _d, _s, owner, owned, *_ in types_rows:
        n_out = heavy_use.get(code) if heavy_use and code in heavy_use else max(1, round(owned * rng.uniform(0.45, 0.8)))
        ids = [set_id(code, i + 1) for i in range(owned)]
        rng.shuffle(ids)
        rep = [i for i in ids if i in repair]
        ids = [i for i in ids if i not in repair]
        out, rest = ids[:n_out], ids[n_out:]
        for sid in out:
            ct = rng.choice(collections[owner])
            ret.append((day_min(day_prev, ct[0]) + ct[1] + rng.choice([0, 0, 5, 10]), sid, code, owner))
        shelf += [(sid, code, owner) for sid in rest]
    ret.sort()
    shelf.sort()
    return ret, shelf


def roster(date, next_date, rng, plan):
    """plan: list of (shift, n, competency mixes). Returns rows code,name,shift,start,end,competencies."""
    rows, k = [], 0
    names = list(zip(FIRST, [LAST[i % len(LAST)] for i in range(len(FIRST))]))
    for shift, start, end, mixes in plan:
        for comp in mixes:
            k += 1
            code = f"T{k:02d}"
            fn, ln = names[(k * 7) % len(names)]
            rows.append([code, f"{fn} {ln}", shift, start, end, ";".join(comp)])
    return rows


def packers_from_roster(rows):
    out = []
    for code, _n, _sh, a, b, comp in rows:
        out.append((code, tmin(a), tmin(b), frozenset(comp.split(";"))))
    return out


def types_dict(rows, with_mass):
    return {r[0]: dict(wu=r[5], su=r[6], pack=r[7], group=GROUP[r[2]], mass=r[8] if with_mass else None) for r in rows}


def sites_dict(rows, date):
    out = {}
    for code, _n, setup, travel, vans, cols in rows:
        out[code] = dict(setup=setup, travel=travel, vans=[day_min(date, v) for v in vans.split()],
                         collections=[day_min(date, c) for c in cols.split()] if cols else [])
    return out


def run(t0, trays_rows, sites_rows, date, cases, shelf, returns, packers, mass_rules=False, inproc=None, down=None,
        van_delay=None, arrivals_extra=(), washers=None, steris=None, extra_demands=()):
    types = types_dict(trays_rows, mass_rules)
    sites = sites_dict(sites_rows, date)
    demands = sim.build_demands(list(cases) + list(extra_demands), sites, types)
    sets = {}
    for code, *_ in trays_rows:
        for i in range(1, 100):
            sets[set_id(code, i)] = code
    arrivals = [(t, sid, 0, None) for (t, sid, _c, _o) in returns] + list(arrivals_extra)
    for (_t, sid, _x, _f) in arrivals_extra:
        sets[sid] = sid.rsplit("/", 1)[0]
    cfg = dict(t0=t0, types=types, sites=sites, demands=demands, sort=15, cool=30, mass_rules=mass_rules,
               washers=[(w[0], w[3], w[4], int(w[5]) if w[5] else None) for w in (washers or WASHERS)],
               steris=[(w[0], w[3], w[4], int(w[5]) if w[5] else None) for w in (steris or STERIS)],
               packers=packers, shelf=[s[0] for s in shelf], sets=sets, arrivals=arrivals, inproc=inproc or [],
               down=down or {}, van_delay=van_delay or {})
    return sim.simulate(cfg)


# ----------------------------------------------------------------------------------------------- truth writers
def plan_csv(res):
    rows = sorted((r["set"], r["tray"], fmt(r["ready"]) if r["ready"] is not None else "") for r in res["plan"])
    return "set,tray_code,ready_at\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows)


def coverage_csv(res):
    rows = sorted((d.case_ref, d.tray, d.status) for d in res["demands"])
    return "case_ref,tray_code,status\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows)


def summary(res):
    st = {}
    for d in res["demands"]:
        st[d.status] = st.get(d.status, 0) + 1
    late = sorted({(d.case_ref, d.tray, fmt(d.arrival) if d.arrival else "", d.arrival - d.needed if d.arrival else None)
                   for d in res["demands"] if d.status == "late"})
    short = sorted((d.case_ref, d.tray) for d in res["demands"] if d.status == "shortfall")
    missed = sorted((d.case_ref, d.tray) for d in res["demands"] if d.status == "missed")
    ready = [r["ready"] for r in res["plan"] if r["ready"] is not None]
    return dict(counts=st, uses=len(res["demands"]), late=[list(x) for x in late], shortfall=[list(x) for x in short],
                missed=[list(x) for x in missed], sets_processed=len(res["plan"]),
                last_ready=fmt(max(ready)) if ready else "", stuck=sorted(s.id for s in res["stuck"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    S = os.path.join(a.out, "sterile")
    T, C = a.truth, a.check_inputs
    rng = random.Random(3401)

    # ---------------- s1: catalogue, sites, lists
    w_csv(f"{S}/sites.csv", ["site_code", "site_name", "setup_minutes", "travel_minutes", "van_departures"],
          [r[:5] for r in SITES_S1])
    w_csv(f"{S}/catalogue/trays.csv", ["tray_code", "description", "specialty", "owner", "sets_owned", "wash_units",
                                       "steri_units", "pack_minutes"], [r[:8] for r in TRAYS])
    w_csv(f"{S}/catalogue/procedure_trays.csv", ["procedure_code", "procedure_name", "tray_code", "qty"],
          [[p[0], p[1], t, q] for p in PROCS for t, q in p[3]])
    nrows, ncases = ngh_cases(D1, NGH_SESSIONS, rng, 418200, extra_unknown=True)
    w_csv(f"{S}/lists/{D1}_northgate.csv", ["list_date", "theatre", "session", "planned_start", "list_order",
                                             "procedure_code", "procedure", "case_ref"], nrows)
    crows, ccases = cvo_cases(D1, CVO_SESSIONS, rng, 77310, cancelled_at=("C", 4))
    w_csv(f"{S}/lists/{D1}_calder.csv", ["Date", "Theatre", "Start", "Proc Code", "Procedure", "Booking No", "Status"],
          crows, delim=";", crlf=True)
    cases1 = ncases + ccases
    types_all = {r[0]: r for r in TRAYS}
    sites1 = sites_dict(SITES_S1, D1)
    # s1 truth: uses per tray type vs owned; van loads
    uses = {}
    vanload = {}
    for c in cases1:
        s = sites1[c["site"]]
        rv = sim.required_van(s, c["start"] - s["setup"])
        for tray, q in c["trays"]:
            uses[tray] = uses.get(tray, 0) + q
            vanload[(c["site"], hhmm(rv))] = vanload.get((c["site"], hhmm(rv)), 0) + q
    dem = [(code, uses.get(code, 0), types_all[code][4], max(0, uses.get(code, 0) - types_all[code][4]))
           for code in sorted(types_all) if uses.get(code, 0)]
    w_text(f"{T}/s1_demand.csv", "tray_code,uses,sets_owned,shortfall\n" + "".join(f"{a},{b},{c},{d}\n" for a, b, c, d in dem))
    w_text(f"{T}/s1_vans.csv", "site,van,trays\n" + "".join(f"{k[0]},{k[1]},{v}\n" for k, v in sorted(vanload.items())))
    unk_line = next(i for i, r in enumerate(nrows) if r[5] == "FESS-REV") + 2
    w_json(f"{T}/s1_facts.json", dict(unknown_procedure="FESS-REV", unknown_line=unk_line,
                                      cancelled=[r[5] for r in crows if r[6] == "CANCELLED"],
                                      total_uses=sum(uses.values()), cases=len(cases1),
                                      shortfall_types=[d[0] for d in dem if d[3] > 0]))
    # check-only: a Calder list with a bad start time and a date from another day
    bad = [list(r) for r in crows[:6]]
    bad[2][2] = "0860"
    bad[4][0] = "12/03/2026"
    w_csv(f"{C}/calder_bad_rows.csv", ["Date", "Theatre", "Start", "Proc Code", "Procedure", "Booking No", "Status"],
          bad, delim=";", crlf=True)

    # ---------------- s2: unit model, expected returns, shelf
    w_csv(f"{S}/unit/machines.csv", ["machine", "type", "model", "capacity_units", "cycle_minutes",
                                     "extended_cycle_minutes"], [list(w) for w in WASHERS + STERIS])
    w_csv(f"{S}/unit/stages.csv", ["stage", "minutes", "note"],
          [["receipt_and_sort", 15, "from van bay to washer queue: count, dismantle, load racks"],
           ["cooling", 30, "on the cooling racks before the store; no handling of warm packs"]])
    collections_d0 = {"NGH": [("13:00", 30), ("17:00", 30), ("19:30", 30)],
                      "CVO": [("12:30", 20), ("16:30", 20), ("18:45", 20), ("18:45", 20), ("18:45", 20)]}
    heavy_use = {"ORTH-POWER": 8, "ORTH-BASIC": 13, "ORTH-HIP-PRIM": 5, "ORTH-KNEE-PRIM": 5, "ORTH-HIP-ACET": 5,
                 "ORTH-KNEE-TRIAL": 5, "ORTH-ARTHRO": 6, "OPH-CATARACT": 7}
    ret1, shelf1 = returns_and_shelf(TRAYS, D0, random.Random(3402), collections_d0,
                                     repair={"ORTH-HIP-PRIM/06", "GEN-RETRACT/04"}, heavy_use=heavy_use)
    w_csv(f"{S}/returns/{D0}_expected_returns.csv", ["set_barcode", "tray_code", "from_site", "expected_at"],
          [[sid, code, owner, fmt(t)] for (t, sid, code, owner) in ret1])
    w_csv(f"{S}/store/{D0}_1200_shelf.csv", ["set_barcode", "tray_code", "owner", "location"],
          [[sid, code, owner, f"Bay {'ABCD'[i % 4]}{1 + i % 12}"] for i, (sid, code, owner) in enumerate(shelf1)])
    w_text(f"{S}/store/out_for_repair.txt",
           "Out for repair (sent to the instrument repairer, not back before the 20th):\n"
           "ORTH-HIP-PRIM/06  broken femoral broach handle\nGEN-RETRACT/04  Balfour blade ratchet slipping\n")
    t1 = {r[0]: dict(wu=r[5], su=r[6], pack=r[7]) for r in TRAYS}
    er = sorted((sid, code, fmt(t + 15 + 55 + t1[code]["pack"] + 70 + 30)) for (t, sid, code, _o) in ret1)
    w_text(f"{T}/s2_earliest.csv", "set,tray_code,earliest_ready\n" + "".join(f"{a},{b},{c}\n" for a, b, c in er))
    wl = dict(sets=len(ret1), wash_units=sum(t1[c]["wu"] for (_t, _s, c, _o) in ret1),
              steri_units=sum(t1[c]["su"] for (_t, _s, c, _o) in ret1),
              pack_minutes={g: sum(t1[c]["pack"] for (_t, _s, c, _o) in ret1 if GROUP[types_all[c][2]] == g)
                            for g in ("general", "orthopaedic", "ophthalmic")})
    wl["min_wash_loads"] = math.ceil(wl["wash_units"] / 8)
    wl["min_steri_loads"] = math.ceil(wl["steri_units"] / 10)
    w_json(f"{T}/s2_workload.json", wl)

    # ---------------- s3: roster + plan
    G, O, P = ["general"], ["general", "orthopaedic"], ["general", "ophthalmic"]
    roster1 = roster(D0, D1, rng, [
        ("early", f"{D0} 06:00", f"{D0} 14:00", [G, O, P, G, G]),
        ("late", f"{D0} 14:00", f"{D0} 22:00", [G, G, G, P]),
        ("twilight", f"{D0} 18:00", f"{D0} 22:00", [O]),
        ("night", f"{D0} 22:00", f"{D1} 06:00", [G, O]),
        ("early", f"{D1} 06:00", f"{D1} 14:00", [O, G, O, P, G]),
    ])
    w_csv(f"{S}/unit/roster_{D0}.csv", ["staff_code", "name", "shift", "start", "end", "competencies"], roster1)
    pk1 = packers_from_roster(roster1)
    t0 = tmin(f"{D0} 12:00")
    r3 = run(t0, TRAYS, SITES_S1, D1, cases1, shelf1, ret1, pk1)
    w_text(f"{T}/s3_plan.csv", plan_csv(r3))
    w_text(f"{T}/s3_coverage.csv", coverage_csv(r3))
    w_text(f"{T}/s3_packing.csv", "set,packer,pack_start\n" + "".join(
        f"{s},{p},{fmt(t)}\n" for s, p, t in sorted(r3["packing"])))
    w_json(f"{T}/s3_summary.json", summary(r3))

    # ---------------- s4: tray weights + Calder report; mass rules
    w_csv(f"{S}/catalogue/tray_weights_2026-03.csv", ["tray_code", "mass_kg", "weighed_on", "note"],
          [[r[0], f"{r[8]:.1f}", "2026-03-13", "with lid and filter" if r[3] == "CVO" else ""] for r in TRAYS])
    w_text(f"{S}/reports/calder_theatre_report_2026-03-12.txt", CALDER_REPORT)
    r4 = run(t0, TRAYS, SITES_S1, D1, cases1, shelf1, ret1, pk1, mass_rules=True)
    w_text(f"{T}/s4_plan.csv", plan_csv(r4))
    w_text(f"{T}/s4_coverage.csv", coverage_csv(r4))
    w_text(f"{T}/s4_steri_loads.csv", "machine,start,set\n" + "".join(
        f"{m},{fmt(t)},{s}\n" for m, t, s in sorted(r4["loads"]) if m.startswith("ST")))
    w_json(f"{T}/s4_summary.json", summary(r4))
    heavy = sorted(r[0] for r in TRAYS if r[8] >= 10.0)
    w_json(f"{T}/s4_facts.json", dict(heavy_types=heavy, cool_bands={"<5": 30, "5-8": 45, ">=8": 60}))

    # ---------------- s5: status export at 23:00 (reality differs from the plan), replan from it
    now5 = tmin(f"{D0} 23:00")
    inproc, shelf5 = status_from(r4, now5, ret1, shelf1, TRAYS, random.Random(3405))
    w_csv(f"{S}/status/{D0}_2300_status.csv", ["set_barcode", "tray_code", "stage", "since", "where", "returned_at"],
          inproc["rows"])
    r5 = run(now5, TRAYS, SITES_S1, D1, cases1, shelf5, inproc["late_returns"], pk1, mass_rules=True,
             inproc=inproc["inproc"])
    w_text(f"{T}/s5_plan.csv", plan_csv(r5))
    w_text(f"{T}/s5_coverage.csv", coverage_csv(r5))
    w_json(f"{T}/s5_summary.json", dict(summary(r5), quarantined=inproc["quarantined"], late_return=inproc["late_ids"]))
    w_csv(f"{C}/status_unknown_set.csv", ["set_barcode", "tray_code", "stage", "since", "where", "returned_at"],
          inproc["rows"][:12] + [["ORTH-HIP-PRIM/09", "ORTH-HIP-PRIM", "pack_queue", fmt(now5 - 20), "", fmt(now5 - 120)]])

    # ---------------- s6: what-ifs from the 23:00 state
    w_text(f"{S}/whatif/st3_revalidation.yaml", "name: ST3 annual revalidation\nmachine_down:\n  machine: ST3\n"
           f"  from: \"{D1} 02:00\"\n  to: \"{D1} 08:00\"\n")
    w_text(f"{S}/whatif/calder_van_late.yaml", "name: Calder 06:00 van leaves late (driver shortage)\nvan_delay:\n"
           f"  site: CVO\n  departure: \"06:00\"\n  leaves_at: \"07:25\"\n")
    trauma = [["THR", "13:30"], ["ORIF-WRIST", "15:40"], ["ORIF-WRIST", "17:25"]]
    extra_rows, extra_cases = [], []
    for i, (p, st) in enumerate(trauma):
        bno = f"CV-{78100 + i * 7:05d}"
        extra_rows.append([f"{D1[8:10]}/{D1[5:7]}/{D1[0:4]}", "Theatre E", st.replace(":", ""), p + "  ",
                           PROC_NAME[p].upper(), bno, "Booked"])
        extra_cases.append(dict(case_ref=bno, site="CVO", start=day_min(D1, st), end=None, trays=PTRAYS[p]))
    w_csv(f"{S}/whatif/calder_extra_trauma_list.csv", ["Date", "Theatre", "Start", "Proc Code", "Procedure",
                                                       "Booking No", "Status"], extra_rows, delim=";", crlf=True)
    w_text(f"{S}/whatif/extra_trauma.yaml", "name: Extra Calder trauma list in Theatre E (afternoon)\n"
           "extra_list: calder_extra_trauma_list.csv\n")
    base6 = summary(r5)
    sc = {}
    rr = run(now5, TRAYS, SITES_S1, D1, cases1, shelf5, inproc["late_returns"], pk1, mass_rules=True,
             inproc=inproc["inproc"], down={"ST3": (day_min(D1, "02:00"), day_min(D1, "08:00"))})
    sc["ST3 annual revalidation"] = summary(rr)
    w_text(f"{T}/s6_st3_coverage.csv", coverage_csv(rr))
    rr = run(now5, TRAYS, SITES_S1, D1, cases1, shelf5, inproc["late_returns"], pk1, mass_rules=True,
             inproc=inproc["inproc"], van_delay={("CVO", day_min(D1, "06:00")): day_min(D1, "07:25")})
    sc["Calder 06:00 van leaves late (driver shortage)"] = summary(rr)
    w_text(f"{T}/s6_van_coverage.csv", coverage_csv(rr))
    rr = run(now5, TRAYS, SITES_S1, D1, cases1, shelf5, inproc["late_returns"], pk1, mass_rules=True,
             inproc=inproc["inproc"], extra_demands=extra_cases)
    sc["Extra Calder trauma list in Theatre E (afternoon)"] = summary(rr)
    w_text(f"{T}/s6_trauma_coverage.csv", coverage_csv(rr))
    comp = [("base", base6)] + list(sc.items())
    w_text(f"{T}/s6_compare.csv", "scenario,ok,late,missed,shortfall\n" + "".join(
        f"{n},{s['counts'].get('ok', 0)},{s['counts'].get('late', 0)},{s['counts'].get('missed', 0)},"
        f"{s['counts'].get('shortfall', 0)}\n" for n, s in comp))
    w_json(f"{T}/s6_scenarios.json", dict(comp))
    w_text(f"{C}/whatif_unknown_machine.yaml", "name: ST4 down\nmachine_down:\n  machine: ST4\n"
           f"  from: \"{D1} 01:00\"\n  to: \"{D1} 05:00\"\n")

    # ---------------- s7: Kestrel joins; D2 with same-day reuse
    sites7 = SITES_S1 + [SITE_KDS]
    w_csv(f"{S}/sites_from_2026-03-16.csv", ["site_code", "site_name", "setup_minutes", "travel_minutes",
                                             "van_departures", "collections"], [list(r) for r in sites7])
    w_csv(f"{S}/catalogue/trays_kestrel.csv", ["tray_code", "description", "specialty", "owner", "sets_owned",
                                               "wash_units", "steri_units", "pack_minutes"], [r[:8] for r in KESTREL_TRAYS])
    w_csv(f"{S}/catalogue/procedure_trays_kestrel.csv", ["procedure_code", "procedure_name", "tray_code", "qty"],
          [[p[0], p[1], t, q] for p in KESTREL_PROCS for t, q in p[3]])
    w_csv(f"{S}/catalogue/tray_weights_kestrel.csv", ["tray_code", "mass_kg", "weighed_on", "note"],
          [[r[0], f"{r[8]:.1f}", "2026-03-16", "weighed at handover"] for r in KESTREL_TRAYS])
    rng7 = random.Random(3407)
    ngh2 = dict(NGH_SESSIONS)
    ngh2["TH1"] = (["LAP-CHOLE", "HERNIA-TEP", "HERNIA-ING"], ["LAPAROTOMY"])
    ngh2["TH6"] = (["PHACO"] * 6, ["PHACO"] * 6)
    nrows2, ncases2 = ngh_cases(D2, ngh2, rng7, 421900)
    cvo2 = dict(CVO_SESSIONS)
    cvo2["A"] = ["REV-THR", "THR", "THR"]
    cvo2["D"] = ["DECOMP-L", "CTD", "CTD", "REV-THR"]
    crows2, ccases2 = cvo_cases(D2, cvo2, rng7, 78390)
    krows2, kcases2 = kds_cases(D2, rng7, 10230)
    w_csv(f"{S}/lists/{D2}_northgate.csv", ["list_date", "theatre", "session", "planned_start", "list_order",
                                             "procedure_code", "procedure", "case_ref"], nrows2)
    w_csv(f"{S}/lists/{D2}_calder.csv", ["Date", "Theatre", "Start", "Proc Code", "Procedure", "Booking No", "Status"],
          crows2, delim=";", crlf=True)
    w_csv(f"{S}/lists/{D2}_kestrel.csv", ["case_ref", "list_date", "room", "session", "planned_start", "planned_end",
                                           "procedure_code", "procedure"], krows2)
    trays7 = TRAYS + KESTREL_TRAYS
    coll7 = dict(collections_d0)
    coll7["KDS"] = [("20:30", 25)]
    heavy7 = dict(heavy_use)
    heavy7.update({"KDS-CATARACT": 4, "KDS-MINOR": 3, "KDS-HAND": 2, "KDS-HERNIA": 1})
    ret2, shelf2 = returns_and_shelf(trays7, D2P, random.Random(3408), coll7,
                                     repair={"ORTH-HIP-PRIM/06"}, heavy_use=heavy7)
    w_csv(f"{S}/returns/{D2P}_expected_returns.csv", ["set_barcode", "tray_code", "from_site", "expected_at"],
          [[sid, code, owner, fmt(t)] for (t, sid, code, owner) in ret2])
    w_csv(f"{S}/store/{D2P}_1200_shelf.csv", ["set_barcode", "tray_code", "owner", "location"],
          [[sid, code, owner, f"Bay {'ABCD'[i % 4]}{1 + i % 12}"] for i, (sid, code, owner) in enumerate(shelf2)])
    roster2 = roster(D2P, D2, rng, [
        ("early", f"{D2P} 06:00", f"{D2P} 14:00", [G, O, P, G, O]),
        ("late", f"{D2P} 14:00", f"{D2P} 22:00", [G, O, G, P, G]),
        ("night", f"{D2P} 22:00", f"{D2} 06:00", [G, P]),
        ("early", f"{D2} 06:00", f"{D2} 14:00", [O, G, O, P, P]),
        ("late", f"{D2} 14:00", f"{D2} 22:00", [G, O, P]),
        ("night", f"{D2} 22:00", "2026-03-19 06:00", [G, O, P]),
    ])
    w_csv(f"{S}/unit/roster_{D2P}.csv", ["staff_code", "name", "shift", "start", "end", "competencies"], roster2)
    pk2 = packers_from_roster(roster2)
    cases2 = ncases2 + ccases2 + kcases2
    t02 = tmin(f"{D2P} 12:00")
    r7 = run(t02, trays7, sites7, D2, cases2, shelf2, ret2, pk2, mass_rules=True)
    w_text(f"{T}/s7_plan.csv", plan_csv(r7))
    w_text(f"{T}/s7_coverage.csv", coverage_csv(r7))
    s7 = summary(r7)
    reused = sorted({r["set"] for r in r7["plan"] if r["arrived"] >= day_min(D2, "00:00")})
    s7["reused_same_day"] = reused
    w_json(f"{T}/s7_summary.json", s7)

    # ---------------- s8: loan kits
    loans = [
        # booking (first REV-THR at A and the one at D), supplier, kit, tray code, desc, wu, su, pack, mass, earliest, latest
        (ccases2_ref(ccases2, crows2, "A", 0), "Arden Orthopaedic Supplies", "Revision hip stem kit", "LN-ARD-RSTEM-1",
         "Modular revision stem instruments 1/2", 2, 2, 35, 12.9, f"{D2P} 15:00", f"{D2P} 17:00"),
        (ccases2_ref(ccases2, crows2, "A", 0), "Arden Orthopaedic Supplies", "Revision hip stem kit", "LN-ARD-RSTEM-2",
         "Modular revision stem implants trial 2/2", 1, 1, 25, 7.4, f"{D2P} 15:00", f"{D2P} 17:00"),
        (ccases2_ref(ccases2, crows2, "A", 0), "Arden Orthopaedic Supplies", "Acetabular revision kit", "LN-ARD-ACET-1",
         "Revision cup reamers and impactors", 2, 2, 30, 10.8, f"{D2P} 18:00", f"{D2P} 21:30"),
        (ccases2_ref(ccases2, crows2, "D", 3), "Pennant Surgical", "Extraction set", "LN-PEN-EXTRACT-1",
         "Cement and stem extraction instruments", 2, 1, 40, 9.1, f"{D2P} 21:00", f"{D2} 05:30"),
    ]
    w_csv(f"{S}/loans/{D2}_loan_manifest.csv", ["booking_no", "supplier", "kit_name", "tray_code", "description",
                                                 "wash_units", "steri_units", "pack_minutes", "mass_kg",
                                                 "earliest_arrival", "latest_arrival"],
          [[l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7], f"{l[8]:.1f}", l[9], l[10]] for l in loans])
    w_text(f"{S}/loans/goods_in_procedure.txt", GOODS_IN)
    loan_rows = [(l[3], "Loan kit", "Orthopaedics", "LOAN", 1, l[5], l[6], l[7], l[8]) for l in loans]
    trays8 = trays7 + loan_rows

    def loan_run(window, packers, **kw):
        arr = []
        extra = []
        bycase = {}
        for l in loans:
            t = tmin(l[10] if window == "latest" else l[9])
            arr.append((t, set_id(l[3], 1), 30, l[0]))
            bycase.setdefault(l[0], []).append(l[3])
        start_of = {c["case_ref"]: c["start"] for c in ccases2}
        for b, codes in bycase.items():
            extra.append(dict(case_ref=b, site="CVO", start=start_of[b], end=None, trays=[(c, 1) for c in codes]))
        return run(t02, trays8, sites7, D2, cases2, shelf2, ret2, packers, mass_rules=True, arrivals_extra=arr,
                   extra_demands=extra, **kw)

    r8 = loan_run("latest", pk2)
    r8e = loan_run("earliest", pk2)
    w_text(f"{T}/s8_plan.csv", plan_csv(r8))
    w_text(f"{T}/s8_coverage.csv", coverage_csv(r8))
    lstat = []
    for d in r8["demands"]:
        if d.tray.startswith("LN-"):
            de = next(x for x in r8e["demands"] if x.tray == d.tray and x.case_ref == d.case_ref)
            risk = "at risk" if d.status != "ok" and de.status == "ok" else d.status
            lstat.append((d.case_ref, d.tray, d.status, de.status, risk))
    w_text(f"{T}/s8_loans.csv", "booking_no,tray_code,status_latest,status_earliest,flag\n" + "".join(
        ",".join(x) + "\n" for x in sorted(lstat)))
    w_json(f"{T}/s8_summary.json", summary(r8))
    w_csv(f"{C}/loan_manifest_no_window.csv", ["booking_no", "supplier", "kit_name", "tray_code", "description",
                                               "wash_units", "steri_units", "pack_minutes", "mass_kg",
                                               "earliest_arrival", "latest_arrival"],
          [[loans[0][0], loans[0][1], loans[0][2], loans[0][3], loans[0][4], 2, 2, 35, "12.9", "", ""]])

    # ---------------- s9: tender sample day (5 sites, ~1,500 tray uses)
    tender(f"{S}/tender", T, rng)

    # ---------------- s10: bench capacity replaces named staff
    bench = []
    groups_by_shift = {}
    for code, _n, shift, st, en, comp in roster2:
        groups_by_shift.setdefault((st, en, shift), []).append(comp)
    for (st, en, shift), comps in sorted(groups_by_shift.items()):
        if shift == "night":
            comps = comps + ["general;orthopaedic"]   # the e-roster now staffs one ortho-trained packer at night
        mix = {}
        for c in comps:
            mix[c] = mix.get(c, 0) + 1
        for c, n in sorted(mix.items(), key=lambda kv: (kv[0] != "general", kv[0])):
            bench.append([shift, st, en, c, n])
    w_csv(f"{S}/unit/bench_capacity_{D2P}.csv", ["shift", "start", "end", "competencies", "benches"], bench)
    w_text(f"{S}/unit/eroster_note.txt", EROSTER_NOTE)
    pk10 = []
    k = 0
    for shift, st, en, comp, n in bench:
        for _ in range(n):
            k += 1
            pk10.append((f"B{k:02d}", tmin(st), tmin(en), frozenset(comp.split(";"))))
    r10 = loan_run("latest", pk10)
    w_text(f"{T}/s10_plan.csv", plan_csv(r10))
    w_text(f"{T}/s10_coverage.csv", coverage_csv(r10))
    w_json(f"{T}/s10_summary.json", dict(summary(r10), staff_names=sorted({r[1] for r in roster1 + roster2})))
    w_json(f"{T}/s8_vs_s10.json", dict(s8=summary(r8)["counts"], s10=summary(r10)["counts"]))


def ccases2_ref(ccases, crows, theatre, idx):
    rows = [r for r in crows if r[1] == f"Theatre {theatre}" and r[6] == "Booked"]
    return rows[idx][5]


def status_from(res, now, returns, shelf, trays_rows, rng):
    """Build the 23:00 tracking-system export from the reference plan, then make reality differ a little."""
    rows, inproc, quarantined, late_ids = [], [], [], []
    by_set = {}
    for r in res["plan"]:
        by_set.setdefault(r["set"], r)
    code_of = {sid: code for (_t, sid, code, _o) in returns}
    ret_at = {sid: t for (t, sid, _c, _o) in returns}
    late_returns = []
    shelf_out = list(shelf)
    types = {r[0]: r for r in trays_rows}
    victims = sorted(by_set)
    rng.shuffle(victims)
    q_set = None
    for sid in sorted(by_set):
        r = by_set[sid]
        code = r["tray"]
        ra = r["arrived"]
        if ra > now:
            # not back yet: one Calder set is running later than the tracking system expected
            late_returns.append((ra, sid, code, "x"))
            continue
        cyc_w = 55
        if r["ready"] is not None and r["ready"] <= now:
            shelf_out.append((sid, code, "unit"))
            rows.append([sid, code, "store", fmt(r["ready"]), "", fmt(ra)])
            continue
        if r["steri_t"] is not None and r["steri_t"] <= now:
            st_end = None
            # cooling or sterilising
            heavy = types[code][8] >= 10.0
            cyc = 85 if (r["steri_m"] == "ST3" and any(
                types[by_set[o]["tray"]][8] >= 10.0 for o in by_set
                if by_set[o]["steri_m"] == r["steri_m"] and by_set[o]["steri_t"] == r["steri_t"])) else 70
            st_end = r["steri_t"] + cyc
            if st_end <= now:
                rows.append([sid, code, "cooling", fmt(st_end), "", fmt(ra)])
                inproc.append(dict(set=sid, stage="cooling", since=st_end, where="", returned_at=ra))
            else:
                rows.append([sid, code, "sterilising", fmt(r["steri_t"]), r["steri_m"], fmt(ra)])
                inproc.append(dict(set=sid, stage="sterilising", since=r["steri_t"], where=r["steri_m"], returned_at=ra))
            continue
        if r["pack_t"] is not None and r["pack_t"] <= now:
            pend = r["pack_t"] + types[code][7]
            if pend <= now:
                rows.append([sid, code, "steri_queue", fmt(pend), "", fmt(ra)])
                inproc.append(dict(set=sid, stage="steri_queue", since=pend, where="", returned_at=ra))
            else:
                rows.append([sid, code, "packing", fmt(r["pack_t"]), r["packer"], fmt(ra)])
                inproc.append(dict(set=sid, stage="packing", since=r["pack_t"], where=r["packer"], returned_at=ra))
            continue
        if r["wash_t"] is not None and r["wash_t"] <= now:
            wend = r["wash_t"] + cyc_w
            if wend <= now:
                rows.append([sid, code, "pack_queue", fmt(wend), "", fmt(ra)])
                inproc.append(dict(set=sid, stage="pack_queue", since=wend, where="", returned_at=ra))
            else:
                rows.append([sid, code, "washing", fmt(r["wash_t"]), r["wash_m"], fmt(ra)])
                inproc.append(dict(set=sid, stage="washing", since=r["wash_t"], where=r["wash_m"], returned_at=ra))
            continue
        if ra + 15 <= now:
            rows.append([sid, code, "wash_queue", fmt(ra + 15), "", fmt(ra)])
            inproc.append(dict(set=sid, stage="wash_queue", since=ra + 15, where="", returned_at=ra))
        else:
            rows.append([sid, code, "sorting", fmt(ra), "", fmt(ra)])
            inproc.append(dict(set=sid, stage="sorting", since=ra, where="", returned_at=ra))
    # reality: one queued ortho set found damaged at inspection -> quarantine (not available)
    for row in rows:
        if row[2] == "pack_queue" and row[1] == "ORTH-BASIC":
            row[2], row[4] = "quarantine", "Langenbeck retractor missing from set"
            quarantined.append(row[0])
            inproc[:] = [x for x in inproc if x["set"] != row[0]]
            break
    # reality: two CVO sets expected 18:45-ish are still at Calder (theatre overran); they come back at 23:40
    moved = 0
    for row in list(rows):
        if moved < 2 and row[0].startswith("ORTH-") and row[2] in ("wash_queue", "washing", "pack_queue") and \
                row[0] not in quarantined and "ORTH-POWER" not in row[0]:
            ra = tmin(row[5])
            if ra >= tmin("2026-03-10 18:40"):
                rows.remove(row)
                inproc[:] = [x for x in inproc if x["set"] != row[0]]
                newt = tmin("2026-03-10 23:40")
                late_returns.append((newt, row[0], row[1], "CVO"))
                rows.append([row[0], row[1], "expected", fmt(newt), "CVO", ""])
                late_ids.append(row[0])
                moved += 1
    # the shelf rows (sets clean at 12:00)
    for sid, code, owner in shelf:
        rows.append([sid, code, "store", "2026-03-10 12:00", "", ""])
    rows.sort(key=lambda r: r[0])
    late_returns.sort()
    shelf_ids = sorted({s[0] for s in shelf_out})
    shelf_tuples = [(sid, sid.rsplit("/", 1)[0], "") for sid in shelf_ids]
    return dict(rows=rows, inproc=inproc, late_returns=late_returns, quarantined=quarantined,
                late_ids=late_ids), shelf_tuples


def tender(base, T, rng0):
    rng = random.Random(3409)
    sites = [("NGH", "Northgate General Hospital", 45, 30, "05:30 10:30 12:30", ""),
             ("CVO", "Calder Vale Orthopaedic Centre", 60, 20, "06:00 11:45", ""),
             ("KDS", "Kestrel Day Surgery Unit", 30, 25, "06:45 16:00", "12:00 20:30"),
             ("PWH", "Pentre Wyn Hospital", 45, 50, "05:00 10:00 12:00", ""),
             ("ASH", "Ashcombe Treatment Centre", 40, 35, "05:45 11:30", "")]
    w_csv(f"{base}/sites.csv", ["site_code", "site_name", "setup_minutes", "travel_minutes", "van_departures",
                                "collections"], [list(s) for s in sites])
    trays = []
    for r in TRAYS + KESTREL_TRAYS:
        trays.append(r)
    # the two bid sites own copies of the NGH/CVO trays under their own prefixes, scaled up
    for pre, owner, scale in (("PW", "PWH", 3.2), ("AS", "ASH", 2.2)):
        for r in TRAYS:
            trays.append((f"{pre}-{r[0]}", r[1], r[2], owner, max(3, int(r[4] * scale)), r[5], r[6], r[7], r[8]))
    big = []
    for r in trays:
        if r[3] in ("NGH", "CVO", "KDS"):
            big.append((r[0], r[1], r[2], r[3], int(r[4] * 2.4) + 1, r[5], r[6], r[7], r[8]))
        else:
            big.append(r)
    trays = big
    w_csv(f"{base}/trays.csv", ["tray_code", "description", "specialty", "owner", "sets_owned", "wash_units",
                                "steri_units", "pack_minutes"], [r[:8] for r in trays])
    w_csv(f"{base}/tray_weights.csv", ["tray_code", "mass_kg", "weighed_on", "note"],
          [[r[0], f"{r[8]:.1f}", "2026-04-01", ""] for r in trays])
    procs = []
    for p in PROCS + KESTREL_PROCS:
        procs.append(p)
    for pre in ("PW", "AS"):
        for p in PROCS:
            procs.append((f"{pre}-{p[0]}", p[1], p[2], [(f"{pre}-{t}", q) for t, q in p[3]]))
    w_csv(f"{base}/procedure_trays.csv", ["procedure_code", "procedure_name", "tray_code", "qty"],
          [[p[0], p[1], t, q] for p in procs for t, q in p[3]])
    pmin = {p[0]: p[2] for p in procs}
    ptr = {p[0]: p[3] for p in procs}
    cases, rows = [], []
    ref = 500000
    gen_procs = [p[0] for p in PROCS if not p[3][0][0].startswith("ORTH")]
    ort_procs = [p[0] for p in PROCS if p[3][0][0].startswith("ORTH") and p[0] != "REV-THR"]
    plan = [("NGH", 30, gen_procs, ""), ("CVO", 16, ort_procs, ""), ("PWH", 40, gen_procs + ort_procs, "PW-"),
            ("ASH", 26, gen_procs + ort_procs, "AS-")]
    for site, nth, pool, pre in plan:
        for th in range(1, nth + 1):
            for sess, start, end in (("AM", "08:00", "12:30"), ("PM", "13:30", "18:00")):
                t = day_min(DT, start)
                e = day_min(DT, end)
                while True:
                    p = pre + rng.choice(pool)
                    if t + pmin[p] > e:
                        break
                    ref += 1
                    rows.append([site, DT, f"TH{th:02d}", sess, hhmm(t), p, f"{site[0]}{ref}"])
                    cases.append(dict(case_ref=f"{site[0]}{ref}", site=site, start=t, end=None, trays=ptr[p]))
                    t += pmin[p] + 20
    for room in ("Room 1", "Room 2", "Room 3"):
        for sess, start, end in (("AM", "08:00", "12:00"), ("EVE", "17:30", "20:30")):
            t = day_min(DT, start)
            e = day_min(DT, end)
            while True:
                p = rng.choice([x[0] for x in KESTREL_PROCS])
                if t + pmin[p] > e:
                    break
                ref += 1
                rows.append(["KDS", DT, room, sess, hhmm(t), p, f"K{ref}", hhmm(t + pmin[p])])
                cases.append(dict(case_ref=f"K{ref}", site="KDS", start=t, end=t + pmin[p], trays=ptr[p]))
                t += pmin[p] + 10
    w_csv(f"{base}/lists_{DT}.csv", ["site_code", "list_date", "theatre", "session", "planned_start",
                                     "procedure_code", "case_ref", "planned_end"], [r + [""] * (8 - len(r)) for r in rows])
    washers = [(f"WD{i}", "washer-disinfector", "Getinge 46-series", 8, 55, "") for i in range(1, 15)]
    steris = [(f"ST{i}", "steam steriliser", "Getinge GSS67 (10 STU)", 10, 70, "85" if i in (3, 6, 8) else "")
              for i in range(1, 13)]
    w_csv(f"{base}/machines.csv", ["machine", "type", "model", "capacity_units", "cycle_minutes",
                                   "extended_cycle_minutes"], [list(w) for w in washers + steris])
    G, O, P = ["general"], ["general", "orthopaedic"], ["general", "ophthalmic"]
    ros = roster(DTP, DT, rng, [
        ("early", f"{DTP} 06:00", f"{DTP} 14:00", [G] * 10 + [O] * 7 + [P] * 3),
        ("late", f"{DTP} 14:00", f"{DTP} 22:00", [G] * 12 + [O] * 7 + [P] * 3),
        ("night", f"{DTP} 22:00", f"{DT} 06:00", [G] * 8 + [O] * 4 + [P] * 2),
        ("early", f"{DT} 06:00", f"{DT} 14:00", [G] * 10 + [O] * 6 + [P] * 3),
        ("late", f"{DT} 14:00", f"{DT} 22:00", [G] * 9 + [O] * 4 + [P] * 2),
        ("night", f"{DT} 22:00", "2026-04-23 06:00", [G] * 6 + [O] * 2 + [P]),
    ])
    w_csv(f"{base}/roster.csv", ["staff_code", "name", "shift", "start", "end", "competencies"], ros)
    coll = {"NGH": [("13:00", 30), ("17:00", 30), ("19:30", 30)], "CVO": [("12:30", 20), ("16:30", 20), ("18:45", 20)],
            "KDS": [("20:30", 25)], "PWH": [("12:00", 50), ("16:00", 50), ("19:00", 50)],
            "ASH": [("13:30", 35), ("18:30", 35)]}
    ret, shelf = returns_and_shelf(trays, DTP, random.Random(3410), coll)
    w_csv(f"{base}/expected_returns.csv", ["set_barcode", "tray_code", "from_site", "expected_at"],
          [[sid, code, owner, fmt(t)] for (t, sid, code, owner) in ret])
    w_csv(f"{base}/shelf.csv", ["set_barcode", "tray_code", "owner", "location"],
          [[sid, code, owner, ""] for (sid, code, owner) in shelf])
    res = run(tmin(f"{DTP} 12:00"), trays, sites, DT, cases, shelf, ret, packers_from_roster(ros), mass_rules=True,
              washers=washers, steris=steris)
    s = summary(res)
    w_json(f"{T}/s9_summary.json", dict(counts=s["counts"], uses=s["uses"], sets_processed=s["sets_processed"],
                                        last_ready=s["last_ready"], late=len(s["late"]), shortfall=len(s["shortfall"]),
                                        missed=len(s["missed"]), stuck=len(s["stuck"])))
    w_text(f"{T}/s9_coverage.csv", coverage_csv(res))


CALDER_REPORT = """Calder Vale Orthopaedic Centre - Theatre Department
Incident / feedback to decontamination provider          Ref: CVO-THR-2026-031
Date of event: 11/03/2026       Reported: 12/03/2026      Category: wet packs / warm trays

What happened
- Theatre A, first case (primary hip). The primary hip instrument set and the acetabular reamer set arrived
  on the 06:00 van warm to the touch. On opening, the reamer tray had visible moisture under the wrap
  (wet pack). The set was rejected and the case started 40 minutes late on the back-up set.
- Theatre B: knee instrument set also warm on arrival; no moisture seen, used.

Our ask
- No tray to leave your unit warm. Heavy orthopaedic sets need longer on the cooling racks.
- Please confirm what you are changing.

Decontamination provider response (Rhys, 13/03/2026)
- We weighed every tray type on 13/03 (tray_weights_2026-03.csv).
- Authorising Engineer (Decontamination) advice received 13/03: cooling time on the racks by tray mass:
  under 5 kg 30 min; 5 kg up to 8 kg 45 min; 8 kg and over 60 min.
- Trays of 10 kg and over must be sterilised on ST3 using the extended-dry program (P7, 85 min cycle).
  ST1 and ST2 do not have P7. A load on ST3 that contains any such tray runs P7.
- Wet-pack checks continue as per our local procedure.
"""

GOODS_IN = """Loan kits - goods-in procedure (unit copy)

Suppliers deliver loan kits to the goods-in bay. The delivery window on the manifest is what the supplier
committed to; we plan on the LATEST arrival time, and flag a kit as "at risk" if it would make its case on the
earliest time but not on the latest.

Every loan tray is counted against the supplier's content list and inspected before it goes to the washers:
30 minutes per tray at goods-in, on top of the normal 15-minute receipt and sort. Then the normal process.
A loan tray belongs to its booking only. Never use it for another case.
A manifest line with no delivery window cannot be planned: send it back to the supplier for a time.
"""

EROSTER_NOTE = """From: Workforce lead
Subject: e-roster go-live 4 May (pilot export attached)

From 4 May the e-roster assigns people to packing benches. Trayflow no longer needs to know who is on.
The e-roster exports, per shift, how many packing benches are staffed and with which competency mix
(bench_capacity_*.csv). The attached file is the pilot export for the week of 17 March, so you can replay
that week and compare. From go-live the night shift always has one orthopaedic-trained packer.
Please stop printing names on plans and work lists: HR asked us not to keep named rosters outside the
e-roster.
"""

if __name__ == "__main__":
    main()
