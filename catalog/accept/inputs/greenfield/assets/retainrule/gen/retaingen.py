"""retainrule asset generator: Ilse's schedule/, mappings/, exports/, notes/, share-testcopy/, plus check_inputs/ and
truth/. Deterministic (random.Random seeds, no clock, no network). Run from the assets folder:
    python3 -I gen/retaingen.py
The second half is a small reference model of the rules the card states (classification, triggers, revisions with
transitions, holds, proposals, queue, manifests, certificates) used only to write truth/."""
import calendar
import csv
import io
import json
import os
import random
import re
import shutil
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schedule as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM = os.path.join(ROOT, "samples")
TRU = os.path.join(ROOT, "truth")
CHK = os.path.join(ROOT, "check_inputs")


def w(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="") as f:
        f.write(text)


def csv_text(header, rows):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\r\n")
    wr.writerow(header)
    for r in rows:
        wr.writerow(r)
    return b.getvalue()


def d(s):
    return date.fromisoformat(s) if s else None


def add_years(t, n):
    try:
        return t.replace(year=t.year + n)
    except ValueError:  # 29 Feb
        return t.replace(year=t.year + n, day=28)


def eofy(t):
    m = date(t.year, 3, 31)
    return m if t <= m else date(t.year + 1, 3, 31)


def month_end(ym):
    y, m = map(int, ym.split("-"))
    return date(y, m, calendar.monthrange(y, m)[1])


SURN = ["Harlow", "Okonjo", "Ferreira", "Lindqvist", "Brennan", "Achterberg", "Nakashima", "Duval", "Mensah",
        "Castellano", "Whitcombe", "Varga", "Oyelaran", "Petrakis", "Sandhu", "Kowalczyk", "Moreau", "Tiernan",
        "Haddad", "Ekwueme", "Rossiter", "Bianchi", "Halloran", "Iqbal", "Strand", "Delacroix", "Abernethy"]
INIT = "abcdefghjklmnprstw"
TOPICS = ["Marine carbon cycling", "Soil microbiome resilience", "Urban heat islands", "Coastal sediment transport",
          "Early-years literacy", "Battery recycling chemistry", "Rural broadband adoption", "Antimicrobial resistance",
          "Peatland restoration", "Machine translation for minority languages", "Glacier mass balance",
          "Dementia care pathways", "Hydrogen storage alloys", "Pollinator decline", "Flood forecasting",
          "Medieval trade networks", "Quantum sensing", "Wildfire smoke exposure", "Bridge fatigue monitoring",
          "Plastic degradation in estuaries", "Child poverty measurement", "Seagrass mapping", "Volcanic ash dispersion"]
SUPPLIERS = ["Northfield-Office-Supplies", "Brightline-IT-Services", "Harbour-Facilities", "Cobalt-Travel",
             "Meridian-Legal", "Quayside-Catering", "Lantern-Print", "Westgate-Cleaning"]


# ----------------------------------------------------------------------------------------------- data
def people(rng, n):
    out = set()
    while len(out) < n:
        out.add(f"{rng.choice(INIT)}.{rng.choice(SURN).lower()}")
    return sorted(out)


def rand_date(rng, a, b):
    a, b = d(a), d(b)
    return a + timedelta(days=rng.randrange((b - a).days + 1))


