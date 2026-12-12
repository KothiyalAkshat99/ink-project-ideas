#!/usr/bin/env python3
"""blockplan asset generator (stdlib only, deterministic).

Makes the theatre directorate's files (samples/theatres/...), check-only inputs and the QA reference answers
(truth/) for the blockplan card. The hospital, theatres, consultants and every case are fictional; there is no
patient data (case references are list positions, procedures are generic names).

    python3 -I gen/blockgen.py --out samples --truth truth --check-inputs check_inputs
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import random

SEED = 3301
D = dt.date
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]

SERVICES = [  # code, name in the theatre system, turnover allowance (2026 policy, s7), weight (s10 priority)
    ("GEN", "General Surgery", 15), ("ORTH", "Trauma & Orthopaedics", 25), ("URO", "Urology", 15),
    ("GYN", "Gynaecology", 15), ("ENT", "ENT", 15), ("OPH", "Ophthalmology", 10),
    ("PLAS", "Plastic Surgery", 15), ("VASC", "Vascular Surgery", 20), ("BRST", "Breast Surgery", 15),
]
NAME = {c: n for c, n, _ in SERVICES}
CODE = {n: c for c, n, _ in SERVICES}
ALLOW = {c: a for c, _, a in SERVICES}

MAIN = ["TH1", "TH2", "TH3", "TH4", "TH5", "TH6", "TH7", "TH8"]
FEATURES = {"TH1": "laminar-flow", "TH2": "laminar-flow", "TH3": "hybrid-imaging", "TH4": "laminar-flow",
            "TH5": "", "TH6": "", "TH7": "", "TH8": "microscope"}
DSU = ["DSUA", "DSUB", "DSUC"]
DSU_ROOM = {"DSUA": "DSU A", "DSUB": "DSU B", "DSUC": "DSU C"}
WIN = {"AM": (8 * 60 + 30, 12 * 60 + 30), "PM": (13 * 60 + 30, 17 * 60 + 30), "AD": (8 * 60, 18 * 60)}

# Q1 2026 main template: per theatre, per day "AM PM"; X/Y = odd/even ISO weeks; * = surgeon block
GRID = {
    "TH1": ["ORTH ORTH", "ORTH ORTH", "GEN GEN", "ORTH ORTH", "ORTH GEN"],
    "TH2": ["ORTH* ORTH*", "GEN GEN", "ORTH ORTH", "GEN GEN", "ORTH ORTH"],
    "TH3": ["VASC VASC", "GEN URO", "VASC GEN", "VASC VASC", "URO URO"],
    "TH4": ["ORTH URO", "ORTH ORTH", "URO URO", "ORTH PLAS", "GEN GEN"],
    "TH5": ["GEN GEN", "URO GEN*", "GYN GYN", "URO URO", "GYN BRST"],
    "TH6": ["GYN GYN", "BRST BRST", "ENT/GYN ENT", "GYN GYN", "ENT ENT"],
    "TH7": ["ENT ENT", "PLAS PLAS", "BRST BRST", "ENT GEN", "PLAS/BRST PLAS"],
    "TH8": ["OPH OPH", "OPH PLAS", "OPH OPH", "OPH* OPH", "PLAS GYN"],
}
SURGEON_OF = {("TH2", "Mon"): "ORT-KMA", ("TH5", "Tue"): "GEN-PLW", ("TH8", "Thu"): "OPH-RDS"}
DSU_GRID = {"DSUA": ["OPH", "OPH", "ENT", "GEN", "OPH"], "DSUB": ["GYN", "URO", "GEN", "PLAS", "ORTH"],
            "DSUC": ["ENT", "GEN", "BRST", "URO", "GYN"]}
# Q2 draft (theatre user group, March): changes vs Q1
Q2_CHANGES = {("Tue", "TH3", "AM"): "URO", ("Fri", "TH1", "PM"): "URO", ("Thu", "TH4", "AM"): "URO"}
Q2_WEEKLY = {("Fri", "TH7", "AM"): "BRST"}   # alternate PLAS/BRST becomes weekly BRST
Q2_FROM = D(2026, 4, 13)

CONSULTANTS = {"GEN": ["GEN-PLW", "GEN-AHT", "GEN-SNM", "GEN-ROD"], "ORTH": ["ORT-KMA", "ORT-JBE", "ORT-LFC", "ORT-DWU"],
               "URO": ["URO-MBK", "URO-TAS", "URO-NIG"], "GYN": ["GYN-ECR", "GYN-HPV", "GYN-OYA"],
               "ENT": ["ENT-RMC", "ENT-SKD"], "OPH": ["OPH-RDS", "OPH-VNL", "OPH-CJA"], "PLAS": ["PLA-FGO", "PLA-ITB"],
               "VASC": ["VAS-WEM", "VAS-BQH"], "BRST": ["BRS-ALN", "BRS-CPF"]}
PROCS = {
    "GEN": [("Laparoscopic cholecystectomy", 75, 18), ("Inguinal hernia repair (open)", 55, 12),
            ("Laparoscopic inguinal hernia repair", 70, 15), ("Right hemicolectomy", 175, 35),
            ("Excision of lipoma", 30, 8)],
    "ORTH": [("Total hip replacement", 110, 20), ("Total knee replacement", 105, 18), ("Knee arthroscopy", 45, 10),
             ("Arthroscopic subacromial decompression", 60, 12), ("ACL reconstruction", 95, 15)],
    "URO": [("TURP", 70, 15), ("TURBT", 45, 12), ("Ureteroscopy and laser lithotripsy", 60, 15),
            ("Flexible cystoscopy", 20, 5), ("Laparoscopic nephrectomy", 185, 30)],
    "GYN": [("Hysteroscopy", 25, 7), ("Total laparoscopic hysterectomy", 140, 25), ("Diagnostic laparoscopy", 40, 10),
            ("Vaginal hysterectomy", 90, 15)],
    "ENT": [("Tonsillectomy", 40, 8), ("Septoplasty", 50, 10), ("Functional endoscopic sinus surgery", 80, 15),
            ("Insertion of grommets", 15, 4)],
    "OPH": [("Phacoemulsification with IOL", 22, 5), ("Vitrectomy", 70, 15), ("Trabeculectomy", 60, 12)],
    "PLAS": [("Excision of skin lesion with local flap", 50, 12), ("Breast reduction", 150, 25),
             ("Dupuytren's fasciectomy", 75, 15)],
    "VASC": [("EVAR", 185, 35), ("Carotid endarterectomy", 130, 20), ("Endovenous laser ablation", 60, 12),
             ("Femoral-popliteal bypass", 210, 35)],
    "BRST": [("Wide local excision with sentinel node biopsy", 75, 15), ("Mastectomy", 110, 18),
             ("Mastectomy with immediate implant reconstruction", 230, 30)],
}
TURN = {"ORTH": 22, "OPH": 8, "VASC": 20}
DSU_PROCS = {"OPH": PROCS["OPH"][:1], "ENT": [PROCS["ENT"][0], PROCS["ENT"][3]], "GEN": [PROCS["GEN"][1], PROCS["GEN"][4]],
             "GYN": [PROCS["GYN"][0], PROCS["GYN"][2]], "URO": [PROCS["URO"][3], PROCS["URO"][1]],
             "PLAS": [PROCS["PLAS"][0]], "ORTH": [("Carpal tunnel release", 25, 6), PROCS["ORTH"][2]],
             "BRST": [PROCS["BRST"][0]]}

CLOSED = {D(2026, 1, 1), D(2026, 4, 3), D(2026, 4, 6), D(2026, 5, 4), D(2026, 5, 25), D(2026, 8, 31),
          D(2026, 12, 25), D(2026, 12, 28)}
TH4_SHUT = (D(2026, 2, 16), D(2026, 2, 20))
Q1 = (D(2026, 1, 1), D(2026, 3, 31))


def closed(day, th):
    if day in CLOSED:
        return True
    return th == "TH4" and TH4_SHUT[0] <= day <= TH4_SHUT[1]


def daterange(a, b):
    d = a
    while d <= b:
        yield d
        d += dt.timedelta(days=1)


def hm(m):
    return "%02d:%02d" % (m // 60, m % 60)


# ---------------------------------------------------------------- templates
def main_template(version="Q1"):
    rows = []
    for th in MAIN:
        for di, cell in enumerate(GRID[th]):
            am, pm = cell.split()
            for ses, spec in (("AM", am), ("PM", pm)):
                day = DAYS[di]
                surgeon = ""
                if spec.endswith("*"):
                    spec = spec[:-1]
                    surgeon = SURGEON_OF[(th, day)]
                if version == "Q2":
                    if (day, th, ses) in Q2_CHANGES:
                        spec, surgeon = Q2_CHANGES[(day, th, ses)], ""
                    if (day, th, ses) in Q2_WEEKLY:
                        spec = Q2_WEEKLY[(day, th, ses)]
                if "/" in spec:
                    a, b = spec.split("/")
                    rows.append(dict(day=day, theatre=th, session=ses, service=a, surgeon="", weeks="odd"))
                    rows.append(dict(day=day, theatre=th, session=ses, service=b, surgeon="", weeks="even"))
                else:
                    rows.append(dict(day=day, theatre=th, session=ses, service=spec, surgeon=surgeon, weeks="all"))
    return rows


def dsu_template():
    return [dict(day=DAYS[i], theatre=th, session="AD", service=s, surgeon="", weeks="all")
            for th in DSU for i, s in enumerate(DSU_GRID[th])]


def owner(template, day, th, ses):
    wd = DAYS[day.weekday()] if day.weekday() < 5 else None
    odd = day.isocalendar()[1] % 2 == 1
    for r in template:
        if r["day"] == wd and r["theatre"] == th and r["session"] == ses:
            if r["weeks"] == "all" or (r["weeks"] == "odd") == odd:
                return r
    return None


# ---------------------------------------------------------------- case generation
class Gen:
    def __init__(self, rng):
        self.rng = rng
        self.n = {}

    def ref(self, prefix, day):
        k = (prefix, day.year)
        self.n[k] = self.n.get(k, 0) + 1
        return "%s%02d%05d" % (prefix, day.year % 100, self.n[k])

    def fill(self, svc, ses, procs, start_off=None, cap_over=55, surgeon=None, max_cases=None):
        rng = self.rng
        ws, we = WIN[ses]
        t = ws + (start_off if start_off is not None else rng.choice([-8, 0, 4, 7, 10, 12, 15, 18, 22, 28]))
        out = []
        while True:
            name, mu, sd = rng.choice(procs)
            dur = max(10, int(round(rng.gauss(mu, sd))))
            if out and t + mu > we + 10:
                break
            if not out and t + mu > we + 30 and len(procs) > 1:
                continue
            end = t + dur
            if end > we + cap_over:
                end = we + cap_over - rng.randint(1, 10)
                if end <= t + 10:
                    break
            out.append([name, t, end])
            if max_cases and len(out) >= max_cases:
                break
            t = end + max(4, int(round(rng.gauss(TURN.get(svc, 14), 4))))
            if t >= we - 15:
                break
        return out


def build_main(rng, gen, start, end, tmpl_for, rel_rate=0.07, plant=None):
    """Returns (cases, releases). cases: dict rows in theatre-system export shape (internal minutes kept)."""
    cases, rels = [], []
    for day in daterange(start, end):
        if day.weekday() >= 5:
            continue
        tmpl = tmpl_for(day)
        for th in MAIN:
            for ses in ("AM", "PM"):
                if closed(day, th):
                    continue
                o = owner(tmpl, day, th, ses)
                if o is None:
                    continue
                svc = o["service"]
                r = rng.random()
                ws = WIN[ses][0]
                st = dt.datetime.combine(day, dt.time(ws // 60, ws % 60))
                if r < rel_rate:
                    early = rng.random() < 0.66
                    hours = rng.uniform(80, 700) if early else rng.uniform(4, 70)
                    rel_at = st - dt.timedelta(hours=hours)
                    rel_at = rel_at.replace(minute=(rel_at.minute // 5) * 5, second=0, microsecond=0)
                    picker = ""
                    if rng.random() < 0.55:
                        cands = [c for c, _, _ in SERVICES if c != svc and allowed(c, th)]
                        picker = rng.choice(cands)
                    rels.append(dict(ListDate=day.isoformat(), Theatre=th, Session=ses, Specialty=NAME[svc],
                                     ReleasedAt=rel_at.strftime("%Y-%m-%d %H:%M"),
                                     PickedUpBy=NAME[picker] if picker else ""))
                    if picker:
                        for p in gen.fill(picker, ses, PROCS[picker]):
                            cases.append(case(gen, day, th, ses, picker, rng.choice(CONSULTANTS[picker]), p))
                    continue
                if r < rel_rate + 0.02:
                    continue  # list dropped (not released)
                surg = o["surgeon"]
                cons = surg if surg and rng.random() > 0.25 else None
                if cons is None:
                    pool = [c for c in CONSULTANTS[svc] if c != surg] if surg else CONSULTANTS[svc]
                    cons = rng.choice(pool)
                for p in gen.fill(svc, ses, PROCS[svc]):
                    cases.append(case(gen, day, th, ses, svc, cons, p))
                # a cancelled-on-the-day booking now and then (no times)
                if rng.random() < 0.12:
                    cases.append(dict(CaseRef=gen.ref("TC", day), ListDate=day.isoformat(), Theatre=th, Session=ses,
                                      Specialty=NAME[svc], Consultant=cons, Procedure=rng.choice(PROCS[svc])[0],
                                      Urgency="Elective", Status="Cancelled on day", In=None, Out=None))
    return cases, rels


def allowed(svc, th):
    if svc == "ORTH":
        return th in ("TH1", "TH2", "TH4")
    if svc == "VASC":
        return th == "TH3"
    if svc == "OPH":
        return th == "TH8"
    return True


def case(gen, day, th, ses, svc, cons, p, urg="Elective", status="Completed", prefix="TC"):
    return dict(CaseRef=gen.ref(prefix, day), ListDate=day.isoformat(), Theatre=th, Session=ses, Specialty=NAME[svc],
                Consultant=cons, Procedure=p[0], Urgency=urg, Status=status, In=p[1], Out=p[2])


MAIN_COLS = ["CaseRef", "ListDate", "Theatre", "Session", "Specialty", "Consultant", "Procedure", "Urgency", "Status",
             "IntoTheatre", "OutOfTheatre"]


def main_csv(rows):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\r\n")
    w.writerow(MAIN_COLS)
    for c in rows:
        ts = lambda m: "" if m is None else "%s %s" % (c["ListDate"], hm(m))
        w.writerow([c["CaseRef"], c["ListDate"], c["Theatre"], c["Session"], c["Specialty"], c["Consultant"],
                    c["Procedure"], c["Urgency"], c["Status"], ts(c["In"]), ts(c["Out"]) if not c.get("NoOut") else ""])
    return s.getvalue()


def build_dsu(rng, gen, start, end):
    rows = []
    tmpl = dsu_template()
    for day in daterange(start, end):
        if day.weekday() >= 5 or day in CLOSED:
            continue
        for th in DSU:
            o = owner(tmpl, day, th, "AD")
            svc = o["service"]
            if rng.random() < 0.03:
                continue
            cons = rng.choice(CONSULTANTS[svc])
            for p in gen.fill(svc, "AD", DSU_PROCS[svc], start_off=rng.choice([-5, 0, 5, 10, 15]), cap_over=40):
                rows.append(dict(Ref=gen.ref("DS", day), day=day, room=th, svc=svc, cons=cons, proc=p[0], In=p[1],
                                 Out=p[2], outcome="Discharged"))
            if rng.random() < 0.2:
                rows.append(dict(Ref=gen.ref("DS", day), day=day, room=th, svc=svc, cons=cons,
                                 proc=DSU_PROCS[svc][0][0], In=None, Out=None, outcome="Cancelled - patient DNA"))
    return rows


def dsu_csv(rows):
    s = io.StringIO()
    w = csv.writer(s, delimiter=";", lineterminator="\r\n")
    w.writerow(["Ref", "Date", "Room", "Spec", "Surgeon", "Proc", "TimeIn", "TimeOut", "Outcome"])
    for r in rows:
        f = lambda m: "" if m is None else "%02d%02d" % (m // 60, m % 60)
        w.writerow([r["Ref"], r["day"].strftime("%d/%m/%Y"), DSU_ROOM[r["room"]], NAME[r["svc"]], r["cons"], r["proc"],
                    f(r["In"]), f(r.get("OutShown", r["Out"])), r["outcome"]])
    return s.getvalue()


# ---------------------------------------------------------------- reference metrics
def counted(c, rules6):
    if c["In"] is None:
        return False
    if c.get("NoOut"):
        return False
    if c["Out"] is None or c["Out"] <= c["In"]:
        return False
    if c["Status"] == "Completed":
        return True
    return rules6 and c["Status"] == "Cancelled after arrival in theatre"


def ov(a, b, lo, hi):
    return max(0, min(b, hi) - max(a, lo))


def metrics(start, end, tmpl_for, main_cases, dsu_rows, releases, rules6=False, with_dsu=False,
            allowance=False):
    """Per-block and per-service figures. Returns (blocks, services, extra)."""
    by_list = {}
    for c in main_cases:
        by_list.setdefault((c["ListDate"], c["Theatre"], c["Session"]), []).append(c)
    for r in dsu_rows if with_dsu else []:
        c = dict(Specialty=NAME[r["svc"]], Consultant=r["cons"], Urgency="Elective",
                 Status="Completed" if r["outcome"] == "Discharged" else r["outcome"], In=r["In"], Out=r["Out"],
                 CaseRef=r["Ref"])
        by_list.setdefault((r["day"].isoformat(), r["room"], "AD"), []).append(c)
    rel = {(r["ListDate"], r["Theatre"], r["Session"]): r for r in releases}
    blocks, svc = {}, {}
    extra = {"missing_out": [], "after_arrival": []}

    def S(code):
        return svc.setdefault(code, dict(allocated=0, used=0, early=0, late=0, picked=0, overrun=0, emergency=0,
                                         lost=0, other=0, credit_used=0))

    for day in daterange(start, end):
        if day.weekday() >= 5:
            continue
        tmpl = tmpl_for(day)
        theatres = [(th, s) for th in MAIN for s in ("AM", "PM")]
        if with_dsu:
            theatres += [(th, "AD") for th in DSU]
        for th, ses in theatres:
            if (closed(day, th) if th in MAIN else day in CLOSED):
                continue
            t = tmpl if th in MAIN else dsu_template()
            o = owner(t, day, th, ses)
            if o is None:
                continue
            code = o["service"]
            bkey = (o["day"], th, ses, o["weeks"], code, o["surgeon"])
            b = blocks.setdefault(bkey, dict(occ=0, allocated=0, used=0, overrun=0, other=0, own=0, cover=0))
            ws, we = WIN[ses]
            length = we - ws
            lst = by_list.get((day.isoformat(), th, ses), [])
            if rules6:
                for c in lst:
                    if c["In"] is not None and c.get("NoOut"):
                        extra["missing_out"].append(c["CaseRef"])
                    if c["Status"] == "Cancelled after arrival in theatre" and c["In"] is not None:
                        extra["after_arrival"].append(c["CaseRef"])
            lost = 0
            if rules6 and ses == "PM":
                for c in by_list.get((day.isoformat(), th, "AM"), []):
                    if counted(c, True):
                        lost += ov(c["In"], c["Out"], ws, we)
            b["occ"] += 1
            r = rel.get((day.isoformat(), th, ses))
            s = S(code)
            if r is not None:
                pre = (dt.datetime.combine(day, dt.time(ws // 60, ws % 60)) -
                       dt.datetime.strptime(r["ReleasedAt"], "%Y-%m-%d %H:%M"))
                early = pre >= dt.timedelta(hours=72)
                if early:
                    s["early"] += length
                else:
                    s["late"] += length
                    s["allocated"] += length - lost
                    b["allocated"] += length - lost
                if r["PickedUpBy"]:
                    pk = CODE[r["PickedUpBy"]]
                    S(pk)["picked"] += sum(ov(c["In"], c["Out"], ws, we) for c in lst
                                           if counted(c, rules6) and c["Specialty"] == r["PickedUpBy"])
                continue
            s["allocated"] += length - lost
            s["lost"] += lost
            b["allocated"] += length - lost
            used_occ = 0
            mine = []
            for c in lst:
                if not counted(c, rules6):
                    continue
                m = ov(c["In"], c["Out"], ws, we)
                is_emerg = rules6 and c["Urgency"] == "Emergency"
                if c["Specialty"] == NAME[code] or is_emerg:
                    used_occ += m
                    mine.append(c)
                    if is_emerg:
                        s["emergency"] += m
                    over = max(0, c["Out"] - max(we, c["In"]))
                    s["overrun"] += over
                    b["overrun"] += over
                    if o["surgeon"]:
                        if c["Consultant"] == o["surgeon"]:
                            b["own"] += m
                        else:
                            b["cover"] += m
                else:
                    b["other"] += m
                    s["other"] += m
            s["used"] += used_occ
            b["used"] += used_occ
            mine.sort(key=lambda c: c["In"])
            credit = 0
            for a, nb in zip(mine, mine[1:]):
                gap = max(0, min(nb["In"], we) - max(a["Out"], ws))
                credit += min(gap, ALLOW[code])
            s["credit_used"] += min(length - lost, used_occ + credit)
    return blocks, svc, extra


def pct(a, b):
    return "" if b == 0 else "%.1f" % (100.0 * a / b + 1e-9)


def write(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="") as f:
        f.write(text)


def table(rows, header):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return s.getvalue()


def block_rows(blocks, surgeon=True):
    out = []
    order = {d: i for i, d in enumerate(DAYS)}
    for k in sorted(blocks, key=lambda k: (order[k[0]], k[1], k[2], k[3])):
        b = blocks[k]
        row = ["%s %s %s" % (k[0], k[1], k[2]), k[3], k[4]] + ([k[5]] if surgeon else []) + \
              [b["occ"], b["allocated"], b["used"], pct(b["used"], b["allocated"]), b["overrun"]]
        out.append(row)
    return out


def tmpl_csv(rows, surgeon=True):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    hdr = ["day", "theatre", "session", "service"] + (["surgeon"] if surgeon else []) + ["weeks"]
    w.writerow(hdr)
    for r in rows:
        w.writerow([r[h] for h in hdr])
    return s.getvalue()


def weekly_capacity(rows):
    cap = {}
    for r in rows:
        f = 1.0 if r["weeks"] == "all" else 0.5
        cap[r["service"]] = cap.get(r["service"], 0) + f * (WIN[r["session"]][1] - WIN[r["session"]][0])
    return cap


def apply_moves(rows, moves):
    rows = [dict(r) for r in rows]
    for m in moves:
        slot, change = m.rsplit(" ", 1)
        day, th, ses = slot.split()
        frm, to = change.split("->")
        hit = [r for r in rows if (r["day"], r["theatre"], r["session"], r["service"]) == (day, th, ses, frm)]
        assert len(hit) == 1, m
        hit[0]["service"] = to
        hit[0]["surgeon"] = ""
    return rows


# ---------------------------------------------------------------- min-cost flow for s10
def mcmf(n, edges, s, t):
    g = [[] for _ in range(n)]
    E = []
    for u, v, cap, cost in edges:
        g[u].append(len(E)); E.append([v, cap, cost])
        g[v].append(len(E)); E.append([u, 0, -cost])
    flow = cost = 0
    while True:
        dist = [None] * n
        prev = [None] * n
        dist[s] = 0
        for _ in range(n):
            ch = False
            for u in range(n):
                if dist[u] is None:
                    continue
                for ei in g[u]:
                    v, cap, c = E[ei]
                    if cap > 0 and (dist[v] is None or dist[u] + c < dist[v]):
                        dist[v] = dist[u] + c
                        prev[v] = ei
                        ch = True
            if not ch:
                break
        if dist[t] is None:
            return flow, cost, E, g
        v = t
        while v != s:
            ei = prev[v]
            E[ei][1] -= 1
            E[ei ^ 1][1] += 1
            v = E[ei ^ 1][0]
        flow += 1
        cost += dist[t]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    rng = random.Random(SEED)
    gen = Gen(rng)
    T = os.path.join(a.out, "theatres")
    TR = a.truth
    CI = a.check_inputs
    q1 = main_template("Q1")
    q2 = main_template("Q2")
    dsu = dsu_template()

    # ---- s1: reference files and Q1 exports
    write(f"{T}/theatres.csv", table([[th, "Main theatres, level 2", hm(WIN["AM"][0]), hm(WIN["AM"][1]),
                                       hm(WIN["PM"][0]), hm(WIN["PM"][1]), FEATURES[th]] for th in MAIN],
                                     ["theatre", "location", "am_start", "am_end", "pm_start", "pm_end", "features"]))
    write(f"{T}/services.csv", table([[c, n] for c, n, _ in SERVICES], ["code", "theatre_system_name"]))
    write(f"{T}/closures_2026.csv", table(
        [[d.isoformat(), "all", "bank holiday"] for d in sorted(CLOSED)] +
        [[d.isoformat(), "TH4", "ventilation plant maintenance"] for d in daterange(*TH4_SHUT) if d.weekday() < 5],
        ["date", "theatre", "reason"]))
    write(f"{T}/template_2026Q1.csv", tmpl_csv(q1))
    cases_q1, rel_q1 = build_main(rng, gen, Q1[0], Q1[1], lambda d: q1)
    # plant the 72-hour edge releases on two Q1 lists that were otherwise used
    edge = []
    for target, hours in ((D(2026, 2, 3), 72), (D(2026, 3, 10), 71.98333)):
        key = (target.isoformat(), "TH6", "PM")
        cases_q1 = [c for c in cases_q1 if (c["ListDate"], c["Theatre"], c["Session"]) != key]
        st = dt.datetime.combine(target, dt.time(13, 30))
        rel_q1.append(dict(ListDate=key[0], Theatre="TH6", Session="PM", Specialty=NAME[owner(q1, target, "TH6", "PM")["service"]],
                           ReleasedAt=(st - dt.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M"), PickedUpBy=""))
        edge.append(key)
    rel_q1.sort(key=lambda r: (r["ReleasedAt"]))
    for mon, (a_, b_) in (("01", (D(2026, 1, 1), D(2026, 1, 31))), ("02", (D(2026, 2, 1), D(2026, 2, 28))),
                          ("03", (D(2026, 3, 1), D(2026, 3, 31)))):
        rows = [c for c in cases_q1 if a_.isoformat() <= c["ListDate"] <= b_.isoformat()]
        write(f"{T}/cases/theatre_cases_2026-{mon}.csv", main_csv(rows))
    write(f"{T}/NOTES.txt", NOTES)

    blocks1, svc1, _ = metrics(Q1[0], Q1[1], lambda d: q1, cases_q1, [], [])
    write(f"{TR}/s1_blocks.csv", table(block_rows(blocks1),
          ["block", "weeks", "service", "surgeon", "occurrences", "allocated_min", "used_min", "utilisation_pct",
           "overrun_min"]))
    write(f"{TR}/s1_surgeon_blocks.csv", table(
        [["%s %s %s" % (k[0], k[1], k[2]), k[5], b["own"], b["cover"]] for k, b in sorted(blocks1.items()) if k[5]],
        ["block", "surgeon", "own_min", "cover_min"]))
    write(f"{TR}/s1_services.csv", table(
        [[c, svc1[c]["allocated"], svc1[c]["used"], pct(svc1[c]["used"], svc1[c]["allocated"]), svc1[c]["other"]]
         for c, _, _ in SERVICES], ["service", "allocated_min", "used_min", "utilisation_pct", "other_specialty_min"]))
    # check-only: rows the importer must refuse
    bad = [dict(CaseRef="TC2609990", ListDate="2026-02-11", Theatre="TH9", Session="AM", Specialty="Urology",
                Consultant="URO-MBK", Procedure="TURBT", Urgency="Elective", Status="Completed", In=520, Out=570),
           dict(CaseRef="TC2609991", ListDate="2026-02-11", Theatre="TH5", Session="PM", Specialty="Urology",
                Consultant="URO-TAS", Procedure="TURP", Urgency="Elective", Status="Completed", In=900, Out=845),
           dict(CaseRef="TC2609992", ListDate="2026-02-11", Theatre="TH5", Session="AM", Specialty="Urology",
                Consultant="URO-TAS", Procedure="Flexible cystoscopy", Urgency="Elective", Status="Completed",
                In=545, Out=566)]
    write(f"{CI}/theatre_cases_badrows.csv", main_csv(bad))
    write(f"{TR}/s1_badrows.json", json.dumps({"refused": ["TC2609990", "TC2609991"], "kept": ["TC2609992"],
                                               "kept_used_min": 21}, indent=1) + "\n")

    # ---- s2: release log
    write(f"{T}/releases/release_log_2026Q1.csv", table(
        [[r["ListDate"], r["Theatre"], r["Session"], r["Specialty"], r["ReleasedAt"], r["PickedUpBy"]] for r in rel_q1],
        ["ListDate", "Theatre", "Session", "Specialty", "ReleasedAt", "PickedUpBy"]))
    write(f"{T}/releases/RELEASE_POLICY.txt", RELEASE_POLICY)
    blocks2, svc2, _ = metrics(Q1[0], Q1[1], lambda d: q1, cases_q1, [], rel_q1)
    svc_hdr = ["service", "allocated_min", "used_min", "utilisation_pct", "early_released_min", "late_released_min",
               "picked_up_min", "overrun_min"]

    def svc_rows(sv, extra_cols=()):
        out = []
        for c, _, _ in SERVICES:
            x = sv.get(c)
            if x is None:
                continue
            out.append([c, x["allocated"], x["used"], pct(x["used"], x["allocated"]), x["early"], x["late"], x["picked"],
                        x["overrun"]] + [x[e] for e in extra_cols])
        return out
    write(f"{TR}/s2_services.csv", table(svc_rows(svc2), svc_hdr))
    write(f"{TR}/s2_blocks.csv", table(block_rows(blocks2),
          ["block", "weeks", "service", "surgeon", "occurrences", "allocated_min", "used_min", "utilisation_pct",
           "overrun_min"]))
    write(f"{TR}/s2_edges.json", json.dumps({"exactly_72h": "2026-02-03 TH6 PM (early, out of the denominator)",
                                             "71h59": "2026-03-10 TH6 PM (late, stays in the denominator)"}, indent=1) + "\n")

    # ---- s3: day surgery unit
    dsu_rows = build_dsu(rng, gen, Q1[0], Q1[1])
    # plant one impossible row (time out before time in) and keep it out of the reference
    for r in dsu_rows:
        if r["day"] == D(2026, 2, 25) and r["room"] == "DSUB" and r["In"] is not None:
            r["OutShown"] = r["In"] - 37
            r["Out"] = r["In"] - 37
            bad_dsu = r["Ref"]
            break
    write(f"{T}/dsu/dsu_theatres.csv", table([[th, DSU_ROOM[th], "Day Surgery Unit, ground floor", "08:00", "18:00", ""]
                                              for th in DSU],
                                             ["theatre", "dsu_room_name", "location", "day_start", "day_end", "features"]))
    write(f"{T}/dsu/template_dsu_2026Q1.csv", tmpl_csv(dsu))
    write(f"{T}/dsu/dsu_cases_2026Q1.csv", dsu_csv(dsu_rows), enc="cp1252")
    write(f"{T}/dsu/README_dsu_export.txt", DSU_NOTE)
    blocks3, svc3, _ = metrics(Q1[0], Q1[1], lambda d: q1, cases_q1, dsu_rows, rel_q1, with_dsu=True)
    write(f"{TR}/s3_services.csv", table(svc_rows(svc3), svc_hdr))
    write(f"{TR}/s3_blocks.csv", table(block_rows(blocks3),
          ["block", "weeks", "service", "surgeon", "occurrences", "allocated_min", "used_min", "utilisation_pct",
           "overrun_min"]))
    write(f"{TR}/s3_dsu_blocks.csv", table([r for r in block_rows(blocks3) if r[0].split()[1].startswith("DSU")],
          ["block", "weeks", "service", "surgeon", "occurrences", "allocated_min", "used_min", "utilisation_pct",
           "overrun_min"]))
    write(f"{TR}/s3_dsu.json", json.dumps({"bad_row": bad_dsu, "dna_rows": sum(1 for r in dsu_rows if r["In"] is None),
                                           "dsu_cases_counted": sum(1 for r in dsu_rows if r["In"] is not None and r["Out"] > r["In"])},
                                          indent=1) + "\n")

    # ---- s4: grid edits
    write(f"{T}/tug/tug_requests_2026-03.txt", TUG)
    t4 = [dict(r) for r in q1]
    for r in t4:
        if (r["day"], r["theatre"], r["session"]) == ("Wed", "TH6", "PM"):
            r["service"] = "URO"
    write(f"{TR}/s4_template_after_edit.csv", tmpl_csv(t4))

    # ---- s5: what-if
    write(f"{T}/scenarios/q2_options.txt", OPTIONS)
    allq1 = q1 + dsu
    demand = {}
    backlog = {"GEN": 9000, "ORTH": 22000, "URO": 22000, "GYN": 6000, "ENT": 4000, "OPH": 8000, "PLAS": 3000,
               "VASC": 2500, "BRST": 9000}
    waiting = {"GEN": 61, "ORTH": 118, "URO": 203, "GYN": 57, "ENT": 64, "OPH": 214, "PLAS": 29, "VASC": 14, "BRST": 71}
    write(f"{T}/scenarios/waiting_list_2026-03-31.csv", table(
        [[c, waiting[c], backlog[c]] for c, _, _ in SERVICES], ["service", "patients_waiting", "estimated_theatre_min"]))
    for c, _, _ in SERVICES:
        demand[c] = (svc3[c]["used"] + svc3[c]["picked"] + backlog[c]) / 13.0
    optA = ["Tue TH3 AM GEN->URO", "Fri TH1 PM GEN->URO"]
    optB = ["Thu TH4 AM ORTH->URO", "Mon TH5 AM GEN->BRST"]
    cap0 = weekly_capacity(allq1)

    def whatif(moves):
        cap1 = weekly_capacity(apply_moves(allq1, moves))
        rows = []
        for c, _, _ in SERVICES:
            d_ = demand[c]
            k = cap1.get(c, 0)
            rows.append([c, int(cap0.get(c, 0)), int(k), int(round(d_)), pct(min(d_, k), k),
                         int(round(max(0, d_ - k)))])
        return rows
    wh = ["service", "current_min_per_week", "scenario_min_per_week", "demand_min_per_week", "projected_util_pct",
          "unmet_min_per_week"]
    write(f"{TR}/s5_option_a.csv", table(whatif(optA), wh))
    write(f"{TR}/s5_option_b.csv", table(whatif(optB), wh))

    # ---- s6: April audit extract (1-10 April) with the new cases the memo talks about
    rng6 = random.Random(SEED + 6)
    gen.rng = rng6
    a0, a1 = D(2026, 4, 1), D(2026, 4, 10)
    cases_a, rel_a = build_main(rng6, gen, a0, a1, lambda d: q1, rel_rate=0.05)
    # emergencies on elective lists (W15)
    def first_case(day, th, ses):
        return [c for c in cases_a if (c["ListDate"], c["Theatre"], c["Session"]) == (day.isoformat(), th, ses)]
    plants = {}
    ems = [(D(2026, 4, 7), "TH2", "PM", "GEN", "Laparoscopic appendicectomy", 840, 905),
           (D(2026, 4, 8), "TH5", "AM", "GEN", "Laparotomy", 700, 735),
           (D(2026, 4, 9), "TH7", "PM", "ORTH", "Manipulation under anaesthesia", 1000, 1025)]
    for day, th, ses, sv, proc, i, o in ems:
        lst = first_case(day, th, ses)
        cases_a.append(dict(CaseRef=gen.ref("TC", day), ListDate=day.isoformat(), Theatre=th, Session=ses,
                            Specialty=NAME[sv], Consultant=rng6.choice(CONSULTANTS[sv]), Procedure=proc,
                            Urgency="Emergency", Status="Completed", In=i, Out=o))
    # long AM overruns into the PM session: two W15 days where both lists ran (not released) and owners differ
    relk = {(r["ListDate"], r["Theatre"], r["Session"]) for r in rel_a}
    cands = []
    for day in daterange(D(2026, 4, 7), D(2026, 4, 10)):
        for th in MAIN:
            if any((day.isoformat(), th, x) in relk for x in ("AM", "PM")):
                continue
            o_am, o_pm = owner(q1, day, th, "AM"), owner(q1, day, th, "PM")
            am = [c for c in first_case(day, th, "AM") if c["In"] is not None]
            if o_am["service"] != o_pm["service"] and am and first_case(day, th, "PM") and \
                    max(c["In"] for c in am) >= 10 * 60 + 45 and o_am["service"] not in ("OPH", "ENT"):
                cands.append((day, th))
    for (day, th), extra in zip((cands[0], cands[-1]), (42, 25)):
        am = [c for c in first_case(day, th, "AM") if c["In"] is not None]
        last = max(am, key=lambda c: c["Out"])
        last["Out"] = 13 * 60 + 30 + extra
        last["Procedure"] = max(PROCS[CODE[last["Specialty"]]], key=lambda p: p[1])[0]
        sh = (last["Out"] + 15) - (13 * 60 + 30)
        for c in first_case(day, th, "PM"):
            if c["In"] is not None:
                c["In"] += sh
                c["Out"] += sh
        plants[(day.isoformat(), th)] = last["CaseRef"]
    # missing out-of-theatre time and a cancellation after arrival
    lst = [c for c in cases_a if c["ListDate"] == "2026-04-08" and c["Theatre"] == "TH1" and c["In"] is not None]
    lst[-1]["NoOut"] = True
    missing_ref = lst[-1]["CaseRef"]
    lst = [c for c in cases_a if c["ListDate"] == "2026-04-09" and c["Theatre"] == "TH6" and c["Session"] == "AM"
           and c["In"] is not None]
    aa = dict(lst[0])
    aa.update(CaseRef=gen.ref("TC", D(2026, 4, 9)), Status="Cancelled after arrival in theatre",
              In=lst[-1]["Out"] + 12, Out=lst[-1]["Out"] + 12 + 18, Procedure=lst[-1]["Procedure"])
    cases_a.append(aa)
    cases_a.sort(key=lambda c: (c["ListDate"], c["Theatre"], c["Session"], c["In"] if c["In"] is not None else 9999))
    write(f"{T}/cases/theatre_cases_2026-04a.csv", main_csv(cases_a))
    write(f"{T}/releases/release_log_2026-04a.csv", table(
        [[r["ListDate"], r["Theatre"], r["Session"], r["Specialty"], r["ReleasedAt"], r["PickedUpBy"]] for r in rel_a],
        ["ListDate", "Theatre", "Session", "Specialty", "ReleasedAt", "PickedUpBy"]))
    write(f"{T}/audit/audit_memo_W15.txt", AUDIT_MEMO.format(missing=missing_ref, aa=aa["CaseRef"]))
    w15 = (D(2026, 4, 6), D(2026, 4, 10))
    b6, s6, x6 = metrics(w15[0], w15[1], lambda d: q1, cases_a, [], rel_a, rules6=True)
    h6 = svc_hdr + ["emergency_min", "lost_to_overrun_min"]
    write(f"{TR}/s6_w15_services.csv", table(svc_rows(s6, ("emergency", "lost")), h6))
    write(f"{TR}/s6_w15.json", json.dumps({"missing_out": x6["missing_out"], "after_arrival": x6["after_arrival"],
                                           "overrun_cases": sorted(plants.values())}, indent=1) + "\n")

    # ---- s7: adjusted utilisation
    write(f"{T}/policy/turnover_allowances_2026.csv", table([[c, ALLOW[c]] for c, _, _ in SERVICES],
                                                             ["service", "turnover_allowance_min"]))
    write(f"{T}/policy/utilisation_definitions_draft.txt", DEFS)
    rows7 = []
    for c, _, _ in SERVICES:
        x = svc3[c]
        rows7.append([c, x["allocated"], x["used"], pct(x["used"], x["allocated"]), x["credit_used"],
                      pct(x["credit_used"], x["allocated"])])
    write(f"{TR}/s7_q1_raw_adjusted.csv", table(rows7, ["service", "allocated_min", "used_min", "raw_util_pct",
                                                        "adjusted_used_min", "adjusted_util_pct"]))

    # ---- s8: Q2 draft, plan versions, April second half on the Q2 plan
    write(f"{T}/template_2026Q2_draft.csv", tmpl_csv(q2))
    rng8 = random.Random(SEED + 8)
    gen.rng = rng8
    cases_b, rel_b = build_main(rng8, gen, D(2026, 4, 11), D(2026, 4, 30), lambda d: q2 if d >= Q2_FROM else q1,
                                rel_rate=0.06)
    write(f"{T}/cases/theatre_cases_2026-04b.csv", main_csv(cases_b))
    write(f"{T}/releases/release_log_2026-04b.csv", table(
        [[r["ListDate"], r["Theatre"], r["Session"], r["Specialty"], r["ReleasedAt"], r["PickedUpBy"]] for r in rel_b],
        ["ListDate", "Theatre", "Session", "Specialty", "ReleasedAt", "PickedUpBy"]))
    c1, c2 = weekly_capacity(q1 + dsu), weekly_capacity(q2 + dsu)

    def spw(rows):
        o = {}
        for r in rows:
            o[r["service"]] = o.get(r["service"], 0) + (1.0 if r["weeks"] == "all" else 0.5)
        return o
    n1, n2 = spw(q1), spw(q2)
    diff = []
    for c, _, _ in SERVICES:
        diff.append([c, "%g" % n1.get(c, 0), "%g" % n2.get(c, 0), "%g" % (n2.get(c, 0) - n1.get(c, 0)),
                     "%g" % (c1.get(c, 0) / 60), "%g" % (c2.get(c, 0) / 60), "%g" % ((c2.get(c, 0) - c1.get(c, 0)) / 60)])
    write(f"{TR}/s8_diff_q1_q2.csv", table(diff, ["service", "q1_main_sessions_per_week", "q2_main_sessions_per_week",
                                                  "delta_sessions", "q1_hours_per_week_incl_dsu",
                                                  "q2_hours_per_week_incl_dsu", "delta_hours"]))
    apr_cases = cases_a + cases_b
    b8, s8, _ = metrics(D(2026, 4, 1), D(2026, 4, 30), lambda d: q2 if d >= Q2_FROM else q1, apr_cases, [],
                        rel_a + rel_b, rules6=True)
    write(f"{TR}/s8_april_main_services.csv", table(svc_rows(s8, ("emergency", "lost")), h6))
    bwrong, swrong, _ = metrics(D(2026, 4, 1), D(2026, 4, 30), lambda d: q1, apr_cases, [], rel_a + rel_b, rules6=True)
    write(f"{TR}/s8_notes.json", json.dumps({"q2_effective_from": Q2_FROM.isoformat(),
                                             "uro_april_if_q1_all_month": [swrong["URO"]["allocated"], swrong["URO"]["used"]],
                                             "uro_april_by_version": [s8["URO"]["allocated"], s8["URO"]["used"]]},
                                            indent=1) + "\n")

    # ---- s9: service-level blocks only
    write(f"{T}/memos/service_level_blocks_from_Q3.txt", MEMO_Q3)
    write(f"{TR}/s9_q1_blocks_service_level.csv", table(block_rows(blocks3, surgeon=False),
          ["block", "weeks", "service", "occurrences", "allocated_min", "used_min", "utilisation_pct", "overrun_min"]))

    # ---- s10: suggested Q3 allocation (exact optimum by min-cost flow)
    fc = {"GEN": (3700, 1), "ORTH": (4700, 1), "URO": (4400, 2), "GYN": (2900, 1), "ENT": (2600, 1),
          "OPH": (3300, 1), "PLAS": (1900, 1), "VASC": (1050, 2), "BRST": (2300, 2)}
    write(f"{T}/planning/q3_demand_forecast.csv", table([[c, fc[c][0], fc[c][1]] for c, _, _ in SERVICES],
                                                        ["service", "forecast_min_per_week", "priority_weight"]))
    limits = {"GEN": (8, 16), "ORTH": (10, 16), "URO": (8, 16), "GYN": (5, 10), "ENT": (4, 9), "OPH": (5, 8),
              "PLAS": (3, 7), "VASC": (4, 5), "BRST": (4, 8)}
    locked = [("Mon", "TH2", "AM", "ORTH"), ("Mon", "TH2", "PM", "ORTH"), ("Mon", "TH3", "AM", "VASC"),
              ("Mon", "TH3", "PM", "VASC"), ("Thu", "TH3", "AM", "VASC"), ("Thu", "TH3", "PM", "VASC"),
              ("Thu", "TH8", "AM", "OPH"), ("Fri", "TH6", "AM", "ENT")]
    write(f"{T}/planning/q3_constraints.txt", CONSTRAINTS.format(
        locked="\n".join("lock %s %s %s %s" % l for l in locked),
        limits="\n".join("sessions %s min %d max %d" % (c, limits[c][0], limits[c][1]) for c, _, _ in SERVICES)))
    lk = {(l[0], l[1], l[2]): l[3] for l in locked}
    cur = {}
    for r in q2:
        cur.setdefault((r["day"], r["theatre"], r["session"]), set()).add(r["service"])
    slots = [k for k in sorted(cur) if k not in lk]
    svcs = [c for c, _, _ in SERVICES]
    dsu_cap = {}
    for r in dsu:
        dsu_cap[r["service"]] = dsu_cap.get(r["service"], 0) + 600
    lock_n = {}
    for v in lk.values():
        lock_n[v] = lock_n.get(v, 0) + 1
    BIG = 10 ** 7
    PEN = 120
    nS = len(slots)
    src, snk = 0, 1 + nS + len(svcs)
    edges = []
    for i, k in enumerate(slots):
        edges.append((0, 1 + i, 1, 0))
        for j, c in enumerate(svcs):
            if allowed(c, k[1]):
                edges.append((1 + i, 1 + nS + j, 1, 0 if c in cur[k] else PEN))
    for j, c in enumerate(svcs):
        dem, w = fc[c]
        base = 240 * lock_n.get(c, 0) + dsu_cap.get(c, 0)
        rest = max(0, dem - base)
        mn = max(0, limits[c][0] - lock_n.get(c, 0))
        mx = limits[c][1] - lock_n.get(c, 0)
        for kk in range(1, mx + 1):
            gain = w * (min(rest, 240 * kk) - min(rest, 240 * (kk - 1)))
            edges.append((1 + nS + j, snk, 1, -gain - (BIG if kk <= mn else 0)))
    flow, cost, E, g = mcmf(snk + 1, edges, src, snk)
    assert flow == nS
    assign = dict(lk)
    for i, k in enumerate(slots):
        for ei in g[1 + i]:
            v, cap, _ = E[ei]
            if 1 + nS <= v < snk and cap == 0 and ei % 2 == 0:
                assign[k] = svcs[v - 1 - nS]
    n = {}
    for v in assign.values():
        n[v] = n.get(v, 0) + 1
    for c in svcs:
        assert limits[c][0] <= n.get(c, 0) <= limits[c][1], c
    unmet = {c: max(0, fc[c][0] - 240 * n.get(c, 0) - dsu_cap.get(c, 0)) for c in svcs}
    changes = sum(1 for k, v in assign.items() if v not in cur[k])
    obj = sum(fc[c][1] * unmet[c] for c in svcs) + PEN * changes
    write(f"{TR}/s10_optimum.json", json.dumps({"objective": obj, "weighted_unmet_min": obj - PEN * changes,
                                                "changes": changes, "locked": ["%s %s %s %s" % l for l in locked],
                                                "one_optimal_assignment": {"%s %s %s" % k: v for k, v in sorted(assign.items())},
                                                "sessions": n, "unmet": unmet}, indent=1) + "\n")
    write(f"{CI}/q3_constraints_infeasible.txt", CONSTRAINTS.format(
        locked="\n".join("lock %s %s %s %s" % l for l in locked),
        limits="\n".join("sessions %s min %d max %d" % (c, limits[c][0] + (9 if c == "VASC" else 0),
                                                       max(limits[c][1], limits[c][0] + (9 if c == "VASC" else 0)))
                         for c, _, _ in SERVICES)))


NOTES = """Theatre block template workings - M. Kowalczyk, performance team (seconded to theatres directorate)

