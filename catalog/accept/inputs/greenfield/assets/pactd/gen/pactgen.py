"""pactd assets: a ferry operator's supplier contract records (YAML), amendments, holiday calendars, closure days, the
legal review, the query log, owners, and the truth from a reference deadline engine that follows notes/notice_rules.txt.
Python stdlib only (YAML written by hand), seeded, deterministic. Companies, people and contracts are fictional;
public holidays are the statutory ones (computed from Easter).

python3 -I gen/pactgen.py --out samples --truth truth --check-inputs check_inputs
"""
import sys
sys.dont_write_bytecode = True
import argparse
import calendar
import csv
import gzip
import io
import json
import random
import tarfile
from datetime import date, timedelta
from pathlib import Path

KINDS = ["maintenance", "port_services", "catering", "software", "dry_docking", "fuel", "cleaning", "security", "telecom", "insurance_broker"]
COUNTRY_CAL = {"DK": "DK", "DE": "DE-SH", "SE": "SE"}
WORDS = ["Nord", "Øresund", "Baltic", "Kiel", "Fehmarn", "Skagen", "Hav", "Marin", "Port", "Fjord", "Sund", "Bælt", "Trelleborg",
         "Lübeck", "Aros", "Kattegat", "Malmö", "Rostock", "Vik", "Ankar"]
SUFFIX = {"DK": ["ApS", "A/S"], "DE": ["GmbH", "GmbH & Co. KG"], "SE": ["AB"]}
KIND_WORD = {"maintenance": ["Lift & Ramp Service", "Marine Technics", "Hydraulik Service", "Deck Systems"],
             "port_services": ["Havneservice", "Port Agency", "Mooring Services", "Terminal Drift"],
             "catering": ["Ombord Catering", "Bordverpflegung", "Galley Supply", "Kök & Kaffe"],
             "software": ["Booking Systems", "Fleet Software", "IT Drift", "Datatjänst"], "dry_docking": ["Værft", "Werft", "Varv", "Dock Services"],
             "fuel": ["Bunker", "Marine Fuel", "Bränsle"], "cleaning": ["Rengøring", "Reinigung", "Städ"], "security": ["Sikkerhed", "Sicherheit", "Säkerhet"],
             "telecom": ["Satcom", "Telekom", "Mobil Data"], "insurance_broker": ["Forsikringsmægler", "Versicherungsmakler", "Försäkringsmäklare"]}
NOTE_BITS = ["price review each January against the CPI", "price review every two years", "volume rebate above 2,000 crossings",
             "penalty for late attendance at sea", "spare parts at list price minus 12 %", "24-hour call-out within 4 hours",
             "annual service visit in October", "liability capped at the annual fee", "data processing agreement attached",
             "exclusive supplier for the Kiel route", "index-linked fuel surcharge", "dry-dock slot reserved in week 9",
             "termination for convenience after year one", "invoices quarterly in advance", "on-board staff training included",
             "escalation clause tied to wage agreement"]
OWNERS = ["Ida Holm", "Jonas Petersen", "Karin Lindqvist", "Lars Brandt", "Maja Schulz", "Nils Ekström"]
KIND_OWNER = {"maintenance": "Lars Brandt", "dry_docking": "Lars Brandt", "port_services": "Ida Holm", "fuel": "Jonas Petersen",
              "catering": "Karin Lindqvist", "cleaning": "Karin Lindqvist", "software": "Maja Schulz", "telecom": "Maja Schulz",
              "security": "Nils Ekström", "insurance_broker": "Jonas Petersen"}


# ------------------------------------------------------------------ calendars
def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; mo = (h + l - 7 * m + 114) // 31; da = ((h + l - 7 * m + 114) % 31) + 1
    return date(y, mo, da)