def build_fileshare(rng, owners):
    rows = []  # path, files, bytes, created, modified, owner, folder_closed

    def add(path, created, closed, modified=None, owner=None):
        created = created if isinstance(created, date) else d(created)
        closed = closed if (closed is None or isinstance(closed, date)) else d(closed)
        if modified is None:
            if closed is None:   # live folders have recent activity
                start = max(created, date(2024, 7, 1))
                modified = start + timedelta(days=rng.randrange(max(1, (date(2026, 1, 20) - start).days)))
            else:
                modified = created + timedelta(days=rng.randrange(max(1, (closed - created).days)))
        n = rng.randrange(3, 180)
        rows.append([path, n, n * rng.randrange(40_000, 900_000), created.isoformat(), modified.isoformat(),
                     owner or rng.choice(owners), closed.isoformat() if closed else ""])

    for y in range(2006, 2026):
        for mth in (3, 6, 9, 12):
            c = date(y, mth, rng.randrange(5, 25))
            add(f"Board/{y}/{y}-{mth:02d}-Board", c, c + timedelta(days=40))
        c = date(y, 6, 14)
        add(f"Board/Committees/Audit/{y}-06", c, c + timedelta(days=30))
    for y in range(2014, 2026):
        for t in rng.sample(TOPICS, 8):
            c = rand_date(rng, f"{y}-01-05", f"{y}-12-15")
            add(f"Corporate/Correspondence/{y}/{t.replace(' ', '-')}", c, None if rng.random() < .5 else c + timedelta(days=200))
    for y in range(2018, 2026):
        for k in range(1, 9):
            c = rand_date(rng, f"{y}-01-05", f"{y}-11-30")
            add(f"Corporate/FOI/FOI-{y}-{k * 7:03d}", c, c + timedelta(days=rng.randrange(20, 60)))
    for fy in range(2012, 2026):
        lab = f"FY{fy}-{(fy + 1) % 100:02d}"
        add(f"Finance/Accounts/{lab}", date(fy, 4, 1), date(fy + 1, 9, 30))
        for k in range(8):
            closed = date(fy + 1, 3, 31) if fy < 2025 else None
            add(f"Finance/Payments/{lab}/PV-{(fy % 100) * 100 + k * 11 + 3:04d}", date(fy, 4, 1) + timedelta(days=45 * k), closed)
        for sup in rng.sample(SUPPLIERS, 5):
            closed = date(fy + 1, 3, 31) if fy < 2025 else None
            add(f"Finance/Invoices/{sup}/{lab}", date(fy, 4, 1), closed)
    staff = []
    for k in range(140):
        eid = f"E{1000 + k * 3}"
        start = rand_date(rng, "2004-01-01", "2024-06-30")
        left = None
        if rng.random() < .62:
            left = start + timedelta(days=rng.randrange(300, 4500))
            if left > date(2025, 12, 31):
                left = None
        if k % 9 == 4:
            left = rand_date(rng, "2019-05-02", "2020-04-28")
        staff.append((eid, start, left))
        add(f"HR/Personnel/{eid}", start, left)
        if k % 4 == 0:
            add(f"HR/Personnel/{eid}/Payroll", start, left)
    for k in range(26):
        c = rand_date(rng, "2016-01-10", "2025-09-30")
        camp = f"REC-{c.year}-{k + 1:02d}"
        add(f"HR/Recruitment/{camp}/Unsuccessful", c, c + timedelta(days=rng.randrange(40, 90)))
        add(f"HR/Recruitment/{camp}/Appointed", c, c + timedelta(days=rng.randrange(40, 90)))
    grants = []
    for y in range(2010, 2026):
        for k in range(10):
            ref = f"GR-{y}-{k * 37 + 11:04d}"
            c = rand_date(rng, f"{y}-02-01", f"{y}-10-30")
            end = c + timedelta(days=rng.randrange(700, 1800))
            closed = end if end < date(2026, 1, 1) else None
            grants.append((ref, c, end))
            add(f"Grants/{y}/Awards/{ref}", c, closed)
        for k in range(14):
            ref = f"GR-{y}-{k * 29 + 503:04d}"
            c = rand_date(rng, f"{y}-02-01", f"{y}-10-30")
            add(f"Grants/{y}/Declined/{ref}", c, c + timedelta(days=rng.randrange(60, 200)) if y < 2025 or k % 2 else None)
        for k in range(6):
            ref = f"GR-{y}-{k * 31 + 1009:04d}"
            c = rand_date(rng, f"{y}-02-01", f"{y}-10-30")
            add(f"Grants/{y}/Reviews/{ref}", c, c + timedelta(days=rng.randrange(60, 150)))
    for y in (2024, 2025):
        for mth in range(1, 13):
            add(f"IT/Logs/{y}-{mth:02d}", date(y, mth, 1), date(y, mth, calendar.monthrange(y, mth)[1]))
    for k in range(48):
        c = rand_date(rng, "2008-01-01", "2024-12-31")
        end = c + timedelta(days=rng.randrange(200, 1500))
        add(f"Projects/PRJ-{c.year % 100:02d}{k:02d}", c, end if end < date(2026, 1, 15) else None)
    # unclassified and traps
    for u in rng.sample(owners, 6):
        c = rand_date(rng, "2015-01-01", "2025-06-01")
        add(f"Scratch/{u}/old-drafts", c, None)
    add("Corporate/FOI/FOI-2020-099", "2020-02-03", "2020-02-29")         # closed on a leap day
    add("Shared/Misc/Christmas-party-2019", "2019-11-01", "2020-01-10")
    add("Shared/Misc/Car-park-permits", "2017-03-01", None)
    g = grants[23]
    add(f"Grants/{g[1].year}/Awards/{g[0]}/Final-report", g[1], g[2] if g[2] < date(2026, 1, 1) else None)
    add("finance/payments/FY2013-14/PV-1388", "2013-11-02", "2014-03-31")      # lower-case path (NTFS)
    add("GRANTS/2017/Declined/GR-2017-0910", "2017-05-03", "2017-09-12")
    add("HR/Personnel/E1093/payroll", "2011-03-01", "2018-07-31")
    rows.sort(key=lambda r: r[0].lower())
    return rows, grants, staff


def build_cases(rng, owners, grants):
    rows = []  # case_id,case_type,title,status,opened,closed,grant_end,outcome,custodian,programme
    progs = ["Environment", "Health", "Engineering", "Humanities", "Physical Sciences", "Social Sciences"]
    for ref, c, end in grants:
        closed = end + timedelta(days=rng.randrange(20, 120))
        st = "CLOSED" if closed < date(2026, 1, 20) else "ACTIVE"
        rows.append([ref, "GRANT", f"{rng.choice(TOPICS)} ({ref})", st, c.isoformat(),
                     closed.isoformat() if st == "CLOSED" else "", end.isoformat(), "FUNDED", rng.choice(owners), rng.choice(progs)])
    for y in range(2012, 2026):
        for k in range(18):
            ref = f"GR-{y}-{k * 13 + 2003:04d}"
            c = rand_date(rng, f"{y}-01-10", f"{y}-10-30")
            closed = c + timedelta(days=rng.randrange(50, 220))
            st = "CLOSED" if closed < date(2026, 1, 20) else "OPEN"
            rows.append([ref, "GRANT", f"{rng.choice(TOPICS)} (application {ref})", st, c.isoformat(),
                         closed.isoformat() if st == "CLOSED" else "", "", "WITHDRAWN" if k % 7 == 3 else "DECLINED",
                         rng.choice(owners), rng.choice(progs)])
        for k in range(6):
            ref = f"REV-{y}-{k * 17 + 101:04d}"
            c = rand_date(rng, f"{y}-01-10", f"{y}-10-30")
            closed = c + timedelta(days=rng.randrange(30, 120))
            st = "CLOSED" if closed < date(2026, 1, 20) else "OPEN"
            rows.append([ref, "REVIEW", f"Panel review round {k + 1} {y}", st, c.isoformat(),
                         closed.isoformat() if st == "CLOSED" else "", "", "", rng.choice(owners), rng.choice(progs)])
    for y in range(2016, 2026):
        for k in range(5):
            ref = f"FOI-{y}-{k * 9 + 4:03d}"
            c = rand_date(rng, f"{y}-01-10", f"{y}-11-30")
            closed = c + timedelta(days=rng.randrange(15, 40))
            rows.append([ref, "FOI", "Request for information", "CLOSED", c.isoformat(), closed.isoformat(), "", "",
                         rng.choice(owners), ""])
            ref = f"CMP-{y}-{k * 11 + 2:03d}"
            c = rand_date(rng, f"{y}-01-10", f"{y}-11-30")
            rows.append([ref, "COMPLAINT", "Complaint about funding decision", "CLOSED", c.isoformat(),
                         (c + timedelta(days=50)).isoformat(), "", "", rng.choice(owners), rng.choice(progs)])
    for k in range(7):
        c = rand_date(rng, "2015-01-01", "2024-01-01")
        rows.append([f"AUD-{c.year}-{k + 1:02d}", "AUDIT", "Internal audit assignment", "CLOSED", c.isoformat(),
                     (c + timedelta(days=90)).isoformat(), "", "", rng.choice(owners), ""])
    rows.sort(key=lambda r: r[0])
    return rows


