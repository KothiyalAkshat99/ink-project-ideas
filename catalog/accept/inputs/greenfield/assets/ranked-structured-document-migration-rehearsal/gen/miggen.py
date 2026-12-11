#!/usr/bin/env python3
"""Generator for migdry (ranked-structured-document-migration-rehearsal): Dalia's couch/ folder + QA truth.

Stdlib only, deterministic (random.Random seeds below). Usage (from the assets folder):
    python3 -I gen/miggen.py --out samples --truth truth --check-inputs check_inputs           # small set, committed
    python3 -I gen/miggen.py --big --out samples --truth truth                                  # s9 full export (~250 MB)
The independent reference migrator below (Decimal money, Europe/London epochs, keyed-rider order by number) is the
truth for every check; it implements the mapping rules stated in the idea file, mapping v3 (s2-s7) and v4 (s8).
"""
import argparse, json, random, hashlib
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SEED_SMALL, SEED_BIG = 1304, 1805
N_POL, N_CUST = 4000, 2500
N_POL_BIG, N_CUST_BIG = 400_000, 99_000

FIRST = ["Aaliyah", "Adam", "Amelia", "Arjun", "Beth", "Callum", "Chloe", "Connor", "Daniel", "Deborah", "Eilidh",
         "Elliot", "Fatima", "Freya", "Gareth", "Grace", "Hamza", "Hannah", "Isaac", "Jasmine", "Jack", "Joanne",
         "Kieran", "Leah", "Liam", "Maisie", "Mohammed", "Naomi", "Nathan", "Olivia", "Owen", "Priya", "Rhys",
         "Ruth", "Ryan", "Saima", "Samuel", "Sophie", "Thomas", "Yasmin", "Zara", "Bogdan", "Agnieszka", "Siobhan"]
LAST = ["Ahmed", "Akhtar", "Atkinson", "Barker", "Begum", "Booth", "Bradley", "Brown", "Chapman", "Clarke", "Dawson",
        "Dixon", "Ellis", "Fletcher", "Greenwood", "Haigh", "Hussain", "Iqbal", "Jackson", "Kaur", "Kowalczyk",
        "Lister", "Marsden", "Mahmood", "Nolan", "O'Neill", "Parkinson", "Patel", "Robinson", "Shaw", "Sutcliffe",
        "Taylor", "Thornton", "Walsh", "Whitaker", "Wood", "Wright", "Yousaf", "Nowak", "McAllister"]
STREETS = ["Otley Road", "Kirkstall Lane", "Harehills Avenue", "Chapeltown Road", "Roundhay Road", "Street Lane",
           "Cardigan Road", "Royal Park Terrace", "Woodhouse Street", "Moor Grange View", "Stainbeck Lane",
           "Beckett Park Crescent", "Hyde Park Road", "Victoria Road", "Spen Lane", "Tong Road", "Selby Road"]
TOWNS = ["Leeds", "Leeds", "Leeds", "Horsforth", "Pudsey", "Morley", "Wetherby", "Otley", "Garforth", "Rothwell"]
OUTWARD = ["LS1", "LS2", "LS4", "LS6", "LS7", "LS8", "LS11", "LS12", "LS16", "LS17", "LS18", "LS20", "LS22", "LS25",
           "LS26", "LS27", "LS28"]
