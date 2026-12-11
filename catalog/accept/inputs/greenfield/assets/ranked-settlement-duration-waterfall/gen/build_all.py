#!/usr/bin/env python3
"""Build every settletrace fixture (samples/) and truth file (truth/). Stdlib only, deterministic.

python3 -I gen/build_all.py            # s1-s8, s10 (committed)
python3 -I gen/build_all.py --big      # also the s9 August month (60 000 payments, ~130 MB, not committed)
Seeds: 316 (s1), 318 (s3), 327 (s4), 404 (s5), 505 (s6), 630 (s7), 707 (s8), 808 (s9).
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, random, statistics, uuid
from datetime import datetime, timedelta, timezone, date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import payfiles as pf   # noqa: E402

ROOT = HERE.parent
S, T = ROOT / "samples", ROOT / "truth"
UTC = timezone.utc

DEBTOR_GB = {"name": "Fenwright General Insurance plc",
             "iban": {"GBP": pf.iban("GB", "XINS", "404412", "31877206"), "USD": pf.iban("GB", "XINS", "404412", "72019455"),
                      "CAD": pf.iban("GB", "XINS", "404412", "72019463")},
             "bic": {"GBP": "XINSGB2LXXX", "USD": "XINSGB2LXXX", "CAD": "XINSGB2LXXX"}}
DEBTOR_IE = {"name": "Fenwright General Insurance DAC", "iban": {"EUR": pf.iban("IE", "XINS", "991204", "45220918")},
             "bic": {"EUR": "XINSIE2DXXX"}}
VENDORS = [("V-10014", "Brightwater Glass Repairs Ltd", "GBP", "FPS"), ("V-10022", "Halden Loss Adjusters Ltd", "GBP", "FPS"),
           ("V-10037", "Northgate Vehicle Bodyworks", "GBP", "FPS"), ("V-10041", "Corrie & Lyle Surveyors LLP", "GBP", "FPS"),
           ("V-10058", "Medway Flood Restoration Ltd", "GBP", "FPS"), ("V-10063", "Oakfield Locksmiths", "GBP", "FPS"),
           ("V-20011", "Ríordáin Engineering Ltd", "EUR", "SCT"), ("V-20019", "Lough Mask Building Services", "EUR", "SCT"),
           ("V-20026", "Grafton Medical Reports DAC", "EUR", "INST"), ("V-20031", "Kinsella Auto Glass", "EUR", "INST"),
           ("V-30004", "Calder & Pike Adjusting LLC", "USD", "GPI"), ("V-30009", "Bayshore Marine Surveyors Inc", "USD", "GPI"),
           ("V-30015", "Lakehead Claims Services Ltd", "CAD", "GPI")]
CRED_BIC = {"GBP": "XBRWGB2LXXX", "EUR": "XLRKIE2DXXX", "USD": "XCHSUS33XXX", "CAD": "XRBCCATTXXX"}
CORR = {"USD": ["XINSGB2LXXX", "XCITUS33XXX", "XCHSUS33XXX"], "CAD": ["XINSGB2LXXX", "XBNSCATTXXX", "XRBCCATTXXX"]}
RUNS = [(9, 30), (13, 30), (16, 0)]   # London-local payment runs


def w(rel, text, enc="utf-8", crlf=False):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding=enc, newline="\r\n" if crlf else "\n") as fh:
        fh.write(text)
    return p


def L(y, m, d, hh, mm, ss=0):
    """London local wall time -> UTC."""
    naive = datetime(y, m, d, hh, mm, ss, tzinfo=UTC)
    off = pf.london_offset(naive - timedelta(hours=1))
    return naive - timedelta(hours=off)


def next_run(t_utc):
    loc = t_utc + timedelta(hours=pf.london_offset(t_utc))
    d = loc.date()
    while True:
        if d.weekday() < 5:
            for hh, mm in RUNS:
                cand = L(d.year, d.month, d.day, hh, mm)
                if cand >= t_utc + timedelta(minutes=5):
                    return cand
        d += timedelta(days=1)


def next_bday(d):
    d = d + timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


class Gen:
    def __init__(self, seed, tag):
        self.r = random.Random(seed)
        self.tag = tag
        self.n = 0

    def uuid(self):
        return str(uuid.UUID(int=self.r.getrandbits(128), version=4))

    def payment(self, approved, vendor=None, amount=None, invoice=None, hold=None, e2e_suffix="", force_route=None,
                status="settled"):
        r = self.r
        self.n += 1
        v = vendor or VENDORS[r.randrange(len(VENDORS))]
        vid, vname, ccy, route = v
        route = force_route or route
        amount = amount if amount is not None else round(r.choice([r.uniform(80, 900), r.uniform(900, 6000),
                                                                    r.uniform(6000, 48000)]), 2)
        inv = invoice or "SUP-%05d" % r.randrange(20000, 29999)
        p = {"invoice": inv, "vendor": vid, "vendor_name": vname, "currency": ccy, "route": route, "amount": amount,
             "e2e": inv + (e2e_suffix or "-1"), "uetr": self.uuid(), "instr_id": "%s%06d" % (self.tag, self.n),
             "journal": "APJ-%06d" % (100000 + self.n // 7), "voucher": "APV-%07d" % (2000000 + self.n),
             "entity": "IE01" if ccy == "EUR" else "GB01", "creditor_bic": CRED_BIC[ccy],
             "creditor_acct": (pf.iban("GB", "XBRW", "%06d" % r.randrange(10**6), "%08d" % r.randrange(10**8)) if ccy == "GBP" else
                               pf.iban("IE", "XLRK", "%06d" % r.randrange(10**6), "%08d" % r.randrange(10**8)) if ccy == "EUR" else
                               "%010d" % r.randrange(10**10)),
             "vendor_ref": "CLM-%07d" % r.randrange(10**7), "charge_bearer": r.choice(["SHAR", "SHAR", "DEBT"]),
             "status": status, "t": {}}
        t = p["t"]
        t["approved"] = approved
        t["released"] = next_run(approved)
        t["accepted"] = t["released"] + timedelta(seconds=r.randint(90, 1100))
        cur = t["accepted"]
        p["exec_date"] = (t["released"] + timedelta(hours=pf.london_offset(t["released"]))).date().isoformat()
        if hold:
            t["hold_start"] = cur + timedelta(seconds=r.randint(30, 200))
            t["hold_end"] = t["hold_start"] + hold["duration"]
            p["hold_reason"] = hold["reason"]
            if hold.get("reject"):
                p["status"] = "rejected"
                t["rejected"] = t["hold_end"]
                return p
            cur = t["hold_end"]
        if route == "FPS":
            t["debited"] = cur + timedelta(seconds=r.randint(8, 70))
            t["credited"] = t["debited"] + timedelta(seconds=r.randint(4, 40))
        elif route == "INST":
            t["debited"] = cur + timedelta(seconds=r.randint(2, 9))
            t["credited"] = t["debited"] + timedelta(seconds=r.randint(1, 6))
        elif route == "SCT":
            loc = cur + timedelta(hours=pf.london_offset(cur))
            nd = next_bday(loc.date())
            t["debited"] = L(nd.year, nd.month, nd.day, 7, r.randint(5, 50), r.randint(0, 59))
            t["credited"] = t["debited"] + timedelta(seconds=r.randint(3 * 3600, 6 * 3600))
        else:  # GPI
            t["debited"] = cur + timedelta(seconds=r.randint(1200, 3 * 3600))
            hops = []
            h = t["debited"]
            for k in range(2):
                h = h + timedelta(seconds=r.randint(300, 4 * 3600))
                hops.append(h)
            t["gpi_hops"] = hops
            t["credited"] = hops[-1] + timedelta(seconds=r.randint(1800, 20 * 3600))
            ded = round(r.choice([0.0, 15.0, 20.0, 25.0]) if p["charge_bearer"] == "SHAR" else 0.0, 2)
            p["deducted"] = ded
            p["our_charge"] = round(r.choice([18.0, 22.5, 30.0]) if p["charge_bearer"] in ("SHAR", "DEBT") else 0.0, 2)
        return p


PHASES = ["approval", "bank_acceptance", "hold", "clearing", "beneficiary_credit"]


def waterfall(p, policy=None):
    t = dict(p["t"])
    flags = []
    if policy and t["approved"] > t["released"]:
        t["approved"] = t["released"]; flags.append("P1")
    if policy and p.get("debit_midnight"):
        t["debited"] = p["debit_from_acsc"]; flags.append("P2")
    if "credited" not in t:
        return None
    hold = (t["hold_end"] - t["hold_start"]).total_seconds() if "hold_start" in t else 0.0
    ph = {"approval": (t["released"] - t["approved"]).total_seconds(),
          "bank_acceptance": (t["accepted"] - t["released"]).total_seconds(), "hold": hold,
          "clearing": (t["debited"] - t["accepted"]).total_seconds() - hold,
          "beneficiary_credit": (t["credited"] - t["debited"]).total_seconds()}
    ph["total"] = (t["credited"] - t["approved"]).total_seconds()
    ph = {k: int(round(v)) for k, v in ph.items()}
    if flags:
        ph["flags"] = flags
    return ph


def hms(s):
    s = int(s); d, s = divmod(s, 86400); h, s = divmod(s, 3600); m, s = divmod(s, 60)
    return ("%dd " % d if d else "") + "%02d:%02d:%02d" % (h, m, s)


def write_trail(folder, pays, *, gen, stamp_tag, truncate=None, midnight=()):
    """Write the ERP export, pain.001 per run, pain.002 reports, camt.054 notifications and the gpi export."""
    files = {}
    name = lambda kind, t: "%s/%s_%s.xml" % (folder, kind, (t + timedelta(hours=pf.london_offset(t))).strftime("%Y%m%d_%H%M%S"))
    ev = {p["e2e"]: [] for p in pays}
    # ERP
    erp_name = "%s/D365_vendpayments_%s.csv" % (folder, stamp_tag)
    w(erp_name, pf.erp_csv(sorted(pays, key=lambda p: p["t"]["approved"])), enc="utf-8-sig", crlf=True)
    for p in pays:
        ev[p["e2e"]].append((p["t"]["approved"], "ERP approved", erp_name.split("/")[-1]))
    # pain.001 per (release time, entity)
    runs = {}
    for p in pays:
        runs.setdefault((p["t"]["released"], p["entity"]), []).append(p)
    for (rt, ent), ps in sorted(runs.items()):
        msg = "PAY%s%s" % ((rt + timedelta(hours=pf.london_offset(rt))).strftime("%Y%m%d%H%M"), ent)
        deb = DEBTOR_IE if ent == "IE01" else DEBTOR_GB
        fn = name("pain001_" + ent, rt)
        w(fn, pf.pain001(msg, rt, deb, ps))
        for p in ps:
            p["msg"] = msg
            ev[p["e2e"]].append((rt, "pain.001 released", fn.split("/")[-1]))
    # pain.002: one ACCP report per run (+ PDNG), then status reports for holds and settlement grouped per hour
    reps = {}
    for p in pays:
        t = p["t"]
        reps.setdefault(("acc", p["msg"]), []).append((p, "ACCP", t["accepted"], None))
        if "hold_start" in t:
            hk = ("hold", t["hold_start"].replace(minute=0, second=0))
            reps.setdefault(hk, []).append((p, "PDNG", t["hold_start"], (None, "SANCTIONS-SCREENING", p["hold_reason"])))
            if "rejected" in t:
                reps.setdefault(("rel", t["hold_end"]), []).append((p, "RJCT", t["hold_end"], ("RR04", None, "Regulatory reason")))
            else:
                reps.setdefault(("rel", t["hold_end"]), []).append((p, "ACSP", t["hold_end"], None))
        if "credited" in t and p["route"] != "GPI":
            reps.setdefault(("sc", t["credited"].replace(minute=0, second=0) + timedelta(hours=1)), []).append((p, "ACSC", t["credited"], None))
        if "debited" in t and p["route"] == "GPI":
            reps.setdefault(("sc", t["debited"].replace(minute=0, second=0) + timedelta(hours=1)), []).append((p, "ACSC", t["debited"], None))
    k = 0
    used = set()
    for key, items in sorted(reps.items(), key=lambda kv: max(i[2] for i in kv[1])):
        k += 1
        created = max(i[2] for i in items) + timedelta(seconds=40)
        fn = name("pain002", created)
        if fn in used:
            fn = fn.replace(".xml", "_%d.xml" % k)
        used.add(fn)
        off = pf.dublin_offset if all(i[0]["entity"] == "IE01" for i in items) else pf.london_offset
        w(fn, pf.pain002("STS%s%04d" % (stamp_tag.replace("-", ""), k), created, items[0][0]["msg"], items, off_fn=off))
        for p, st, t, rs in items:
            ev[p["e2e"]].append((t, "pain.002 " + st, fn.split("/")[-1]))
    # camt.054: debit notifications per account and hour
    notes = {}
    for p in pays:
        if "debited" in p["t"]:
            hk = p["t"]["debited"].replace(minute=0, second=0) + timedelta(hours=1)
            notes.setdefault((p["entity"], p["currency"], hk), []).append(p)
    out_files = []
    for (ent, ccy, hk), ps in sorted(notes.items(), key=lambda kv: kv[0][2]):
        created = hk + timedelta(minutes=5)
        if any(p["e2e"] in midnight for p in ps):
            created += timedelta(hours=6)
        deb = DEBTOR_IE if ent == "IE01" else DEBTOR_GB
        entries = []
        for p in ps:
            bk = p["t"]["debited"]
            if p["e2e"] in midnight:
                loc = bk + timedelta(hours=pf.london_offset(bk))
                bk = L(loc.year, loc.month, loc.day, 0, 0, 0)
                p["debit_midnight"] = True
                p["debit_from_acsc"] = p["t"]["credited"]
            entries.append((p, bk, (p["t"]["debited"] + timedelta(hours=pf.london_offset(p["t"]["debited"]))).date().isoformat(),
                            p["amount"], p.get("our_charge", 0.0)))
        fn = name("camt054_" + ent + "_" + ccy, created)
        w(fn, pf.camt054("NTF%s%s%s" % (ent, ccy, hk.strftime("%m%d%H")), created, deb["iban"][ccy], ccy, entries,
                         off_fn=pf.dublin_offset if ent == "IE01" else pf.london_offset))
        out_files.append(fn)
        for p, bk, vd, a, c in entries:
            ev[p["e2e"]].append((bk, "camt.054 debit booked", fn.split("/")[-1]))
    broken = None
    if truncate is not None:
        multi = [f for f in out_files if (S / f).read_text().count("<Ntry>") >= 3]
        broken = multi[truncate]
        data = (S / broken).read_text()
        cut = data.index("<Ntry>", data.index("<Ntry>") + 10) + 180
        (S / broken).write_text(data[:cut])
        # the payments in the broken file have no readable debit event
        txt = data[cut:]
        for p in pays:
            if p["e2e"] in txt:
                ev[p["e2e"]] = [e for e in ev[p["e2e"]] if e[2] != broken.split("/")[-1]]
                p["debit_lost"] = True
    # gpi tracker
    rows = []
    for p in pays:
        if p["route"] != "GPI" or "debited" not in p["t"]:
            continue
        t = p["t"]; ccy = p["currency"]; chain = CORR[ccy]
        rows.append((p["uetr"], t["debited"], "ACSP", "G000", chain[0], chain[1], ccy, p["amount"], None, "", None))
        rows.append((p["uetr"], t["gpi_hops"][0], "ACSP", "G000", chain[1], chain[2], ccy, p["amount"], None, "", None))
        rows.append((p["uetr"], t["gpi_hops"][1], "ACSP", "G004", chain[2], chain[2], ccy, p["amount"], None, "", None))
        ded = p.get("deducted", 0.0)
        rows.append((p["uetr"], t["credited"], "ACCC", "", chain[2], "", ccy, p["amount"], round(p["amount"] - ded, 2),
                     ccy if ded else "", ded if ded else None))
        ev[p["e2e"]] += [(t["debited"], "gpi ACSP G000", "gpi"), (t["gpi_hops"][0], "gpi ACSP G000", "gpi"),
                         (t["gpi_hops"][1], "gpi ACSP G004", "gpi"), (t["credited"], "gpi ACCC", "gpi")]
    if rows:
        rows.sort(key=lambda r: (r[1], r[0]))
        gname = "%s/gpi_tracker_export_%s.csv" % (folder, stamp_tag)
        w(gname, pf.gpi_csv(rows))
        for e2e in ev:
            ev[e2e] = [(a, b, gname.split("/")[-1] if c == "gpi" else c) for a, b, c in ev[e2e]]
    return ev, broken


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(rel):
    return hashlib.sha256((S / rel).read_bytes()).hexdigest()


def main():
    big = "--big" in sys.argv
    truth = {}
    import shutil
    for d in ["trail/s%d" % n for n in range(1, 9)] + ["notes"] + (["trail/s9"] if big else []):
        shutil.rmtree(S / d, ignore_errors=True)

    # ------------------------------------------------------------------ s1 + s2: one day of payment runs
    g = Gen(316, "A")
    pays = []
    for k in range(40):
        appr = L(2026, 3, 16, 8, 0) + timedelta(seconds=g.r.randint(0, 8 * 3600))
        pays.append(g.payment(appr))
    probe = g.payment(L(2026, 3, 16, 10, 12, 40), vendor=VENDORS[10], amount=18450.00, invoice="SUP-20419")
    pays.append(probe)
    ev, _ = write_trail("trail/s1", pays, gen=g, stamp_tag="2026-03-16")
    w("notes/phases.txt", """How I split a payment's time (agreed with the treasury manager, Feb 2026)
