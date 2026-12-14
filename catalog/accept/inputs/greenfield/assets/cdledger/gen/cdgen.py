"""Generator for the cdledger card's samples/, check_inputs/ and truth/ (next50 card #38).

Run from the assets folder: python3 -I gen/cdgen.py
Pure stdlib, fixed seeds, no clock, no network. Signatures are ECDSA P-256 / SHA-256 with RFC 6979 nonces (gen/p256.py),
so every register and batch is byte-for-byte reproducible. Staff and register private keys are derived from fixed seed
strings; only the register's own key (which the product needs to sign checkpoints) and the training keys are written.
Everybody named here is fictional: names are random pairs of common first names and surnames.
"""
import datetime as dt
import gzip
import hashlib
import io
import json
import os
import random
import shutil
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cdmodel as M  # noqa: E402
import p256  # noqa: E402

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, CI, T = os.path.join(A, "samples"), os.path.join(A, "check_inputs"), os.path.join(A, "truth")
D = dt.date


def kd(name):
    return int.from_bytes(hashlib.sha256(("cdledger/" + name).encode()).digest(), "big") % (p256.N - 1) + 1


def w(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)


def gzw(path, data: bytes):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
            g.write(data)


# ============================================================ configuration

FORM_SOLID = """code,drug,strength,form,unit,schedule
ALF1,Alfentanil,1 mg/2 mL,injection (500 micrograms/mL),amp,2
DIA10,Diamorphine,10 mg,powder for injection,amp,2
DIA5,Diamorphine,5 mg,powder for injection,amp,2
FEN25,Fentanyl,25 microgram/h,transdermal patch,patch,2
MSI10,Morphine sulfate,10 mg/1 mL,injection,amp,2
MST10,Morphine sulfate,10 mg,modified-release tablet,tab,2
OXC5,Oxycodone,5 mg,capsule,cap,2
OXI10,Oxycodone,10 mg/1 mL,injection,amp,2
OXT10,Oxycodone,10 mg,modified-release tablet,tab,2
TAP50,Tapentadol,50 mg,tablet,tab,2
"""
FORM_LIQUID = """MET1,Methadone,1 mg/mL,oral solution,mL,2
MSC20,Morphine sulfate,100 mg/5 mL,concentrated oral solution,mL,2
MSO2,Morphine sulfate,10 mg/5 mL,oral solution (board policy: recorded as CD),mL,5
OXL1,Oxycodone,5 mg/5 mL,oral solution,mL,2
OXL10,Oxycodone,10 mg/mL,concentrated oral solution,mL,2
"""
FORM_ALL = FORM_SOLID + FORM_LIQUID

LOC1 = """code,name,kind
CAU,Combined Assessment Unit,ward
PHARM,Pharmacy CD store,pharmacy
W06,Ward 6 (Palliative Care),ward
W103,Ward 103 (Medicine of the Elderly),ward
W118,Ward 118 (General Surgery),ward
W204,Ward 204 (Respiratory),ward
"""
LOC10 = """code,name,kind,site
CAU,Combined Assessment Unit,ward,LGH
PHARM,Pharmacy CD store,pharmacy,LGH
W06,Ward 6 (Palliative Care),ward,LGH
W103,Ward 103 (Medicine of the Elderly),ward,LGH
W118,Ward 118 (General Surgery),ward,LGH
W204,Ward 204 (Respiratory),ward,LGH
IV-PHARM,Inverbrae Community Hospital pharmacy CD cupboard,pharmacy,IVB
IV-W1,Inverbrae Ward 1 (Rehabilitation),ward,IVB
IV-W2,Inverbrae Ward 2 (Palliative and GP beds),ward,IVB
"""

FIRST = ("Aileen Alasdair Alison Andrew Ailsa Callum Catriona Craig Euan Eilidh Fraser Gillian Graeme Hamish Iona Isla "
         "Jamie Kirsty Lachlan Lorna Mairi Morag Murray Niamh Rhona Ross Rory Shona Sorcha Stuart Struan Tamsin "
         "Calum Duncan Fiona Grant Heather Innes Jenna Keir Lewis Moira Nicola Ruaridh Siobhan Ewan Kenna Mhairi").split()
LAST = ("Aitken Baird Bell Brodie Buchanan Cairns Campbell Crawford Cunningham Dalgleish Docherty Duncan Ferguson Fleming "
        "Fraser Gillespie Gordon Hamilton Henderson Hutchison Kerr Lindsay Logan MacDonald MacInnes Mackay McAllister "
        "McBride McGregor McIntyre McKenzie McLean Moffat Munro Murray Ogilvie Paterson Rennie Robertson Ross Sinclair "
        "Stewart Sutherland Thomson Wallace Watt Weir Wilson Young").split()

WARDS = ("CAU", "W06", "W103", "W118", "W204")
PROFILE = {  # ward -> products used (solids; liquids from the day liquids arrive)
    "CAU": ["MSI10", "DIA10", "OXC5"],
    "W06": ["DIA5", "MSI10", "OXI10", "ALF1", "FEN25"],
    "W103": ["MST10", "OXC5", "FEN25"],
    "W118": ["OXC5", "OXT10", "MSI10", "TAP50"],
    "W204": ["MST10", "OXC5", "MSI10"],
}
PROFILE_LIQ = {"CAU": ["MET1"], "W06": ["MSC20", "OXL10", "MSO2"], "W103": ["MSO2"], "W118": ["OXL1"],
               "W204": ["MSO2"]}
PACK = {"tab": 28, "cap": 56, "amp": 10, "patch": 5}
BOTTLE = {"MET1": 500, "MSC20": 120, "MSO2": 100, "OXL1": 250, "OXL10": 120}
DOSES = {
    "tab": ["1 tab", "1 tab", "2 tab"], "cap": ["1 cap", "1 cap", "2 cap"], "amp": ["1 amp"], "patch": ["1 patch"],
    "MSO2": ["2.5 mL", "5 mL", "5 mg", "2.5 mg", "1.25 mL", "10 mg", "3.75 mL"],
    "MSC20": ["0.25 mL", "5 mg", "10 mg", "0.1 mL", "2 mg", "0.15 mL", "0.35 mL", "7 mg"],
    "MET1": ["35 mg", "60 mg", "42.5 mL", "82.5 mg", "20 mL", "55 mg"],
    "OXL1": ["2.5 mL", "5 mg", "2.5 mg", "7.5 mL", "1.25 mg"],
    "OXL10": ["0.25 mL", "2.5 mg", "5 mg", "0.15 mL", "1.5 mg", "0.35 mL"],
}
WASTES = ["0.05 mL", "0.1 mL", "0.2 mL", "0.35 mL", "0.15 mL"]
NOTES = ["", "", "", "", "", "", "breakthrough pain", "PRN, per kardex", "dose split | see kardex",
         "renal: dose reduced 50%", "pre-procedure", "given at 4-hourly review", "patient asleep at 02:00, given on waking"]


class Staff:
    def __init__(self, seed=38):
        r = random.Random(seed)
        names = set()
        self.rows = []  # dicts id,name,role,valid_from,valid_to,ward,key(bool)
        n = 400

        def add(role, ward="", vf="2025-01-01", vt="", key=True, sid=None):
            nonlocal n
            while True:
                nm = f"{r.choice(FIRST)} {r.choice(LAST)}"
                if nm not in names:
                    names.add(nm)
                    break
            n += r.randint(3, 41)
            row = dict(id=sid or f"S{n:04d}", name=nm, role=role, valid_from=vf, valid_to=vt, ward=ward, key=key)
            self.rows.append(row)
            return row
        for _ in range(4):
            add("PHARM", "PHARM")
        for _ in range(4):
            add("PTECH", "PHARM")
        for wd in WARDS:
            for _ in range(6):
                add("RN", wd)
        for _ in range(3):
            add("DR", "CAU")
        add("ODP", "CAU")
        for _ in range(2):
            add("AW", "")
        self.leaver = add("RN", "W118", vt="2026-02-28")
        self.starter = add("RN", "W204", vf="2026-03-05")
        # s2: agency nurses (PIN witnesses, no key)
        self.agency = [add("AGY", "", vf="2026-03-09", key=False, sid=f"A{900 + i}") for i in range(3)]
        # s8: agency nurses with temporary keys from e-rostering
        self.agency_keyed = [add("AGY", "", vf="2026-09-14", sid=f"A{950 + i}") for i in range(3)]
        # s10: Inverbrae
        self.iv = [add("PHARM", "IV-PHARM"), add("PTECH", "IV-PHARM")] + \
                  [add("RN", wd, vf="2026-11-01") for wd in ("IV-W1", "IV-W1", "IV-W1", "IV-W2", "IV-W2", "IV-W2")]
        for x in self.iv[:2]:
            x["valid_from"] = "2026-11-01"
        self.by_id = {x["id"]: x for x in self.rows}

    def csv(self, version):
        keep = []
        for x in self.rows:
            if x in self.agency and version < 2:
                continue
            if x in self.agency_keyed and version < 8:
                continue
            if x in self.iv and version < 10:
                continue
            keep.append(x)
        out = "id,name,role,valid_from,valid_to\n"
        for x in sorted(keep, key=lambda x: x["id"]):
            out += f"{x['id']},{x['name']},{x['role']},{x['valid_from']},{x['valid_to']}\n"
        return out

    def ward(self, wd, role="RN", day=None):
        return [x for x in self.rows if x["ward"] == wd and x["role"] == role and valid(x, day)]


def valid(x, day):
    if day is None:
        return True
    if x["valid_from"] and day < D.fromisoformat(x["valid_from"]):
        return False
    if x["valid_to"] and day > D.fromisoformat(x["valid_to"]):
        return False
    return True


STAFF = Staff()
REG_D = kd("register/LGH-2026")


def pubs():
    return {x["id"]: p256.pub_of_cached(kd("staff/" + x["id"])) for x in STAFF.rows if x["key"]}


def config(version, formulary=None, locations=None):
    form = formulary or (FORM_SOLID if version < 3 else FORM_ALL)
    loc = locations or (LOC1 if version < 10 else LOC10)
    return M.Config(form, loc, STAFF.csv(version), pubs(), p256.pub_of_cached(REG_D))


def write_reg(folder, version, with_key=None, formulary=None, locations=None):
    """A register folder as docs/REGISTER.md describes (no register.cdl)."""
    form = formulary or (FORM_SOLID if version < 3 else FORM_ALL)
    loc = locations or (LOC1 if version < 10 else LOC10)
    w(os.path.join(folder, "formulary.csv"), form)
    w(os.path.join(folder, "locations.csv"), loc)
    w(os.path.join(folder, "staff.csv"), STAFF.csv(version))
    ids = {ln.split(",")[0] for ln in STAFF.csv(version).splitlines()[1:]}
    for x in STAFF.rows:
        if x["key"] and x["id"] in ids:
            w(os.path.join(folder, "keys", x["id"] + ".pub"), p256.spki_pem(p256.pub_of_cached(kd("staff/" + x["id"]))))
    if with_key if with_key is not None else version >= 2:
        w(os.path.join(folder, "register-key.pem"), p256.pkcs8_pem(REG_D))
        w(os.path.join(folder, "keys", "register.pub"), p256.spki_pem(p256.pub_of_cached(REG_D)))


# ============================================================ batches

