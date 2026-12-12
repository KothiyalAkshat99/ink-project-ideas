#!/usr/bin/env python3
"""treatyrec asset generator (stdlib only, deterministic, seed 1111).

Rin's reinsurance desk at a UK property and motor insurer (fictional): the programme register for underwriting years
2024 and 2025, claims, events and their windows, the claims handlers' event codes, overrides, development factors,
two reinsurers' quarterly statements, a reinsurer's worked reinstatement example, branch claims in EUR and USD with
rates of exchange per treaty year, the broker's slip summaries, a stop-loss and a commutation, and ten years of claims
for the optimise session. The `Engine` class is the reference engine for truth/treatyrec.json.
Run from the assets folder: python3 -I gen/build_all.py [--no-bulk]
"""
import csv
import json
import os
import random
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal as D, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
C2 = D("0.01")


def q2(x):
    return D(x).quantize(C2, rounding=ROUND_HALF_UP)


def s(x):
    return str(q2(x))


def wcsv(rel, header, rows):
    p = os.path.join(S, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([str(x) if not isinstance(x, D) else s(x) for x in r])


def wtext(rel, text):
    p = os.path.join(S, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


# ------------------------------------------------------------------------------------------- programme register
# Per-risk and cat layers in GBP. PROP inures QS -> per-risk XoL -> cat; MOTOR inures XoL -> QS.
def register(uy):
    k = D("1.00") if uy == 2025 else D("0.92")
    return {
        "PROP": {"order": ["QS", "XOLR", "CAT"], "qs_share": D("0.30"), "qs_commission": D("0.325"),
                 "gwp": q2(D("48600000") * k),
                 "xolr": [{"id": "PR1", "ret": D("250000"), "lim": D("750000"), "rate": D("0.042")},
                          {"id": "PR2", "ret": D("1000000"), "lim": D("2000000"), "rate": D("0.017")}],
                 "cat": [{"id": "C1", "ret": D("5000000"), "lim": D("5000000"), "reinst": 1, "rp_pct": D("1.00"),
                          "premium": q2(D("600000") * k), "time": False, "adjustable": False},
                         {"id": "C2", "ret": D("10000000"), "lim": D("10000000"), "reinst": 1, "rp_pct": D("1.00"),
                          "rate": D("0.015"), "gnpi_est": q2(D("50000000") * k), "gnpi_final": q2(D("54200000") * k),
                          "time": True, "adjustable": True}]},
        "MOTOR": {"order": ["XOL", "QS"], "qs_share": D("0.40"), "qs_commission": D("0.25"),
                  "gwp": q2(D("31200000") * k),
                  "xol": [{"id": "MX1", "ret": D("500000"), "lim": D("1500000"), "rate": D("0.031")}]},
    }


def xol(x, ret, lim):
    return min(max(x - ret, D(0)), lim)


def deposit(layer):
    return layer["premium"] if not layer.get("adjustable") else q2(layer["rate"] * layer["gnpi_est"])


def adjusted(layer):
    return layer["premium"] if not layer.get("adjustable") else q2(layer["rate"] * layer["gnpi_final"])


class Engine:
    def __init__(self, reg, rp_base="deposit", roe=None):
        self.reg, self.rp_base, self.roe = reg, rp_base, roe or {}

    def gbp(self, c, field):
        rate = self.roe.get((c["uy"], c["currency"]), D(1)) if c["currency"] != "GBP" else D(1)
        return q2(c[field] * rate)

    def per_claim(self, c, field="incurred"):
        """Returns dict of ceded amounts per cover and net retained, in GBP."""
        p = self.reg[c["uy"]][c["prog"]]
        g = self.gbp(c, field)
        out = {"gross": g}
        net = g
        for step in p["order"]:
            if step == "QS":
                out["QS"] = q2(net * p["qs_share"])
                net -= out["QS"]
            elif step == "XOLR":
                for L in p["xolr"]:
                    out[L["id"]] = xol(net, L["ret"], L["lim"])
                net -= sum(out[L["id"]] for L in p["xolr"])
            elif step == "XOL":
                for L in p["xol"]:
                    out[L["id"]] = xol(net, L["ret"], L["lim"])
                net -= sum(out[L["id"]] for L in p["xol"])
        out["net_before_cat"] = net
        return out

    def cat(self, claims, assign, uy, field="incurred", events=None):
        """Event-by-event cat recoveries for the PROP programme of one year, with reinstatements."""
        p = self.reg[uy]["PROP"]
        ev_net = {}
        for c in claims:
            if c["uy"] != uy or c["prog"] != "PROP":
                continue
            e = assign.get(c["id"])
            if not e:
                continue
            ev_net[e] = ev_net.get(e, D(0)) + self.per_claim(c, field)["net_before_cat"]
        order = sorted(ev_net, key=lambda e: (events[e]["start"], e))
        res = {}
        state = {L["id"]: {"agg_left": L["lim"] * (1 + L["reinst"]), "reinst_left": L["lim"] * L["reinst"]} for L in p["cat"]}
        for e in order:
            r = {"net": q2(ev_net[e])}
            for L in p["cat"]:
                st = state[L["id"]]
                loss = min(xol(ev_net[e], L["ret"], L["lim"]), st["agg_left"])
                st["agg_left"] -= loss
                reinst = min(loss, st["reinst_left"])
                st["reinst_left"] -= reinst
                base = deposit(L) if self.rp_base == "deposit" else adjusted(L)
                rp = base * reinst / L["lim"] * L["rp_pct"]
                if L["time"]:
                    yend = date(uy, 12, 31)
                    days_left = (yend - events[e]["start"].date()).days + 1
                    rp = rp * D(days_left) / D(365)
                r[L["id"]] = q2(loss)
                r[L["id"] + "_rp"] = q2(rp)
            res[e] = r
        return res


# ------------------------------------------------------------------------------------------- claims and events
REGIONS = ["SW", "SE", "LON", "MID", "NW", "NE", "YH", "WAL", "SCO", "EA"]
EVENTS = {
    2025: [("EV25-01", "Storm Ilse", "wind", datetime(2025, 1, 23, 18, 0), 72, ["SW", "WAL", "MID"]),
           ("EV25-02", "Ashbeck Valley flood", "flood", datetime(2025, 6, 11, 6, 0), 168, ["YH", "NE"]),
           ("EV25-03", "Midlands hail", "hail", datetime(2025, 7, 19, 14, 0), 48, ["MID", "EA"])],
    2024: [("EV24-01", "Storm Brannoc", "wind", datetime(2024, 11, 2, 0, 0), 72, ["SCO", "NE", "NW"])],
}
# event net sizes targeted (approx) so the layers bite: Ilse ~14.3m, Ashbeck ~7.3m, hail ~3.1m, Brannoc ~8.6m
TARGET = {"EV25-01": 14300000, "EV25-02": 7300000, "EV25-03": 3100000, "EV24-01": 8600000}


def gen_claims(rng, uy, n_prop, n_motor, start_id):
    claims = []
    cid = start_id
    evs = EVENTS[uy]

    def add(**kw):
        nonlocal cid
        cid += 1
        c = dict(id="CL%d-%06d" % (uy, cid), uy=uy, currency="GBP", event_code="", **kw)
        claims.append(c)
        return c
    # attritional property claims
    for k in range(n_prop):
        ld = datetime(uy, 1, 1) + timedelta(days=rng.randint(0, 364), hours=rng.randint(0, 23))
        inc = q2(D(int(rng.lognormvariate(9.2, 1.1))))
        add(prog="PROP", loss_date=ld, peril=rng.choice(["fire", "escape of water", "theft", "wind", "flood", "impact"]),
            region=rng.choice(REGIONS), incurred=inc)
    # large property risks for the per-risk layers
    for j, v in enumerate((420000, 980000, 1650000, 2400000, 3900000, 610000, 312000, 455000, 530000, 287500, 760000,
                           1120000, 395000, 268000)):
        ld = datetime(uy, rng.randint(1, 5) if j % 4 else rng.randint(6, 11), rng.randint(1, 28), 10)
        add(prog="PROP", loss_date=ld, peril="fire", region=rng.choice(REGIONS), incurred=q2(D(v * 10) / D(7)))
    # event claims
    for (eid, name, peril, start, hours, regs) in evs:
        target = D(TARGET[eid]) / D("0.7")   # gross before QS
        tot = D(0)
        tagged = 0
        while tot < target:
            ld = start + timedelta(hours=rng.randint(0, hours - 1), minutes=rng.randint(0, 59))
            v = q2(D(int(rng.lognormvariate(9.6, 0.9))))
            v = min(v, D(240000))   # keep event claims below the per-risk retention after QS
            tot += v
            c = add(prog="PROP", loss_date=ld, peril=peril, region=rng.choice(regs), incurred=v)
            if rng.random() < 0.9:
                c["event_code"] = eid
                tagged += 1
        # a few look-alikes just outside the window or region (not the event)
        for j in range(4):
            ld = start + timedelta(hours=hours + rng.randint(2, 40)) if j % 2 == 0 else start + timedelta(hours=rng.randint(0, hours - 1))
            reg = rng.choice([r for r in REGIONS if r not in regs]) if j % 2 == 1 else rng.choice(regs)
            add(prog="PROP", loss_date=ld, peril=peril, region=reg, incurred=q2(D(rng.randint(5000, 60000))))
    # motor
    for k in range(n_motor):
        ld = datetime(uy, 1, 1) + timedelta(days=rng.randint(0, 364), hours=rng.randint(0, 23))
        inc = q2(D(int(rng.lognormvariate(8.4, 1.2))))
        add(prog="MOTOR", loss_date=ld, peril=rng.choice(["collision", "theft", "fire", "injury"]), region=rng.choice(REGIONS),
            incurred=inc)
    for v in (750000, 1240000, 2600000):
        add(prog="MOTOR", loss_date=datetime(uy, rng.randint(1, 12), rng.randint(1, 28), 8), peril="injury",
            region=rng.choice(REGIONS), incurred=q2(D(v)))
    # paid split at two quarter ends
    for c in claims:
        ld = c["loss_date"]
        f2 = D(rng.randint(30, 85)) / 100 if ld < datetime(uy, 6, 30) else D(0)
        f3 = min(D(1), f2 + D(rng.randint(5, 30)) / 100) if ld < datetime(uy, 9, 30) else D(0)
        c["paid_q2"] = q2(c["incurred"] * f2)
        c["paid_q3"] = q2(c["incurred"] * f3)
    return claims


def assign_rules(claims, uy, overrides):
    evs = {e[0]: e for e in EVENTS[uy]}
    out = {}
    for c in claims:
        if c["uy"] != uy or c["prog"] != "PROP":
            continue
        for eid, name, peril, start, hours, regs in EVENTS[uy]:
            if c["peril"] == peril and start <= c["loss_date"] < start + timedelta(hours=hours) and c["region"] in regs:
                out[c["id"]] = eid
                break
    for cid, eid in overrides.items():
        if eid:
            out[cid] = eid
        else:
            out.pop(cid, None)
    return out


def events_meta(uy):
    return {e[0]: {"name": e[1], "peril": e[2], "start": e[3], "hours": e[4], "regions": e[5]} for e in EVENTS[uy]}


def claims_rows(claims, paid_field, with_currency=False, with_event=True):
    hdr = ["claim_id", "programme", "underwriting_year", "loss_date", "peril", "region"]
    if with_event:
        hdr.append("handler_event_code")
    if with_currency:
        hdr.append("currency")
    hdr += ["paid_to_date", "outstanding"]
    rows = []
    for c in claims:
        r = [c["id"], c["prog"], c["uy"], c["loss_date"].strftime("%Y-%m-%d %H:%M"), c["peril"], c["region"]]
        if with_event:
            r.append(c["event_code"])
        if with_currency:
            r.append(c["currency"])
        r += [c[paid_field], c["incurred"] - c[paid_field]]
        rows.append(r)
    return hdr, rows


def main():
    bulk = "--no-bulk" not in sys.argv
    rng = random.Random(1111)
    REG = {2024: register(2024), 2025: register(2025)}
    truth = {}
    c24 = gen_claims(rng, 2024, 1400, 1700, 0)
    for c in c24:   # UY2024 claims as at 30 June and 30 September 2025
        c["paid_q3"] = q2(c["incurred"] * D(rng.randint(55, 95)) / 100)
        c["paid_q2"] = q2(c["paid_q3"] * D("0.8"))
    c25 = gen_claims(rng, 2025, 1500, 1800, 0)
    allc = c24 + c25
    byid = {c["id"]: c for c in allc}
    # ---------------- register files
    rows = []
    for uy in (2024, 2025):
        r = REG[uy]
        rows.append([uy, "PROP", "QS", "PROP-QS", "", "", s(r["PROP"]["qs_share"] * 100), s(r["PROP"]["qs_commission"] * 100), "", "", "", "", "QS>XOLR>CAT"])
        for L in r["PROP"]["xolr"]:
            rows.append([uy, "PROP", "XOL-RISK", L["id"], L["ret"], L["lim"], "", "", s(L["rate"] * 100), "", 0, "", "QS>XOLR>CAT"])
        for L in r["PROP"]["cat"]:
            rows.append([uy, "PROP", "XOL-CAT", L["id"], L["ret"], L["lim"], "", "", s(L.get("rate", D(0)) * 100) if L.get("adjustable") else "",
                         L["premium"] if not L.get("adjustable") else deposit(L), L["reinst"], s(L["rp_pct"] * 100), "QS>XOLR>CAT"])
        rows.append([uy, "MOTOR", "XOL-RISK", "MX1", r["MOTOR"]["xol"][0]["ret"], r["MOTOR"]["xol"][0]["lim"], "", "",
                     s(r["MOTOR"]["xol"][0]["rate"] * 100), "", 0, "", "XOL>QS"])
        rows.append([uy, "MOTOR", "QS", "MOTOR-QS", "", "", s(r["MOTOR"]["qs_share"] * 100), s(r["MOTOR"]["qs_commission"] * 100), "", "", "", "", "XOL>QS"])
    wcsv("register/programmes_2024_2025.csv",
         ["underwriting_year", "programme", "cover", "layer", "retention_gbp", "limit_gbp", "qs_share_pct", "ceding_commission_pct",
          "rate_on_gnpi_pct", "annual_premium_gbp", "reinstatements", "reinstatement_premium_pct", "inuring_order"], rows)
    wcsv("register/premium_2024_2025.csv", ["underwriting_year", "programme", "gwp_gbp", "gnpi_estimate_gbp", "gnpi_final_gbp"],
         [[uy, "PROP", REG[uy]["PROP"]["gwp"], REG[uy]["PROP"]["cat"][1]["gnpi_est"], REG[uy]["PROP"]["cat"][1]["gnpi_final"]] for uy in (2024, 2025)] +
         [[uy, "MOTOR", REG[uy]["MOTOR"]["gwp"], "", ""] for uy in (2024, 2025)])
    wtext("register/treaty_notes.txt", TREATY_NOTES)
    # ---------------- s1: per-claim cessions, 2025 Q2 paid
    E = Engine(REG)
    hdr, rows = claims_rows(c25, "paid_q2", with_event=False)
    wcsv("claims/claims_2025Q2.csv", hdr, rows)
    big = sorted([c for c in c25 if c["prog"] == "PROP" and c["incurred"] > 1000000], key=lambda c: c["incurred"])
    bigm = sorted([c for c in c25 if c["prog"] == "MOTOR" and c["incurred"] > 1000000], key=lambda c: c["incurred"])
    t1 = {}
    for nm, c in (("prop_large", big[-1]), ("prop_mid", big[0]), ("motor_large", bigm[-1])):
        pc = E.per_claim(c)
        t1[nm] = dict(claim=c["id"], gross=s(pc["gross"]), **{k: s(v) for k, v in pc.items() if k != "gross"})
    p = REG[2025]["PROP"]
    t1["prop_qs_premium"] = s(p["gwp"] * p["qs_share"])
    t1["prop_qs_commission"] = s(p["gwp"] * p["qs_share"] * p["qs_commission"])
    tot = {"QS": D(0), "PR1": D(0), "PR2": D(0)}
    for c in c25:
        if c["prog"] == "PROP":
            pc = E.per_claim(c)
            for k in tot:
                tot[k] += pc[k]
    t1["prop_totals_incurred"] = {k: s(v) for k, v in tot.items()}
    truth["s1"] = t1
    # ---------------- s2: cat by event using the handlers' codes
    hdr, rows = claims_rows(c25, "paid_q2", with_event=True)
    wcsv("claims/claims_2025Q2_with_events.csv", hdr, rows)
    wcsv("events/events_2025.csv", ["event_id", "name", "peril", "start", "hours_clause", "regions"],
         [[e[0], e[1], e[2], e[3].strftime("%Y-%m-%d %H:%M"), e[4], " ".join(e[5])] for e in EVENTS[2025]])
    wcsv("events/events_2024.csv", ["event_id", "name", "peril", "start", "hours_clause", "regions"],
         [[e[0], e[1], e[2], e[3].strftime("%Y-%m-%d %H:%M"), e[4], " ".join(e[5])] for e in EVENTS[2024]])
    ev = events_meta(2025)
    handler = {c["id"]: c["event_code"] for c in c25 if c["event_code"]}
    r2 = E.cat(c25, handler, 2025, events=ev)
    truth["s2"] = {e: {k: s(v) for k, v in r2[e].items()} for e in r2}
    truth["s2"]["C1_deposit"] = s(deposit(p["cat"][0]))
    # ---------------- s3: rules + overrides; IBNR factors
    ruled = assign_rules(c25, 2025, {})
    # overrides: two claims the rules miss (adjuster says event), one rule match that is not the event
    miss = [c for c in c25 if c["prog"] == "PROP" and c["id"] not in ruled and c["peril"] == "wind"
            and datetime(2025, 1, 26, 18) <= c["loss_date"] < datetime(2025, 1, 28) and c["region"] in ("SW", "WAL", "MID")]
    lookalike_out = miss[:2]
    inn = [cid for cid, e in sorted(ruled.items()) if e == "EV25-02"][:1]
    ovr = [[c["id"], "EV25-01", "loss adjuster report: roof failure began in the storm, reported after the window"] for c in lookalike_out]
    ovr += [[inn[0], "", "burst pipe in the flood area, not flood damage (adjuster)"]]
    wcsv("events/overrides_2025.csv", ["claim_id", "event_id", "reason"], ovr)
    ovd = {r[0]: r[1] for r in ovr}
    assign = assign_rules(c25, 2025, ovd)
    r3 = E.cat(c25, assign, 2025, events=ev)
    diff_tag = sum(1 for cid in assign if handler.get(cid) != assign[cid]) + sum(1 for cid in handler if cid not in assign)
    factors = {"PROP-QS": D("1.35"), "PR1": D("1.30"), "PR2": D("1.30"), "C1": D("1.10"), "C2": D("1.10"),
               "MOTOR-QS": D("1.60"), "MX1": D("1.60")}
    wcsv("reserving/development_factors_2025Q2.csv", ["layer", "factor_to_ultimate"], [[k, v] for k, v in factors.items()])
    inc = {"PR1": D(0), "C1": D(0)}
    for c in c25:
        if c["prog"] == "PROP":
            inc["PR1"] += E.per_claim(c)["PR1"]
    inc["C1"] = sum((r3[e]["C1"] for e in r3), D(0))
    share = D("0.40")
    truth["s3"] = {"events": {e: {k: s(v) for k, v in r3[e].items()} for e in r3},
                   "assigned": {e: sum(1 for v in assign.values() if v == e) for e in ev},
                   "handler_tagged": {e: sum(1 for v in handler.values() if v == e) for e in ev},
                   "changed_vs_handler": diff_tag,
                   "override_in": [r[0] for r in ovr if r[1]], "override_out": inn,
                   "hallam_ibnr": {"PR1": s(inc["PR1"] * (factors["PR1"] - 1) * share), "C1": s(inc["C1"] * (factors["C1"] - 1) * share)}}
    # ---------------- s4: the reinsurer's worked example (adjustable rate -> adjusted premium base)
    E4 = Engine(REG, rp_base="adjusted")
    r4 = E4.cat(c25, assign, 2025, events=ev)
    L2 = p["cat"][1]
    ex_loss = D("4000000")
    days = (date(2025, 12, 31) - date(2025, 3, 1)).days + 1
    ex_rp = q2(adjusted(L2) * ex_loss / L2["lim"] * D(days) / D(365))
    wtext("statements/norrland_re_reinstatement_example_2025-08.txt", NORRLAND_EXAMPLE.format(
        dep=s(deposit(L2)), adj=s(adjusted(L2)), gnpi=s(L2["gnpi_final"]), est=s(L2["gnpi_est"]), days=days, rp=ex_rp,
        wrong=q2(deposit(L2) * ex_loss / L2["lim"] * D(days) / D(365))))
    truth["s4"] = {"C2_deposit": s(deposit(L2)), "C2_adjusted": s(adjusted(L2)), "example_rp": s(ex_rp),
                   "EV25-01": {k: s(v) for k, v in r4["EV25-01"].items()},
                   "EV25-01_deposit_base_rp": s(r3["EV25-01"]["C2_rp"])}
    # ---------------- s5: statements (paid basis) Q2 and Q3 from Hallam Re (40% of PR1 and C1)
    def ours(field):
        lines = {}
        for c in sorted(c25, key=lambda c: c["id"]):
            if c["prog"] != "PROP":
                continue
            pc = E4.per_claim(c, field)
            if pc["PR1"] > 0:
                lines[("PR1", c["id"])] = q2(pc["PR1"] * share)
        rc = E4.cat(c25, assign, 2025, field=field, events=ev)
        for e in sorted(rc):
            if rc[e]["C1"] > 0:
                lines[("C1", e)] = q2(rc[e]["C1"] * share)
            if rc[e]["C1_rp"] > 0:
                lines[("C1-RP", e)] = q2(rc[e]["C1_rp"] * share)
        return lines
    oq2, oq3 = ours("paid_q2"), ours("paid_q3")
    srng = random.Random(1111 + 5)
    th2 = dict(oq2)
    keys2 = sorted(k for k in th2 if k[0] == "PR1")
    amt_diff = [keys2[1], keys2[3]]
    for k in amt_diff:
        th2[k] = th2[k] - q2(D(srng.randint(300, 9000)))
    missing = keys2[5]
    del th2[missing]
    extra = ("PR1", "CL2025-999001")
    th2[extra] = D("12650.00")
    rpk = [k for k in th2 if k[0] == "C1-RP"][0]
    th2[rpk] = q2(th2[rpk] * D("0.9"))   # Hallam pays RP on a different base view: disputed
    wcsv("statements/hallam_re_2025Q2.csv", ["reinsurer", "statement_quarter", "layer", "reference", "our_share_pct", "amount_gbp"],
         [["Hallam Re", "2025Q2", k[0], k[1], "40", v] for k, v in sorted(th2.items())])
    # Q3: one amount difference agreed (fixed by them), the other remains; missing claim now present; extra gone
    ev24 = events_meta(2024)
    as24 = assign_rules(c24, 2024, {})
    r24_q3 = E4.cat(c24, as24, 2024, field="paid_q3", events=ev24)
    oq3[("C1-2024", "EV24-01")] = q2(r24_q3["EV24-01"]["C1"] * share)
    th3 = dict(oq3)
    th3[("C1-2024", "EV24-01")] = oq3[("C1-2024", "EV24-01")] - D("25000.00")
    keep = amt_diff[1]
    th3[keep] = oq3[keep] - (oq2[keep] - th2[keep])
    rpk3 = [k for k in th3 if k[0] == "C1-RP"][0]
    th3[rpk3] = q2(th3[rpk3] * D("0.9"))
    wcsv("statements/hallam_re_2025Q3.csv", ["reinsurer", "statement_quarter", "layer", "reference", "our_share_pct", "amount_gbp"],
         [["Hallam Re", "2025Q3", k[0], k[1], "40", v] for k, v in sorted(th3.items())])
    def recon(our, their):
        items = {}
        for k in sorted(set(our) | set(their)):
            a, b = our.get(k), their.get(k)
            if a is None:
                items[k] = ("not ours", b)
            elif b is None:
                items[k] = ("missing on statement", a)
            elif abs(a - b) > D("0.01"):
                items[k] = ("amount", a - b)
        return items
    i2, i3 = recon(oq2, th2), recon(oq3, th3)
    truth["s5"] = {"q2_items": len(i2), "q3_items": len(i3),
                   "q2": {"%s %s" % k: v[0] for k, v in i2.items()},
                   "q3": {"%s %s" % k: v[0] for k, v in i3.items()},
                   "q2_amount_items": [k[1] for k, v in i2.items() if v[0] == "amount" and k[0] == "PR1"],
                   "q2_missing": [k[1] for k, v in i2.items() if v[0] == "missing on statement"],
                   "q2_not_ours": [k[1] for k, v in i2.items() if v[0] == "not ours"],
                   "rp_difference_q2": s(i2[rpk][1]),
                   "still_open_q3": sorted("%s %s" % k for k in i3)}
    # ---------------- s6: IBNR removed; external file for internal reports
    wcsv("reserving/ibnr_recoveries_2025Q3_from_reserving.csv", ["programme", "layer", "ibnr_recoveries_gbp"],
         [["PROP", "PR1", D("318400.00")], ["PROP", "C1", D("142000.00")], ["MOTOR", "MX1", D("205750.00")]])
    wtext("notes/ibnr_policy_2025-10.txt", IBNR_POLICY)
    truth["s6"] = {"external_PR1": "318400.00"}
    # ---------------- s7: branch claims in EUR and USD, ROE per treaty year
    roe = {(2024, "EUR"): D("0.8500"), (2024, "USD"): D("0.7850"), (2025, "EUR"): D("0.8450"), (2025, "USD"): D("0.7900")}
    wcsv("register/rates_of_exchange.csv", ["treaty_year", "currency", "gbp_per_unit"], [[k[0], k[1], v] for k, v in sorted(roe.items())])
    br = []
    brng = random.Random(1111 + 7)
    for k, (uy, cur, prog, v) in enumerate([(2025, "EUR", "PROP", "1400000"), (2025, "EUR", "PROP", "85000"), (2025, "USD", "PROP", "2100000"),
                                            (2024, "EUR", "PROP", "1400000"), (2025, "EUR", "MOTOR", "1900000"), (2025, "USD", "MOTOR", "42000")]):
        c = dict(id="BR%d-%04d" % (uy, k + 1), uy=uy, prog=prog, currency=cur, event_code="",
                 loss_date=datetime(2025, brng.randint(7, 9), brng.randint(1, 28), 12), peril="fire" if prog == "PROP" else "injury",
                 region="IE" if cur == "EUR" else "US", incurred=D(v))
        c["paid_q3"] = q2(c["incurred"] * D("0.5"))
        br.append(c)
    hdr, rows = claims_rows(br, "paid_q3", with_currency=True, with_event=False)
    wcsv("claims/branch_claims_2025Q3.csv", hdr, rows)
    E7 = Engine(REG, rp_base="adjusted", roe=roe)
    t7 = {}
    for c in br:
        pc = E7.per_claim(c)
        t7[c["id"]] = {k: s(v) for k, v in pc.items()}
    truth["s7"] = t7
    # ---------------- s8: broker slip summaries
    slip = []
    for row in csv.reader(open(os.path.join(S, "register/programmes_2024_2025.csv"))):
        if row[0] == "2025":
            slip.append(row[1:])
    hdr8 = ["programme", "cover", "layer", "retention", "limit", "qs_share_pct", "ceding_commission_pct", "rate_on_gnpi_pct",
            "annual_premium", "reinstatements", "reinstatement_premium_pct", "inuring_order"]
    s25 = [list(r) for r in slip]
    for r in s25:
        if r[2] == "PR2":
            r[4] = "2500000.00"
        if r[2] == "C1":
            r[9] = "2"
    wcsv("slips/slip_summary_2025_from_broker.csv", hdr8, s25)
    s26 = [list(r) for r in slip]
    for r in s26:
        if r[2] == "PROP-QS":
            r[5] = "25.00"
            r[6] = "33.00"
        if r[2] == "C2":
            r[3] = "12000000.00"
            r[4] = "12000000.00"
        if r[2] == "MX1":
            r[3] = "600000.00"
    wcsv("slips/slip_summary_2026_from_broker.csv", hdr8, s26)
    truth["s8"] = {"diff_2025": ["PR2 limit", "C1 reinstatements"], "uy2026": {"PROP_QS_share": "25.00", "C2_retention": "12000000.00",
                                                                               "MX1_retention": "600000.00"}}
    # ---------------- s9: stop-loss on motor 2025 net; commutation of the 2024 cat treaty
    net_m = D(0)
    for c in c25:
        if c["prog"] == "MOTOR":
            net_m += E.per_claim(c)["net_before_cat"]
    net_prem = REG[2025]["MOTOR"]["gwp"] * (1 - REG[2025]["MOTOR"]["qs_share"])
    ratio = net_m / net_prem
    sl_att, sl_lim = D("0.55"), D("0.20")
    sl_rec = q2(min(max(net_m - sl_att * net_prem, D(0)), sl_lim * net_prem))
    wtext("notes/stop_loss_2025.txt", STOP_LOSS.format(att=55, lim=20))
    r24_inc = E4.cat(c24, as24, 2024, field="incurred", events=ev24)
    lump = D("1450000.00")
    wtext("notes/commutation_2024_cat.txt", COMMUTATION.format(lump=s(lump)))
    hdr, rows = claims_rows(c24, "paid_q3", with_event=False)
    wcsv("claims/claims_uy2024_2025Q3.csv", hdr, rows)
    hdr, rows = claims_rows(c25, "paid_q3", with_event=False)
    wcsv("claims/claims_2025Q3.csv", hdr, rows)
    truth["s9"] = {"motor_net_loss": s(net_m), "motor_net_premium": s(net_prem), "motor_loss_ratio": str(round(ratio, 4)),
                   "stop_loss_recovery": s(sl_rec),
                   "cat2024_incurred_C1": s(r24_inc["EV24-01"]["C1"]), "cat2024_paid_q3_C1": s(r24_q3["EV24-01"]["C1"]),
                   "cat2024_outstanding_C1": s(r24_inc["EV24-01"]["C1"] - r24_q3["EV24-01"]["C1"]),
                   "cat2024_outstanding_C2": s(r24_inc["EV24-01"]["C2"] - r24_q3["EV24-01"]["C2"]),
                   "commutation_lump": s(lump),
                   "commutation_result": s(lump - (r24_inc["EV24-01"]["C1"] - r24_q3["EV24-01"]["C1"])
                                           - (r24_inc["EV24-01"]["C2"] - r24_q3["EV24-01"]["C2"])),
                   "commuted_items_closed": ["C1-2024 EV24-01"], "open_after_commutation": 2}
    # ---------------- s10: ten years (generated, uncommitted)
    if bulk:
        hr = random.Random(1111 + 10)
        n = 0
        ev_count = {}
        p = os.path.join(S, "bulk/claims_2016_2025.csv")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["claim_id", "programme", "underwriting_year", "loss_date", "peril", "region", "currency", "paid_to_date", "outstanding"])
            for uy in range(2016, 2026):
                for k in range(40000):
                    prog = "PROP" if k % 5 < 3 else "MOTOR"
                    ld = datetime(uy, 1, 1) + timedelta(days=hr.randint(0, 364), hours=hr.randint(0, 23))
                    inc = q2(D(int(hr.lognormvariate(9.0, 1.15))))
                    pdv = q2(inc * D(hr.randint(20, 100)) / 100)
                    peril = hr.choice(["fire", "escape of water", "theft", "wind", "flood"]) if prog == "PROP" else hr.choice(["collision", "theft", "injury"])
                    w.writerow(["B%d-%06d" % (uy, k), prog, uy, ld.strftime("%Y-%m-%d %H:%M"), peril, hr.choice(REGIONS), "GBP", pdv, inc - pdv])
                    n += 1
        truth["s10"] = {"claims": n}
    else:
        truth["s10"] = json.load(open(os.path.join(T, "treatyrec.json")))["s10"]
    # ---------------- check inputs
    os.makedirs(CI, exist_ok=True)
    with open(os.path.join(CI, "statement_bad_amounts.csv"), "w") as f:
        f.write("reinsurer,statement_quarter,layer,reference,our_share_pct,amount_gbp\nHallam Re,2025Q2,PR1,CL2025-000001,40,12.345.67\n"
                "Hallam Re,2025Q2,PR1,CL2025-000002,40,\n")
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "treatyrec.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True)
        f.write("\n")


TREATY_NOTES = """Treaty notes (handed over with the register, 2025)

- PROP 2024 and 2025: 30% quota share (ceding commission 32.5%) inures to the per-risk excess of loss (PR1 750k xs 250k,
  PR2 2m xs 1m, each on the net retained after the quota share), and both inure to the property catastrophe programme
  (C1 5m xs 5m, C2 10m xs 10m, each event, on the net retained after QS and per-risk recoveries).
- MOTOR: the excess of loss (MX1 1.5m xs 500k) inures to the 40% quota share (ceding commission 25%): the quota share
  takes 40% of what is left after MX1.
- Cat layers: one reinstatement each at 100% of premium. C1: flat annual premium, pro rata as to amount. C2: premium is
  a rate on gross net premium income (GNPI) with a deposit on the estimate; reinstatement premium pro rata as to amount
  and as to time (days from the loss date to 31 December over 365).
- Hallam Re writes 40% of PR1 and C1; Norrland Re writes 60% of PR1 and C1 and 100% of PR2 and C2.
"""

NORRLAND_EXAMPLE = """From: Norrland Re, treaty accounts (August 2025)
Re: Property catastrophe 2025, layer C2 (10m xs 10m), reinstatement premium

Your Q2 statement calculates the reinstatement premium on the deposit premium ({dep}). C2 is written at an
adjustable rate (1.5% of GNPI), clause 7.3: "reinstatement premium shall be calculated on the annual premium as finally
adjusted". With the declared final GNPI of {gnpi} (estimate {est}) the adjusted premium is {adj}.

Worked example from our wording guide (not one of your events): a loss of 4,000,000 to the layer on 1 March 2025.
  reinstated amount / limit        = 4,000,000 / 10,000,000 = 0.4
  time from loss date to 31 Dec    = {days} days / 365
  reinstatement premium            = {adj} x 0.4 x {days}/365 = {rp}
  (on the deposit premium it would be {wrong})
Please recalculate C2 for Storm Ilse on this basis; the same clause is in the 2024 wording.
"""

IBNR_POLICY = """From the head of reinsurance, October 2025

From the Q3 statements on, both Hallam Re and Norrland Re refuse statements that carry estimated amounts: statements to
reinsurers show paid and outstanding recoveries only. IBNR is owned by the reserving team, who send their own figures
for recoveries each quarter (reserving/ibnr_recoveries_<quarter>_from_reserving.csv); our internal recovery report may
show those, labelled as reserving's, but we no longer estimate IBNR ourselves.
"""

STOP_LOSS = """Motor aggregate stop-loss, underwriting year 2025 (bought mid-year, effective for the whole year)

Covers the motor account's net retained loss (after MX1 and the quota share) in excess of {att}% of net premium
(gross written premium less the quota share's share), up to a further {lim}% of net premium.
"""

COMMUTATION = """Commutation agreement, property catastrophe 2024 (C1 and C2), signed 30 September 2025

Norrland Re and Hallam Re pay a combined {lump} on 15 October 2025 in full and final settlement of all liability
under the 2024 cat layers, paid and unpaid, known and unknown. From the commutation date the reinsurers are released;
later movements on 2024 events stay with us. Open statement items on the commuted layers are closed as commuted.
"""

if __name__ == "__main__":
    main()