1 approval            ERP approved (ApprovedDateTime)        -> payment file released (pain.001 CreDtTm)
2 bank acceptance     file released                           -> bank accepts the payment (pain.002 ACCP)
3 hold                sanctions/AML hold (pain.002 PDNG)       -> released (pain.002 ACSP); zero if no hold
4 clearing            bank acceptance -> our account debited (camt.054 booking), minus any hold
5 beneficiary credit  our account debited -> beneficiary credited
                      (gpi tracker ACCC for SWIFT; pain.002 ACSC for Faster Payments and SEPA)
The five must add up to ERP approved -> beneficiary credited, to the second. Times are instants: convert every
file's clock to UTC before subtracting.
""")
    wf = {p["e2e"]: waterfall(p) for p in pays}
    truth["s1"] = {"probe": "SUP-20419", "probe_e2e": probe["e2e"], "probe_uetr": probe["uetr"],
                   "probe_events": [(iso(t), e, f) for t, e, f in sorted(ev[probe["e2e"]])],
                   "probe_event_count": len(ev[probe["e2e"]]), "payments": len(pays),
                   "routes": {r: sum(1 for p in pays if p["route"] == r) for r in ("FPS", "SCT", "INST", "GPI")}}
    truth["s2"] = {"probe": {k: v for k, v in wf[probe["e2e"]].items()},
                   "probe_hms": {k: hms(v) for k, v in wf[probe["e2e"]].items() if k != "flags"},
                   "all": wf, "total_seconds_sum": sum(v["total"] for v in wf.values())}

    # ------------------------------------------------------------------ s3: holds
    g = Gen(318, "B")
    pays3 = [g.payment(L(2026, 3, 18, 8, 0) + timedelta(seconds=g.r.randint(0, 7 * 3600))) for _ in range(20)]
    held = [g.payment(L(2026, 3, 18, 9, 41, 7), vendor=VENDORS[11], amount=27310.55, invoice="SUP-20488",
                      hold={"duration": timedelta(hours=3, minutes=12, seconds=31), "reason": "Name match on screening list, under review"}),
            g.payment(L(2026, 3, 18, 11, 5, 52), vendor=VENDORS[6], amount=8120.00, invoice="SUP-20491",
                      hold={"duration": timedelta(hours=26, minutes=4, seconds=9), "reason": "Beneficiary country review"}),
            g.payment(L(2026, 3, 18, 14, 22, 30), vendor=VENDORS[12], amount=4390.10, invoice="SUP-20502",
                      hold={"duration": timedelta(hours=5, minutes=47, seconds=0), "reason": "Name match on screening list, under review", "reject": True})]
    pays3 += held
    ev3, _ = write_trail("trail/s3", pays3, gen=g, stamp_tag="2026-03-18")
    truth["s3"] = {"held": {p["invoice"]: {"hold_seconds": int((p["t"]["hold_end"] - p["t"]["hold_start"]).total_seconds()),
                                           "status": p["status"], "reason": p["hold_reason"],
                                           "waterfall": waterfall(p)} for p in held},
                   "s1_probe_hold": 0}

    # ------------------------------------------------------------------ s4: clocks around the BST change
    g = Gen(327, "C")
    pays4 = []
    for k in range(24):
        appr = L(2026, 3, 27, 9, 0) + timedelta(seconds=g.r.randint(0, 8 * 3600))
        pays4.append(g.payment(appr))
    friday = g.payment(L(2026, 3, 27, 16, 50, 12), vendor=VENDORS[1], amount=2215.40, invoice="SUP-20533")
    friday2 = g.payment(L(2026, 3, 27, 15, 58, 3), vendor=VENDORS[10], amount=12900.00, invoice="SUP-20540")
    pays4 += [friday, friday2]
    for k in range(12):
        pays4.append(g.payment(L(2026, 3, 30, 8, 0) + timedelta(seconds=g.r.randint(0, 6 * 3600))))
    ev4, _ = write_trail("trail/s4", pays4, gen=g, stamp_tag="2026-03-27_to_31")
    wf4 = {p["e2e"]: waterfall(p) for p in pays4}
    naive = (friday["t"]["released"] + timedelta(hours=pf.london_offset(friday["t"]["released"]))) - \
            (friday["t"]["approved"] + timedelta(hours=pf.london_offset(friday["t"]["approved"])))
    # a notification that arrived after a later event: camt.054 file created after the gpi credit of SUP-20540?
    truth["s4"] = {"friday": {"e2e": friday["e2e"], "waterfall": wf4[friday["e2e"]], "approval_hms": hms(wf4[friday["e2e"]]["approval"]),
                              "naive_local_approval_seconds": int(naive.total_seconds())},
                   "friday2": {"e2e": friday2["e2e"], "waterfall": wf4[friday2["e2e"]],
                               "events": [(iso(t), e, f) for t, e, f in sorted(ev4[friday2["e2e"]])]},
                   "payments": len(pays4)}

    # ------------------------------------------------------------------ s5: instalments, charges, ledger
    g = Gen(404, "D")
    pays5 = []
    inst = [("SUP-20877", VENDORS[10], 31200.00, [15600.00, 15600.00]), ("SUP-20911", VENDORS[11], 12000.00, [6000.00]),
            ("SUP-20902", VENDORS[12], 5000.00, [5000.00]), ("SUP-20925", VENDORS[2], 2840.00, [1420.00, 1420.00])]
    ledger = []
    for inv, v, total, parts in inst:
        for j, a in enumerate(parts):
            appr = L(2026, 4, 7 + 7 * j, 10, 15 + j, 0)
            pays5.append(g.payment(appr, vendor=v, amount=a, invoice=inv, e2e_suffix="-%d" % (j + 1)))
        ledger.append((inv, v, total))
    for k in range(18):
        pays5.append(g.payment(L(2026, 4, 1, 9, 0) + timedelta(seconds=g.r.randint(0, 25 * 86400))))
    for p in pays5:
        if p["route"] == "GPI" and p["invoice"] == "SUP-20902":
            p["charge_bearer"] = "SHAR"; p["deducted"] = 20.0; p["our_charge"] = 22.5
    ev5, _ = write_trail("trail/s5", pays5, gen=g, stamp_tag="2026-04")
    # camt.053 month statement for the USD account (payments + charges as separate entries)
    usd = sorted([p for p in pays5 if p["currency"] == "USD" and "debited" in p["t"]], key=lambda p: p["t"]["debited"])
    ents = []
    for p in usd:
        bd = (p["t"]["debited"] + timedelta(hours=1)).date().isoformat()
        ents.append(("STMT-" + p["instr_id"], p["e2e"], bd, p["amount"], "PAYMENT", "DBIT"))
        if p.get("our_charge"):
            ents.append(("CHG-" + p["instr_id"], p["e2e"], bd, p["our_charge"], "CHARGE", "DBIT"))
    w("trail/s5/camt053_GB01_USD_202604.xml", pf.camt053("STM202604USD", L(2026, 5, 1, 6, 0), DEBTOR_GB["iban"]["USD"], "USD",
                                                        "2026-04-30", 250000.00, ents))
    lrows = ["Voucher,InvoiceId,VendorAccount,VendorName,InvoiceAmount,CurrencyCode,DueDate,Closed"]
    for inv, v, total in ledger:
        name = '"%s"' % v[1] if "," in v[1] else v[1]
        lrows.append("APINV-%s,%s,%s,%s,%.2f,%s,2026-04-30,%s" % (inv[4:], inv, v[0], name, total, v[2],
                                                                    "Yes"))
    w("trail/s5/ledger_AP_open_2026-04.csv", "\n".join(lrows) + "\n", enc="utf-8-sig", crlf=True)
    paid = {}
    for p in pays5:
        paid[p["invoice"]] = round(paid.get(p["invoice"], 0.0) + p["amount"], 2)
    truth["s5"] = {"instalments": {inv: {"invoice_total": total, "paid": paid[inv], "open": round(total - paid[inv], 2),
                                         "parts": len(parts)} for inv, v, total, parts in inst},
                   "usd_charges_total": round(sum(e[3] for e in ents if e[4] == "CHARGE"), 2),
                   "usd_charge_entries": sum(1 for e in ents if e[4] == "CHARGE"),
                   "sup20902_net_received": round(5000.00 - 20.0, 2), "mismatch_invoice": "SUP-20911"}

    # ------------------------------------------------------------------ s6: a month of mixed routes
    g = Gen(505, "E")
    pays6 = []
    mix = [VENDORS[i] for i in range(6)] * 50 + [VENDORS[6], VENDORS[7]] * 75 + [VENDORS[8], VENDORS[9]] * 40 + \
          [VENDORS[10], VENDORS[11], VENDORS[12]] * 23 + [VENDORS[10]]
    for v in mix:
        d0 = L(2026, 5, 1, 8, 0) + timedelta(days=g.r.randint(0, 28))
        while (d0 + timedelta(hours=1)).weekday() >= 5:
            d0 += timedelta(days=1)
        pays6.append(g.payment(d0 + timedelta(seconds=g.r.randint(0, 8 * 3600)), vendor=v))
    ev6, _ = write_trail("trail/s6", pays6, gen=g, stamp_tag="2026-05")
    med = {}
    for route in ("FPS", "SCT", "INST", "GPI"):
        ws = [waterfall(p) for p in pays6 if p["route"] == route]
        med[route] = {"n": len(ws)}
        for ph in PHASES + ["total"]:
            med[route][ph] = statistics.median(x[ph] for x in ws)
    diff_sct_inst = {ph: med["SCT"][ph] - med["INST"][ph] for ph in PHASES}
    truth["s6"] = {"medians_seconds": med, "sct_vs_inst_biggest_phase": max(diff_sct_inst, key=lambda k: abs(diff_sct_inst[k])),
                   "gpi_vs_fps_biggest_phase": max(PHASES, key=lambda ph: abs(med["GPI"][ph] - med["FPS"][ph])),
                   "payments": len(pays6)}

    # ------------------------------------------------------------------ s7: open items and a truncated file
    g = Gen(630, "F")
    pays7 = []
    for k in range(60):
        pays7.append(g.payment(L(2026, 6, 26, 8, 0) + timedelta(seconds=g.r.randint(0, 4 * 86400 + 7 * 3600))))
    cutoff = L(2026, 6, 30, 17, 0)
    ev7, broken = write_trail("trail/s7", pays7, gen=g, stamp_tag="2026-06-26_to_30", truncate=3)
    open7 = []
    for p in pays7:
        evs = [e for e in ev7[p["e2e"]] if e[0] <= cutoff]
        credited = any(e[1] in ("gpi ACCC", "pain.002 ACSC") and (p["route"] != "GPI" or e[1] == "gpi ACCC") for e in evs)
        released = any(e[1] == "pain.001 released" for e in evs)
        if released and not credited:
            open7.append(p)
    tot = {}
    for p in open7:
        tot[p["currency"]] = round(tot.get(p["currency"], 0.0) + p["amount"], 2)
    truth["s7"] = {"cutoff": "30/06/2026 17:00 London", "broken_file": broken.split("/")[-1],
                   "open_items": sorted(p["e2e"] for p in open7), "open_count": len(open7), "open_totals": tot,
                   "debit_unreadable": sorted(p["e2e"] for p in pays7 if p.get("debit_lost"))}

    # ------------------------------------------------------------------ s8: disputed timestamps + policy
    g = Gen(707, "G")
    pays8 = []
    for k in range(30):
        pays8.append(g.payment(L(2026, 7, 14, 8, 0) + timedelta(seconds=g.r.randint(0, 2 * 86400))))
    late = pays8[:4]
    for p in late:   # the D365 batch job stamped approval when the journal was posted, hours late
        p["t"]["approved"] = p["t"]["released"] + timedelta(seconds=g.r.randint(2 * 3600, 5 * 3600))
    mid = [p["e2e"] for p in pays8[10:13] if p["route"] in ("FPS", "SCT", "INST")]
    ev8, _ = write_trail("trail/s8", pays8, gen=g, stamp_tag="2026-07-14_to_15", midnight=set(mid))
    w("trail/s8/policy.yaml", """# Timestamp policy for disputed payment trails (treasury, v3, approved 01/07/2026)