def row_csv(e):
    s = io.StringIO()
    import csv
    csv.writer(s, lineterminator="\n").writerow([e[f] for f in M.ENTRY_FIELDS + ("sig_by", "sig_wit")])
    return s.getvalue()


def make_entry(kind, location, product, qty, when, by, witness="", patient="", ref="", note="", pin=False,
               sign_by=None, sign_wit=None):
    e = dict(kind=kind, location=location, product=product, qty=qty, when=when, by=by, witness=witness,
             patient=patient, ref=ref, note=note)
    st = M.statement(e)
    e["sig_by"] = M.b64(M.sign(kd("staff/" + (sign_by or by)), st))
    if witness:
        e["sig_wit"] = "PIN" if pin else M.b64(M.sign(kd("staff/" + (sign_wit or witness)), st))
    else:
        e["sig_wit"] = ""
    return e


def batch_text(bid, entries):
    return f"batch,{bid}\n{M.BATCH_HEADER}\n" + "".join(row_csv(e) for e in entries)


def local_naive_to_utc(naive):
    c = M.local_candidates(naive)
    return c[0]


def wstr(naive):
    return naive.strftime("%Y-%m-%dT%H:%M")


def now_of(day, hh, mm, ss=0):
    u = local_naive_to_utc(dt.datetime(day.year, day.month, day.day, hh, mm))
    return M.utc_str(u + dt.timedelta(seconds=ss))


class Sim:
    """Simulates the hospital's CD traffic in register order; every batch is appended to `reg` as it is made."""

    def __init__(self, cfg, seed, *, liquids_from=None, pin=False, corrections_from=None, seal=True,
                 intensity=(2, 6), wards=WARDS, removed_pin=False, sites=False, discrepancy=0.04, corr_prob=0.15):
        self.cfg, self.r = cfg, random.Random(seed)
        self.reg = M.Register(cfg)
        self.batches = []  # (now, bid, text)
        self.liquids_from, self.pin, self.corr_from = liquids_from, pin, corrections_from
        self.seal, self.intensity, self.wards, self.removed_pin = seal, intensity, wards, removed_pin
        self.disc, self.corr_prob = discrepancy, corr_prob
        self.recent_admin = {}  # ward -> list of (seq, entry)
        self.pharm = {wd: self.cfg.pharmacy_of(wd) for wd in wards}

    def add(self, now, bid, entries):
        text = batch_text(bid, entries)
        out = M.append(self.reg, text, now, REG_D, seal_batches=self.seal, removed_pin=self.removed_pin)
        self.batches.append((now, bid, text, out))
        return out

    def bal(self, loc, p, extra=None):
        v = self.reg.bal.get((loc, p), 0)
        if extra:
            v += extra.get((loc, p), 0)
        return v

    def products(self, wd, day):
        ps = list(PROFILE.get(wd, PROFILE.get(wd.replace("IV-W1", "W103").replace("IV-W2", "W06"), [])))
        if self.liquids_from and day >= self.liquids_from:
            ps += PROFILE_LIQ.get(wd, PROFILE_LIQ.get(wd.replace("IV-W1", "W103").replace("IV-W2", "W06"), []))
        return ps

    def unit(self, p):
        return self.cfg.products[p]["unit"]

    def pack(self, p):
        u = self.unit(p)
        return BOTTLE[p] if u == "mL" else PACK[u]

    def pstaff(self, site_pharm, role, day):
        return [x for x in STAFF.rows if x["ward"] == site_pharm and x["role"] == role and valid(x, day)]

    # ---- opening stock
    def opening(self, day, note="carried forward from the paper register"):
        ents = []
        pharms = sorted(set(self.pharm.values()))
        for ph in pharms:
            ph_staff = self.pstaff(ph, "PHARM", day)
            by = ph_staff[0]["id"]
            wit = self.pstaff(ph, "PTECH", day)[0]["id"]
            plist = sorted({p for wd in self.wards if self.pharm[wd] == ph for p in self.products(wd, day)})
            t = dt.datetime(day.year, day.month, day.day, 7, 0)
            for p in plist:
                q = self.pack(p) * (8 if self.unit(p) != "mL" else 4)
                ents.append(make_entry("RECEIVE", ph, p, f"{q} {self.unit(p)}", wstr(t), by, wit,
                                       ref="book 14 c/f", note=note))
                t += dt.timedelta(minutes=1)
            for wd in self.wards:
                if self.pharm[wd] != ph:
                    continue
                nurse = STAFF.ward(wd, "RN", day)[0]["id"]
                for p in self.products(wd, day):
                    q = self.pack(p) * (2 if self.unit(p) != "mL" else 1)
                    ents.append(make_entry("ISSUE", wd, p, f"{q} {self.unit(p)}", wstr(t), by, nurse,
                                           ref="opening stock", note=note))
                    t += dt.timedelta(minutes=1)
        self.add(now_of(day, 7, 45), f"OPEN-{day:%Y%m%d}", ents)

    # ---- one ward shift
    def ward_shift(self, wd, day, shift, extra_rows=None):
        r = self.r
        start = dt.datetime(day.year, day.month, day.day, 8 if shift == "D" else 20, 0)
        nurses = STAFF.ward(wd, "RN", day)
        if wd == "CAU":
            nurses = nurses + [x for x in STAFF.rows if x["ward"] == "CAU" and x["role"] in ("DR", "ODP")]
        ents = []
        pend = {}
        times = []
        for p in self.products(wd, day):
            k = r.randint(*self.intensity) if self.unit(p) != "patch" else r.randint(0, 1)
            for _ in range(k):
                times.append((r.randint(0, 12 * 60 - 1), p))
        if shift == "N" and day.weekday() == (WARDS.index(wd) if wd in WARDS else 3) % 7:
            times.append((6 * 60 + r.randint(0, 50), "__CHECK__"))
        times.sort()
        patients = [f"LG{r.randint(100000, 999999)}" for _ in range(6)]
        for minute, p in times:
            t = start + dt.timedelta(minutes=minute)
            if M.local_candidates(t) == [] or len(M.local_candidates(t)) == 2:
                continue  # keep ordinary fixtures off the clock-change hours
            if p == "__CHECK__":
                a, b = r.sample(STAFF.ward(wd, "RN", day), 2)
                for pp in self.products(wd, day):
                    bal = self.bal(wd, pp, pend)
                    counted = bal
                    note = ""
                    if r.random() < self.disc:
                        if self.unit(pp) == "mL":
                            counted = bal + Fraction(r.choice([3, -2, 5]), 10)
                            note = "overage on measuring" if counted > bal else "short on measuring"
                        elif bal > 0:
                            counted = bal - 1
                            note = "one short: reported to charge nurse"
                    if counted < 0:
                        counted = bal
                    ents.append(make_entry("CHECK", wd, pp, f"{M.fmt(counted)} {self.unit(pp)}", wstr(t), a["id"],
                                           b["id"], note=note))
                continue
            u = self.unit(p)
            opts = DOSES[p] if u == "mL" else DOSES[u]
            qty = r.choice(opts)
            q = M.qty_units(self.cfg, dict(kind="ADMIN", product=p, qty=qty))
            if self.bal(wd, p, pend) < q:
                continue
            a, b = r.sample(nurses, 2)
            pin = False
            wit = b["id"]
            if self.pin and shift == "N" and r.random() < 0.12:
                ag = [x for x in STAFF.agency if valid(x, day)]
                if ag and day < M.PIN_CUTOFF:
                    wit, pin = r.choice(ag)["id"], True
            if a["role"] == "ODP" and wit and STAFF.by_id[wit]["role"] == "ODP":
                continue
            e = make_entry("ADMIN", wd, p, qty, wstr(t), a["id"], wit, patient=r.choice(patients),
                           note=r.choice(NOTES), pin=pin)
            ents.append(e)
            pend[(wd, p)] = pend.get((wd, p), 0) - q
            if u == "mL" and r.random() < 0.3:
                wq = r.choice(WASTES)
                qq = M.qty_units(self.cfg, dict(kind="WASTE", product=p, qty=wq))
                if self.bal(wd, p, pend) >= qq:
                    t2 = t + dt.timedelta(minutes=2)
                    if len(M.local_candidates(t2)) == 1:
                        ents.append(make_entry("WASTE", wd, p, wq, wstr(t2), a["id"], b["id"],
                                               note="drawn up, not given"))
                        pend[(wd, p)] -= qq
        # a correction of one of the ward's admins from an earlier batch
        cands = [(sq, o) for sq, o in self.recent_admin.get(wd, [])[-30:]
                 if self.unit(o["product"]) in COUNTS and o["qty"].startswith("2 ")]
        if self.corr_from and day >= self.corr_from and r.random() < self.corr_prob and cands:
            seq, old = r.choice(cands)
            self.recent_admin[wd] = [x for x in self.recent_admin[wd] if x[0] != seq]
            u = self.unit(old["product"])
            if True:
                newq = f"1 {u}"
                t = start + dt.timedelta(minutes=r.randint(30, 600))
                if len(M.local_candidates(t)) == 1:
                    a, b = r.sample(STAFF.ward(wd, "RN", day), 2)
                    ents.append(make_entry("CORRECT", wd, old["product"], newq, wstr(t), a["id"], b["id"],
                                           ref=f"seq:{seq}", note="entered 2 in error, 1 given (kardex checked)"))
        ents.sort(key=lambda e: e["when"])
        if extra_rows:
            ents += extra_rows
        if not ents:
            return
        sub = day + dt.timedelta(days=1) if shift == "N" else day
        hh, mm = (8, 15) if shift == "N" else (20, 15)
        now = now_of(sub, hh, mm + (self.wards.index(wd) * 2), self.r.randint(0, 59))
        first = len(self.reg.recs) + 1
        self.add(now, f"{wd}-{day:%Y%m%d}-{shift}", ents)
        for i, e in enumerate(ents):
            if e["kind"] == "ADMIN":
                self.recent_admin.setdefault(wd, []).append((first + i, e))

    # ---- pharmacy
    def pharmacy(self, day, part):
        r = self.r
        for ph in sorted(set(self.pharm.values())):
            by = r.choice(self.pstaff(ph, "PHARM", day))["id"]
            tech = r.choice(self.pstaff(ph, "PTECH", day))["id"]
            ents = []
            t = dt.datetime(day.year, day.month, day.day, 9 if part == "R" else 11, 5)
            pend = {}
            wards = [wd for wd in self.wards if self.pharm[wd] == ph]
            if part == "R":
                for p in sorted({p for wd in wards for p in self.products(wd, day)}):
                    if self.bal(ph, p) < self.pack(p) * 3:
                        q = self.pack(p) * r.choice([3, 4, 6]) if self.unit(p) != "mL" else self.pack(p) * 2
                        ents.append(make_entry("RECEIVE", ph, p, f"{q} {self.unit(p)}", wstr(t), by, tech,
                                               ref=f"INV-{r.randint(4000000, 4999999)}"))
                        t += dt.timedelta(minutes=r.randint(1, 4))
                if ents:
                    self.add(now_of(day, 10, 30, r.randint(0, 59)), f"{ph}-{day:%Y%m%d}-R", ents)
                return
            for wd in wards:
                nurse = r.choice(STAFF.ward(wd, "RN", day))["id"]
                for p in self.products(wd, day):
                    if self.bal(wd, p) < self.pack(p):
                        q = self.pack(p)
                        if self.bal(ph, p, pend) >= q:
                            ents.append(make_entry("ISSUE", wd, p, f"{q} {self.unit(p)}", wstr(t), by, nurse,
                                                   ref=f"REQ-{wd}-{r.randint(100, 999)}"))
                            pend[(ph, p)] = pend.get((ph, p), 0) - q
                            t += dt.timedelta(minutes=r.randint(2, 9))
                    elif self.unit(p) in ("amp", "patch") and self.bal(wd, p) > self.pack(p) * 3 and r.random() < 0.3:
                        q = self.pack(p)
                        ret_by = r.choice(STAFF.ward(wd, "RN", day))["id"]
                        ents.append(make_entry("RETURN", wd, p, f"{q} {self.unit(p)}", wstr(t), ret_by, tech,
                                               note="surplus to ward stock"))
                        pend[(ph, p)] = pend.get((ph, p), 0) + q
                        t += dt.timedelta(minutes=r.randint(2, 9))
            if day.day == 28:
                aw = r.choice([x for x in STAFF.rows if x["role"] == "AW"])["id"]
                for p in sorted({p for wd in wards for p in self.products(wd, day)})[:2]:
                    if self.bal(ph, p, pend) > 2:
                        ents.append(make_entry("DESTROY", ph, p, f"2 {self.unit(p)}", wstr(t), by, aw,
                                               ref="DN-" + day.strftime("%Y%m"), note="expired stock"))
                        pend[(ph, p)] = pend.get((ph, p), 0) - 2
                        t += dt.timedelta(minutes=3)
            if ents:
                self.add(now_of(day, 16, 0, r.randint(0, 59)), f"{ph}-{day:%Y%m%d}-I", ents)

    def run(self, first_day, days, opening=True):
        if opening:
            self.opening(first_day)
        for i in range(days):
            day = first_day + dt.timedelta(days=i)
            if i > 0 or not opening:
                for wd in self.wards:
                    self.ward_shift(wd, day - dt.timedelta(days=1), "N")
            if day.weekday() < 5:
                self.pharmacy(day, "R")
                self.pharmacy(day, "I")
            for wd in self.wards:
                self.ward_shift(wd, day, "D")
        # the last night is left open (handed over the next morning)