UNIT_BAD = "CIKMOV"            # letters never used first in a real inward unit: every postcode here is fictional
UNIT_OK = "ABDEFGHJLNPQRSTUWXYZ"
PRODUCTS = ["HOME", "HOME", "HOME", "LANDLORD", "CONTENTS", "SHOP"]
RIDERS = ["ACC", "PPS", "LEG", "HEC", "BIC"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DROP_APPROVED = ["fax_number", "broker_notes_old"]


# ----------------------------------------------------------------------------------------------- legacy writers
def london_midnight_ms(d):
    """epoch ms of local midnight in Europe/London (the old app stored dates that way). BST = last Sun Mar..Oct."""
    def last_sunday(y, m):
        x = date(y, m + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
        return x - timedelta(days=(x.weekday() + 1) % 7)
    bst = last_sunday(d.year, 3) < d <= last_sunday(d.year, 10)   # midnight is before the 01:00 UTC switch
    off = 1 if bst else 0
    dt = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) - timedelta(hours=off)
    return int(dt.timestamp() * 1000)


def fmt_date(rng, d, style=None):
    style = style or rng.choices(["dmy", "iso", "dmonyy", "epoch"], [45, 30, 15, 10])[0]
    if style == "dmy":
        return f"{d.day:02d}/{d.month:02d}/{d.year}"
    if style == "iso":
        return d.isoformat()
    if style == "dmonyy":
        return f"{d.day:02d}-{MONTHS[d.month - 1]}-{d.year % 100:02d}"
    return london_midnight_ms(d)


def money_legacy(rng, pence):
    pounds = Decimal(pence) / 100
    style = rng.choices(["gbp", "plain", "num", "comma"], [30, 35, 25, 10])[0]
    if style == "gbp":
        return f"£{pounds:,.2f}" if rng.random() < .5 else f"£{pounds:.2f}"
    if style == "plain":
        s = f"{pounds:.2f}"
        if s.endswith(".00") and rng.random() < .5:
            s = s[:-3]                          # whole pounds typed without pence
        return s
    if style == "num":
        return float(pounds) if pence % 100 else int(pounds)
    return f"{pounds:,.2f}"


def postcode(rng, low=False):
    pc = f"{rng.choice(OUTWARD)} {rng.randint(1, 9)}{rng.choice(UNIT_BAD)}{rng.choice(UNIT_OK)}"
    return pc.lower() if low else pc


def make_customer(rng, i):
    cid = f"{i:05d}"
    name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    dob = date(1940, 1, 1) + timedelta(days=rng.randint(0, 60 * 365))
    doc = {"_id": f"cust:{cid}", "_rev": f"{rng.randint(1, 9)}-{rng.getrandbits(128):032x}", "type": "customer",
           "name": name if rng.random() > .05 else "  " + name.replace(" ", "  ") + " ",
           "dob": f"{dob.day:02d}/{dob.month:02d}/{dob.year}",
           "email": (name.split()[0] + "." + name.split()[1]).lower().replace("'", "") + f"{rng.randint(1, 99)}@example.co.uk",
           "postcode": postcode(rng, rng.random() < .2), "created": fmt_date(rng, date(2013, 1, 1) + timedelta(days=rng.randint(0, 3000)))}
    if rng.random() < .1:
        doc["email"] = " " + doc["email"].upper()
    return doc


def make_policy(rng, i, cust_ids, orphan_rate=.006, draft_rate=.004, baddate_rate=.003):
    yr = rng.randint(13, 26)
    num = f"{i:06d}"
    pol = f"HB/{yr}/{num}"
    start = date(2000 + yr, 1, 1) + timedelta(days=rng.randint(0, 364))
    end = start + timedelta(days=365 if rng.random() > .02 else 182)
    doc = {"_id": f"pol:HB-{yr}-{num}", "_rev": f"{rng.randint(1, 14)}-{rng.getrandbits(128):032x}", "type": "policy"}
    doc["polNo"] = pol if rng.random() > .04 else " " + pol.lower() + " "
    cust = rng.choice(cust_ids)
    if rng.random() < orphan_rate:
        cust = f"{99100 + rng.randint(0, 899):05d}"   # ids above 99000 never exist
    if yr <= 15 and rng.random() < .6:
        doc["custRef"] = cust                    # 2013-2015 docs used custRef
    else:
        doc["customer_id"] = f"cust:{cust}"
    p = rng.choice(PRODUCTS)
    doc["product"] = p if rng.random() > .15 else p.capitalize()
    doc["inception"] = fmt_date(rng, start)
    doc["expiry"] = fmt_date(rng, end)
    if rng.random() < baddate_rate:
        doc["inception"] = f"{rng.choice([30, 31])}/02/{start.year}"
    pence = rng.randint(90, 2400) * 100 + rng.choice([0, 0, 0, rng.randint(1, 99)])
    doc["premium"] = money_legacy(rng, pence)
    ex = rng.choice([100, 150, 250, 250, 350, 500, 1000])
    r = rng.random()
    doc["excess"] = ex if r < .6 else (str(ex) if r < .8 else (f"{ex}.00" if r < .985 else ex + .5))
    if rng.random() > .07:
        doc["agent_code"] = f"AG{rng.randint(1, 48):03d}"
    st = rng.choices(["live", "LIVE", "lapsed", "LAPSED", "cancelled", None], [50, 10, 15, 5, 12, 8])[0]
    if st:
        doc["status"] = st
    line1 = f"{rng.randint(1, 240)} {rng.choice(STREETS)}"
    town = rng.choice(TOWNS)
    if rng.random() < .35:
        doc["addr1"], doc["addr_town"], doc["postcode"] = line1, town, postcode(rng, rng.random() < .3)
    else:
        doc["address"] = {"line1": line1, "town": town, "postcode": postcode(rng, rng.random() < .15)}
    nr = rng.choices([0, 1, 2, 3, 4], [35, 30, 20, 10, 5])[0]
    if nr:
        rs = []
        for k in range(nr):
            rs.append({"code": rng.choice(RIDERS), "sum_insured": money_legacy(rng, rng.choice([1000, 2500, 5000, 10000]) * 100),
                       "added": fmt_date(rng, start + timedelta(days=rng.randint(0, 200)), rng.choice(["dmy", "iso"]))})
        if rng.random() < .4:
            doc["riders"] = {f"r{k + 1}": x for k, x in enumerate(rs)}
        else:
            doc["riders"] = rs
    if rng.random() < .3:
        doc["fax_number"] = f"0113 496 0{rng.randint(0, 999):03d}"
    if rng.random() < .2:
        doc["broker_notes_old"] = rng.choice(["rang re renewal", "wants cheaper quote", "see email 2015",
                                              "claims history checked", "DD mandate chased"])
    if rng.random() < .12:
        doc["marketing_optin"] = rng.choice(["Y", "N", "y", True, False, "yes"])
    if rng.random() < draft_rate:
        doc = {"_id": doc["_id"], "_rev": doc["_rev"], "type": "policy", "draft": True, "product": doc["product"],
               "inception": doc["inception"]}
    return doc


def planted(cust_ids):
    """Hand-made docs that the checks name. Ids are fixed."""
    c = cust_ids
    base = lambda pid, **kw: dict({"_id": f"pol:HB-{pid[3:5]}-{pid[6:]}", "_rev": "4-8f0c2a7d1e9b4c3a5f6e7d8c9b0a1f2e",
                                    "type": "policy", "polNo": pid, "customer_id": f"cust:{c[7]}", "product": "HOME",
                                    "inception": "2016-04-01", "expiry": "2017-03-31", "premium": "£245.10",
                                    "excess": 250, "agent_code": "AG017", "status": "live",
                                    "address": {"line1": "14 Otley Road", "town": "Leeds", "postcode": "LS6 3KA"}}, **kw)
    P = {
        "P01": base("HB/14/900101", inception="03/12/2014", expiry="02/12/2015"),
        "P02": base("HB/14/900102", inception="12-Mar-14", expiry="11-Mar-15"),
        "P03": base("HB/14/900103", inception=london_midnight_ms(date(2014, 6, 1)),
                    expiry=london_midnight_ms(date(2015, 5, 31))),
        "P04": base("HB/16/900104", premium=312.45),
        "P05": base("HB/16/900105", premium="1,204.50"),
        "P06": base("HB/16/900106", premium="312"),
        "P07": base("HB/16/900107", excess=250.5),
        "P08": base("HB/16/900108", excess="250.00"),
        "P09": base("HB/16/900109", excess=99.99),
        "P10": base("HB/17/900110", riders={f"r{k}": {"code": RIDERS[k % 5], "sum_insured": f"£{k * 500:,}.00",
                                                      "added": f"{k:02d}/05/2017"} for k in (1, 10, 2, 3, 4, 5, 6, 7, 8, 9)}),   # stored key-sorted, as the old app's
                                                                                          # serializer wrote them
        "P11": base("HB/17/900111", riders=[{"code": "LEG", "sum_insured": "50000", "added": "2017-04-01"},
                                            {"code": "ACC", "sum_insured": 2500, "added": "14/09/2017"}]),
        "P12": base("HB/18/900112", address=None, addr1="7 Royal Park Terrace", addr_town="Leeds", postcode="ls6  1kb"),
        "P13": base("HB/18/900113", address={"line1": "Flat 12, Hollybank House, 221 Harehills Avenue (rear entrance by the garages)",
                                             "town": "Leeds", "postcode": "LS8 4MA"}),
        "P14": base("HB/14/900114", customer_id=None, custRef=c[11]),
        "P15": base("HB/13/900115", polNo=" hb/13/900115 "),
        "P16": base("HB/19/900116", agent_code=None),
        "P17": base("HB/19/900117", status=None),
        "P18": base("HB/20/900118", premium="£45.995"),
        "P19": base("HB/20/900119", marketing_optin="Y"),
        "P20": base("HB/21/900120", fax_number="0113 496 0412", broker_notes_old="spoke to Mrs Patel, wants DD on 1st"),
        "Q1": base("HB/21/900121", customer_id="cust:99123"),
        "Q2": {"_id": "pol:HB-22-900122", "_rev": "1-0d4c1f9e8a7b6c5d4e3f2a1b0c9d8e7f", "type": "policy", "draft": True,
               "product": "LANDLORD", "inception": "2022-08-01"},
        "Q3": base("HB/15/900123", inception="31/02/2015", expiry="29/02/2016"),
    }
    for k, d in P.items():
        for f in [f for f, v in d.items() if v is None]:
            del d[f]
        n = 2 + int(hashlib.sha256(d["_id"].encode()).hexdigest()[:2], 16) % 9
        d["_rev"] = f"{n}-" + hashlib.md5(d["_id"].encode()).hexdigest()
    return P


# ----------------------------------------------------------------------------------------------- reference migrator
class Q(Exception):
    def __init__(self, reason, field):
        self.reason, self.field = reason, field


def parse_date(v, field):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        utc = datetime.fromtimestamp(v / 1000, tz=timezone.utc)
        for off in (0, 1):                            # local midnight in London is 00:00 or 23:00 UTC
            d = (utc + timedelta(hours=off)).date()
            if london_midnight_ms(d) == v:
                return d.isoformat()
        return utc.date().isoformat()
    s = str(v).strip()
    try:
        if "/" in s:
            dd, mm, yy = s.split("/")
            return date(int(yy), int(mm), int(dd)).isoformat()
        if len(s) == 9 and s[2] == "-":
            dd, mon, yy = s.split("-")
            return date(2000 + int(yy), MONTHS.index(mon) + 1, int(dd)).isoformat()
        return date.fromisoformat(s).isoformat()
    except ValueError:
        raise Q("bad_date", field)


def money_pence(v):
    """-> (pence, exact). Decimal throughout; a bare whole number is pounds."""
    d = Decimal(repr(v)) if isinstance(v, float) else Decimal(str(v).replace("£", "").replace(",", "").strip())
    p = (d * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return int(p), (d * 100) == p


def norm_pc(s):
    s = "".join(str(s).split()).upper()
    return s[:-3] + " " + s[-3:]


def migrate_policy(d, customers, version=3, approvals=True):
    """-> (target dict, losses list). Raises Q for quarantine."""
    if d.get("draft") or "polNo" not in d or "premium" not in d:
        raise Q("half_written", "polNo" if "polNo" not in d else "draft")
    losses = []
    t = {"legacy_id": d["_id"], "legacy_rev": d["_rev"]}
    t["policy_number"] = d["polNo"].strip().upper()
    cref = d.get("customer_id", "").replace("cust:", "") or d.get("custRef", "")
    t["inception_date"] = parse_date(d["inception"], "inception")
    t["expiry_date"] = parse_date(d["expiry"], "expiry") if "expiry" in d else None
    if customers is not None and cref not in customers:
        raise Q("orphan_customer", "customer_id")
    t["customer_id"] = "C" + cref
    t["product"] = d["product"].upper()
    pence, exact = money_pence(d["premium"])
    t["premium_pence"] = pence
    if not exact:
        losses.append(("premium", str(d["premium"]), str(pence)))
    ex = Decimal(repr(d["excess"])) if isinstance(d["excess"], float) else Decimal(str(d["excess"]))
    exi = int(ex.quantize(Decimal(1), rounding=ROUND_HALF_UP))
    t["excess_gbp"] = exi
    if ex != exi:
        losses.append(("excess", str(d["excess"]), str(exi)))
    t["agent_code"] = d.get("agent_code") or ("UNASSIGNED" if version == 3 else None)
    t["status"] = (d.get("status") or ("live" if version == 3 else "unknown")).lower()
    if "address" in d:
        a = d["address"]
        line1, town, pc = a["line1"], a["town"], a["postcode"]
    else:
        line1, town, pc = d["addr1"], d["addr_town"], d["postcode"]
    if len(line1) > 60:
        losses.append(("address.line1", line1, line1[:60]))
        line1 = line1[:60]
    t["address"] = {"line1": line1, "town": town, "postcode": norm_pc(pc)}
    rs = d.get("riders", [])
    if isinstance(rs, dict):
        rs = [rs[k] for k in sorted(rs, key=lambda k: int(k[1:]))]
    out = []
    for n, r in enumerate(rs, 1):
        rp, rex = money_pence(r["sum_insured"])
        out.append({"seq": n, "code": r["code"], "sum_insured_pence": rp,
                    "added_date": parse_date(r["added"], f"riders[{n}].added"), "parent_policy": t["policy_number"]})
    t["riders"] = out
    if "marketing_optin" in d:
        v = d["marketing_optin"]
        t["marketing_opt_in"] = v if isinstance(v, bool) else str(v).strip().lower() in ("y", "yes", "true")
    else:
        t["marketing_opt_in"] = None
    return t, losses


def migrate_customer(d):
    return {"legacy_id": d["_id"], "legacy_rev": d["_rev"], "customer_id": "C" + d["_id"][5:],
            "full_name": " ".join(d["name"].split()), "date_of_birth": parse_date(d["dob"], "dob"),
            "email": d["email"].strip().lower(), "postcode": norm_pc(d["postcode"]),
            "created_date": parse_date(d["created"], "created")}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def run_all(pols, custs, version=3, check_customers=True):
    cust_ids = {c["_id"][5:] for c in custs} if check_customers else None
    ok, quar, losses = {}, {}, []
    for d in pols:
        try:
            t, l = migrate_policy(d, cust_ids, version)
            ok[d["_id"]] = t
            losses += [(d["_id"],) + x for x in l]
        except Q as q:
            quar[d["_id"]] = q.reason
    return ok, quar, losses


# ----------------------------------------------------------------------------------------------- dataset
def dataset(seed, npol, ncust):
    rng = random.Random(seed)
    custs = [make_customer(rng, i) for i in range(1, ncust + 1)]
    cust_ids = [c["_id"][5:] for c in custs]
    pols = [make_policy(rng, i, cust_ids) for i in range(1, npol + 1)]
    return pols, custs


def profile(pols):
    prof = {}
    for d in pols:
        for k, v in d.items():
            t = ("array" if isinstance(v, list) else "object" if isinstance(v, dict) else "boolean" if isinstance(v, bool)
                 else "number" if isinstance(v, (int, float)) else "string")
            prof.setdefault(k, {}).setdefault(t, 0)
            prof[k][t] += 1
    n = len(pols)
    return {k: {"types": v, "present": sum(v.values()), "missing": n - sum(v.values())} for k, v in sorted(prof.items())}


def nd(docs):
    return "".join(json.dumps(d, ensure_ascii=False) + "\n" for d in docs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs"); ap.add_argument("--big", action="store_true")
    o = ap.parse_args()
    S, T, C = Path(o.out) / "couch", Path(o.truth), Path(o.check_inputs)
    S.mkdir(parents=True, exist_ok=True); T.mkdir(parents=True, exist_ok=True)
    if o.big:
        pols, custs = dataset(SEED_BIG, N_POL_BIG, N_CUST_BIG)
        (S / "policies-full.ndjson").write_text(nd(pols))
        (S / "customers-full.ndjson").write_text(nd(custs))
        ok, quar, _ = run_all(pols, custs, 4)
        h = hashlib.sha256("".join(canon(ok[k]) + "\n" for k in sorted(ok)).encode()).hexdigest()
        by = {}
        for r in quar.values():
            by[r] = by.get(r, 0) + 1
        (T / "s9_full.json").write_text(json.dumps({"policies": len(pols), "migrated": len(ok), "quarantined": len(quar),
                                                     "by_reason": dict(sorted(by.items())), "migrated_canonical_sha256": h},
                                                    indent=1) + "\n")
        print("big", len(pols), len(ok), by)
        return
    pols, custs = dataset(SEED_SMALL, N_POL, N_CUST)
    cust_ids = [c["_id"][5:] for c in custs]
    P = planted(cust_ids)
    # planted docs go at fixed positions so the file looks unsorted, like a real _all_docs dump by _id
    for k, d in P.items():
        pols.insert(int(k[1:]) * 173 % len(pols), d)
    pols.sort(key=lambda d: d["_id"])            # _all_docs order
    (S / "policies-sample.ndjson").write_text(nd(pols))
    (S / "customers-sample.ndjson").write_text(nd(custs))
    (S / "target-schema.json").write_text(json.dumps(TARGET_SCHEMA, indent=2) + "\n")
    (S / "target-schema-customer.json").write_text(json.dumps(CUSTOMER_SCHEMA, indent=2) + "\n")
    (S / "approvals.yaml").write_text(APPROVALS)
    (S / "README-export.txt").write_text(EXPORT_NOTE)
    # check-time: an extra unapproved field nobody mapped
    C.mkdir(parents=True, exist_ok=True)
    extra = [dict(d) for d in pols[:300]]
    for i in (17, 88, 203):
        if extra[i].get("type") == "policy" and not extra[i].get("draft"):
            extra[i]["legacy_uw_score"] = 640 + i
    (C / "policies-extra-field.ndjson").write_text(nd(extra))
    a, b = APPROVALS.index("  - id: excess-rounding"), APPROVALS.index("  - id: premium-subpenny")
    (C / "approvals-no-excess.yaml").write_text(APPROVALS[:a] + APPROVALS[b:])   # an older draft without the excess sign-off
    extra_ids = [extra[i]["_id"] for i in (17, 88, 203) if "legacy_uw_score" in extra[i]]

    tw = lambda n, x: (T / n).write_text(json.dumps(x, indent=1, ensure_ascii=False) + "\n")
    prof = profile(pols)
    tw("s1_profile.json", {"docs": len(pols), "paths": sorted(prof), "profile": prof,
                           "agent_code_missing": prof["agent_code"]["missing"],
                           "status_missing": prof["status"]["missing"]})
    # v3, no customer check (s2-s6): planted showcase records, canonical
    show = {}
    cid = {c["_id"][5:] for c in custs}
    for k, d in P.items():
        try:
            t, l = migrate_policy(d, None, 3)
            show[k] = {"id": d["_id"], "canonical": canon(t), "losses": l, "riders": '"riders":' + canon(t["riders"])}
        except Q as q:
            show[k] = {"id": d["_id"], "quarantine": q.reason}
    tw("showcase_v3.json", show)
    ok3, quar3, losses = run_all(pols, custs, 3, check_customers=False)
    _, quar_all, _ = run_all(pols, custs, 3)      # ids quarantined from s7 on are left out of the id lists
    tw("s3_losses.json", {"rows": [list(x) for x in losses],
                          "excess_ids": sorted({x[0] for x in losses if x[1] == "excess" and x[0] not in quar_all}),
                          "premium_ids": sorted({x[0] for x in losses if x[1] == "premium"}),
                          "line1_ids": sorted({x[0] for x in losses if x[1] == "address.line1"}),
                          "no_loss_ids": [P["P08"]["_id"], P["P04"]["_id"], P["P05"]["_id"]]})
    # s6 round trip: original canonical for the showcase docs and two customers
    tw("s6_originals.json", {k: canon(d) for k, d in P.items()} | {"cust1": canon(custs[0]), "cust2": canon(custs[1])})
    tw("s6_customers.json", {"cust1": canon(migrate_customer(custs[0])), "cust2": canon(migrate_customer(custs[1])),
                             "spaced": [canon(migrate_customer(c)) for c in custs if c["name"] != " ".join(c["name"].split())][:3]})
    # s7 quarantine (v3 with customers)
    ok, quar, _ = run_all(pols, custs, 3)
    by = {}
    for r in quar.values():
        by[r] = by.get(r, 0) + 1
    tw("s7_quarantine.json", {"migrated": len(ok), "quarantined": len(quar), "by_reason": dict(sorted(by.items())),
                              "ids": quar, "id_list": sorted(quar)})
    # s8 v3 -> v4 diff (over the migrated set)
    ok4, quar4, _ = run_all(pols, custs, 4)
    diff = {}
    for k in sorted(ok):
        a, b = ok[k], ok4[k]
        f = [x for x in a if a[x] != b[x]]
        if f:
            diff[k] = f
    tw("s8_diff.json", {"changed": len(diff), "agent_code_ids": sorted(k for k, f in diff.items() if "agent_code" in f),
                        "status_ids": sorted(k for k, f in diff.items() if "status" in f),
                        "both_ids": sorted(k for k, f in diff.items() if len(f) == 2), "fields": diff,
                        "p16_v4": canon(ok4[P["P16"]["_id"]]), "p17_v4": canon(ok4[P["P17"]["_id"]])})
    tw("s5_approvals.json", {"extra_field": "legacy_uw_score", "extra_ids": extra_ids,
                             "optin_true_ids": sorted(k for k, t in ok3.items() if t["marketing_opt_in"] is True)[:5]})
    tw("s10_report.json", {"policies": len(pols), "customers": len(custs), "migrated": len(ok4),
                           "quarantined": len(quar4), "by_reason": dict(sorted(by.items())),
                           "lineage": LINEAGE, "approvals": DROP_APPROVED + ["excess_rounding", "premium_subpenny_rounding",
                                                                          "address_line1_truncation"]})
    print("small", len(pols), "migrated", len(ok), "quarantine", by, "losses", len(losses), "v4 diff", len(diff))


LINEAGE = {"policy_number": ["polNo"], "customer_id": ["customer_id", "custRef"], "product": ["product"],
           "inception_date": ["inception"], "expiry_date": ["expiry"], "premium_pence": ["premium"],
           "excess_gbp": ["excess"], "agent_code": ["agent_code"], "status": ["status"],
           "address.line1": ["address.line1", "addr1"], "address.town": ["address.town", "addr_town"],
           "address.postcode": ["address.postcode", "postcode"], "riders": ["riders"],
           "marketing_opt_in": ["marketing_optin"], "legacy_id": ["_id"], "legacy_rev": ["_rev"]}

TARGET_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "policy.v1.json",
    "title": "policy row for claims_platform.policies (Postgres JSONB column doc)",
    "type": "object",
    "additionalProperties": False,
    "required": ["legacy_id", "legacy_rev", "policy_number", "customer_id", "product", "inception_date",
                 "expiry_date", "premium_pence", "excess_gbp", "agent_code", "status", "address", "riders"],
    "properties": {
        "legacy_id": {"type": "string"}, "legacy_rev": {"type": "string"},
        "policy_number": {"type": "string", "pattern": "^HB/[0-9]{2}/[0-9]{6}$"},
        "customer_id": {"type": "string", "pattern": "^C[0-9]{5}$"},
        "product": {"enum": ["HOME", "LANDLORD", "CONTENTS", "SHOP"]},
        "inception_date": {"type": "string", "format": "date"},
        "expiry_date": {"type": "string", "format": "date"},
        "premium_pence": {"type": "integer", "minimum": 0},
        "excess_gbp": {"type": "integer", "minimum": 0},
        "agent_code": {"type": "string", "pattern": "^(AG[0-9]{3}|UNASSIGNED)$"},
        "status": {"enum": ["live", "lapsed", "cancelled"]},
        "address": {"type": "object", "additionalProperties": False, "required": ["line1", "town", "postcode"],
                    "properties": {"line1": {"type": "string", "maxLength": 60}, "town": {"type": "string"},
                                   "postcode": {"type": "string", "pattern": "^[A-Z]{1,2}[0-9][0-9A-Z]? [0-9][A-Z]{2}$"}}},
        "riders": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                   "required": ["seq", "code", "sum_insured_pence", "added_date", "parent_policy"],
                   "properties": {"seq": {"type": "integer", "minimum": 1}, "code": {"enum": RIDERS},
                                  "sum_insured_pence": {"type": "integer"}, "added_date": {"type": "string", "format": "date"},
                                  "parent_policy": {"type": "string"}}}},
        "marketing_opt_in": {"type": ["boolean", "null"]},
    },
}