policy_version: 3
rules:
  - id: P1
    name: approval stamped after release
    when: ERP ApprovedDateTime is later than the pain.001 CreDtTm that carried the payment
    use: the pain.001 CreDtTm as the approval time (approval phase = 0)
    note: the D365 batch job writes the approval time when the journal is posted
  - id: P2
    name: date-only bank booking
    when: camt.054 BookgDt is exactly 00:00:00 local time
    use: the pain.002 ACSC time as the debit time (beneficiary credit phase = 0)
    note: the bank books some same-day items with a date only
report: show both times and the rule id for every payment a rule changed
""")
    wf8 = {p["e2e"]: waterfall(p, policy=True) for p in pays8}
    truth["s8"] = {"p1": sorted(p["e2e"] for p in late), "p2": sorted(mid),
                   "examples": {p["e2e"]: wf8[p["e2e"]] for p in late[:1] + [x for x in pays8 if x["e2e"] in mid][:1]}}

    # ------------------------------------------------------------------ s9: a big month (staging only)
    if big:
        g = Gen(808, "H")
        months = []
        for k in range(60000):
            d0 = L(2026, 8, 3, 8, 0) + timedelta(days=g.r.randint(0, 25))
            while (d0 + timedelta(hours=1)).weekday() >= 5:
                d0 -= timedelta(days=1)
            p = g.payment(d0 + timedelta(seconds=g.r.randint(0, 8 * 3600)))
            if g.r.random() < 0.012:
                p["erp_status"] = "Cancelled"; p["status"] = "cancelled"
            months.append(p)
        live = [p for p in months if p["status"] != "cancelled"]
        write_trail("trail/s9", live, gen=g, stamp_tag="2026-08")
        w("trail/s9/D365_vendpayments_2026-08.csv", pf.erp_csv(sorted(months, key=lambda p: p["t"]["approved"])),
          enc="utf-8-sig", crlf=True)
        coh = {}
        for p in months:
            ap = p["t"]["approved"]
            wk = (ap + timedelta(hours=1)).isocalendar()[1]
            c = coh.setdefault(str(wk), {"released": 0, "cancelled": 0, "totals": []})
            if p["status"] == "cancelled":
                c["cancelled"] += 1
            else:
                c["released"] += 1
                c["totals"].append(waterfall(p)["total"])
        truth_s9 = {wk: {"released": c["released"], "cancelled": c["cancelled"],
                         "median_total_s": statistics.median(c["totals"])} for wk, c in sorted(coh.items())}
        (T / "s9_cohorts.json").parent.mkdir(parents=True, exist_ok=True)
        (T / "s9_cohorts.json").write_text(json.dumps({"payments": len(months), "cohorts": truth_s9}, indent=1, sort_keys=True) + "\n")

    # ------------------------------------------------------------------ s10: the manager's questions
    w("notes/bridge_questions.txt", """From the treasury manager (for the May bridge)
1. If I rerun your numbers next quarter from the same files, do I get exactly the same figures?
2. Which files went in? I want to be able to prove nothing was swapped.
3. Which timestamp policy was used, and how many payments did it change?
4. Median days from ERP approval to beneficiary credit, per route, May 2026.
5. Which phase explains the gap between SEPA credit transfers and SEPA Instant?
""")
    may_files = sorted(str(p.relative_to(S)) for p in (S / "trail/s6").glob("*"))
    truth["s10"] = {"may_inputs": len(may_files), "pain001_first": may_files[[i for i, f in enumerate(may_files) if "pain001" in f][0]],
                    "pain001_first_sha256": sha(may_files[[i for i, f in enumerate(may_files) if "pain001" in f][0]]),
                    "erp_may_sha256": sha("trail/s6/D365_vendpayments_2026-05.csv")}
    T.mkdir(parents=True, exist_ok=True)
    (T / "settletrace.json").write_text(json.dumps(truth, indent=1, sort_keys=True, ensure_ascii=False, default=str) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