Main theatres TH1-TH8 run two sessions a day: AM 08:30-12:30 and PM 13:30-17:30 (240 min each).
template_2026Q1.csv is the block template as the theatre coordinator holds it (A3 sheet in her office + the
theatre system's session table). weeks = all | odd | even (ISO week number) for the two alternating slots.
Three consultants hold personal blocks inside their service's time (surgeon column): ORT-KMA (TH2 Monday,
both sessions), GEN-PLW (TH5 Tuesday PM), OPH-RDS (TH8 Thursday AM). The clinical director wants those blocks
reported on their own, and who actually operated in them.

cases/ = monthly case exports from the theatre system (Reports > Case Times > CSV). One row per booked case.
IntoTheatre / OutOfTheatre are the patient-in / patient-out timestamps. Cancelled-on-the-day bookings come out
with no times. The Session column is the list the case was booked on, not the clock.

closures_2026.csv: bank holidays, plus TH4 shut 16-20 Feb for the ventilation plant work.
"""

RELEASE_POLICY = """Theatres directorate - session release policy (extract, v3 2025)

1. A service that will not use an allocated session must release it in the theatre system.
2. Released 72 hours or more before the session start ("early release"): the session leaves the service's
   allocated time for utilisation purposes and goes to the theatre coordinator for re-allocation.