CUSTOMER_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "customer.v1.json",
    "title": "customer row for claims_platform.customers (Postgres JSONB column doc)",
    "type": "object", "additionalProperties": False,
    "required": ["legacy_id", "legacy_rev", "customer_id", "full_name", "date_of_birth", "email", "postcode",
                 "created_date"],
    "properties": {
        "legacy_id": {"type": "string"}, "legacy_rev": {"type": "string"},
        "customer_id": {"type": "string", "pattern": "^C[0-9]{5}$"},
        "full_name": {"type": "string", "description": "single spaces, trimmed"},
        "date_of_birth": {"type": "string", "format": "date"},
        "email": {"type": "string", "description": "lower case, trimmed"},
        "postcode": {"type": "string", "pattern": "^[A-Z]{1,2}[0-9][0-9A-Z]? [0-9][A-Z]{2}$"},
        "created_date": {"type": "string", "format": "date"},
    },
}

APPROVALS = """# Approved lossy steps for the policies migration (signed off by Legal & Compliance, 2027-02-11)
# Anything lossy that is not listed here must stop the run.
approvals:
  - id: drop-fax
    field: fax_number
    action: drop
    reason: fax no longer used for policy correspondence; numbers kept in the reverse map only
    signed: L. Okafor (Compliance)
  - id: drop-old-notes
    field: broker_notes_old
    action: drop
    reason: free-text notes pre-2016, superseded by the CRM; retained in the reverse map for 7 years
    signed: L. Okafor (Compliance)
  - id: excess-rounding
    field: excess
    action: round
    rule: round half up to whole pounds
    signed: R. Sutcliffe (Underwriting)
  - id: premium-subpenny
    field: premium
    action: round
    rule: round half up to the penny (IPT calc left 3 decimals on a few 2020 renewals)
    signed: R. Sutcliffe (Underwriting)
  - id: line1-truncation
    field: address.line1
    action: truncate
    rule: first 60 characters; full text kept in the reverse map
    signed: D. Haddad (Engineering), countersigned L. Okafor
"""

EXPORT_NOTE = """How these exports were made (Dalia, 2027-02-04)

curl -s "$COUCH/policies/_all_docs?include_docs=true" | jq -c '.rows[].doc | select(.type=="policy")' > policies-sample.ndjson
(same for type=="customer"), run against the 2027-02-03 restore of the CouchDB 1.6 box, first 4,000 policies by _id
range plus every customer they could point to. Design docs (_design/*) left out.

Known mess from 11 years of the old broker app:
- dates: dd/mm/yyyy, ISO, 12-Mar-14, and epoch milliseconds (the 2016-2018 mobile app; it stored local midnight)
- premium: "£312.45", "312.45", "1,204.50", numbers, and whole pounds typed as "312"
- excess: number, string, "250.00", the odd 250.5
- riders: an array in newer docs, an object keyed r1, r2, ... in older ones
- address: nested object, or flat addr1 / addr_town / postcode on pre-2016 docs
- custRef instead of customer_id on 2013-2015 docs
- the old app half-wrote some drafts (draft: true, no polNo)
Target: claims_platform.policies (Postgres 16, JSONB doc column), schema in target-schema.json.
"""

if __name__ == "__main__":
    main()