def holidays(cal, y):
    E = easter(y)
    D = lambda m, d: date(y, m, d)
    if cal == "DK":
        h = [(D(1, 1), "Nytårsdag"), (E - timedelta(3), "Skærtorsdag"), (E - timedelta(2), "Langfredag"), (E, "Påskedag"),
             (E + timedelta(1), "2. påskedag"), (E + timedelta(39), "Kristi himmelfartsdag"), (E + timedelta(49), "Pinsedag"),
             (E + timedelta(50), "2. pinsedag"), (D(6, 5), "Grundlovsdag"), (D(12, 24), "Juleaftensdag"), (D(12, 25), "Juledag"),
             (D(12, 26), "2. juledag")]
    elif cal == "DE-SH":
        h = [(D(1, 1), "Neujahr"), (E - timedelta(2), "Karfreitag"), (E + timedelta(1), "Ostermontag"), (D(5, 1), "Tag der Arbeit"),
             (E + timedelta(39), "Christi Himmelfahrt"), (E + timedelta(50), "Pfingstmontag"), (D(10, 3), "Tag der Deutschen Einheit"),
             (D(10, 31), "Reformationstag"), (D(12, 25), "1. Weihnachtstag"), (D(12, 26), "2. Weihnachtstag")]
    else:
        mids = next(D(6, d) for d in range(19, 26) if D(6, d).weekday() == 4)
        ah = next(date(y, 10, 31) + timedelta(k) for k in range(7) if (date(y, 10, 31) + timedelta(k)).weekday() == 5)
        h = [(D(1, 1), "Nyårsdagen"), (D(1, 6), "Trettondedag jul"), (E - timedelta(2), "Långfredagen"), (E, "Påskdagen"),
             (E + timedelta(1), "Annandag påsk"), (D(5, 1), "Första maj"), (E + timedelta(39), "Kristi himmelsfärds dag"),
             (D(6, 6), "Sveriges nationaldag"), (mids, "Midsommarafton"), (mids + timedelta(1), "Midsommardagen"),
             (ah, "Alla helgons dag"), (D(12, 24), "Julafton"), (D(12, 25), "Juldagen"), (D(12, 26), "Annandag jul"), (D(12, 31), "Nyårsafton")]
    return sorted(h)


CLOSURES = [(date(2027, 12, 27), "office closed between Christmas and New Year"), (date(2027, 12, 28), "office closed"),
            (date(2027, 12, 29), "office closed"), (date(2027, 12, 30), "office closed"), (date(2027, 7, 16), "summer timetable changeover"),
            (date(2028, 12, 27), "office closed"), (date(2028, 12, 28), "office closed"), (date(2028, 12, 29), "office closed"),
            (date(2027, 3, 26), "company day"), (date(2028, 4, 21), "company day")]


class Cal:
    def __init__(self, use_holidays, use_closures):
        self.h = {}
        for cal in ("DK", "DE-SH", "SE"):
            s = set()
            for y in range(2024, 2033):
                s |= {d for d, n in holidays(cal, y)}
            self.h[cal] = s
        self.use_h, self.use_c = use_holidays, use_closures
        self.c = {d for d, n in CLOSURES}

    def business(self, d, cal):
        if d.weekday() >= 5:
            return False
        if self.use_h and d in self.h[cal]:
            return False
        if self.use_c and d in self.c:
            return False
        return True


# ------------------------------------------------------------------ deadline engine (notes/notice_rules.txt)
def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    m += 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def month_end(d):
    return d.day == calendar.monthrange(d.year, d.month)[1]


def deadline(c, E, cal, service_rule=False):
    n, unit = c["notice_period"], c["notice_unit"]
    if unit == "days":
        d = E - timedelta(n)
    elif unit == "months":
        d = add_months(E, -n)
    else:
        d, k = E, 0
        while k < n:
            d -= timedelta(1)
            if cal.business(d, c["calendar"]):
                k += 1
    if c["end_of_month"] and not month_end(d):
        d = d.replace(day=1) - timedelta(1)
    if service_rule and c.get("service_day") == "next_business_day":
        while not cal.business(d, c["calendar"]):
            d -= timedelta(1)
    return d


def next_deadline(c, today, cal, service_rule=False):
    E = c["term_end"]
    while True:
        d = deadline(c, E, cal, service_rule)
        if d >= today:
            return E, d, "open"
        if not c["auto_renew"]:
            return E, d, "passed"
        E = add_months(E, c["renewal_months"])


# ------------------------------------------------------------------ YAML (hand-written, simple)
def yv(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, date):
        return v.isoformat()
    s = str(v)
    if any(ch in s for ch in ":#&,[]{}'\"") or s.strip() != s or s.lower() in ("yes", "no", "true", "false", "null"):
        return '"' + s.replace('"', '\\"') + '"'
    return s