3. Released less than 72 hours before the start ("late release"): the session stays in the service's allocated
   time and counts as unused.
4. A released session taken by another service is "picked-up time" for that service. It is reported separately
   and does not count towards the picking service's own block utilisation.
"""

DSU_NOTE = """Day Surgery Unit booking system export (Reports > Theatre activity > semicolon CSV, Windows-1252).
Rooms DSU A/B/C run one all-day list 08:00-18:00 (600 min). Times are HHMM. Outcome "Cancelled - patient DNA"
rows have no times. The unit's lists follow template_dsu_2026Q1.csv (session AD).
"""

TUG = """Theatre User Group 24 March - requests to try on the grid before the Q2 draft goes out

- Urology: Wed TH6 PM is ENT's but ENT has dropped it 4 times this quarter; give it to URO.
- Vascular asked whether they could have Thu TH6 AM as overflow. TH6 has no imaging - check.
- Keep the alternating ENT/GYN Wednesday morning in TH6 as is.
- Plastics want to see their Thursday afternoon in TH4 next to ORTH's figures.
"""

OPTIONS = """Q2 options for the clinical director (what-ifs, not decisions)

Option A: give Urology two General Surgery sessions
  Tue TH3 AM  GEN -> URO
  Fri TH1 PM  GEN -> URO