FS_HDR = ["path", "files", "bytes", "created", "modified", "owner", "folder_closed"]
CS_HDR = ["case_id", "case_type", "title", "status", "opened", "closed", "grant_end", "outcome", "custodian", "programme"]


# ----------------------------------------------------------------------------------------------- reference model
def path_match(pat, path):
    # explicit segment matcher: '*' = one segment, '**' = zero or more segments
    ps, xs = pat.lower().split("/"), path.lower().split("/")

    def m(i, j):
        if i == len(ps):
            return j == len(xs)
        if ps[i] == "**":
            return any(m(i + 1, k) for k in range(j, len(xs) + 1))
        if j == len(xs):
            return False
        return re.fullmatch(re.escape(ps[i]).replace(r"\*", "[^/]*"), xs[j]) is not None and m(i + 1, j + 1)
    return m(0, 0)


def parse_map(text):
    m = {"rules": [], "dates": {}, "key": None, "system": None}
    for ln, line in enumerate(text.splitlines(), 1):
        line = line.split("#")[0].strip() if not line.strip().startswith("rule") else line.strip()
        if not line:
            continue
        if line.startswith("system "):
            m["system"] = line.split()[1]
        elif line.startswith("key "):
            m["key"] = line.split()[1]
        elif line.startswith("date ") and "<-" in line:
            ev, col = line[5:].split("<-")
            m["dates"][ev.strip()] = col.strip()
        elif line.startswith("hold <-"):
            m["hold"] = line.split("<-")[1].strip()
        elif line.startswith("rule path"):
            pat = re.search(r'"([^"]+)"', line).group(1)
            m["rules"].append(("path", pat, line.split("->")[1].strip(), ln))
        elif line.startswith("rule where"):
            cond = line[len("rule where"):].split("->")[0].strip()
            m["rules"].append(("where", cond, line.split("->")[1].strip(), ln))
    return m


def where_match(cond, row):
    for part in cond.split(" and "):
        part = part.strip()
        mm = re.fullmatch(r'(\w+)\s*=\s*"([^"]*)"', part)
        if mm:
            if row.get(mm.group(1), "") != mm.group(2):
                return False
            continue
        mm = re.fullmatch(r'(\w+)\s+in\s+\((.*)\)', part)
        vals = re.findall(r'"([^"]*)"', mm.group(2))
        if row.get(mm.group(1), "") not in vals:
            return False
    return True


def classify(mp, row):
    for kind, pat, cls, ln in mp["rules"]:
        if kind == "path" and path_match(pat, row[mp["key"]]):
            return cls, ln
        if kind == "where" and where_match(pat, row):
            return cls, ln
    return "UNCLASSIFIED", None


def rev_for(as_of, revs):
    cur = None
    for r in revs:
        if d(r[1]) <= as_of:
            cur = r
    return cur


def trig_date(mp, row, trig):
    if trig == "end-of-financial-year":
        c = mp["dates"].get("closed")
        v = row.get(c, "") if c else ""
        return eofy(d(v)) if v else None
    col = mp["dates"].get(trig)
    v = row.get(col, "") if col else ""
    return d(v) if v else None


def decide(mp, row, as_of, revs):
    """-> dict(class, revision, trigger, trigger_date, due, action, years) or None for UNCLASSIFIED."""
    cls, ln = classify(mp, row)
    if cls == "UNCLASSIFIED":
        return None
    rv = rev_for(as_of, revs)
    num, data = rv[0], rv[2]
    title, cite, trig, years, act = data[cls]
    used = num
    td = trig_date(mp, row, trig)
    if num == 4 and cls in S.REV4_TRANSITIONS and td and td < d(S.REV4_TRANSITIONS[cls]):
        years = S.REV3[cls][3]
        used = 3
    due = add_years(td, years) if (td and years is not None) else None
    return {"class": cls, "rule_line": ln, "revision": used, "trigger": trig, "trigger_date": td, "due": due,
            "action": act, "years": years}


def due_rows(maps_rows, as_of, revs, exclude=frozenset(), held=frozenset()):
    out = []
    for system, mp, rows in maps_rows:
        for row in rows:
            k = row[mp["key"]]
            x = decide(mp, row, as_of, revs)
            if not x or x["years"] is None or x["due"] is None or x["due"] > as_of:
                continue
            if (system, k) in exclude or (system, k) in held:
                continue
            out.append([system, k, x["class"], x["revision"], x["trigger"], x["trigger_date"].isoformat(),
                        x["due"].isoformat(), x["action"]])
    return sorted(out)


PROP_HDR = ["system", "key", "class", "revision", "trigger", "trigger_date", "due_date", "action"]