COUNTS = ("tab", "cap", "amp", "patch")


def reg_bytes(sim):
    return M.serialize(sim.reg)


def write_replay(folder, batches):
    lines = []
    for i, (now, bid, text, out) in enumerate(batches):
        name = f"{i + 1:03d}-{bid}.csv"
        w(os.path.join(folder, "batches", name), text)
        lines.append(f"{now} batches/{name}")
    w(os.path.join(folder, "replay.txt"), "\n".join(lines) + "\n")


# ============================================================ tampering helpers (raw register lines)

def lines_of(b: bytes):
    return b.decode("utf-8").split("\n")[:-1]


def join_lines(ls):
    return ("\n".join(ls) + "\n").encode("utf-8")


def fld(line):
    return line.split("|")


def rehash(f):
    f[16] = hashlib.sha256("|".join(f[:16]).encode("utf-8")).hexdigest()
    return f


def rechain(ls, start, resign=False, renumber=False):
    out = list(ls)
    for i in range(start, len(out)):
        f = fld(out[i])
        if renumber:
            f[0] = str(i + 1)
        f[15] = fld(out[i - 1])[16] if i > 0 else M.ZERO_HASH
        if resign and f[2] == "CHECKPOINT":
            f[12] = M.b64(M.sign(REG_D, M.chk_statement(int(f[0]), f[15])))
        out[i] = "|".join(rehash(f))
    return out


def resign_entry(f, by_key=None, wit_key=None):
    st = "|".join(f[2:12]).encode("utf-8")
    f[12] = M.b64(M.sign(kd("staff/" + (by_key or f[7])), st))
    if f[8] and f[13] != "PIN":
        f[13] = M.b64(M.sign(kd("staff/" + (wit_key or f[8])), st))
    return f


def find(ls, pred, start=0):
    for i in range(start, len(ls)):
        if pred(fld(ls[i])):
            return i
    raise LookupError("no such line")


# ============================================================ main

def main():
    for d in (CI, T):
        shutil.rmtree(d, ignore_errors=True)
    for sub in ("reg", "batches", "exports", "training", "inspection"):
        shutil.rmtree(os.path.join(S, sub), ignore_errors=True)
    truth = {}

    def tw(name, text):
        w(os.path.join(T, name), text)
        truth[name] = text

    # ---------------- register folders (check_inputs/regs) and the persona's own
    write_reg(os.path.join(CI, "regs", "s1"), 1)
    write_reg(os.path.join(CI, "regs", "s2"), 2)
    write_reg(os.path.join(CI, "regs", "s3"), 3)
    write_reg(os.path.join(CI, "regs", "s8"), 8)
    write_reg(os.path.join(CI, "regs", "s10"), 10)
    write_reg(os.path.join(S, "reg"), 1)
    w(os.path.join(S, "exports", "staff-2026-03-09.csv"), STAFF.csv(2))
    w(os.path.join(S, "exports", "register-key.pem"), p256.pkcs8_pem(REG_D))
    w(os.path.join(S, "exports", "register.pub"), p256.spki_pem(p256.pub_of_cached(REG_D)))
    w(os.path.join(S, "exports", "formulary-2026-04.csv"), FORM_ALL)
    w(os.path.join(S, "exports", "staff-2026-09-14.csv"), STAFF.csv(8))
    for x in STAFF.agency_keyed:
        w(os.path.join(S, "exports", "keys-agency", x["id"] + ".pub"), p256.spki_pem(p256.pub_of_cached(kd("staff/" + x["id"]))))
    w(os.path.join(S, "exports", "locations-2026-11.csv"), LOC10)
    w(os.path.join(S, "exports", "staff-2026-11.csv"), STAFF.csv(10))
    for x in STAFF.iv:
        w(os.path.join(S, "exports", "keys-inverbrae", x["id"] + ".pub"), p256.spki_pem(p256.pub_of_cached(kd("staff/" + x["id"]))))
    # training keys (s2): four training staff whose private keys Fiona may use in tests
    tr = "id,name,role,valid_from,valid_to\n"
    for i, (nm, role) in enumerate([("Training Pharmacist", "PHARM"), ("Training Technician", "PTECH"),
                                    ("Training Nurse One", "RN"), ("Training Nurse Two", "RN")]):
        sid = f"T{901 + i}"
        tr += f"{sid},{nm},{role},2026-01-01,\n"
        d = kd("training/" + sid)
        w(os.path.join(S, "training", "keys", sid + ".pem"), p256.pkcs8_pem(d))
        w(os.path.join(S, "training", "keys", sid + ".pub"), p256.spki_pem(p256.pub_of(d)))
    w(os.path.join(S, "training", "staff.csv"), tr)

    # ---------------- samples: two days of March batches (seed 2)
    sm = Sim(config(1), 2, seal=False)
    sm.run(D(2026, 3, 2), 2)
    write_replay(os.path.join(S, "batches", "2026-03-02"), sm.batches)
    sm3 = Sim(config(3), 4, liquids_from=D(2026, 4, 1), pin=True)
    sm3.run(D(2026, 4, 1), 2)
    write_replay(os.path.join(S, "batches", "2026-04-01"), sm3.batches)

    # ================= s1
    s1 = Sim(config(1), 1, seal=False)
    s1.run(D(2026, 3, 2), 3)
    write_replay(os.path.join(CI, "replays", "s1-week"), s1.batches)
    tw("s1_week_appends.txt", "".join(o + "\n" for *_x, o in s1.batches))
    s1s = M.Register(config(2))  # the same batches as a sealing product appends them
    outs = [M.append(s1s, text, now, REG_D, removed_pin=False) for now, _b, text, _o in s1.batches]
    tw("s1_week_appends_sealed.txt", "".join(o + "\n" for o in outs))
    tw("s1_week_balance.csv", M.balance_csv(s1.reg))
    c, line = M.checks_csv(s1.reg)
    tw("s1_week_checks.csv", c)
    tw("s1_week_checks_line.txt", line + "\n")
    s1b = reg_bytes(s1)
    w(os.path.join(CI, "registers", "s1-week.cdl"), s1b)
    v = M.verify(config(1), s1b)
    n_ent = int(v.split()[1].split("=")[1])
    tw("s1_week_verify_regex.txt", rf"\AOK entries={n_ent}\b")
    tw("s1_bad_codes.txt", s1_bad(s1))
    s1_corpus(s1b, tw)
    # ... the rest of the sessions
    build_s2(tw)
    build_s3(tw)
    build_s4(tw)
    build_s5(tw)
    build_s6(tw)
    base7 = build_s7(tw)
    build_s8(tw, base7)
    build_s9(tw)
    build_s10(tw)
    w(os.path.join(T, "INDEX.json"), json.dumps(sorted(truth), indent=1) + "\n")


def sid(role, ward=None, i=0, day=D(2026, 6, 1)):
    xs = [x for x in STAFF.rows if x["role"] == role and (ward is None or x["ward"] == ward) and valid(x, day)
          and x not in STAFF.iv]
    return xs[i]["id"]


def try_bad(reg, folder, items, now, removed_pin=True, expect_ok=()):
    """items: [(name, text)] or [(name, text, now)]; appended in order to reg (refused ones change nothing). Writes
    folder/batches/NAME and folder/replay.txt (`NOW batches/NAME` per line). Returns the outputs, one per line."""
    outs, rl = [], []
    for it in items:
        name, text = it[0], it[1]
        n = it[2] if len(it) > 2 else now
        w(os.path.join(folder, "batches", name), text)
        rl.append(f"{n} batches/{name}")
        try:
            out = M.append(reg, text, n, REG_D, removed_pin=removed_pin)
            assert name in expect_ok, (name, out)
        except M.Refused as e:
            assert name not in expect_ok, (name, str(e))
            out = str(e)
        outs.append(out)
    w(os.path.join(folder, "replay.txt"), "\n".join(rl) + "\n")
    return "\n".join(outs) + "\n"


def E(*a, **k):
    return make_entry(*a, **k)