Option B: Orthopaedics gives one, General Surgery gives one to Breast
  Thu TH4 AM  ORTH -> URO
  Mon TH5 AM  GEN -> BRST
Demand per week = (what each service actually did in Q1: own lists + picked-up time, all theatres incl. DSU
+ the waiting-list backlog the service wants cleared in Q2, waiting_list_2026-03-31.csv) / 13 weeks.
"""

AUDIT_MEMO = """From: Theatre manager
To: M. Kowalczyk
Subject: W15 utilisation - your numbers vs the theatre system's report

I compared your figures for week 15 (6-10 April, Monday was Easter Monday) with the theatre system's own report.
Since April the system records emergency (CEPOD) cases that are put onto elective lists, and the April extract
has a few things your Q1 data never had. The directorate agreed these rules at the performance meeting:

1. Emergency cases done on an elective list count as used time of the list's owner (they displaced the owner's
   patients), and must be shown separately as emergency minutes.
2. When a morning case runs past 13:30 into the afternoon session, the minutes it takes from the afternoon list
   are "lost to overrun": they come off the afternoon owner's allocated time. The morning owner still shows the
   whole overrun.
3. A case with no out-of-theatre time (e.g. {missing}, patient went straight to ICU) is not guessed: leave it out
   of the minutes and list it for the data-quality report.