def contract_yaml(c, v2=False):
    L = [f"id: {c['id']}", "supplier:", f"  name: {yv(c['supplier'])}", f"  kind: {c['kind']}", f"  country: {c['country']}",
         f"title: {yv(c['title'])}", f"start: {c['start']}", f"term_end: {c['term_end']}", f"auto_renew: {yv(c['auto_renew'])}"]
    if c["auto_renew"]:
        L.append(f"renewal_months: {c['renewal_months']}")
    L += [f"annual_value_eur: {c['value']}"]
    L += ["notice:", f"  period: {c['notice_period']}", f"  unit: {c['notice_unit']}"]
    if c["end_of_month"]:
        L.append("  end_of_month: true")
    if c.get("notes"):
        L.append("notes: |")
        L += ["  " + x for x in c["notes"]]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    out, tr, ck = Path(a.out), Path(a.truth), Path(a.check_inputs)
    for d in ("contracts", "calendars", "amendments", "legal", "logs", "notes", "owners", "bulk"):
        (out / d).mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    ck.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(3701)
    C = []
    used = set()
    for i in range(900):
        country = rnd.choices(["DK", "DE", "SE"], [5, 3, 2])[0]
        kind = rnd.choices(KINDS, [14, 12, 8, 8, 4, 4, 6, 4, 4, 3])[0]
        while True:
            nm = f"{rnd.choice(WORDS)} {rnd.choice(KIND_WORD[kind])} {rnd.choice(SUFFIX[country])}"
            if nm not in used:
                used.add(nm)
                break
        start = date(2019, 1, 1) + timedelta(rnd.randrange(0, 365 * 8))
        start = start.replace(day=1) if rnd.random() < 0.6 else start
        years = rnd.choice([1, 2, 3, 3, 5])
        term_end = add_months(start, 12 * years) - timedelta(1)
        unit = rnd.choices(["months", "days", "business_days"], [6, 3, 2])[0]
        period = {"months": rnd.choice([1, 2, 3, 3, 6]), "days": rnd.choice([30, 60, 90, 90, 180]), "business_days": rnd.choice([10, 20, 30, 60])}[unit]
        c = dict(id=f"C-{1001 + i}", supplier=nm, kind=kind, country=country, calendar=COUNTRY_CAL[country],
                 title=f"{kind.replace('_', ' ').capitalize()} agreement", start=start, term_end=term_end,
                 auto_renew=rnd.random() < 0.7, renewal_months=rnd.choice([12, 12, 12, 24, 36]), value=rnd.randrange(8, 900) * 1000,
                 notice_period=period, notice_unit=unit, end_of_month=(unit == "months" and rnd.random() < 0.35),
                 notes=rnd.sample(NOTE_BITS, rnd.choice([0, 1, 1, 2, 3])))
        C.append(c)
    # the lift-and-ramp contract that auto-renewed (the trigger)
    lr = C[16]
    lr.update(supplier="Fehmarn Lift & Ramp Service GmbH", kind="maintenance", title="Linkspan and ramp maintenance agreement", country="DE", calendar="DE-SH", auto_renew=True,
              renewal_months=36, start=date(2023, 10, 1), term_end=date(2026, 9, 30), notice_period=6, notice_unit="months",
              end_of_month=True, notes=["linkspan ramp hydraulics, all eight vessels", "price review every two years"])
    for c in C:
        (out / "contracts" / f"{c['id']}.yaml").write_text(contract_yaml(c))
    (out / "notes/notice_rules.txt").write_text(RULES)
    (out / "notes/README_share.txt").write_text(README)
    checks = {}
    T1 = date(2027, 1, 4)
    cal0 = Cal(False, False)

    def dl_rows(today, cal, service=False, cs=None):
        rows = []
        for c in (cs or C):
            E, d, st = next_deadline(c, today, cal, service)
            rows.append(dict(id=c["id"], term_end=E.isoformat(), notice_deadline=d.isoformat(), status=st))
        return rows

    def write_rows(name, rows, cols):
        with open(tr / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    r1 = dl_rows(T1, cal0)
    R1 = {r["id"]: r for r in r1}
    # a sample of 40 tricky ones: month clamps, end of month, business days, rolled terms
    def tricky(c):
        return (c["notice_unit"] == "months" and (c["end_of_month"] or c["term_end"].day > 28)) or c["notice_unit"] == "business_days"
    sample = [c["id"] for c in C if tricky(c)][:28] + [c["id"] for c in C if c["auto_renew"] and R1[c["id"]]["term_end"] != c["term_end"].isoformat()][:12]
    write_rows("s1_deadlines_sample.csv", [R1[i] for i in sample], ["id", "term_end", "notice_deadline", "status"])
    write_rows("s1_deadlines_all.csv", r1, ["id", "term_end", "notice_deadline", "status"])
    checks["s1"] = dict(today=T1.isoformat(), lift_and_ramp=R1[lr["id"]], sample=len(sample))
    # check input: broken records
    (ck / "bad_contracts").mkdir(exist_ok=True)
    (ck / "bad_contracts/C-9001.yaml").write_text(contract_yaml(dict(C[1], id="C-9001")).replace("unit: ", "unit: fortnights #"))
    (ck / "bad_contracts/C-9002.yaml").write_text(contract_yaml(dict(C[2], id="C-9002")).replace(f"term_end: {C[2]['term_end']}", "term_end: 2027-02-30"))
    (ck / "bad_contracts/C-9003.yaml").write_text(contract_yaml(dict(C[3], id="C-9003")))
    nf = dict(C[5], id="C-1901", supplier="Kattegat Mooring Services ApS", kind="port_services", country="DK", calendar="DK",
              title="Mooring assistance agreement", start=date(2026, 4, 20), term_end=date(2027, 4, 19), auto_renew=True, renewal_months=12,
              notice_period=30, notice_unit="days", end_of_month=False, notes=["night mooring surcharge"])
    (ck / "C-1901.yaml").write_text(contract_yaml(nf))
    assert next_deadline(nf, date(2027, 3, 1), cal0)[1] == date(2027, 3, 20)
    # ---------------- s2: queries (today 2027-03-01)
    T2 = date(2027, 3, 1)
    r2 = {r["id"]: r for r in dl_rows(T2, cal0)}
    cid = {c["id"]: c for c in C}
    q1 = sorted([i for i, r in r2.items() if r["status"] == "open" and (date.fromisoformat(r["notice_deadline"]) - T2).days <= 60
                 and cid[i]["kind"] == "maintenance" and cid[i]["auto_renew"]], key=lambda i: (r2[i]["notice_deadline"], i))
    q2 = sorted(i for i, c in cid.items() if c["country"] == "SE" and c["value"] >= 500000 and not c["auto_renew"])
    q3 = sorted(i for i, c in cid.items() if any("price review" in n for n in c["notes"]))
    checks["s2"] = dict(today=T2.isoformat(), q1=q1, q1_deadlines=[r2[i]["notice_deadline"] for i in q1], q2=q2, q3_count=len(q3), q3=q3[:400])
    # ---------------- s3: daemon reminders (today 2027-03-01, lead 30 days)
    rem = sorted(i for i, r in r2.items() if r["status"] == "open" and (date.fromisoformat(r["notice_deadline"]) - T2).days <= 30)
    checks["s3"] = dict(today=T2.isoformat(), lead_days=30, reminders=rem)
    (out / "notes/reminder_setup.txt").write_text(REMINDERS)
    # ---------------- s4: holiday calendars + closure days
    for cal in ("DK", "DE-SH", "SE"):
        with open(out / f"calendars/{cal}_2024-2032.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["date", "name"])
            for y in range(2024, 2033):
                for d, n in holidays(cal, y):
                    w.writerow([d.isoformat(), n])
    with open(out / "calendars/company_closures.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "reason"])
        for d, n in CLOSURES:
            w.writerow([d.isoformat(), n])
    cal1 = Cal(True, True)
    T4 = date(2027, 4, 12)
    r4 = {r["id"]: r for r in dl_rows(T4, cal1)}
    r40 = {r["id"]: r for r in dl_rows(T4, cal0)}
    moved = sorted(i for i in r4 if r4[i] != r40[i])
    write_rows("s4_business_day_changes.csv", [r4[i] for i in moved], ["id", "term_end", "notice_deadline", "status"])
    checks["s4"] = dict(today=T4.isoformat(), changed=len(moved), changed_ids=moved)
    # ---------------- s5: amendments (today 2027-05-03)
    A = []
    picks = rnd.sample([c for c in C if c["auto_renew"]], 40)
    for k, c in enumerate(picks):
        eff = date(2027, 1, 1) + timedelta(rnd.randrange(0, 240))
        change = rnd.choice(["notice", "end", "renewal"])
        if change == "notice":
            s = {"notice.period": c["notice_period"] * 2 if c["notice_unit"] != "months" else c["notice_period"] + 3}
        elif change == "end":
            s = {"term_end": add_months(c["term_end"], 12).isoformat()}
        else:
            s = {"renewal_months": 12 if c["renewal_months"] != 12 else 24}
        A.append(dict(contract=c["id"], n=1, effective=eff, set=s, ref=f"Amendment no. 1, signed {(eff - timedelta(rnd.randrange(5, 40))).isoformat()}"))
    # two amendments to one contract: the second overrides the first for the same clause
    two = picks[0]
    A.append(dict(contract=two["id"], n=2, effective=date(2027, 4, 1), set={"notice.period": 1 if two["notice_unit"] == "months" else 15},
                  ref="Amendment no. 2, signed 2027-03-20"))
    for am in A:
        L = [f"contract: {am['contract']}", f"amendment: {am['n']}", f"effective: {am['effective']}", f"reference: {yv(am['ref'])}", "set:"]
        L += [f"  {k}: {v}" for k, v in am["set"].items()]
        (out / "amendments" / f"{am['contract']}_A{am['n']}.yaml").write_text("\n".join(L) + "\n")
    T5 = date(2027, 5, 3)

    def apply(c, today, amds):
        c = dict(c)
        for am in sorted([x for x in amds if x["contract"] == c["id"] and x["effective"] <= today], key=lambda x: (x["effective"], x["n"])):
            for k, v in am["set"].items():
                if k == "notice.period":
                    c["notice_period"] = v
                elif k == "term_end":
                    c["term_end"] = date.fromisoformat(v)
                else:
                    c[k] = v
        return c
    C5 = [apply(c, T5, A) for c in C]
    r5 = {r["id"]: r for r in dl_rows(T5, cal1, cs=C5)}
    r50 = {r["id"]: r for r in dl_rows(T5, cal1)}
    ch5 = sorted(i for i in r5 if r5[i] != r50[i])
    write_rows("s5_amended.csv", [r5[i] for i in ch5], ["id", "term_end", "notice_deadline", "status"])
    pend = sorted(am["contract"] for am in A if am["effective"] > T5)
    checks["s5"] = dict(today=T5.isoformat(), changed=ch5, future_amendments=pend, future_unchanged={i: r5[i]["notice_deadline"] for i in pend[:3]}, two_amendments=two["id"],
                        two_history=[am["set"] for am in A if am["contract"] == two["id"]])
    # ---------------- s6: the legal review: service-day rule for two suppliers
    t6 = [c for c in C if c["kind"] in ("port_services", "dry_docking") and c["auto_renew"]]
    # choose two suppliers whose next deadline lands on a non-business day
    T6 = date(2027, 6, 7)
    cand = []
    for c in C5:
        if c["kind"] not in ("port_services", "dry_docking", "maintenance"):
            continue
        E, d, st = next_deadline(c, T6, cal1)
        if st == "open" and not cal1.business(d, c["calendar"]):
            cand.append(c["id"])
    sv = cand[:2]
    for c in C5:
        if c["id"] in sv:
            c["service_day"] = "next_business_day"
    (out / "legal/legal_review_2027-06.txt").write_text(LEGAL.format(a=sv[0], b=sv[1], sa=cid[sv[0]]["supplier"], sb=cid[sv[1]]["supplier"]))
    for i in sv:
        (out / f"legal/{i}_clause_14_notices.txt").write_text(CLAUSE.format(id=i, s=cid[i]["supplier"]))
    (out / "legal/service_day_rules_2027-06.csv").write_text("contract,service_day,source\n" + "".join(f"{i},next_business_day,clause 14.3\n" for i in sv))
    r6 = {r["id"]: r for r in dl_rows(T6, cal1, True, cs=C5)}
    r60 = {r["id"]: r for r in dl_rows(T6, cal1, False, cs=C5)}
    checks["s6"] = dict(today=T6.isoformat(), suppliers=sv, before={i: r60[i]["notice_deadline"] for i in sv}, after={i: r6[i]["notice_deadline"] for i in sv},
                        unchanged_sample={i: r6[i]["notice_deadline"] for i in sorted(r6)[:5]})
    # ---------------- s7: the query log
    qlog = []
    t = 0
    for k in range(2310):
        t += rnd.randrange(60, 4000)
        user = rnd.choice(["mikkel", "ida.holm", "lars.brandt", "karin.l", "fleet-scripts", "fleet-scripts", "fleet-scripts"])
        if k in (311, 1207, 1530, 2044):
            q, ms = rnd.choice(['notes ~ "price review"', 'notes ~ "rebate"', 'notes ~ "dry-dock slot"']), rnd.randrange(4200, 9800)
        else:
            q = rnd.choice(["due within 30d", "due within 60d where supplier.kind = maintenance and auto_renew order by notice_date",
                            "where supplier.country = SE and annual_value_eur >= 500000", "due within 90d where calendar = DK order by notice_date",
                            "where id = C-1017", "due within 14d order by notice_date limit 20"])
            ms = rnd.randrange(80, 900)
        ts = date(2027, 3, 1) + timedelta(seconds=t)  # noqa  (date + seconds: day resolution)
        qlog.append([f"{(date(2027, 3, 1) + timedelta(days=t // 86400)).isoformat()}", user, q, ms])
    with open(out / "logs/query_log_2027-03_to_06.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "user", "query", "ms"])
        w.writerows(qlog)
    checks["s7"] = dict(tilde_queries=4, total=2310)
    # ---------------- s8: 5,000 amendments (bulk) + benchmark queries
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        cnt = 0
        for k in range(5000):
            c = rnd.choice(C)
            eff = date(2020, 1, 1) + timedelta(rnd.randrange(0, 365 * 7))
            s = rnd.choice([{"annual_value_eur": rnd.randrange(8, 900) * 1000}, {"notes": "price review " + rnd.choice(["2028", "2029"])},
                            {"title": c["title"] + " (rev.)"}])
            body = (f"contract: {c['id']}\namendment: {100 + k}\neffective: {eff}\nreference: \"bulk import of the archive, item {k + 1}\"\nset:\n"
                    + "".join(f"  {kk}: {yv(v)}\n" for kk, v in s.items())).encode()
            ti = tarfile.TarInfo(f"amendments_archive/{c['id']}_A{100 + k}.yaml")
            ti.size, ti.mtime, ti.mode = len(body), 1798675200, 0o644
            tf.addfile(ti, io.BytesIO(body))
            cnt += 1
    with open(out / "bulk/amendments_archive_2020-2026.tar.gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write(buf.getvalue())
    (out / "notes/fleet_scripts_queries.txt").write_text(FLEETQ)
    checks["s8"] = dict(amendments=cnt, q1_same_as_s2=True)
    # ---------------- s9: schema v2 (obligations with owners)
    with open(out / "owners/contract_owners.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["contract", "obligation", "owner"])
        for c in C:
            w.writerow([c["id"], "notice", KIND_OWNER[c["kind"]]])
            if c["kind"] in ("software", "maintenance") and int(c["id"][2:]) % 3 == 0:
                w.writerow([c["id"], "price_review", "Jonas Petersen"])
    (out / "notes/schema_v2.txt").write_text(SCHEMA2)
    by_owner = {}
    for c in C:
        by_owner.setdefault(KIND_OWNER[c["kind"]], []).append(c["id"])
    pr = [c["id"] for c in C if c["kind"] in ("software", "maintenance") and int(c["id"][2:]) % 3 == 0]
    checks["s9"] = dict(records=len(C), owners={k: len(v) for k, v in by_owner.items()}, price_review_obligations=len(pr), sample_pr=pr[:5])
    # ---------------- s10: ICS per owner (today 2027-09-06, next 12 months, notice obligations)
    T10 = date(2027, 9, 6)
    C10 = [apply(c, T10, A) for c in C]
    for c in C10:
        if c["id"] in sv:
            c["service_day"] = "next_business_day"
    r10 = {r["id"]: r for r in dl_rows(T10, cal1, True, cs=C10)}
    ev = {}
    for c in C:
        r = r10[c["id"]]
        d = date.fromisoformat(r["notice_deadline"])
        if r["status"] == "open" and d <= add_months(T10, 12):
            ev.setdefault(KIND_OWNER[c["kind"]], []).append((d.isoformat(), c["id"]))
    lb = sorted(ev["Lars Brandt"])
    checks["s10"] = dict(today=T10.isoformat(), events={k: len(v) for k, v in ev.items()}, lars_first=lb[:3])
    (tr / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True, ensure_ascii=False, default=str) + "\n")


RULES = """Notice deadlines (Mikkel's rules, agreed with legal)
A contract's term ends on term_end (the last day of the term). If auto_renew is true and nobody serves notice in time,
a new term of renewal_months follows (new term_end = old term_end plus renewal_months, same day of the month or the
last day of a shorter month).
The notice deadline is the last day notice can be served for the term to end on term_end:
- unit days: term_end minus that many calendar days;
- unit months: term_end minus that many months (same day number, or the last day of a shorter month);
- unit business_days: count back that many business days before term_end (term_end itself not counted);
  a business day is Monday to Friday;
- end_of_month: true moves a deadline that is not a month end back to the last day of the previous month.
The deadline that matters is the first one on or after today; for an auto-renewing contract whose deadline has
passed, look at the next term. A contract that does not renew and whose deadline has passed is 'passed'.
"""

README = """Procurement share (contract register)
contracts/   one YAML record per contract (entered by procurement from the signed PDF)
amendments/  amendments as separate files
calendars/   holiday calendars and company closure days
legal/       legal's reviews and clause extracts
logs/        query logs from the daemon
owners/      who owns which obligation
notes/       rules, setup notes
bulk/        archives
"""

REMINDERS = """Reminder setup (Mikkel)
Remind 30 days before a notice deadline: one file per reminder in the outbox folder and one mail to procurement.
The mail goes through the server's local mail command (sendmail-compatible, '-t' reads the recipients from the
headers); which command is used must be configurable, because the new VM has none installed yet.
"""

LEGAL = """Legal review of service provisions, June 2027 (summary for procurement)
We reviewed how notices are served under the port-services and yard contracts. Two contracts say that a notice
delivered on a day that is not a business day of the supplier (weekend, public holiday, or our own closure day,
which they treat the same way) counts as served on the next business day:
  {a}  {sa}  (clause 14.3)
  {b}  {sb}  (clause 14.3)
For these two, a deadline that falls on such a day is effectively the business day before it. All other contracts
keep calendar-day service. The clause extracts are in this folder.
"""

CLAUSE = """{id}  {s}
14. Notices
14.1 Notices shall be in writing and sent by e-mail and registered letter to the addresses in Schedule 1.
14.2 A notice of termination must be received no later than the last day of the notice period.
14.3 A notice received on a day that is not a Business Day shall be deemed received on the next Business Day.
"Business Day" means a day other than a Saturday, Sunday, public holiday at the Supplier's registered office, or a
day on which the Customer's offices are closed as notified to the Supplier.
"""

FLEETQ = """Queries the fleet team's scripts run over the socket (from their repo), every few minutes on each vessel:
due within 14d order by notice_date limit 20
due within 60d where supplier.kind = maintenance and auto_renew order by notice_date
where supplier.kind in (dry_docking, maintenance) and annual_value_eur >= 250000
They time out after one second. The archive of signed amendments since 2020 is in bulk/ (5,000 files).
"""

SCHEMA2 = """Contract records, schema v2 (from 1 September 2027)
A contract can carry several obligations, each with its own owner: a notice obligation (the v1 notice block) and,
for some, a price-review obligation (a date each year by which the price review must be requested).
v2 records: 'schema: 2' and an 'obligations' list; each item has kind (notice | price_review), owner and its terms.
Owners per contract and obligation are in owners/contract_owners.csv. Price reviews fall on 1 October each year
(request by 1 September). v1 records must be migrated with a dry run first that reports every record.
"""

if __name__ == "__main__":
    main()