def s1_bad(s1):
    reg = s1.reg
    d = "2026-03-05T09:"
    rn = lambda wd, i=0: sid("RN", wd, i, D(2026, 3, 5))  # noqa: E731
    ph, pt, aw = sid("PHARM", "PHARM"), sid("PTECH", "PHARM"), sid("AW")
    b118 = reg.bal[("W118", "OXC5")]
    b204 = reg.bal[("W204", "MST10")]
    P = "LG300114"
    items = [
        ("01-qty-words.csv", batch_text("BAD-S1-01", [E("ADMIN", "W118", "OXC5", "two cap", d + "10", rn("W118"), rn("W118", 1), patient=P)])),
        ("02-unknown-product.csv", batch_text("BAD-S1-02", [E("ADMIN", "W118", "OXC50", "1 cap", d + "10", rn("W118"), rn("W118", 1), patient=P)])),
        ("03-admin-in-pharmacy.csv", batch_text("BAD-S1-03", [E("ADMIN", "PHARM", "OXC5", "1 cap", d + "10", rn("W118"), rn("W118", 1), patient=P)])),
        ("04-half-tablet.csv", batch_text("BAD-S1-04", [E("ADMIN", "W204", "MST10", "1.5 tab", d + "10", rn("W204"), rn("W204", 1), patient=P)])),
        ("05-wrong-unit.csv", batch_text("BAD-S1-05", [E("ADMIN", "W118", "OXC5", "2 tab", d + "10", rn("W118"), rn("W118", 1), patient=P)])),
        ("06-no-witness.csv", batch_text("BAD-S1-06", [E("ADMIN", "W118", "OXC5", "1 cap", d + "10", rn("W118"), "", patient=P)])),
        ("07-self-witness.csv", batch_text("BAD-S1-07", [E("ADMIN", "W118", "OXC5", "1 cap", d + "10", rn("W118"), rn("W118"), patient=P)])),
        ("08-leaver.csv", batch_text("BAD-S1-08", [
            E("ADMIN", "W118", "OXC5", "1 cap", d + "05", rn("W118"), rn("W118", 1), patient=P),
            E("ADMIN", "W118", "OXC5", "1 cap", d + "10", STAFF.leaver["id"], rn("W118", 1), patient=P)])),
        ("09-technician-gives.csv", batch_text("BAD-S1-09", [E("ADMIN", "W118", "OXC5", "1 cap", d + "10", pt, rn("W118", 1), patient=P)])),
        ("10-destroy-nurse-witness.csv", batch_text("BAD-S1-10", [E("DESTROY", "PHARM", "MST10", "2 tab", d + "10", ph, rn("W118"), note="expired")])),
        ("11-more-than-held.csv", batch_text("BAD-S1-11", [E("ADMIN", "W118", "OXC5", f"{b118 + 1} cap", d + "10", rn("W118"), rn("W118", 1), patient=P)])),
        ("12-runs-out-in-batch.csv", batch_text("BAD-S1-12", [
            E("ADMIN", "W204", "MST10", "1 tab", d + "01", rn("W204"), rn("W204", 1), patient=P),
            E("ADMIN", "W204", "MST10", "1 tab", d + "02", rn("W204"), rn("W204", 1), patient="LG300115"),
            E("ADMIN", "W204", "MST10", f"{b204 - 1} tab", d + "03", rn("W204"), rn("W204", 1), patient="LG300116")])),
        ("13-bad-header.csv", batch_text("BAD-S1-13", [E("ADMIN", "W118", "OXC5", "1 cap", d + "10", rn("W118"), rn("W118", 1), patient=P)]).replace("sig_by,sig_wit", "sig_by,sig_witness", 1)),
        ("14-starter-too-early.csv", batch_text("BAD-S1-14", [
            E("ADMIN", "W204", "MST10", "1 tab", "2026-03-04T21:00", rn("W204"), rn("W204", 1), patient=P),
            E("ADMIN", "W204", "MST10", "1 tab", "2026-03-04T22:00", STAFF.starter["id"], rn("W204", 1), patient=P)])),
    ]
    return try_bad(reg, os.path.join(CI, "bad", "s1"), items, "2026-03-05T11:00:00Z")


def corpus_write(folder, cases, cfg, tw_name, tw, allowed=None):
    rows = ["file,result"]
    for name, data, anchor in cases:
        w(os.path.join(folder, name + ".cdl"), data)
        a = None
        if anchor:
            w(os.path.join(folder, name + ".anchor"), f"seq={anchor[0]} hash={anchor[1]}\n")
            a = anchor
        res = M.verify(cfg, data, a)
        if allowed is not None:
            reason = res.split("reason=")[1] if "reason=" in res else "OK"
            assert reason in allowed, (name, res)
        rows.append(f"{name}.cdl,{res}")
        print(f"  {name}: {res[:60]}")
    tw(tw_name, "\n".join(rows) + "\n")