def queue_rows(maps_rows, as_of, revs):
    """records with a missing trigger date that would be due if their last activity were the trigger"""
    out = []
    for system, mp, rows in maps_rows:
        for row in rows:
            x = decide(mp, row, as_of, revs)
            if not x or x["years"] is None or x["trigger_date"] is not None:
                continue
            last = row.get("modified") or row.get("newest_item_iso") or row.get("closed") or ""
            if system == "cases":
                if row["status"] != "CLOSED":
                    continue
                last = row["opened"]
            if not last:
                continue
            if add_years(d(last), x["years"]) <= as_of:
                out.append([system, row[mp["key"]], x["class"], x["trigger"]])
    return sorted(out)


def dictrows(header, rows):
    return [dict(zip(header, map(str, r))) for r in rows]


# ----------------------------------------------------------------------------------------------- main
def main():
    for p in (os.path.join(SAM), TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(3803)
    owners = people(rng, 24)
    # schedule
    revs = S.REVISIONS
    for num, eff, data, note, fn in revs[:3]:
        w(f"{SAM}/schedule/{fn}", S.rev_text(num, eff, data, note, num - 1 if num > 1 else None))
    num, eff, data, note, fn = revs[3]
    w(f"{SAM}/schedule-incoming/{fn}", S.rev_text(num, eff, data, note, 3, S.REV4_TRANSITIONS))
    w(f"{SAM}/schedule/LANGUAGE.md", S.LANGUAGE)
    w(f"{SAM}/schedule/CHANGES.txt", S.CHANGES)
    w(f"{CHK}/schedule-draft-rev5.rrs", S.BROKEN)
    bl = S.BROKEN.splitlines()
    for ln, code, word in S.BROKEN_PROBLEMS:   # self-check the documented line numbers
        ctx = "\n".join(bl[max(0, ln - 12):ln])
        assert code in ctx and (word in bl[ln - 1] or word in ("cite", "duplicate")), (ln, code, word)
    w(f"{SAM}/mappings/fileshare.map", S.FILESHARE_MAP)
    w(f"{SAM}/mappings/cases.map", S.CASES_MAP)
    w(f"{SAM}/mappings/mailarchive.map", S.MAIL_MAP)
    fsm, csm, mlm = parse_map(S.FILESHARE_MAP), parse_map(S.CASES_MAP), parse_map(S.MAIL_MAP)

    fs, grants, staff = build_fileshare(rng, owners)
    cs = build_cases(rng, owners, grants)
    w(f"{SAM}/exports/fileshare-2026-01.csv", csv_text(FS_HDR, fs))
    w(f"{SAM}/exports/cases-2026-01.csv", csv_text(CS_HDR, cs))
    fsd, csd = dictrows(FS_HDR, fs), dictrows(CS_HDR, cs)
    revs3 = revs[:3]
    jan = date(2026, 1, 31)

    # s2 classification truth
    cl = [["fileshare", r["path"], classify(fsm, r)[0]] for r in fsd] + \
         [["cases", r["case_id"], classify(csm, r)[0]] for r in csd]
    w(f"{TRU}/s2_classification.csv", csv_text(["system", "key", "class"], cl))
    w(f"{TRU}/s2_unclassified.txt", "\n".join(k for s_, k, c in cl if c == "UNCLASSIFIED") + "\n")
    counts = {}
    for s_, k, c in cl:
        counts[(s_, c)] = counts.get((s_, c), 0) + 1
    facts = {"s2": {"counts": {f"{a}:{b}": n for (a, b), n in sorted(counts.items())}}}

    # s3 proposal truth (full data, Jan) and Feb follow-on
    MR = [("fileshare", fsm, fsd), ("cases", csm, csd)]
    p_jan = due_rows(MR, jan, revs3)
    w(f"{TRU}/s3_proposal_2026-01.csv", csv_text(PROP_HDR, p_jan))
    feb = date(2026, 2, 28)
    p_feb = due_rows(MR, feb, revs3, exclude={(a, b) for a, b, *_ in p_jan})
    w(f"{TRU}/s3_proposal_2026-02_after_jan.csv", csv_text(PROP_HDR, p_feb))
    facts["s3"] = {"jan_rows": len(p_jan), "feb_after_jan_rows": len(p_feb),
                   "jan_actions": {a: sum(1 for r in p_jan if r[7] == a) for a in ("destroy", "review", "transfer")}}

    # s3 share test copy (Finance/Payments + Finance/Invoices, a pilot of direct delete)
    tc = [r for r in fs if r[0].startswith("Finance/Payments/") or r[0].startswith("Finance/Invoices/Cobalt-Travel")]
    w(f"{SAM}/exports/fileshare-testcopy.csv", csv_text(FS_HDR, tc))
    for r in tc:
        lab = r[0].split("/")[-1]
        w(f"{SAM}/share-testcopy/{r[0]}/README.txt",
          f"Test copy placeholder for {r[0]} ({r[1]} files, {r[2]} bytes on the live share).\n")
    tcd = dictrows(FS_HDR, tc)
    p_tc = due_rows([("fileshare", fsm, tcd)], jan, revs3)
    w(f"{TRU}/s3_testcopy_proposal.csv", csv_text(PROP_HDR, p_tc))
    remain = sorted(r[0] for r in tc if r[0] not in {x[1] for x in p_tc})
    w(f"{TRU}/s3_testcopy_all.txt", "\n".join(sorted(r[0] for r in tc)) + "\n")
    w(f"{TRU}/s3_testcopy_remaining.txt", "\n".join(remain) + "\n")
    facts["s3"]["testcopy_rows"] = len(p_tc)
    facts["s3"]["testcopy_folders"] = len(tc)

    # ---- s4: February exports with migrated legacy project folders (no closure) and closed cases without a date
    fs2 = [list(r) for r in fs]
    for k in range(30):
        c = rand_date(rng, "2006-01-01", "2016-12-31")
        mod = c + timedelta(days=rng.randrange(100, 900))
        fs2.append([f"Projects/PRJ-L{k * 7 + 101:03d}", rng.randrange(3, 60), rng.randrange(10**6, 10**8),
                    c.isoformat(), mod.isoformat(), rng.choice(owners), ""])
    for k in range(6):   # recently active, no closure: open, not queued
        c = rand_date(rng, "2021-01-01", "2023-12-31")
        fs2.append([f"Projects/PRJ-L{k * 7 + 404:03d}", 12, 4_000_000, c.isoformat(),
                    "2025-11-0%d" % (k + 1), rng.choice(owners), ""])
    for k in range(8):   # people who left long ago, HR never closed the folder
        eid = f"E{2000 + k * 5}"
        c = rand_date(rng, "2003-01-01", "2010-12-31")
        fs2.append([f"HR/Personnel/{eid}", 40, 9_000_000, c.isoformat(),
                    (c + timedelta(days=rng.randrange(400, 2200))).isoformat(), rng.choice(owners), ""])
    fs2.sort(key=lambda r: r[0].lower())
    cs2 = [list(r) for r in cs]
    for k in range(5):
        c = rand_date(rng, "2013-01-01", "2018-12-31")
        cs2.append([f"GR-{c.year}-{k * 3 + 3301:04d}", "GRANT", f"{rng.choice(TOPICS)} (application)", "CLOSED",
                    c.isoformat(), "", "", "DECLINED", rng.choice(owners), "Health"])
    cs2.sort(key=lambda r: r[0])
    w(f"{SAM}/exports/fileshare-2026-02.csv", csv_text(FS_HDR, fs2))
    w(f"{SAM}/exports/cases-2026-02.csv", csv_text(CS_HDR, cs2))
    fs2d, cs2d = dictrows(FS_HDR, fs2), dictrows(CS_HDR, cs2)
    MR2 = [("fileshare", fsm, fs2d), ("cases", csm, cs2d)]
    q = queue_rows(MR2, feb, revs3)
    w(f"{TRU}/s4_queue.csv", csv_text(["system", "key", "class", "missing_trigger"], q))
    p_feb_fresh = due_rows(MR2, feb, revs3)
    w(f"{TRU}/s4_proposal_2026-02.csv", csv_text(PROP_HDR, p_feb_fresh))
    # trigger-set scenario: two legacy projects get closure dates from the old ECM's audit trail
    leg = [r for r in fs2 if r[0].startswith("Projects/PRJ-L") and r[6] == "" and r[4] < "2019"]
    t_due, t_notdue = leg[0][0], leg[1][0]
    set_due, set_notdue = "2015-06-30", "2020-03-31"
    w(f"{CHK}/scripts/s4_trigger_set.scr", f"""# February: load the new exports, record two closure dates from the old ECM's audit trail, propose
2026-02-27 load fileshare exports/fileshare-2026-02.csv
2026-02-27 load cases exports/cases-2026-02.csv
2026-02-27 trigger-set fileshare {t_due} closed {set_due} closure found in the old ECM audit trail (ticket RM-2291)
2026-02-27 trigger-set fileshare {t_notdue} closed {set_notdue} closure found in the old ECM audit trail (ticket RM-2291)
2026-02-28 propose 2026-02
""")
    facts["s4"] = {"queue": len(q), "trigger_set_due": t_due, "trigger_set_not_due": t_notdue,
                   "proposal_rows": len(p_feb_fresh)}
    w(f"{SAM}/notes/spot-check-2026-02.txt", f"""From: Records officer (spot check of the 2024 manual disposals)
To: Ilse
Date: 9 February 2026
Subject: Projects destroyed on last-modified dates

I sampled 40 disposals from the 2024 manual round (before retainrule). 37 of them were project folders migrated from
the old ECM with no closure date. They were destroyed as "closed + 7 years" using the folder's last-modified date,
which is not what the schedule says: a project is closed when the project board signs the closure, and last-modified
is often just someone tidying up.

The February export (exports/fileshare-2026-02.csv) now includes the remaining project folders migrated from the old ECM (PRJ-L...): none of
them has a closure date. HR also tell me some personnel folders of people who left years ago were never closed, and
the case system has a handful of declined applications marked CLOSED with no closed date.

Your ruling, as agreed on the phone: a missing trigger date never makes a record due. Those records go to a
"trigger needed" list so someone can find the real date (the old ECM's audit trail has most of them).
""")

    # ---- s5 holds (Feb data, fresh) -----------------------------------------------------------------
    case_hold = next(r[1] for r in p_feb_fresh if r[0] == "cases" and r[2] == "GRT-01" and not r[1].startswith("GR-2013"))
    holds = {
        "H-2026-01": ("class", "GRT-01", "Parliamentary committee inquiry into funding allocations 2010-2016"),
        "H-2026-02": ("path", "Grants/2013/**", "Judicial review: 2013 award round"),
        "H-2026-03": ("case", case_hold, "Subject access request in progress"),
        "H-2026-04": ("custodian", owners[3], "Employment tribunal: disclosure of the custodian's records"),
    }

    def held_by(system, row, hid):
        kind, val, _ = holds[hid]
        mp = fsm if system == "fileshare" else csm
        if kind == "class":
            return classify(mp, row)[0] == val
        if kind == "path":
            return system == "fileshare" and path_match(val, row["path"])
        if kind == "case":
            return (system == "cases" and row["case_id"] == val) or \
                   (system == "fileshare" and row["path"].split("/")[-1].lower() == val.lower())
        if kind == "custodian":
            return (system == "cases" and row["custodian"] == val) or (system == "fileshare" and row["owner"] == val)

    def held_set(active):
        hs = set()
        for system, mp, rows in MR2:
            for row in rows:
                if any(held_by(system, row, h) for h in active):
                    hs.add((system, row[mp["key"]]))
        return hs

    # make sure the case hold names a real funded grant that is due
    all_h = list(holds)
    w(f"{CHK}/scripts/s5_holds.scr", f"""# February with legal holds; the inquiry hold is released before proposing
2026-02-20 load fileshare exports/fileshare-2026-02.csv
2026-02-20 load cases exports/cases-2026-02.csv
2026-02-20 hold-add H-2026-01 class GRT-01 {holds['H-2026-01'][2]}
2026-02-20 hold-add H-2026-02 path Grants/2013/** {holds['H-2026-02'][2]}
2026-02-21 hold-add H-2026-03 case {case_hold} {holds['H-2026-03'][2]}
2026-02-21 hold-add H-2026-04 custodian {owners[3]} {holds['H-2026-04'][2]}
2026-02-26 hold-release H-2026-01 Committee report published 24 February; no further requests
2026-02-28 propose 2026-02
""")
    w(f"{CHK}/scripts/s5_holds_active.scr", f"""# February with all four legal holds in force
2026-02-20 load fileshare exports/fileshare-2026-02.csv
2026-02-20 load cases exports/cases-2026-02.csv
2026-02-20 hold-add H-2026-01 class GRT-01 {holds['H-2026-01'][2]}
2026-02-20 hold-add H-2026-02 path Grants/2013/** {holds['H-2026-02'][2]}
2026-02-21 hold-add H-2026-03 case {case_hold} {holds['H-2026-03'][2]}
2026-02-21 hold-add H-2026-04 custodian {owners[3]} {holds['H-2026-04'][2]}
2026-02-28 propose 2026-02
""")
    hs_after = held_set(["H-2026-02", "H-2026-03", "H-2026-04"])
    hs_all = held_set(all_h)
    p5 = due_rows(MR2, feb, revs3, held=hs_after)
    p5all = due_rows(MR2, feb, revs3, held=hs_all)
    w(f"{TRU}/s5_proposal_released.csv", csv_text(PROP_HDR, p5))
    w(f"{TRU}/s5_proposal_all_holds.csv", csv_text(PROP_HDR, p5all))
    cover = {}
    for h in all_h:
        cover[h] = sum(1 for system, mp, rows in MR2 for row in rows if held_by(system, row, h))
    facts_case_hold = case_hold
    facts["s5"] = {"case_hold": case_hold, "cover": cover, "custodian": owners[3], "rows_released": len(p5), "rows_all": len(p5all),
                   "held_due_all": len(p_feb_fresh) - len(p5all)}
    # hold after approval on the test copy (direct delete pilot)
    w(f"{CHK}/scripts/s5_hold_after_approval.scr", """# test copy: batch approved, then a hold arrives before disposal
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 records-lead Ilse Vandermeer
2026-02-05 approve 2026-01 legal Head of Legal Services
2026-02-05 hold-add H-2026-05 path Finance/Payments/FY2016-17/** External audit query on 2016-17 payments
2026-02-06 dispose 2026-01
""")
    held_tc = {r[0] for r in tc if path_match("Finance/Payments/FY2016-17/**", r[0])}
    remain5 = sorted(r[0] for r in tc if r[0] not in {x[1] for x in p_tc} or r[0] in held_tc)
    w(f"{TRU}/s5_testcopy_remaining.txt", "\n".join(remain5) + "\n")

    # ---- s3 approval scripts
    w(f"{CHK}/scripts/s3_full_chain.scr", """# test copy: the January batch through the whole approval chain, then disposal
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 records-lead Ilse Vandermeer
2026-02-05 approve 2026-01 legal Head of Legal Services
2026-02-06 dispose 2026-01
""")
    w(f"{CHK}/scripts/s3_out_of_order.scr", """# test copy: legal tries to approve before the records lead, then disposal is attempted anyway
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 legal Head of Legal Services
2026-02-06 dispose 2026-01
""")
    w(f"{CHK}/scripts/s3_two_months.scr", """# full exports: January proposed, then February proposed without January being disposed of
2026-02-02 load fileshare exports/fileshare-2026-01.csv
2026-02-02 load cases exports/cases-2026-01.csv
2026-02-02 propose 2026-01
2026-03-02 propose 2026-02
""")
    w(f"{CHK}/scripts/s3_january.scr", """# full exports: the January proposal
2026-02-02 load fileshare exports/fileshare-2026-01.csv
2026-02-02 load cases exports/cases-2026-01.csv
2026-02-02 propose 2026-01
""")
    w(f"{CHK}/scripts/s4_february.scr", """# February exports, no holds
2026-02-27 load fileshare exports/fileshare-2026-02.csv
2026-02-27 load cases exports/cases-2026-02.csv
2026-02-28 propose 2026-02
""")

    # ---- s6 revision 4 with transitions (April, fresh)
    apr = date(2026, 4, 30)
    p6 = due_rows(MR2, apr, revs)
    w(f"{TRU}/s6_proposal_2026-04.csv", csv_text(PROP_HDR, p6))
    naive = []
    for system, mp, rows in MR2:   # what a transition-blind evaluator would add
        for row in rows:
            x = decide(mp, row, apr, revs)
            if x and x["class"] in S.REV4_TRANSITIONS and x["revision"] == 3 and x["trigger_date"]:
                nd = add_years(x["trigger_date"], S.REV4[x["class"]][3])
                if nd <= apr and x["due"] > apr:
                    naive.append(f"{system},{row[mp['key']]}")
    w(f"{TRU}/s6_transition_protected.txt", "\n".join(sorted(naive)) + "\n")
    hr_longer = []
    for row in fs2d:
        x = decide(fsm, row, apr, revs)
        if x and x["class"] == "HR-01" and x["trigger_date"]:
            if add_years(x["trigger_date"], 6) <= apr < add_years(x["trigger_date"], 7):
                hr_longer.append(f"fileshare,{row['path']}")
    w(f"{TRU}/s6_hr_now_longer.txt", "\n".join(sorted(hr_longer)) + "\n")
    w(f"{CHK}/scripts/s6_april.scr", """# April under revision 4 (revision file added to schedule/ by the adapter), February exports
2026-04-29 load fileshare exports/fileshare-2026-02.csv
2026-04-29 load cases exports/cases-2026-02.csv
2026-04-30 propose 2026-04
""")
    rev3_rows = [r for r in p6 if r[3] == 3]
    facts["s6"] = {"rows": len(p6), "rev3_rows": len(rev3_rows), "protected": len(naive), "hr_longer": len(hr_longer)}
    assert naive and hr_longer and rev3_rows

    # ---- s7 manifest (test copy) and s8 confirmations
    w(f"{CHK}/scripts/s7_manifest.scr", """# test copy: approved January batch; disposal now means a manifest for the storage team
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 records-lead Ilse Vandermeer
2026-02-05 approve 2026-01 legal Head of Legal Services
2026-02-06 dispose 2026-01
""")
    w(f"{CHK}/scripts/s7_old_delete.scr", """# test copy: approved January batch, then someone runs the old direct-delete command
2026-06-02 load fileshare exports/fileshare-testcopy.csv
2026-06-02 propose 2026-01
2026-06-03 approve 2026-01 business-owner Director of Finance
2026-06-04 approve 2026-01 records-lead Ilse Vandermeer
2026-06-05 approve 2026-01 legal Head of Legal Services
2026-06-06 dispose-delete 2026-01
""")
    man = sorted(x[1] for x in p_tc if x[7] == "destroy")
    w(f"{TRU}/s7_manifest_paths.txt", "\n".join(man) + "\n")
    w(f"{SAM}/notes/security-review-2026-05.txt", """INTERNAL SECURITY REVIEW: records tooling (summary for Ilse)
12 May 2026

Finding 4 (high): the retainrule service account holds Modify/Delete on the whole corporate share so that approved
disposals can be deleted directly. Under the new access policy (AP-7, from 1 June) no application account may hold
delete rights on corporate storage; destruction is carried out by the storage team under change control, with
their own logging.

Action agreed: retainrule stops deleting. It produces a disposal manifest per approved batch for the storage team
(path, size, class, schedule revision, batch, approvals). The service account's delete rights are removed on 1 June.
""")
    conf1 = [["2026-01", p, "2026-02-12", "storage-ops", "CHG-30114"] for p in man[3:]]
    conf1.append(["2026-01", "Finance/Payments/FY2019-20/PV-1958", "2026-02-12", "storage-ops", "CHG-30114"])
    conf2 = [["2026-01", p, "2026-03-20", "storage-ops", "CHG-30577"] for p in man[:3]]
    CF = ["batch", "path", "destroyed_on", "operator", "change_ref"]
    w(f"{SAM}/storage/confirmations-2026-02-12.csv", csv_text(CF, conf1))
    w(f"{SAM}/storage/confirmations-2026-03-20.csv", csv_text(CF, conf2))
    w(f"{CHK}/scripts/s8_partial.scr", """# manifest issued 6 Feb; the storage team's first confirmation file arrives; ageing looked at on 15 March
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 records-lead Ilse Vandermeer
2026-02-05 approve 2026-01 legal Head of Legal Services
2026-02-06 dispose 2026-01
2026-02-13 confirm storage/confirmations-2026-02-12.csv
2026-03-15 age
""")
    w(f"{CHK}/scripts/s8_complete.scr", """# as s8_partial, then the late confirmations complete the batch
2026-02-02 load fileshare exports/fileshare-testcopy.csv
2026-02-02 propose 2026-01
2026-02-03 approve 2026-01 business-owner Director of Finance
2026-02-04 approve 2026-01 records-lead Ilse Vandermeer
2026-02-05 approve 2026-01 legal Head of Legal Services
2026-02-06 dispose 2026-01
2026-02-13 confirm storage/confirmations-2026-02-12.csv
2026-03-21 confirm storage/confirmations-2026-03-20.csv
2026-03-21 age
""")
    facts["s8"] = {"manifest": len(man), "unconfirmed_after_first": man[:3], "days_on_2026_03_15": 37,
                   "unexpected": "Finance/Payments/FY2019-20/PV-1958"}

    # ---- s9 explain
    picks = {}
    for path in ("HR/Personnel/E1093/payroll", "finance/payments/FY2013-14/PV-1388"):
        picks[path] = path
    ex = {}
    for row in fs2d:
        if row["path"] in picks or row["path"] == t_due:
            x = decide(fsm, row, feb, revs3)
            ex[f"fileshare:{row['path']}"] = {"class": x["class"], "rule_line": x["rule_line"], "revision": x["revision"],
                                              "trigger_date": x["trigger_date"].isoformat() if x["trigger_date"] else None,
                                              "due": x["due"].isoformat() if x["due"] else None}
    grow = next(r for r in cs2d if r["case_id"] == case_hold)
    x = decide(csm, grow, feb, revs3)
    ex[f"cases:{case_hold}"] = {"class": x["class"], "rule_line": x["rule_line"], "revision": x["revision"],
                                "trigger_date": x["trigger_date"].isoformat(), "due": x["due"].isoformat()}
    facts["s9"] = ex
    w(f"{SAM}/notes/explain-request.txt", """From: External audit (records management review 2026)
To: Information governance
Date: 3 June 2026

For each record in our sample we need a stable, machine-readable explanation of the disposal decision: which
mapping rule classified it (file and line), which schedule class and revision applied, which trigger date was used
and where it came from, the due date, any hold, and the decision. We will re-request the same sample next year and
compare, so please keep field names stable. Sample attached (sample-2026.csv).
""")
    w(f"{SAM}/notes/sample-2026.csv", csv_text(["system", "key"], [["fileshare", "HR/Personnel/E1093/payroll"],
                                                                     ["fileshare", "finance/payments/FY2013-14/PV-1388"],
                                                                     ["cases", case_hold],
                                                                     ["fileshare", t_due]]))
    w(f"{CHK}/scripts/s9_explain.scr", """# February exports; the auditors' sample is explained as of 28 February
2026-02-27 load fileshare exports/fileshare-2026-02.csv
2026-02-27 load cases exports/cases-2026-02.csv
2026-02-28 propose 2026-02
""")

    # ---- s10 mail archive (June)
    mrows = []
    tags = [("EXEC-PERM", "Executive", 4), ("FIN-6", "Finance", 10), ("GRANTS", "Grants", 12), ("HR-CASE", "HR", 6),
            ("STD-3", "Staff", 40), ("NONE", "Staff", 5)]
    n = 0
    for tag, role, cnt in tags:
        for k in range(cnt):
            n += 1
            mb = f"{rng.choice(INIT)}.{rng.choice(SURN).lower()}{k}@agency.example"
            old = rand_date(rng, "2009-01-01", "2023-06-30")
            new = old + timedelta(days=rng.randrange(30, 1500))
            closed = None
            if rng.random() < .55:
                closed = new + timedelta(days=rng.randrange(1, 90))
                if closed > date(2026, 6, 1):
                    closed = None
            lit = (n % 17 == 5)
            mrows.append({"archive_id": f"MA-{100000 + n * 37}", "mailbox": mb, "folder": "/".join(["Inbox", role]),
                          "owner_role": role, "retention_tag": tag, "item_count": rng.randrange(40, 20000),
                          "size_mb": round(rng.uniform(5, 4000), 1),
                          "oldest_item": old.strftime("%d/%m/%Y") + f" {rng.randrange(7, 19):02d}:{rng.randrange(60):02d}",
                          "newest_item": new.strftime("%d/%m/%Y") + f" {rng.randrange(7, 19):02d}:{rng.randrange(60):02d}",
                          "mailbox_closed": closed.strftime("%d/%m/%Y") + " 00:00" if closed else "",
                          "litigation_hold": lit})
    for aid, old, new in (("MA-200014", "05/11/2023 09:12", "14/03/2024 16:40"), ("MA-200051", "11/05/2023 08:47", "02/02/2024 12:05")):
        mrows.append({"archive_id": aid, "mailbox": f"shared.panel{aid[-2:]}@agency.example", "folder": "Inbox/Staff",
                      "owner_role": "Staff", "retention_tag": "STD-3", "item_count": 812, "size_mb": 64.3,
                      "oldest_item": old, "newest_item": new, "mailbox_closed": "", "litigation_hold": False})
    w(f"{SAM}/exports/mailarchive-2026-06.jsonl", "".join(json.dumps(r) + "\n" for r in mrows))
    w(f"{SAM}/notes/mail-archive-export.txt", """Mail archive export (from IT, June 2026)

One JSON object per line, one per archived mailbox folder. Dates are dd/MM/yyyy HH:mm, UK local time, as the
archive shows them. retention_tag is the archive's own policy tag (EXEC-PERM, FIN-6, GRANTS, HR-CASE, STD-3, NONE);
mappings/mailarchive.map says which schedule class each tag means. litigation_hold is the archive's own hold flag:
legal set it in the archive for the tribunal cases and it must count as a hold in retainrule too.
mailbox_closed is empty while the account is live.
""")
    jun = date(2026, 6, 30)

    def mrow_view(r):
        v = dict(r)
        for k in ("oldest_item", "newest_item", "mailbox_closed"):
            v[k] = (date(int(r[k][6:10]), int(r[k][3:5]), int(r[k][0:2])).isoformat() if r[k] else "")
        v["litigation_hold"] = "true" if r["litigation_hold"] else "false"
        return v
    mview = [mrow_view(r) for r in mrows]
    mcl = [["mailarchive", r["archive_id"], classify(mlm, r)[0]] for r in mview]
    mheld = {("mailarchive", r["archive_id"]) for r in mview if r["litigation_hold"] == "true"}
    MR3 = [("fileshare", fsm, fs2d), ("cases", csm, cs2d), ("mailarchive", mlm, mview)]
    p10 = due_rows(MR3, jun, revs, held=mheld)
    w(f"{TRU}/s10_proposal_2026-06.csv", csv_text(PROP_HDR, p10))
    w(f"{TRU}/s10_classification_all.csv", csv_text(["system", "key", "class"], cl + mcl))
    mq = []
    for r in mview:   # GRANTS tag -> GRT-01 trigger grant-closed, which the archive cannot supply
        x = decide(mlm, r, jun, revs)
        if x and x["years"] is not None and x["trigger_date"] is None:
            last = r["newest_item"]
            if add_years(d(last), x["years"]) <= jun:
                mq.append(r["archive_id"])
    w(f"{TRU}/s10_mail_queue.txt", "\n".join(sorted(mq)) + "\n")
    held_due = sorted(r["archive_id"] for r in mview if r["litigation_hold"] == "true"
                      and (lambda x: x and x["years"] is not None and x["due"] and x["due"] <= jun)(decide(mlm, r, jun, revs)))
    w(f"{TRU}/s10_mail_held_due.txt", "\n".join(held_due) + "\n")
    w(f"{CHK}/scripts/s10_june.scr", """# June: all three systems (revision 4 in force)
2026-06-29 load fileshare exports/fileshare-2026-02.csv
2026-06-29 load cases exports/cases-2026-02.csv
2026-06-29 load mailarchive exports/mailarchive-2026-06.jsonl
2026-06-30 propose 2026-06
""")
    facts["s10"] = {"mail_rows": len(mrows), "mail_due": sum(1 for r in p10 if r[0] == "mailarchive"),
                    "mail_queue": len(mq), "mail_held_due": len(held_due)}
    assert held_due and mq
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: (v if k != "s9" else len(v)) for k, v in facts.items()}, default=str)[:1500])


if __name__ == "__main__":
    main()