4. Status "Cancelled after arrival in theatre" (e.g. {aa}) still used the theatre: count its in-room time.

Please make blockplan follow these and give me W15 per service so I can put the two side by side.
"""

DEFS = """Draft wording from the performance meeting (to be confirmed):
Raw utilisation = minutes the owning service's patients were in theatre inside the session, divided by the
session minutes allocated to the service (after early releases, lost-to-overrun minutes taken off).
Adjusted utilisation = raw used minutes plus a turnover allowance per changeover between two of the owner's
consecutive cases on the same list (the actual gap, capped at the service's allowance), never above the
allocated minutes of that list.
"""

MEMO_Q3 = """Theatres directorate - decision note, 21 May 2026

From Q3 all blocks are service-level. Personal (surgeon) blocks end: services decide internally which consultant
operates on their lists. Past plans and reports should show service-level blocks only; nobody will ask for
per-surgeon block figures again (job planning has its own system).
"""

CONSTRAINTS = """# Q3 template constraints (theatre user group, 2 June) - main theatres only; the DSU template stays as is.
# Session = 240 min. Every main session gets exactly one service, the same every week (no alternating weeks in Q3).
# Keep what is locked. Orthopaedics only in laminar-flow theatres (TH1, TH2, TH4), Vascular only in the hybrid
# theatre (TH3), Ophthalmology only in TH8 (microscope). Moving a session away from the Q2 owner costs 120
# weighted minutes (disruption); for the alternating Q2 slots either current owner counts as no change.
# Objective: minimise sum over services of priority_weight x unmet forecast minutes per week (forecast minus main
# sessions x 240 minus the service's DSU minutes, never below 0) + 120 per changed session.
{locked}
{limits}
"""

if __name__ == "__main__":
    main()