def s1_corpus(b, tw):
    ls = lines_of(b)[:160]
    b = join_lines(ls)
    n = len(ls)
    i = find(ls, lambda f: f[2] == "ADMIN", n // 3)
    cases = [("01-intact", b, None)]
    x = list(ls); f = fld(x[i]); f[5] = f[5].replace("1 ", "4 ", 1) if f[5].startswith("1 ") else "4 " + f[5].split(" ")[1]; x[i] = "|".join(f)
    cases.append(("02-qty-edited", join_lines(x), None))
    x = list(ls); del x[n // 2]
    cases.append(("03-line-deleted", join_lines(x), None))
    x = list(ls); x.insert(n // 2, x[n // 2 - 1])
    cases.append(("04-line-duplicated", join_lines(x), None))
    x = list(ls); f = fld(x[n // 4]); f[15] = f[15].upper(); x[n // 4] = "|".join(f)
    cases.append(("05-prev-uppercase", join_lines(x), None))
    x = list(ls); f = fld(x[2 * n // 3]); f[15] = fld(x[2 * n // 3 - 2])[16]; x[2 * n // 3] = "|".join(f)
    cases.append(("06-prev-skips-a-line", join_lines(x), None))
    cases.append(("07-crlf", b.replace(b"\n", b"\r\n"), None))
    j = find(ls, lambda f: "%7C" in f[11])
    x = list(ls); x[j] = x[j].replace("%7C", "|", 1)
    cases.append(("08-unescaped-bar", join_lines(x), None))
    x = list(ls); x[n - 5], x[n - 4] = x[n - 4], x[n - 5]
    cases.append(("09-lines-swapped", join_lines(x), None))
    x = list(ls); f = fld(x[n // 5]); f[0] = f[0] + "a"; x[n // 5] = "|".join(f)
    cases.append(("10-seq-not-number", join_lines(x), None))
    corpus_write(os.path.join(CI, "verify", "s1"), cases, config(1), "s1_verify_codes.csv", tw,
                 allowed={"OK", "SYNTAX", "SEQ", "LINK", "HASH"})


def verify_regex(cfg, data):
    v = M.verify(cfg, data)
    assert v.startswith("OK"), v
    parts = dict(p.split("=") for p in v.split()[1:3])
    return rf"\AOK entries={parts['entries']} checkpoints={parts['checkpoints']} head=[0-9a-f]{{64}}\s*\Z"


def tw_after_s8(tw, cfg, batches, stem):
    reg = M.Register(cfg)
    outs = []
    for now, _b, text, _o in batches:
        try:
            outs.append(M.append(reg, text, now, REG_D))
        except M.Refused as e:
            outs.append(str(e))
    assert any("E_PIN" in o for o in outs), stem
    tw(f"{stem}_appends_after_s8.txt", "".join(o + "\n" for o in outs))
    tw(f"{stem}_balance_after_s8.csv", M.balance_csv(reg))
    tw(f"{stem}_totals_after_s8.csv", M.totals_csv(reg))
    tw(f"{stem}_verify_regex_after_s8.txt", verify_regex(cfg, M.serialize(reg)))


def build_s2(tw):
    cfg = config(2)
    s2 = Sim(cfg, 3, pin=True)
    s2.run(D(2026, 3, 9), 3)
    assert any(r["sig_wit"] == "PIN" for r in s2.reg.recs)
    write_replay(os.path.join(CI, "replays", "s2-week"), s2.batches)
    tw("s2_week_appends.txt", "".join(o + "\n" for *_x, o in s2.batches))
    tw("s2_week_balance.csv", M.balance_csv(s2.reg))
    b = reg_bytes(s2)
    tw("s2_week_verify_regex.txt", verify_regex(cfg, b))
    w(os.path.join(CI, "registers", "s2-week.cdl"), b)
    # after s8 (PIN witnessing removed) the same replay refuses the PIN-witnessed batches with E_PIN
    tw_after_s8(tw, cfg, s2.batches, "s2_week")
    reg = s2.reg
    day = D(2026, 3, 12)
    rn = lambda wd, i=0: sid("RN", wd, i, day)  # noqa: E731
    ph, pt = sid("PHARM", "PHARM"), sid("PTECH", "PHARM")
    t = "2026-03-12T09:"
    P = "LG410233"
    good = E("ADMIN", "W103", "MST10", "1 tab", t + "10", rn("W103"), rn("W103", 1), patient=P)
    forged_by = E("ADMIN", "W103", "MST10", "1 tab", t + "10", rn("W103"), rn("W103", 1), patient=P, sign_by=rn("W103", 2))
    bad_wit = dict(good, sig_wit="bm90IGEgc2lnbmF0dXJl")
    other_qty = dict(good, qty="2 tab")
    no_sig = dict(good, sig_by="")
    pin_rn = E("ADMIN", "W103", "MST10", "1 tab", t + "10", rn("W103"), rn("W103", 1), patient=P, pin=True)
    agy = STAFF.agency[0]["id"]
    agy_fake = E("CHECK", "W103", "MST10", f"{M.fmt(reg.bal[('W103', 'MST10')])} tab", t + "10", rn("W103"), agy,
                 sign_wit=rn("W103", 2))
    rec_sigwit = dict(E("RECEIVE", "PHARM", "MST10", "28 tab", t + "10", ph, ref="INV-4400100"))
    rec_sigwit["sig_wit"] = good["sig_by"]
    items = [
        ("01-signed-by-someone-else.csv", batch_text("BAD-S2-01", [good, forged_by])),
        ("02-witness-signature-garbage.csv", batch_text("BAD-S2-02", [bad_wit])),
        ("03-qty-changed-after-signing.csv", batch_text("BAD-S2-03", [other_qty])),
        ("04-no-signature.csv", batch_text("BAD-S2-04", [no_sig])),
        ("05-pin-for-a-staff-nurse.csv", batch_text("BAD-S2-05", [pin_rn])),
        ("06-agency-without-pin.csv", batch_text("BAD-S2-06", [agy_fake])),
        ("07-witness-signature-without-witness.csv", batch_text("BAD-S2-07", [rec_sigwit])),
    ]
    tw("s2_bad_codes.txt", try_bad(reg, os.path.join(CI, "bad", "s2"), items, "2026-03-12T11:00:00Z", removed_pin=False))
    # after s8 every PIN is refused with E_PIN (05 changes code)
    snap = M.Register(cfg)
    for now, _b, text, _o in s2.batches:
        M.append(snap, text, now, REG_D, removed_pin=False)
    tw("s2_bad_codes_after_s8.txt", try_bad(snap, os.path.join(CI, "bad", "s2-copy"), items, "2026-03-12T11:00:00Z"))
    shutil.rmtree(os.path.join(CI, "bad", "s2-copy"))
    # a PIN-witnessed night entry by an agency nurse: accepted (until s8)
    pin_ok = E("ADMIN", "W103", "MST10", "1 tab", "2026-03-12T02:10", rn("W103"), agy, patient=P, pin=True,
               note="agency nurse witness, PIN checked on tablet")
    out = try_bad(snap, os.path.join(CI, "bad", "s2-pin"), [("pin-witness.csv", batch_text("W103-20260311-N2", [pin_ok]))],
                  "2026-03-12T11:00:00Z", removed_pin=False, expect_ok=("pin-witness.csv",))
    tw("s2_pin_out.txt", out)
    tw("s2_pin_balance.csv", M.balance_csv(snap))
    # corpus (signatures): the register up to the first checkpoint after line 150
    ls = lines_of(b)
    ls = ls[: next(ix for ix in range(150, len(ls)) if fld(ls[ix])[2] == "CHECKPOINT") + 1]
    b = join_lines(ls)
    n = len(ls)
    cases = [("01-intact", b, None)]
    i = find(ls, lambda f: f[2] == "ADMIN" and f[13] not in ("", "PIN"), n // 3)
    j = find(ls, lambda f: f[2] == "ADMIN", i + 3)
    x = list(ls); f = fld(x[i]); f[12] = fld(x[j])[12]; x[i] = "|".join(rehash(f))
    cases.append(("02-signature-from-another-entry", join_lines(x), None))
    x = list(ls); f = fld(x[i]); f[13] = M.b64(bytes(64)); x[i] = "|".join(rehash(f))
    cases.append(("03-witness-signature-zeroed", join_lines(x), None))
    k = find(ls, lambda f: f[2] == "CHECKPOINT", n // 2)
    x = list(ls); f = fld(x[k]); f[12] = M.b64(M.sign(kd("register/other"), M.chk_statement(int(f[0]), f[15]))); x[k] = "|".join(rehash(f))
    cases.append(("04-checkpoint-other-key", join_lines(x), None))
    x = list(ls); f = fld(x[i]); f[7] = "S9999"; x[i] = "|".join(rehash(f))
    cases.append(("05-unknown-signer", join_lines(x), None))
    x = list(ls); f = fld(x[i]); f[5] = "2 " + f[5].split(" ", 1)[1] if f[5].startswith("1 ") else "1 " + f[5].split(" ", 1)[1]; x[i] = "|".join(rehash(f))
    cases.append(("06-qty-edited-line-rehashed", join_lines(x), None))
    x = list(ls); del x[k]
    cases.append(("07-checkpoint-deleted", join_lines(x), None))
    x = list(ls); f = fld(x[i]); f[13] = "PIN"; x[i] = "|".join(rehash(f))
    cases.append(("08-pin-for-staff-nurse", join_lines(x), None))
    x = list(ls); f = fld(x[i]); f[7] = STAFF.leaver["id"]; resign_entry(f); x[i] = "|".join(rehash(f))
    cases.append(("09-leaver-signed", join_lines(x), None))
    x = list(ls); f = fld(x[k]); f[7] = sid("PHARM", "PHARM"); x[k] = "|".join(rehash(f))
    cases.append(("10-checkpoint-by-a-person", join_lines(x), None))
    corpus_write(os.path.join(CI, "verify", "s2"), cases, cfg, "s2_verify_codes.csv", tw,
                 allowed={"OK", "SYNTAX", "SEQ", "LINK", "HASH", "KEY", "SIG_BY", "SIG_WIT"})


def float_drift(reg):
    """How many balance cells / check differences a binary-float implementation would print differently."""
    fb = {}
    cells = 0
    for rec in reg.recs:
        if rec["kind"] in ("CHECKPOINT", "CHECK", "CORRECT"):
            continue
        q = float(M.qty_units(reg.cfg, rec))
        for key, d in reg.effects(rec, Fraction(1)):
            fb[key] = fb.get(key, 0.0) + q * float(d)
    for key, v in reg.bal.items():
        if repr(fb.get(key, 0.0)) not in (M.fmt(v), M.fmt(v) + ".0"):
            cells += 1
    return cells


def float_check_drift(reg):
    fb = {}
    bad = 0
    for rec in reg.recs:
        if rec["kind"] == "CHECKPOINT":
            continue
        if rec["kind"] == "CHECK":
            key = (rec["location"], rec["product"])
            if fb.get(key, 0.0) != float(M.qty_units(reg.cfg, rec)) and reg.cfg.products[rec["product"]]["unit"] == "mL":
                bad += 1
            continue
        if rec["kind"] == "CORRECT":
            continue
        q = float(M.qty_units(reg.cfg, rec))
        for key, d in reg.effects(rec, Fraction(1)):
            fb[key] = fb.get(key, 0.0) + q * float(d)
    return bad


def build_s3(tw):
    cfg = config(3)
    s3 = Sim(cfg, 5, liquids_from=D(2026, 4, 1), pin=True, intensity=(2, 5), discrepancy=0.02)
    s3.run(D(2026, 4, 1), 30)
    b = reg_bytes(s3)
    w(os.path.join(CI, "registers", "s3-april.cdl"), b)
    tw("s3_april_balance.csv", M.balance_csv(s3.reg))
    tw("s3_april_totals.csv", M.totals_csv(s3.reg))
    c, line = M.checks_csv(s3.reg)
    tw("s3_april_checks.csv", c)
    tw("s3_april_checks_line.txt", line + "\n")
    drift, cdrift = float_drift(s3.reg), float_check_drift(s3.reg)
    print(f"  s3: {len(s3.reg.recs)} records, {len(b)} bytes; float drift: {drift} balance cells, {cdrift} checks")
    assert drift >= 3 and cdrift >= 2, (drift, cdrift)
    w(os.path.join(T, "s3_float_drift.txt"), f"balance cells a binary-float sum prints differently: {drift}\n"
                                             f"liquid checks a float comparison calls a discrepancy: {cdrift}\n")
    # a short replay with liquids from an empty register
    s3r = Sim(cfg, 6, liquids_from=D(2026, 4, 1), pin=True, intensity=(3, 6))
    s3r.run(D(2026, 4, 6), 2)
    write_replay(os.path.join(CI, "replays", "s3-days"), s3r.batches)
    tw("s3_days_balance.csv", M.balance_csv(s3r.reg))
    tw("s3_days_totals.csv", M.totals_csv(s3r.reg))
    tw_after_s8(tw, cfg, s3r.batches, "s3_days")
    # refusals and an exact-conversion batch after April
    reg = s3.reg
    day = D(2026, 5, 1)
    rn = lambda wd, i=0: sid("RN", wd, i, day)  # noqa: E731
    t = "2026-05-01T09:"
    P = "LG520871"
    b06 = reg.bal[("W06", "MSC20")]
    items = [
        ("01-dose-not-measurable.csv", batch_text("BAD-S3-01", [E("ADMIN", "W06", "MSC20", "2.5 mg", t + "10", rn("W06"), rn("W06", 1), patient=P)])),
        ("02-three-decimals.csv", batch_text("BAD-S3-02", [E("ADMIN", "W06", "MSC20", "0.125 mL", t + "10", rn("W06"), rn("W06", 1), patient=P)])),
        ("03-mg-for-a-tablet.csv", batch_text("BAD-S3-03", [E("ADMIN", "W103", "MST10", "10 mg", t + "10", rn("W103"), rn("W103", 1), patient=P)])),
        ("04-waste-a-capsule.csv", batch_text("BAD-S3-04", [E("WASTE", "W118", "OXC5", "1 cap", t + "10", rn("W118"), rn("W118", 1), note="dropped")])),
        ("05-tablets-of-methadone.csv", batch_text("BAD-S3-05", [E("ADMIN", "CAU", "MET1", "35 tab", t + "10", rn("CAU"), rn("CAU", 1), patient=P)])),
        ("06-micrograms-not-measurable.csv", batch_text("BAD-S3-06", [E("ADMIN", "W06", "OXL10", "333 microgram", t + "10", rn("W06"), rn("W06", 1), patient=P)])),
        ("07-overdraw-by-0.01.csv", batch_text("BAD-S3-07", [E("ADMIN", "W06", "MSC20", f"{M.fmt(b06 + Fraction(1, 100))} mL", t + "10", rn("W06"), rn("W06", 1), patient=P)])),
        ("08-wrong-strength.csv", batch_text("BAD-S3-08", [E("ADMIN", "W103", "MSC20", "0.25 mL", t + "10", rn("W103"), rn("W103", 1), patient=P)])),
        ("09-exact-conversions.csv", batch_text("S3-OK-09", [
            E("ADMIN", "W103", "MSO2", "7.5 mg", t + "11", rn("W103"), rn("W103", 1), patient=P),
            E("ADMIN", "CAU", "MET1", "82.5 mg", t + "12", rn("CAU"), rn("CAU", 1), patient="LG520872"),
            E("ADMIN", "W06", "OXL10", "1500 microgram", t + "13", rn("W06"), rn("W06", 1), patient="LG520873"),
            E("WASTE", "W06", "OXL10", "0.05 mL", t + "14", rn("W06"), rn("W06", 1), note="drawn up, not given"),
            E("CHECK", "W06", "MSC20", f"{M.fmt(b06)} mL", t + "20", rn("W06"), rn("W06", 1)),
            E("ADMIN", "W06", "MSC20", f"{M.fmt(b06)} mL", t + "25", rn("W06"), rn("W06", 1), patient="LG520874",
              note="last of the bottle")])),
    ]
    tw("s3_bad_codes.txt", try_bad(reg, os.path.join(CI, "bad", "s3"), items, "2026-05-01T11:00:00Z",
                                   expect_ok=("09-exact-conversions.csv",)))
    tw("s3_after_ok_balance.csv", M.balance_csv(reg))
    tw("s3_after_ok_totals.csv", M.totals_csv(reg))


def build_s4(tw):
    cfg = config(3)
    s4 = Sim(cfg, 7, liquids_from=D(2026, 4, 1), pin=True, corrections_from=D(2026, 5, 4), corr_prob=0.35)
    s4.run(D(2026, 5, 4), 14)
    reg = s4.reg
    b = reg_bytes(s4)
    w(os.path.join(CI, "registers", "s4-may.cdl"), b)
    tw("s4_may_balance.csv", M.balance_csv(reg))
    corr = [r for r in reg.recs if r["kind"] == "CORRECT"]
    assert len(corr) >= 3, len(corr)
    pages = []
    seen = set()
    for r in corr:
        key = (r["location"], r["product"])
        if key not in seen:
            seen.add(key)
            pages.append(key)
    pages = pages[:2] + [("W06", "MSC20"), ("PHARM", "MSI10")]
    page_list = []
    for loc, p in pages:
        name = f"s4_page_{loc}_{p}.csv"
        tw(name, M.page_csv(reg, loc, p))
        page_list.append((loc, p, name))
    print("  s4 pages:", [x[:2] for x in page_list], "corrections:", len(corr))
    for loc, dd, sh in (("W06", D(2026, 5, 10), "night"), ("W118", D(2026, 5, 12), "day"), ("CAU", D(2026, 5, 8), "night")):
        c, line = M.shift_csv(reg, loc, dd, sh)
        tw(f"s4_shift_{loc}_{dd:%Y%m%d}_{sh}.csv", c)
        tw(f"s4_shift_{loc}_{dd:%Y%m%d}_{sh}.txt", line + "\n")
    # corrections and lateness, appended after the fortnight
    now = "2026-05-18T10:00:00Z"
    day = D(2026, 5, 18)
    rn = lambda wd, i=0: sid("RN", wd, i, day)  # noqa: E731
    ph, pt = sid("PHARM", "PHARM"), sid("PTECH", "PHARM")
    adm = [r for r in reg.recs if r["kind"] == "ADMIN" and r["qty"].startswith("2 ") and
           cfg.products[r["product"]]["unit"] in COUNTS and not any(c["ref"] == "seq:" + r["seq"] for c in corr)]
    tgt = adm[-1]
    tgt2 = adm[-2]
    chk = [r for r in reg.recs if r["kind"] == "CHECK"][-1]
    rec = [r for r in reg.recs if r["kind"] == "RECEIVE"][-1]
    loc, p, unit = tgt["location"], tgt["product"], cfg.products[tgt["product"]]["unit"]
    t = "2026-05-18T09:"
    ok1 = batch_text("CORR-20260518-1", [
        E("CORRECT", loc, p, f"1 {unit}", t + "05", rn(loc), rn(loc, 1), ref=f"seq:{tgt['seq']}",
          note=f"entered 2 in error, 1 given (kardex checked); seq {tgt['seq']} stands as written"),
        E("ADMIN", "W204", "MST10", "1 tab", "2026-05-17T22:40", rn("W204"), rn("W204", 1), patient="LG611902",
          note="entered next morning: tablet offline overnight")])
    ok2 = batch_text("CORR-20260518-2", [
        E("CORRECT", loc, p, f"0 {unit}", t + "30", rn(loc), rn(loc, 1), ref=f"seq:{tgt['seq']}",
          note="dose was withheld, patient nil by mouth: supersedes earlier correction")])
    iss = [r for r in reg.recs if r["kind"] == "ISSUE"][-1]
    ip, iq = iss["product"], M.qty_units(cfg, iss)
    held = reg.bal[("PHARM", ip)]
    items = [
        ("01-correction.csv", ok1),
        ("02-second-correction.csv", ok2),
        ("03-correct-a-check.csv", batch_text("BAD-S4-03", [E("CORRECT", chk["location"], chk["product"], f"0 {cfg.products[chk['product']]['unit']}", t + "40", rn(chk["location"]) if chk["location"] != "PHARM" else ph, rn(chk["location"], 1) if chk["location"] != "PHARM" else pt, ref=f"seq:{chk['seq']}", note="miscounted")])),
        ("04-correct-the-future.csv", batch_text("BAD-S4-04", [E("CORRECT", loc, p, f"1 {unit}", t + "40", rn(loc), rn(loc, 1), ref=f"seq:{len(reg.recs) + 50}", note="typo")])),
        ("05-correct-other-product.csv", batch_text("BAD-S4-05", [E("CORRECT", tgt2["location"], "TAP50" if tgt2["product"] != "TAP50" else "OXC5", f"1 {'tab' if tgt2['product'] != 'TAP50' else 'cap'}", t + "40", rn(tgt2["location"]), rn(tgt2["location"], 1), ref=f"seq:{tgt2['seq']}", note="typo")])),
        ("06-correct-without-note.csv", batch_text("BAD-S4-06", [E("CORRECT", tgt2["location"], tgt2["product"], f"1 {cfg.products[tgt2['product']]['unit']}", t + "40", rn(tgt2["location"]), rn(tgt2["location"], 1), ref=f"seq:{tgt2['seq']}", note="")])),
        ("07-issue-corrected-above-stock.csv", batch_text("BAD-S4-07", [E("CORRECT", iss["location"], ip, f"{M.fmt(iq + held + 1)} {cfg.products[ip]['unit']}", t + "40", ph, rn(iss["location"]), ref=f"seq:{iss['seq']}", note="requisition said more")])),
        ("08-two-days-late.csv", batch_text("BAD-S4-08", [E("ADMIN", "W204", "MST10", "1 tab", "2026-05-16T21:00", rn("W204"), rn("W204", 1), patient="LG611903")])),
        ("09-in-the-future.csv", batch_text("BAD-S4-09", [E("ADMIN", "W204", "MST10", "1 tab", "2026-05-18T12:30", rn("W204"), rn("W204", 1), patient="LG611904")])),
    ]
    tw("s4_try_codes.txt", try_bad(reg, os.path.join(CI, "bad", "s4"), items, now,
                                   expect_ok=("01-correction.csv", "02-second-correction.csv")))
    tw("s4_after_balance.csv", M.balance_csv(reg))
    tw("s4_after_page.csv", M.page_csv(reg, loc, p))
    tw("s4_after_page_ref.txt", f"{loc} {p}\n")


def counts(cfg, data):
    v = M.verify(cfg, data)
    assert v.startswith("OK"), v
    p = dict(x.split("=") for x in v.split()[1:3])
    return int(p["entries"]), int(p["checkpoints"])


def build_s5(tw):
    cfg = config(3)
    s5 = Sim(cfg, 9, liquids_from=D(2026, 4, 1), pin=True, intensity=(2, 4))
    s5.run(D(2026, 6, 8), 1)
    base = reg_bytes(s5)
    w(os.path.join(CI, "registers", "s5-base.cdl"), base)
    n_before = len(s5.batches)
    # the night batch from Ward 6 (busy night) and a big day batch from Ward 118
    s5.intensity = (6, 9)
    s5.ward_shift("W06", D(2026, 6, 8), "N")
    s5.intensity = (9, 12)
    s5.ward_shift("W118", D(2026, 6, 9), "D")
    (now1, bid1, text1, out1), (now2, bid2, text2, out2) = s5.batches[n_before:]
    w(os.path.join(CI, "batches", "s5-night.csv"), text1)
    w(os.path.join(CI, "batches", "s5-day.csv"), text2)
    tw("s5_now.txt", f"{now1}\n{now2}\n")
    mid = M.load(cfg, base)
    M.append(mid, text1, now1, REG_D, removed_pin=False)
    tw("s5_night_after_balance.csv", M.balance_csv(mid))
    b0 = counts(cfg, base)
    b1 = counts(cfg, M.serialize(mid))
    tw("s5_night_regex.txt", rf"\A(?:(?:OK entries={b0[0]} checkpoints={b0[1]}|OK entries={b1[0]} checkpoints={b1[1]}) head=[0-9a-f]{{64}}\n?)+\Z")
    # the day batch appended to base + night
    M.append(mid, text2, now2, REG_D, removed_pin=False)
    b2 = counts(cfg, M.serialize(mid))
    tw("s5_day_after_balance.csv", M.balance_csv(mid))
    tw("s5_day_regex.txt", rf"\A(?:(?:OK entries={b1[0]} checkpoints={b1[1]}|OK entries={b2[0]} checkpoints={b2[1]}) head=[0-9a-f]{{64}}\n?)+\Z")
    w(os.path.join(CI, "registers", "s5-base-night.cdl"), _after(cfg, base, text1, now1))
    print(f"  s5: base {b0}, +night {b1} ({len(text1.splitlines()) - 2} entries), +day {b2} ({len(text2.splitlines()) - 2} entries)")
    # opening batch into an empty register
    op = Sim(cfg, 10, liquids_from=D(2026, 4, 1))
    op.opening(D(2026, 6, 15))
    now3, bid3, text3, out3 = op.batches[0]
    w(os.path.join(CI, "batches", "s5-opening.csv"), text3)
    tw("s5_opening_now.txt", now3 + "\n")
    e3 = counts(cfg, reg_bytes(op))
    tw("s5_opening_regex.txt", rf"\A(?:(?:OK entries=0 checkpoints=0 head=0{{64}}|OK entries={e3[0]} checkpoints={e3[1]} head=[0-9a-f]{{64}})\n?)+\Z")
    tw("s5_opening_balance.csv", M.balance_csv(op.reg))
    # re-appending a batch already in the register
    last_now, last_bid, last_text, _ = s5.batches[n_before - 1]
    w(os.path.join(CI, "batches", "s5-again.csv"), last_text)
    tw("s5_again_out.txt", f"refused line=1 code=E_DUPBATCH\n")
    tw("s5_base_balance.csv", M.balance_csv(M.load(cfg, base)))


def _after(cfg, base, text, now):
    r = M.load(cfg, base)
    M.append(r, text, now, REG_D, removed_pin=False)
    return M.serialize(r)


def build_s6(tw):
    cfg = config(3)
    big = Sim(cfg, 11, liquids_from=D(2026, 4, 1), pin=True, corrections_from=D(2026, 5, 4), intensity=(2, 5))
    big.run(D(2026, 3, 2), 120)
    b = reg_bytes(big)
    gzw(os.path.join(CI, "big", "register-since-go-live.cdl.gz"), b)
    print(f"  s6: {len(big.reg.recs)} records, {len(b)} bytes raw")
    tw("s6_big_balance.csv", M.balance_csv(big.reg))
    tw("s6_big_verify_regex.txt", verify_regex(cfg, b))
    tw("s6_big_page_W06_MSC20.csv", M.page_csv(big.reg, "W06", "MSC20"))
    # the next batch (Ward 204, the night of 29 June), appended after a warm-up
    n0 = len(big.batches)
    big.ward_shift("W204", D(2026, 6, 29), "N")
    now, bid, text, out = big.batches[n0]
    w(os.path.join(CI, "big", "next-batch.csv"), text)
    tw("s6_next_now.txt", now + "\n")
    tw("s6_next_out.txt", out + "\n")
    tw("s6_after_next_balance.csv", M.balance_csv(big.reg))
    # a register replaced behind the product's back (insider: an ADMIN deleted, renumbered, re-chained, re-signed)
    base = open(os.path.join(CI, "registers", "s5-base.cdl"), "rb").read()
    ls = lines_of(base)
    i = find(ls, lambda f: f[2] == "ADMIN", len(ls) // 3)
    x = list(ls)
    del x[i]
    x = rechain(x, i, resign=True, renumber=True)
    edited = join_lines(x)
    assert M.verify(cfg, edited).startswith("OK")
    w(os.path.join(CI, "registers", "s5-base-edited.cdl"), edited)
    tw("s6_edited_balance.csv", M.balance_csv(M.load(cfg, edited)))


def build_s7(tw):
    cfg = config(3)
    s7 = Sim(cfg, 13, liquids_from=D(2026, 4, 1), pin=True, corrections_from=D(2026, 7, 27), corr_prob=0.8,
             intensity=(1, 2))
    s7.run(D(2026, 7, 27), 3)
    b = reg_bytes(s7)
    ls = lines_of(b)
    n = len(ls)
    kinds = [fld(x)[2] for x in ls]
    assert "CORRECT" in kinds and "DESTROY" in kinds and any(fld(x)[13] == "PIN" for x in ls), set(kinds)
    w(os.path.join(CI, "registers", "s7-audit.cdl"), b)
    chk_idx = [i for i, k in enumerate(kinds) if k == "CHECKPOINT"]
    last_chk = fld(ls[chk_idx[-1]])
    anchor = (int(last_chk[0]), last_chk[16])
    is_adm = lambda f: f[2] == "ADMIN" and f[13] not in ("", "PIN")  # noqa: E731
    i = find(ls, is_adm, n // 3)
    cases = []

    def add(name, x, anc=None):
        cases.append((name, x if isinstance(x, bytes) else join_lines(x), anc))

    def edit(idx, fn, mode):
        """mode: raw (no rehash) | line (rehash this line) | chain (rechain after, no key) | insider (rechain+resign)"""
        x = list(ls)
        f = fld(x[idx])
        fn(f)
        if mode == "raw":
            x[idx] = "|".join(f)
        else:
            x[idx] = "|".join(rehash(f))
            if mode == "chain":
                x = rechain(x, idx + 1)
            elif mode == "insider":
                x = rechain(x, idx + 1, resign=True)
        return x

    def setqty(f):
        num, unit = f[5].split(" ", 1)
        f[5] = ("2" if num == "1" else "1") + " " + unit

    add("01-intact", b)
    add("02-qty-edited", edit(i, setqty, "raw"))
    add("03-qty-edited-line-rehashed", edit(i, setqty, "line"))
    add("04-qty-edited-rechained", edit(i, setqty, "chain"))
    add("05-note-edited-rechained", edit(i, lambda f: f.__setitem__(11, "given as prescribed"), "chain"))
    add("06-patient-edited-rechained", edit(i, lambda f: f.__setitem__(9, "LG999001"), "chain"))
    # at backdated before the previous record
    j = find(ls, lambda f: f[2] == "ADMIN", n // 2)
    while fld(ls[j - 1])[1] == fld(ls[j])[1]:
        j += 1
    prev_at = fld(ls[j - 1])[1]
    back = M.utc_str(M.parse_utc(prev_at) - dt.timedelta(hours=3))
    x = list(ls)
    for k2 in range(j, len(x)):
        if fld(x[k2])[14] != fld(ls[j])[14]:
            break
        f = fld(x[k2]); f[1] = back; x[k2] = "|".join(f)
    add("07-batch-backdated-rechained", rechain(x, j, resign=True))
    # a whole batch's `at` moved 30 s later (still before the next batch), re-chained without the register key
    k = chk_idx[len(chk_idx) // 2]
    start = max(ix for ix in chk_idx if ix < k) + 1
    later = M.utc_str(M.parse_utc(fld(ls[k])[1]) + dt.timedelta(seconds=30))
    assert later < fld(ls[k + 1])[1]
    x = list(ls)
    for ix in range(start, k + 1):
        f = fld(x[ix]); f[1] = later; x[ix] = "|".join(f)
    add("08-batch-time-nudged-rechained", rechain(x, start))
    x = list(ls); del x[i]
    add("09-entry-deleted", x)
    x = list(ls); del x[i]
    add("10-entry-deleted-renumbered", rechain(x, i, renumber=True))
    # an opening receipt deleted by someone with the register key: stock goes negative later
    r0 = find(ls, lambda f: f[2] == "RECEIVE")
    x = list(ls); del x[r0]
    add("11-receipt-deleted-insider", rechain(x, r0, resign=True, renumber=True))
    last_corr = max(ix for ix, k3 in enumerate(kinds) if k3 == "CORRECT")
    di = find(ls, lambda f: f[2] == "ADMIN", last_corr + 1)
    x = list(ls); del x[di]
    ins = rechain(x, di, resign=True, renumber=True)
    nxt = fld(ls[next(ix for ix in chk_idx if ix > di)])
    add("12-admin-deleted-insider", ins)
    add("13-admin-deleted-insider-anchored", ins, (int(nxt[0]), nxt[16]))
    x = list(ls); x.insert(i + 1, x[i])
    add("14-entry-replayed", x)
    a2 = next(ix for ix in range(n // 4, n - 1) if kinds[ix] == "ADMIN" and kinds[ix + 1] != "CHECKPOINT")
    x = list(ls); x[a2], x[a2 + 1] = x[a2 + 1], x[a2]
    add("16-adjacent-swapped", x)
    # swap the last entry of one batch's run with the first entry of the next batch (different `at`)
    sw = None
    for idx in range(n // 4, n - 3):
        f1, f2 = fld(ls[idx]), fld(ls[idx + 2])
        if f1[2] != "CHECKPOINT" and fld(ls[idx + 1])[2] == "CHECKPOINT" and f2[2] != "CHECKPOINT" and f1[1] < f2[1]:
            sw = idx
            break
    x = list(ls); x[sw], x[sw + 2] = x[sw + 2], x[sw]
    add("17-swapped-across-batches-insider", rechain(x, sw, resign=True, renumber=True))
    add("18-recorder-signed-for-witness", edit(i, lambda f: f.__setitem__(13, f[12]), "chain"))
    other = [x["id"] for x in STAFF.rows if x["ward"] == fld(ls[i])[3] and x["role"] == "RN" and x["id"] not in (fld(ls[i])[7], fld(ls[i])[8])][0]
    add("19-witness-name-changed", edit(i, lambda f: f.__setitem__(8, other), "chain"))

    def flip(f):
        c = f[12][10]
        f[12] = f[12][:10] + ("A" if c != "A" else "B") + f[12][11:]
    add("20-signature-char-flipped", edit(i, flip, "raw"))
    add("21-signature-char-flipped-rechained", edit(i, flip, "chain"))
    add("22-pin-for-staff-nurse", edit(i, lambda f: f.__setitem__(13, "PIN"), "chain"))
    k = chk_idx[len(chk_idx) // 3]
    add("23-checkpoint-signature-zeroed", edit(k, lambda f: f.__setitem__(12, M.b64(bytes(64))), "chain"))
    add("24-checkpoint-by-a-person", edit(k, lambda f: f.__setitem__(7, sid("PHARM", "PHARM")), "chain"))

    def forged(by, wit=None, **chg):
        f = fld(ls[i])
        for kk, v in chg.items():
            f[M.REC_FIELDS.index(kk)] = M.esc(v)
        f[7] = by
        if wit is not None:
            f[8] = wit
        return f

    def insert_after(idx, f, sign_by=None, sign_wit=None):
        resign_entry(f, sign_by, sign_wit)
        x = list(ls)
        x.insert(idx + 1, "|".join(f))
        return rechain(x, idx + 1, resign=True, renumber=True)

    ward = fld(ls[i])[3]
    rnw = [x["id"] for x in STAFF.rows if x["ward"] == ward and x["role"] == "RN" and valid(x, D(2026, 7, 28))]
    add("25-inserted-by-leaver", insert_after(i, forged(STAFF.leaver["id"], rnw[1])))
    add("26-inserted-unknown-signer", insert_after(i, forged("S9999", rnw[1]), sign_by=rnw[2]))
    x = list(ls); cut = x[n // 2]; x[n // 2] = cut[: len(cut) // 2] + x[n // 2 + 1]; del x[n // 2 + 1]
    add("27-line-torn-and-joined", x)
    add("28-bar-in-note", edit(i, lambda f: f.__setitem__(11, f[11] + " a|b"), "line"))
    add("29-prev-uppercase", edit(n // 3, lambda f: f.__setitem__(15, f[15].upper()), "raw"))
    add("30-seq-not-a-number", edit(n // 5, lambda f: f.__setitem__(0, "1e2"), "raw"))
    add("31-at-with-a-space", edit(n // 6, lambda f: f.__setitem__(1, f[1].replace("T", " ")), "line"))
    add("32-unknown-kind", edit(i, lambda f: f.__setitem__(2, "ADJUST"), "line"))
    add("33-self-witnessed-insider", insert_after(i, forged(rnw[0], rnw[0])))
    capi = find(ls, lambda f: f[2] == "ADMIN" and cfg.products[f[4]]["unit"] in COUNTS, n // 3)
    f = fld(ls[capi]); f[5] = "2 mL"
    add("34-millilitres-of-capsules-insider", insert_after(capi, f))
    pidx = find(ls, lambda f: f[2] == "DESTROY")
    f = fld(ls[pidx]); f[8] = rnw[0]
    add("35-destruction-witnessed-by-a-nurse", insert_after(pidx, f))
    ci = find(ls, lambda f: f[2] == "CORRECT")
    f = fld(ls[ci]); f[10] = f"seq:{n + 40}"
    add("36-correction-of-a-later-entry", insert_after(ci, f))
    li = find(ls, lambda f: f[2] == "ADMIN" and f[4] == "MSC20")
    f = fld(ls[li]); f[5] = "2.5 mg"
    add("37-unmeasurable-dose-insider", insert_after(li, f))
    add("38-crlf", b.replace(b"\n", b"\r\n"))
    x = list(ls); x[n // 2] = x[n // 2] + " "
    add("39-trailing-space", x)
    bad = bytearray(join_lines(edit(i, lambda f: f.__setitem__(11, "dose given XYZ"), "line")))
    pos = bad.index(b"dose given XYZ") + 11
    bad[pos] = 0xE9
    # rehash over the raw bytes as an editor would not: leave the hash of the original text (SYNTAX comes first)
    add("40-latin1-byte-in-note", bytes(bad))
    add("41-intact-anchored", b, anchor)
    keep = chk_idx[-3]
    add("42-last-batches-cut-anchored", ls[: keep + 1], anchor)
    two = edit(i, lambda f: f.__setitem__(13, f[12]), "chain")
    later_i = find(two, lambda f: f[2] == "ADMIN", i + 20)
    f = fld(two[later_i]); setqty(f); two[later_i] = "|".join(f)
    add("43-two-faults", two)
    late = forged(rnw[0], rnw[1], when=(M.parse_utc(fld(ls[i])[1]) - dt.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M"))
    add("44-entry-dated-three-days-back", insert_after(i, late))
    fut = forged(rnw[0], rnw[1], when=(M.parse_utc(fld(ls[i])[1]) + dt.timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M"))
    add("45-entry-dated-after-it-was-recorded", insert_after(i, fut))
    corpus_write(os.path.join(CI, "tampered"), cases, cfg, "s7_tampered_codes.csv", tw)
    tw("s7_audit_verify_regex.txt", verify_regex(cfg, b))
    tw("s7_audit_sha256.txt", hashlib.sha256(b).hexdigest() + "\n")
    return s7


def build_s8(tw, s7):
    cfg = config(8)
    base = reg_bytes(s7)
    reg = M.load(cfg, base)
    day = D(2026, 9, 20)
    w6 = [x["id"] for x in STAFF.rows if x["ward"] == "W06" and x["role"] == "RN" and valid(x, day)]
    prod = next(p for p in ("DIA5", "MSI10", "OXI10") if reg.bal.get(("W06", p), 0) >= 2)
    agy_old, agy_new = STAFF.agency[0]["id"], STAFF.agency_keyed[0]["id"]
    pin = batch_text("W06-20260919-N", [E("ADMIN", "W06", prod, "1 amp", "2026-09-20T02:15", w6[0], agy_old,
                                          patient="LG702233", pin=True)])
    keyed = batch_text("W06-20260919-N2", [E("ADMIN", "W06", prod, "1 amp", "2026-09-20T03:40", w6[0], agy_new,
                                             patient="LG702233", note="agency nurse, temporary key")])
    tw("s8_codes.txt", try_bad(reg, os.path.join(CI, "bad", "s8"), [("01-pin.csv", pin), ("02-agency-key.csv", keyed)],
                               "2026-09-20T09:00:00Z", expect_ok=("02-agency-key.csv",)))
    tw("s8_after_balance.csv", M.balance_csv(reg))
    # a register where a PIN entry dated after the cut-off got in (written by an old build still running on a ward PC)
    old = M.load(cfg, base)
    M.append(old, pin, "2026-09-20T09:00:00Z", REG_D, removed_pin=False)
    data = M.serialize(old)
    w(os.path.join(CI, "registers", "s8-pin-after-cutoff.cdl"), data)
    v = M.verify(cfg, data)
    assert "reason=RULE" in v, v
    tw("s8_pin_after_verify.txt", v + "\n")


def build_s9(tw):
    cfg = config(8)
    sim = Sim(cfg, 15, liquids_from=D(2026, 4, 1), intensity=(2, 4))
    sim.run(D(2026, 10, 22), 2)
    base = reg_bytes(sim)
    w(os.path.join(CI, "registers", "s9-base.cdl"), base)
    n0 = len(sim.batches)
    for wd in WARDS:
        sim.ward_shift(wd, D(2026, 10, 23), "N")
    # Saturday: the on-call pharmacist tops up Ward 6 before the weekend nights
    oc = sid("PHARM", "PHARM", 1, D(2026, 10, 24))
    w6n = [x["id"] for x in STAFF.rows if x["ward"] == "W06" and x["role"] == "RN" and valid(x, D(2026, 10, 24))][3]
    topup = [E("ISSUE", "W06", p, f"{q} {cfg.products[p]['unit']}", f"2026-10-24T14:{10 + k:02d}", oc, w6n,
               ref="on-call top-up") for k, (p, q) in enumerate((("DIA5", 10), ("MSI10", 10), ("OXI10", 10), ("MSC20", 120)))]
    sim.add("2026-10-24T13:40:00Z", "PHARM-20261024-OC", topup)
    for wd in WARDS:
        sim.ward_shift(wd, D(2026, 10, 24), "D")
    # the change night
    t = lambda hm: f"2026-10-25T{hm}"  # noqa: E731
    t24 = lambda hm: f"2026-10-24T{hm}"  # noqa: E731
    day = D(2026, 10, 24)
    rn = lambda wd, i=0: [x["id"] for x in STAFF.rows if x["ward"] == wd and x["role"] == "RN" and valid(x, day)][i]  # noqa: E731
    msc = sim.reg.bal[("W06", "MSC20")]
    for key, need in ((("W06", "DIA5"), 3), (("W06", "MSI10"), 2), (("W06", "OXI10"), 1), (("W06", "MSC20"), 2)):
        assert sim.reg.bal.get(key, 0) >= need, (key, sim.reg.bal.get(key))
    pick = lambda wd, n: [p for p in sim.products(wd, day) if cfg.products[p]["unit"] in COUNTS and sim.reg.bal.get((wd, p), 0) >= 3][n]  # noqa: E731
    w06 = [
        E("ADMIN", "W06", "DIA5", "1 amp", t24("20:40"), rn("W06"), rn("W06", 1), patient="LG810101"),
        E("ADMIN", "W06", "MSC20", "5 mg", t24("23:15"), rn("W06"), rn("W06", 1), patient="LG810102"),
        E("ADMIN", "W06", "MSI10", "1 amp", t("00:30"), rn("W06"), rn("W06", 1), patient="LG810103"),
        E("ADMIN", "W06", "MSC20", "0.25 mL", t("01:20"), rn("W06"), rn("W06", 1), patient="LG810101"),
        E("WASTE", "W06", "MSC20", "0.05 mL", t("01:45"), rn("W06"), rn("W06", 1), note="drawn up, not given"),
        E("ADMIN", "W06", "DIA5", "1 amp", t("01:05"), rn("W06", 2), rn("W06", 1), patient="LG810104",
          note="second 01:05 of the night (clocks went back)"),
        E("ADMIN", "W06", "OXI10", "1 amp", t("01:35"), rn("W06", 2), rn("W06", 1), patient="LG810102"),
        E("CHECK", "W06", "MSC20", f"{M.fmt(msc - Fraction(5, 20) - Fraction(25, 100) - Fraction(5, 100))} mL", t("03:10"),
          rn("W06"), rn("W06", 2)),
        E("ADMIN", "W06", "MSC20", "10 mg", t("06:50"), rn("W06"), rn("W06", 2), patient="LG810103"),
    ]
    w204 = [
        E("ADMIN", "W204", pick("W204", 0), f"1 {cfg.products[pick('W204', 0)]['unit']}", t("01:50+01:00"), rn("W204"), rn("W204", 1), patient="LG820201"),
        E("ADMIN", "W204", pick("W204", 1), f"1 {cfg.products[pick('W204', 1)]['unit']}", t("01:10+00:00"), rn("W204"), rn("W204", 1), patient="LG820202"),
        E("ADMIN", "W204", pick("W204", 0), f"1 {cfg.products[pick('W204', 0)]['unit']}", t("01:40"), rn("W204"), rn("W204", 1), patient="LG820203"),
        E("ADMIN", "W204", pick("W204", 1), f"1 {cfg.products[pick('W204', 1)]['unit']}", t("05:00"), rn("W204"), rn("W204", 1), patient="LG820201"),
    ]
    cau = [
        E("ADMIN", "CAU", pick("CAU", 0), f"1 {cfg.products[pick('CAU', 0)]['unit']}", t("01:30"), rn("CAU"), rn("CAU", 1), patient="LG830301"),
        E("ADMIN", "CAU", pick("CAU", 1), f"1 {cfg.products[pick('CAU', 1)]['unit']}", t("02:30"), rn("CAU"), rn("CAU", 1), patient="LG830302"),
    ]
    sim.add("2026-10-25T08:15:21Z", "CAU-20261024-N", cau)
    sim.add("2026-10-25T08:17:03Z", "W06-20261024-N", w06)
    for wd in ("W103", "W118"):
        sim.ward_shift(wd, D(2026, 10, 24), "N")
    sim.add("2026-10-25T08:23:40Z", "W204-20261024-N", w204)
    late = [E("ADMIN", "W06", "MSI10", "1 amp", t("01:50"), rn("W06", 2), rn("W06", 1), patient="LG810104",
              note="entered late: night dose, tablet was offline"),
            E("ADMIN", "W06", "DIA5", "1 amp", t("09:30"), rn("W06"), rn("W06", 1), patient="LG810101")]
    sim.ward_shift("CAU", D(2026, 10, 25), "D")
    sim.add("2026-10-25T20:17:12Z", "W06-20261025-D", late)
    for wd in ("W103", "W118", "W204"):
        sim.ward_shift(wd, D(2026, 10, 25), "D")
    write_replay(os.path.join(CI, "replays", "s9-change"), sim.batches[n0:])
    reg = sim.reg
    tw("s9_balance.csv", M.balance_csv(reg))
    tw("s9_verify_regex.txt", verify_regex(cfg, reg_bytes(sim)))
    for loc, dd, sh in (("W06", D(2026, 10, 24), "night"), ("W204", D(2026, 10, 24), "night"),
                        ("CAU", D(2026, 10, 24), "night"), ("W06", D(2026, 10, 25), "day"),
                        ("W06", D(2026, 10, 23), "night"), ("W06", D(2026, 3, 28), "night")):
        c, line = M.shift_csv(reg, loc, dd, sh)
        tw(f"s9_shift_{loc}_{dd:%Y%m%d}_{sh}.csv", c)
        tw(f"s9_shift_{loc}_{dd:%Y%m%d}_{sh}.txt", line + "\n")
        print("  ", line)
    tw("s9_page_W06_DIA5.csv", M.page_csv(reg, "W06", "DIA5"))
    tw("s9_page_W06_MSC20.csv", M.page_csv(reg, "W06", "MSC20"))
    # clock refusals on an empty register
    ph, pt = sid("PHARM", "PHARM"), sid("PTECH", "PHARM")
    rec = lambda when, inv: E("RECEIVE", "PHARM", "MST10", "28 tab", when, ph, pt, ref=inv)  # noqa: E731
    items = [
        ("01-skipped-hour.csv", batch_text("CLK-01", [rec("2026-03-29T01:30", "INV-4700001")]), "2026-03-29T09:00:00Z"),
        ("02-yesterday-by-uk-date.csv", batch_text("CLK-02", [rec("2026-03-28T23:30", "INV-4700002")]), "2026-03-29T23:30:00Z"),
        ("03-same-uk-day.csv", batch_text("CLK-03", [rec("2026-03-29T23:10", "INV-4700003")]), "2026-03-29T23:30:00Z"),
        ("04-gmt-offset-in-summer.csv", batch_text("CLK-04", [rec("2026-07-01T10:00+00:00", "INV-4700004")]), "2026-07-01T12:00:00Z"),
        ("05-bst-in-the-repeated-hour.csv", batch_text("CLK-05", [rec("2026-10-25T01:30+01:00", "INV-4700005")]), "2026-10-25T09:00:00Z"),
        ("06-bst-offset-in-december.csv", batch_text("CLK-06", [rec("2026-12-01T10:00+01:00", "INV-4700006")]), "2026-12-01T12:00:00Z"),
    ]
    empty = M.Register(cfg)
    tw("s9_clock_codes.txt", try_bad(empty, os.path.join(CI, "bad", "s9"), items, None,
                                     expect_ok=("03-same-uk-day.csv", "05-bst-in-the-repeated-hour.csv")))


def build_s10(tw):
    cfg = config(10)
    wards = WARDS + ("IV-W1", "IV-W2")
    sim = Sim(cfg, 17, liquids_from=D(2026, 4, 1), wards=wards, intensity=(2, 4))
    sim.run(D(2026, 11, 2), 2)
    write_replay(os.path.join(CI, "replays", "s10-two-sites"), sim.batches)
    w(os.path.join(CI, "registers", "s10-two-sites.cdl"), reg_bytes(sim))
    reg = sim.reg
    tw("s10_balance.csv", M.balance_csv(reg))
    tw("s10_balance_IVB.csv", M.balance_csv(reg, "IVB"))
    tw("s10_totals_IVB.csv", M.totals_csv(reg, "IVB"))
    tw("s10_totals.csv", M.totals_csv(reg))
    day = D(2026, 11, 4)
    ph = sid("PHARM", "PHARM", 0, day)
    ivph = STAFF.iv[0]["id"]
    ivpt = STAFF.iv[1]["id"]
    iv1 = [x["id"] for x in STAFF.iv if x["ward"] == "IV-W1"]
    # a product Inverbrae's cupboard does not hold but Leithfield's does
    lacking = next(p for p in ("TAP50", "OXT10", "MST10") if reg.bal.get(("IV-PHARM", p), 0) == 0 and reg.bal.get(("PHARM", p), 0) >= 28)
    unit = cfg.products[lacking]["unit"]
    t = "2026-11-04T10:"
    items = [
        ("01-issue-from-the-wrong-site.csv", batch_text("IV-PHARM-20261104-I", [
            E("ISSUE", "IV-W1", lacking, f"28 {unit}", t + "05", ivph, iv1[0], ref="REQ-IV-W1-101")])),
        ("02-transfer-from-nowhere.csv", batch_text("TR-20261104-02", [
            E("TRANSFER", "IV-PHARM", lacking, f"28 {unit}", t + "10", ph, ivpt, ref="from:CAU")])),
        ("03-transfer-to-itself.csv", batch_text("TR-20261104-03", [
            E("TRANSFER", "PHARM", lacking, f"28 {unit}", t + "10", ph, ivpt, ref="from:PHARM")])),
        ("04-transfer-then-issue.csv", batch_text("TR-20261104-04", [
            E("TRANSFER", "IV-PHARM", lacking, f"28 {unit}", t + "15", ph, ivpt, ref="from:PHARM",
              note="Inverbrae short until Friday's delivery"),
            E("ISSUE", "IV-W1", lacking, f"28 {unit}", t + "40", ivph, iv1[0], ref="REQ-IV-W1-101")])),
    ]
    tw("s10_codes.txt", try_bad(reg, os.path.join(CI, "bad", "s10"), items, "2026-11-04T11:00:00Z",
                                expect_ok=("04-transfer-then-issue.csv",)))
    tw("s10_after_balance.csv", M.balance_csv(reg))
    tw("s10_after_balance_IVB.csv", M.balance_csv(reg, "IVB"))
    tw("s10_page_IV-PHARM.csv", M.page_csv(reg, "IV-PHARM", lacking))
    print("  s10 lacking product:", lacking)


if __name__ == "__main__":
    main()
