#!/usr/bin/env python3
"""Build every nettingrun fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:   python3 -I gen/build_all.py
Real input: ECB euro foreign exchange reference rates (gen/src/eurofxref-hist.zip, downloaded 2026-12-12 from
https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip, sha256 recorded in ASSETS.md; reuse permitted with the
source acknowledged). Everything else is generated: the group, its 25 (later 27) subsidiaries, banks (BICs starting
with X are made up), accounts (IBANs with valid check digits on made-up bank codes), invoices, statements.

Formats: camt.053.001.02 and camt.053.001.08 (ISO 20022 BankToCustomerStatement), MT940 (SWIFT customer statement,
one file per account per month, one statement per business day), BAI2 (one file per US account per day).
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, random, zipfile
from xml.sax.saxutils import escape as xe
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
D2 = Decimal("0.01")
TRUTH = {}

# --------------------------------------------------------------------------------------------- reference data
ENT = [  # code, country, currency, format, bank BIC
    ("NL01", "NL", "EUR", "camt", "XNHBNL2A"), ("NL02", "NL", "EUR", "camt", "XNHBNL2A"), ("NL03", "NL", "EUR", "camt", "XRVBNL2R"),
    ("DE01", "DE", "EUR", "camt", "XDWBDEFF"), ("DE02", "DE", "EUR", "camt", "XDWBDEFF"), ("DE03", "DE", "EUR", "camt", "XSKBDE6S"),
    ("DE04", "DE", "EUR", "mt940", "XGLBDEMM"), ("FR01", "FR", "EUR", "camt", "XCLYFRPP"), ("FR02", "FR", "EUR", "camt", "XCLYFRPP"),
    ("FR03", "FR", "EUR", "camt", "XBRTFRPP"), ("ES01", "ES", "EUR", "camt", "XIBEESMM"), ("ES02", "ES", "EUR", "camt", "XIBEESMM"),
    ("IT01", "IT", "EUR", "camt", "XTRNITMM"), ("IT02", "IT", "EUR", "camt", "XTRNITMM"), ("IT03", "IT", "EUR", "mt940", "XVNTITRR"),
    ("PL01", "PL", "PLN", "mt940", "XWSBPLPW"), ("PL02", "PL", "PLN", "mt940", "XWSBPLPW"), ("SE01", "SE", "SEK", "camt", "XNORSESS"),
    ("SE02", "SE", "SEK", "camt", "XNORSESS"), ("GB01", "GB", "GBP", "camt", "XTHMGB2L"), ("GB02", "GB", "GBP", "camt", "XTHMGB2L"),
    ("GB03", "GB", "GBP", "camt", "XPNNGB2L"), ("US01", "US", "USD", "bai2", "XHDSUS33"), ("US02", "US", "USD", "bai2", "XHDSUS33"),
    ("US03", "US", "USD", "bai2", "XLKSUS44"),
]
JP = ("JP01", "JP", "JPY", "mt940", "XSKRJPJT")          # joins the April cycle (s5)
CH = ("CH01", "CH", "CHF", "camt08", "XZRBCHZZ")        # joins the July cycle (s10)
NAMES = {"NL01": "Group Treasury BV (netting centre)", "NL02": "Pumps Nederland BV", "NL03": "Valve Systems Rotterdam BV",
         "DE01": "Pumpenwerk Süd GmbH", "DE02": "Armaturen Nord GmbH", "DE03": "Dichtungstechnik GmbH", "DE04": "Antriebe Bayern GmbH",
         "FR01": "Pompes Industrielles SAS", "FR02": "Robinetterie Lyon SAS", "FR03": "Services Hydrauliques SARL",
         "ES01": "Bombas Ibéricas SL", "ES02": "Válvulas del Norte SA", "IT01": "Pompe Torino Srl", "IT02": "Valvole Milano Srl",
         "IT03": "Fonderia Veneta Srl", "PL01": "Pompy Polska Sp. z o.o.", "PL02": "Zawory Śląsk Sp. z o.o.",
         "SE01": "Pumpar Norden AB", "SE02": "Ventil Göteborg AB", "GB01": "Pumps UK Ltd", "GB02": "Fluid Controls Ltd",
         "GB03": "Seals & Bearings Ltd", "US01": "Pumps America Inc", "US02": "Valve Services LLC", "US03": "Midwest Castings Inc",
         "JP01": "Pump Systems Japan KK", "CH01": "Ventiltechnik AG"}
HOL = {  # settlement-currency holidays (her bank calendars), weekends implicit
    "EUR": "2025-01-01 2025-04-18 2025-04-21 2025-05-01 2025-12-25 2025-12-26 2026-01-01",
    "GBP": "2025-01-01 2025-04-18 2025-04-21 2025-05-05 2025-05-26 2025-08-25 2025-12-25 2025-12-26 2026-01-01",
    "USD": "2025-01-01 2025-01-20 2025-02-17 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-10-13 2025-11-11 2025-11-27 2025-12-25 2026-01-01",
    "SEK": "2025-01-01 2025-01-06 2025-04-18 2025-04-21 2025-05-01 2025-05-29 2025-06-06 2025-06-20 2025-12-24 2025-12-25 2025-12-26 2025-12-31 2026-01-01 2026-01-06",
    "PLN": "2025-01-01 2025-01-06 2025-04-21 2025-05-01 2025-06-19 2025-08-15 2025-11-11 2025-12-24 2025-12-25 2025-12-26 2026-01-01 2026-01-06",
    "JPY": "2025-01-01 2025-01-02 2025-01-03 2025-01-13 2025-02-11 2025-02-24 2025-03-20 2025-04-29 2025-05-05 2025-05-06 2025-07-21 2025-08-11 2025-09-15 2025-09-23 2025-10-13 2025-11-03 2025-11-24 2025-12-31 2026-01-01 2026-01-02 2026-01-12",
    "CHF": "2025-01-01 2025-01-02 2025-04-18 2025-04-21 2025-05-29 2025-06-09 2025-08-01 2025-12-24 2025-12-25 2025-12-26 2025-12-31 2026-01-01 2026-01-02",
}
HOL = {k: {date.fromisoformat(x) for x in v.split()} for k, v in HOL.items()}
MINOR = {"EUR": 2, "GBP": 2, "USD": 2, "SEK": 2, "PLN": 2, "JPY": 0, "CHF": 2}


def w(rel, text, base=S, crlf=False, enc="utf-8"):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if crlf:
        text = text.replace("\n", "\r\n")
    p.write_bytes(text.encode(enc))


def q(x, places=2):
    return Decimal(x).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)


def iban(cc, bank, acct):
    bban = bank + acct
    num = "".join(str(int(ch, 36)) for ch in bban + cc + "00")
    return f"{cc}{98 - int(num) % 97:02d}{bban}"


RNG0 = random.Random(5301)
ACCT = {}
for code, cc, ccy, fmt, bic in ENT + [JP, CH]:
    if cc == "US":
        ACCT[code] = f"{RNG0.randrange(10**9, 10**10)}"
    elif cc == "JP":
        ACCT[code] = f"0{RNG0.randrange(10**6, 10**7)}"
    else:
        ln = {"NL": 10, "DE": 18, "FR": 23, "ES": 20, "IT": 23, "PL": 24, "SE": 20, "GB": 18, "CH": 17}[cc]
        bank = bic[:4]
        body = "".join(str(RNG0.randrange(10)) for _ in range(ln - (4 if cc in ("NL", "GB") else 0)))
        ACCT[code] = iban(cc, bank if cc in ("NL", "GB") else "", body) if cc in ("NL", "GB") else iban(cc, "", body)


def tbd(d):            # TARGET business day
    return d.weekday() < 5 and d not in HOL["EUR"]


def all_bd(d, ccys):
    return d.weekday() < 5 and all(d not in HOL[c] for c in ccys)


def add_bd(d, n, ok):
    while n:
        d += timedelta(days=1)
        if ok(d):
            n -= 1
    return d


def cycle_dates(year, month, ccys):
    cut = date(year, month, 25)
    while not tbd(cut):
        cut -= timedelta(days=1)
    fix = add_bd(cut, 2, tbd)
    sett = add_bd(fix, 2, lambda d: all_bd(d, ccys))
    return cut, fix, sett


# --------------------------------------------------------------------------------------------- ECB rates
CCYS_ECB = ["USD", "JPY", "CZK", "DKK", "GBP", "PLN", "SEK", "CHF", "NOK"]


def rates():
    z = zipfile.ZipFile(HERE / "src/eurofxref-hist.zip")
    lines = z.read("eurofxref-hist.csv").decode().splitlines()
    head = lines[0].split(",")
    idx = [head.index(c) for c in CCYS_ECB]
    out, table = ["Date," + ",".join(CCYS_ECB)], {}
    for l in lines[1:]:
        r = l.split(",")
        if not ("2025-01-01" <= r[0] <= "2026-01-31"):
            continue
        out.append(r[0] + "," + ",".join(r[i] for i in idx))
        table[r[0]] = {c: Decimal(r[i]) for c, i in zip(CCYS_ECB, idx)}
    w("rates/eurofxref-hist-2025.csv", "\n".join(out) + "\n")
    return table


# --------------------------------------------------------------------------------------------- statements
class Book:
    """Per-account running balance and per-day entries; renders camt/MT940/BAI2."""

    def __init__(self, ent, rng, opening):
        self.code, self.cc, self.ccy, self.fmt, self.bic = ent
        self.rng, self.bal, self.days = rng, opening, {}

    def add(self, d, amt, text, ref, kind="TRF", ustrd=True):
        self.days.setdefault(d, []).append({"amt": q(amt, MINOR[self.ccy]), "text": text, "ref": ref, "kind": kind, "ustrd": ustrd})

    def noise(self, d):
        r = self.rng
        for _ in range(r.choice([0, 1, 1, 2, 3])):
            if r.random() < 0.55:
                amt = q(r.uniform(800, 60000), MINOR[self.ccy])
                cust = {"NL": "KLANT", "DE": "KUNDE", "FR": "CLIENT", "PL": "KLIENT", "SE": "KUND", "IT": "CLIENTE",
                        "ES": "CLIENTE"}.get(self.cc, "CUSTOMER")
                self.add(d, amt, f"{cust} {r.randrange(10000, 99999)} PAYMENT INV {r.randrange(100000, 999999)}", f"NR{r.randrange(10**8):08d}")
            else:
                amt = -q(r.uniform(300, 40000), MINOR[self.ccy])
                self.add(d, amt, f"SUPPLIER {r.randrange(1000, 9999)} PO {r.randrange(10**6):06d}", f"NP{r.randrange(10**8):08d}")
        if d.day <= 3 and r.random() < 0.5:
            self.add(d, -q(r.uniform(5, 60), MINOR[self.ccy]), "ACCOUNT MAINTENANCE FEE", f"FE{r.randrange(10**6):06d}", kind="CHG")


def camt_doc(book, d, entries, opening, closing, seq, version="02", page=None):
    ns = f"urn:iso:std:iso:20022:tech:xsd:camt.053.001.{version}"
    mid = f"{book.bic[:4]}{d:%Y%m%d}{book.code}{seq:04d}"
    acct = ACCT[book.code]
    pg = f"""
      <MsgPgntn><PgNb>{page[0]}</PgNb><LastPgInd>{'true' if page[0] == page[1] else 'false'}</LastPgInd></MsgPgntn>""" if page else ""
    x = [f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="{ns}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <BkToCstmrStmt>
    <GrpHdr>
      <MsgId>{mid}</MsgId>
      <CreDtTm>{(d + timedelta(days=1)):%Y-%m-%d}T05:{seq % 60:02d}:00</CreDtTm>{pg}
    </GrpHdr>
    <Stmt>
      <Id>{mid}-1</Id>
      <ElctrncSeqNb>{seq}</ElctrncSeqNb>
      <CreDtTm>{(d + timedelta(days=1)):%Y-%m-%d}T05:{seq % 60:02d}:00</CreDtTm>
      <Acct>
        <Id>{f'<Othr><Id>{acct}</Id></Othr>' if book.cc == 'US' else f'<IBAN>{acct}</IBAN>'}</Id>
        <Ccy>{book.ccy}</Ccy>
        <Ownr><Nm>{xe(NAMES[book.code])}</Nm></Ownr>
        <Svcr><FinInstnId><{'BICFI' if version == '08' else 'BIC'}>{book.bic}XXX</{'BICFI' if version == '08' else 'BIC'}></FinInstnId></Svcr>
      </Acct>"""]
    for tp, amt in (("OPBD", opening), ("CLBD", closing)):
        if amt is None:
            continue
        x.append(f"""      <Bal>
        <Tp><CdOrPrtry><Cd>{tp}</Cd></CdOrPrtry></Tp>
        <Amt Ccy="{book.ccy}">{abs(amt):.{MINOR[book.ccy]}f}</Amt>
        <CdtDbtInd>{'CRDT' if amt >= 0 else 'DBIT'}</CdtDbtInd>
        <Dt><Dt>{d:%Y-%m-%d}</Dt></Dt>
      </Bal>""")
    for k, e in enumerate(entries):
        cd = "CRDT" if e["amt"] > 0 else "DBIT"
        if e.get("rvsl"):
            cd = "DBIT"
        dom, fam, sub = ("PMNT", "RCDT", "ESCT") if e["amt"] > 0 else ("PMNT", "ICDT", "ESCT")
        if e["kind"] == "CHG":
            dom, fam, sub = "ACMT", "MDOP", "CHRG"
        rmt = (f"<RmtInf><Ustrd>{xe(e['text'])}</Ustrd></RmtInf>" if e["ustrd"] else
               f"<RmtInf><Strd><CdtrRefInf><Tp><CdOrPrtry><Cd>SCOR</Cd></CdOrPrtry></Tp><Ref>{e['scor']}</Ref></CdtrRefInf>"
               f"<AddtlRmtInf>{xe(e['text'])}</AddtlRmtInf></Strd></RmtInf>")
        x.append(f"""      <Ntry>
        <NtryRef>{k + 1}</NtryRef>
        <Amt Ccy="{book.ccy}">{abs(e['amt']):.{MINOR[book.ccy]}f}</Amt>
        <CdtDbtInd>{cd}</CdtDbtInd>{'''
        <RvslInd>true</RvslInd>''' if e.get('rvsl') else ''}
        <Sts>{'<Cd>BOOK</Cd>' if version == '08' else 'BOOK'}</Sts>
        <BookgDt><Dt>{d:%Y-%m-%d}</Dt></BookgDt>
        <ValDt><Dt>{e.get('val', d):%Y-%m-%d}</Dt></ValDt>
        <AcctSvcrRef>{e['ref']}</AcctSvcrRef>
        <BkTxCd><Domn><Cd>{dom}</Cd><Fmly><Cd>{fam}</Cd><SubFmlyCd>{sub}</SubFmlyCd></Fmly></Domn></BkTxCd>
        <NtryDtls><TxDtls>
          <Refs><EndToEndId>{e.get('e2e', 'NOTPROVIDED')}</EndToEndId></Refs>
          {rmt}
        </TxDtls></NtryDtls>
      </Ntry>""")
    x.append("""    </Stmt>
  </BkToCstmrStmt>
</Document>
""")
    return "\n".join(x)


def mt940_amt(a, ccy):
    s = f"{abs(a):.{MINOR[ccy]}f}".replace(".", ",")
    return s if MINOR[ccy] else s + ","


def mt940_stmt(book, d, entries, opening, closing, seq):
    acct = ACCT[book.code]
    lines = [f":20:{book.code}{d:%y%m%d}", f":25:{acct}", f":28C:{seq:05d}/1",
             f":60F:{'C' if opening >= 0 else 'D'}{d:%y%m%d}{book.ccy}{mt940_amt(opening, book.ccy)}"]
    for e in entries:
        val = e.get("val", d)
        mark = ("RC" if e.get("rvsl") else "D") if e["amt"] < 0 or e.get("rvsl") else "C"
        code = "NCHG" if e["kind"] == "CHG" else "NTRF"
        lines.append(f":61:{val:%y%m%d}{d:%m%d}{mark}{mt940_amt(e['amt'], book.ccy)}{code}{e['ref'][:16]}//{e['ref']}")
        txt = e["text"]
        chunks = [txt[i:i + 65] for i in range(0, len(txt), 65)][:6]
        lines.append(":86:" + chunks[0])
        lines += chunks[1:]
    lines.append(f":62F:{'C' if closing >= 0 else 'D'}{d:%y%m%d}{book.ccy}{mt940_amt(closing, book.ccy)}")
    lines.append(f":64:{'C' if closing >= 0 else 'D'}{d:%y%m%d}{book.ccy}{mt940_amt(closing, book.ccy)}")
    return "\n".join(lines) + "\n-\n"


def bai2_file(book, d, entries, opening, closing, fid):
    cents = lambda a: str(int((abs(a) * 100).to_integral_value()))   # noqa: E731
    recs = [f"01,{book.bic[:8]},GRPTRSY,{d + timedelta(days=1):%y%m%d},0545,{fid},,,2/",
            f"02,GRPTRSY,{book.bic[:8]},1,{d:%y%m%d},2400,USD,2/"]
    body = [f"03,{ACCT[book.code]},USD,010,{'-' if opening < 0 else ''}{cents(opening)},,,015,{'-' if closing < 0 else ''}{cents(closing)},,,"
            f"400,{cents(sum((-e['amt'] for e in entries if e['amt'] < 0), Decimal(0)))},{sum(1 for e in entries if e['amt'] < 0)},,"
            f"100,{cents(sum((e['amt'] for e in entries if e['amt'] > 0), Decimal(0)))},{sum(1 for e in entries if e['amt'] > 0)},/"]
    for e in entries:
        tc = "698" if e["kind"] == "CHG" else ("195" if e["amt"] > 0 else "495")
        text = e["text"]
        body.append(f"16,{tc},{cents(e['amt'])},0,{e['ref']},,{text[:40]}/")
        if len(text) > 40:
            body.append(f"88,{text[40:]}/")
    ctl = (int(cents(opening)) * (-1 if opening < 0 else 1) + int(cents(closing)) * (-1 if closing < 0 else 1)
           + sum(int(cents(e["amt"])) for e in entries)
           + int(cents(sum((-e['amt'] for e in entries if e['amt'] < 0), Decimal(0))))
           + int(cents(sum((e['amt'] for e in entries if e['amt'] > 0), Decimal(0)))))
    body.append(f"49,{ctl},{len(body) + 1}/")
    recs += body
    gtl = ctl
    recs.append(f"98,{gtl},1,{len(body) + 2}/")
    recs.append(f"99,{gtl},1,{len(recs) + 1}/")
    return "\n".join(recs) + "\n"


def bdays(y, m):
    d = date(y, m, 1)
    while d.month == m:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


def write_month(books, y, m, folder, seqs, planted=None, camt_version=None):
    """Render one month of statements for every book. Returns per-account truth: lines, closing, files."""
    planted = planted or {}
    out = {}
    for code, b in books.items():
        lines, files = 0, []
        mt = []
        for d in bdays(y, m):
            if b.cc != "US" and d in HOL[b.ccy]:
                continue
            if b.cc == "US" and d in HOL["USD"]:
                continue
            b.noise(d)
            ents = b.days.get(d, [])
            opening = b.bal
            closing = opening + sum((e["amt"] for e in ents), Decimal(0))
            b.bal = closing
            seqs[code] = seqs.get(code, 0) + 1
            lines += len(ents)
            fmt = b.fmt if not camt_version or code not in camt_version else camt_version[code](d)
            if fmt in ("camt", "camt08"):
                ver = "08" if fmt == "camt08" else "02"
                name = f"{folder}/{code}_camt053_{d:%Y%m%d}.xml"
                pl = planted.get((code, d))
                if pl == "split":
                    half = len(ents) // 2
                    w(name.replace(".xml", "_p1.xml"), camt_doc(b, d, ents[:half], opening, None, seqs[code], ver, page=(1, 2)))
                    w(name.replace(".xml", "_p2.xml"), camt_doc(b, d, ents[half:], None, closing, seqs[code], ver, page=(2, 2)))
                    files += [name.replace(".xml", "_p1.xml"), name.replace(".xml", "_p2.xml")]
                    continue
                if pl == "missing_entry":
                    shown = ents[:-1]
                    w(name, camt_doc(b, d, shown, opening, closing, seqs[code], ver))
                    out.setdefault("_mismatch", []).append({"account": code, "date": d.isoformat(), "file": Path(name).name,
                                                            "missing": str(ents[-1]["amt"]),
                                                            "opening": str(opening), "closing": str(closing),
                                                            "entries_sum": str(sum((e["amt"] for e in shown), Decimal(0)))})
                    lines -= 1
                    files.append(name)
                    continue
                w(name, camt_doc(b, d, ents, opening, closing, seqs[code], ver))
                files.append(name)
            elif fmt == "mt940":
                mt.append(mt940_stmt(b, d, ents, opening, closing, seqs[code]))
            elif fmt == "bai2":
                name = f"{folder}/{code}_{d:%Y%m%d}.bai"
                w(name, bai2_file(b, d, ents, opening, closing, seqs[code]))
                files.append(name)
        if mt:
            name = f"{folder}/{code}_MT940_{y}{m:02d}.sta"
            w(name, "".join(mt), crlf=True)
            files.append(name)
        out[code] = {"lines": lines, "closing": str(b.bal), "files": len(files)}
    return out


# --------------------------------------------------------------------------------------------- invoices + netting
def make_invoices(rng, codes, ym, n, start_no):
    ccy = {e[0]: e[2] for e in ENT + [JP, CH]}
    out = []
    for k in range(n):
        cred, debt = rng.sample(codes, 2)
        if "NL01" in (cred, debt) and rng.random() < 0.7:
            cred, debt = rng.sample([c for c in codes if c != "NL01"], 2)
        inv_ccy = rng.choice([ccy[cred], ccy[cred], ccy[cred], "EUR", ccy[debt]])
        amt = q(rng.uniform(1500, 250000), MINOR[inv_ccy])
        y, m = ym
        issue = date(y, m, 1) + timedelta(days=rng.randrange(0, 24))
        out.append({"invoice": f"IC-{cred}-{y}{m:02d}-{start_no + k:05d}", "creditor": cred, "debtor": debt, "currency": inv_ccy,
                    "amount": amt, "issue": issue, "due": issue + timedelta(days=30), "status": "OPEN", "ap_amount": amt,
                    "reason": ""})
    return out


REG_HDR = ["InvoiceNo", "CreditorEntity", "DebtorEntity", "Currency", "AR_Amount", "AP_Amount", "IssueDate", "DueDate", "Status", "DisputeReason"]


def write_register(rel, invs):
    buf = io.StringIO()
    wr = csv.writer(buf, delimiter=";", lineterminator="\n")
    wr.writerow(REG_HDR)
    for i in invs:
        wr.writerow([i["invoice"], i["creditor"], i["debtor"], i["currency"], f"{i['amount']:.{MINOR[i['currency']]}f}",
                     "" if i["ap_amount"] is None else f"{i['ap_amount']:.{MINOR[i['currency']]}f}", i["issue"].isoformat(),
                     i["due"].isoformat(), i["status"], i["reason"]])
    w(rel, buf.getvalue(), crlf=True)


def net(invs, rate_row, func, include_disputed=True, policy=False):
    """EUR net per participant (+ receivable, - payable); settlement in functional currency. policy = the s5 agreement:
    positions rounded to cents half-up, residual to NL01; settlement amounts in minor units."""
    pos = {}
    for i in invs:
        if i["status"] == "DISPUTED" and not include_disputed:
            continue
        r = Decimal(1) if i["currency"] == "EUR" else rate_row[i["currency"]]
        eur = i["amount"] / r
        pos[i["creditor"]] = pos.get(i["creditor"], Decimal(0)) + eur
        pos[i["debtor"]] = pos.get(i["debtor"], Decimal(0)) - eur
    pos.setdefault("NL01", Decimal(0))
    if policy:
        rp = {k: q(v) for k, v in pos.items()}
        resid = -sum(rp.values(), Decimal(0))
        rp["NL01"] += resid
        sett = {k: q(v * (Decimal(1) if func[k] == "EUR" else rate_row[func[k]]), MINOR[func[k]]) for k, v in rp.items()}
        return rp, sett, resid
    sett = {k: v * (Decimal(1) if func[k] == "EUR" else rate_row[func[k]]) for k, v in pos.items()}
    return pos, sett, None


def fmt_pos(d, places=2):
    return {k: str(q(v, places)) for k, v in sorted(d.items())}


# --------------------------------------------------------------------------------------------- build
def main():
    R = rates()
    func = {e[0]: e[2] for e in ENT + [JP, CH]}
    rng = random.Random(53)
    codes = [e[0] for e in ENT]
    books = {e[0]: Book(e, random.Random(sum(map(ord, e[0]))), q(rng.uniform(150000, 2500000), MINOR[e[2]]))
             for e in ENT}
    seqs = {}

    # ---- February cycle settlement lands on 3 March? (cycle 2025-02: cut 25 Feb, fix 27 Feb, settle 3 Mar)
    feb = make_invoices(random.Random(202), codes, (2025, 2), 140, 1)
    ccys_base = sorted(set(func[c] for c in codes))
    cutF, fixF, setF = cycle_dates(2025, 2, ccys_base)
    posF, settF, _ = net(feb, R[fixF.isoformat()], func, policy=True)
    for c, a in settF.items():
        if a:
            books[c].add(setF, a, f"NETTING CYCLE 2025-02 SETTLEMENT {c}", f"NC2502{c}", kind="TRF")

    # ---- March invoices; 12 of them paid directly between the subsidiaries in March (visible in statements)
    mar = make_invoices(random.Random(203), codes, (2025, 3), 150, 1)
    r3 = random.Random(303)
    direct = r3.sample(mar, 12)
    for i in direct:
        d = i["issue"] + timedelta(days=r3.randrange(3, 12))
        while d.weekday() >= 5 or d in HOL["EUR"]:
            d += timedelta(days=1)
        d = min(d, date(2025, 3, 24))
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        # paid in the invoice currency; the debtor's bank converts if needed (bank rate, not ECB: amount on statement differs)
        ccy_d, ccy_c = func[i["debtor"]], func[i["creditor"]]
        rr = R[d.isoformat()]
        to_eur = Decimal(1) if i["currency"] == "EUR" else rr[i["currency"]]
        for who, sign, ccy in ((i["debtor"], -1, ccy_d), (i["creditor"], 1, ccy_c)):
            amt = i["amount"] if ccy == i["currency"] else (i["amount"] / to_eur) * (Decimal(1) if ccy == "EUR" else rr[ccy]) * Decimal("1.004" if sign < 0 else "0.996")
            books[who].add(d, sign * amt, f"IC INV {i['invoice']} {NAMES[i['debtor'] if sign > 0 else i['creditor']][:28]}",
                           f"IC{r3.randrange(10**8):08d}", ustrd=True)
    # disputed and unconfirmed
    rest = [i for i in mar if i not in direct]
    disputed = r3.sample(rest, 4)
    for i in disputed:
        i["status"] = "DISPUTED"
        i["reason"] = r3.choice(["price difference on PO", "goods returned, credit note pending", "duplicate of earlier invoice",
                                 "quantity short delivered"])
    unconf = r3.sample([i for i in rest if i not in disputed], 3)
    for i in unconf:
        i["ap_amount"] = q(i["amount"] * Decimal("0.9"), MINOR[i["currency"]]) if r3.random() < 0.5 else None
    write_register("register/IC_invoices_2025-03.csv", mar)
    cut3, fix3, set3 = cycle_dates(2025, 3, ccys_base)
    in_cycle = [i for i in mar if i not in direct]
    pos3, sett3, _ = net(in_cycle, R[fix3.isoformat()], func, include_disputed=True)
    pos3x, sett3x, _ = net(in_cycle, R[fix3.isoformat()], func, include_disputed=False)
    for c, a in sett3.items():
        a = q(a, MINOR[func[c]])
        if a:
            books[c].add(set3, a, f"NETTING CYCLE 2025-03 SETTLEMENT {c}", f"NC2503{c}", kind="TRF")
    # one reversal (credit reversed the next day) on ES01, one split camt, one statement with a missing entry
    books["ES01"].add(date(2025, 3, 11), Decimal("12450.00"), "CUSTOMER 40211 PAYMENT INV 771203", "NR40211771")
    books["ES01"].days.setdefault(date(2025, 3, 12), []).append({"amt": Decimal("-12450.00"), "text": "REVERSAL CUSTOMER 40211 PAYMENT INV 771203",
                                                                "ref": "NR40211771R", "kind": "TRF", "ustrd": True, "rvsl": True})
    planted = {("DE02", date(2025, 3, 20)): "split", ("FR02", date(2025, 3, 14)): "missing_entry"}
    books["DE02"].add(date(2025, 3, 20), Decimal("8810.40"), "CUSTOMER 51022 PAYMENT INV 600120", "NR51022600")
    books["DE02"].add(date(2025, 3, 20), Decimal("-2210.00"), "SUPPLIER 4410 PO 220301", "NP44102203")
    books["FR02"].add(date(2025, 3, 14), Decimal("-3125.70"), "SUPPLIER 7781 PO 310077", "NP77813100")
    # MT940: a value date differing from the booking date on PL01
    books["PL01"].days.setdefault(date(2025, 3, 7), []).append({"amt": Decimal("15200.00"), "text": "KLIENT 30411 ZAPLATA FV 2025/03/0144",
                                                               "ref": "PL0307VAL", "kind": "TRF", "ustrd": True, "val": date(2025, 3, 6)})
    # BAI2: a long remittance text that needs an 88 continuation on US02
    books["US02"].add(date(2025, 3, 18), Decimal("4400.00"), "CUSTOMER 88110 PAYMENT INV 515501 REMIT ADVICE SENT BY EMAIL TO AR DEPT",
                      "US0318CONT")
    month3 = write_month(books, 2025, 3, "statements/2025-03", seqs, planted)
    mism = month3.pop("_mismatch")
    fmt_of = {e[0]: e[3] for e in ENT}
    tr = {"accounts": month3, "balance_mismatch": mism,
          "camt_accounts": sorted(c for c in codes if fmt_of[c] == "camt"),
          "mt940_accounts": sorted(c for c in codes if fmt_of[c] == "mt940"),
          "bai2_accounts": sorted(c for c in codes if fmt_of[c] == "bai2"),
          "split_statement": {"account": "DE02", "date": "2025-03-20"}, "reversal": {"account": "ES01", "date": "2025-03-12", "amount": "-12450.00"},
          "value_date": {"account": "PL01", "booked": "2025-03-07", "value": "2025-03-06", "amount": "15200.00"},
          "bai2_continuation": {"account": "US02", "date": "2025-03-18", "ref": "US0318CONT"}}
    tr["camt_total_lines"] = sum(month3[c]["lines"] for c in tr["camt_accounts"])
    tr["mt940_total_lines"] = sum(month3[c]["lines"] for c in tr["mt940_accounts"])
    tr["bai2_total_lines"] = sum(month3[c]["lines"] for c in tr["bai2_accounts"])
    TRUTH["s1_s2"] = tr

    # ---- s3: register matrix (March cycle, before the netting)
    matrix = {}
    for i in in_cycle:
        k = f"{i['debtor']}>{i['creditor']}>{i['currency']}"
        matrix[k] = str(q(Decimal(matrix.get(k, "0")) + i["amount"], MINOR[i["currency"]]))
    big = sorted(matrix.items(), key=lambda kv: -Decimal(kv[1]))[:5]
    TRUTH["s3"] = {"direct_paid": sorted(i["invoice"] for i in direct), "in_cycle": len(in_cycle), "matrix_top5": big,
                   "matrix_cells": len(matrix), "disputed": sorted(i["invoice"] for i in disputed),
                   "unconfirmed": sorted(i["invoice"] for i in unconf),
                   "totals_by_currency": {c: str(q(sum((i["amount"] for i in in_cycle if i["currency"] == c), Decimal(0)), MINOR[c]))
                                          for c in sorted({i["currency"] for i in in_cycle})}}
    # ---- s4: March netting
    TRUTH["s4"] = {"cutoff": cut3.isoformat(), "fixing": fix3.isoformat(), "settlement": set3.isoformat(),
                   "rates": {k: str(v) for k, v in R[fix3.isoformat()].items() if k in ccys_base},
                   "net_eur": fmt_pos(pos3), "net_eur_excl_disputed": fmt_pos(pos3x),
                   "settle_local": {k: str(q(v, MINOR[func[k]])) for k, v in sorted(sett3.items())},
                   "largest_payer": min(pos3, key=lambda k: pos3[k]), "largest_receiver": max(pos3, key=lambda k: pos3[k]),
                   "gross_eur": str(q(sum((i["amount"] / (Decimal(1) if i["currency"] == "EUR" else R[fix3.isoformat()][i["currency"]]) for i in in_cycle), Decimal(0)))),
                   "netted_eur": str(q(sum((v for v in pos3.values() if v > 0), Decimal(0))))}

    # ---- April (s5): JP01 joins, policy rounding
    codes4 = codes + ["JP01"]
    func4 = dict(func)
    ccys4 = sorted(set(func4[c] for c in codes4))
    cut4, fix4, set4 = cycle_dates(2025, 4, ccys4)

    def april(seed):
        apr = make_invoices(random.Random(seed), codes4, (2025, 4), 150, 1)
        for i in random.Random(seed + 200).sample([x for x in apr if "JP01" not in (x["creditor"], x["debtor"])], 6):
            i["creditor"] = "JP01"
            i["invoice"] = i["invoice"].replace(i["invoice"].split("-")[1], "JP01")
            i["currency"] = "JPY"
            i["amount"] = q(i["amount"] * Decimal(160), 0)
        return apr

    seed4 = 204      # first seed whose rounded positions leave a residual (the agreement's clause 6.2 must matter)
    while True:
        apr = april(seed4)
        _, _, r_ = net(apr, R[fix4.isoformat()], func4, include_disputed=True, policy=True)
        if r_ != 0:
            break
        seed4 += 1
    write_register("register/IC_invoices_2025-04.csv", apr)
    pos4, sett4, resid4 = net(apr, R[fix4.isoformat()], func4, include_disputed=True, policy=True)
    raw4, _, _ = net(apr, R[fix4.isoformat()], func4, include_disputed=True, policy=False)
    TRUTH["s5"] = {"cutoff": cut4.isoformat(), "fixing": fix4.isoformat(), "settlement": set4.isoformat(),
                   "net_eur": fmt_pos(pos4), "residual_to_NL01": str(resid4), "sum_after": str(sum(pos4.values(), Decimal(0))),
                   "settle_local": {k: str(v) for k, v in sorted(sett4.items())}, "jp01_settle_jpy": str(sett4["JP01"]),
                   "raw_sum_of_rounded": str(sum((q(v) for v in raw4.values()), Decimal(0))), "seed": seed4}
    books["JP01"] = Book(JP, random.Random(sum(map(ord, "JP01"))), Decimal(48000000))

    # April + May statements: April cycle settles 2 May; settlement check in May (s6) with one short and one late
    w_apr = write_month(books, 2025, 4, "statements/2025-04", seqs)
    late, short = "PL02", "GB03"
    for c, a in sett4.items():
        if not a:
            continue
        d = set4
        amt = a
        if c == late:
            d = add_bd(set4, 1, lambda x: all_bd(x, ["PLN", "EUR"]))
        if c == short and a < 0:
            amt = a + Decimal("25.00")
        elif c == short:
            amt = a - Decimal("25.00")
        books[c].add(d, amt, f"NETTING CYCLE 2025-04 SETTLEMENT {c}", f"NC2504{c}")
    may = make_invoices(random.Random(205), codes4, (2025, 5), 150, 1)
    may_disp = random.Random(505).sample(may, 3)
    for i in may_disp:
        i["status"], i["reason"] = "DISPUTED", "goods returned, credit note pending"
    write_register("register/IC_invoices_2025-05.csv", may)
    cut5, fix5, set5 = cycle_dates(2025, 5, ccys4)
    pos5, sett5, resid5 = net(may, R[fix5.isoformat()], func4, include_disputed=True, policy=True)
    for c, a in sett5.items():
        if a:
            books[c].add(set5, a, f"NETTING CYCLE 2025-05 SETTLEMENT {c}", f"NC2505{c}")
    w_may = write_month(books, 2025, 5, "statements/2025-05", seqs)
    cal = {}
    for m in range(3, 13):
        cu, fx, st = cycle_dates(2025, m, ccys4)
        cal[f"2025-{m:02d}"] = {"cutoff": cu.isoformat(), "fixing": fx.isoformat(), "settlement": st.isoformat()}
    TRUTH["s6"] = {"calendar": cal, "april_settlement_check": {"late": late, "late_date": add_bd(set4, 1, lambda x: all_bd(x, ["PLN", "EUR"])).isoformat(),
                                                             "short": short, "short_by": "25.00", "short_ccy": func4[short],
                                                             "expected_" + short: str(sett4[short])},
                   "may_cycle": {"net_eur": fmt_pos(pos5), "settle_local": {k: str(v) for k, v in sorted(sett5.items())}},
                   "may_disputed_auto_settled": sorted(i["invoice"] for i in may_disp)}

    # ---- June (s8): one May disputed invoice auto-settled, now a credit note reverses it; disputed carried forward
    jun = make_invoices(random.Random(206), codes4, (2025, 6), 140, 1)
    bad = may_disp[0]
    cn = dict(bad, invoice=bad["invoice"].replace("202505", "202506").rsplit("-", 1)[0] + "-CN001", amount=-bad["amount"],
              ap_amount=-bad["amount"], status="OPEN", reason=f"credit note for {bad['invoice']}", issue=date(2025, 6, 4),
              due=date(2025, 7, 4))
    jun.append(cn)
    carried = [dict(i) for i in may_disp[1:]]          # still disputed in June's register (ERP keeps them)
    for i in carried:
        i["reason"] = i["reason"] + " (still open)"
    jun += carried
    jun_disp = random.Random(606).sample(jun[:140], 2)
    for i in jun_disp:
        i["status"], i["reason"] = "DISPUTED", "quantity short delivered"
    write_register("register/IC_invoices_2025-06.csv", jun)
    cut6, fix6, set6 = cycle_dates(2025, 6, ccys4)
    pos6, sett6, resid6 = net(jun, R[fix6.isoformat()], func4, include_disputed=False, policy=True)
    w("cycles/2025-05/treasury_decision_2025-06-05.txt", f"""From the head of group treasury, 5 June 2025

From the June cycle, intercompany disputes are handled in the ERP: the group rolled out the intercompany
dispute workflow in the finance module on 2 June. An entity that disputes an invoice blocks it there, the two
controllers settle it in the ERP, and the outcome comes back to us as a release or a credit note. The netting
run no longer decides anything about a disputed invoice.

So the auto-settle option goes, completely; nobody should be able to switch it back on. Disputed invoices stay
out of the cycle and are carried forward, listed with their age, until the ERP releases them. Cycles already
locked stay as they were.

The first case through the workflow is {bad['invoice']} ({bad['debtor']} owes {bad['creditor']},
{bad['currency']} {bad['amount']:,.2f}), which the May cycle settled under the old default; the controllers
agreed it in the ERP and {bad['creditor']} has issued the credit note in the June register.
""")
    for c, a in sett6.items():
        if a:
            books[c].add(set6, a, f"NETTING CYCLE 2025-06 SETTLEMENT {c}", f"NC2506{c}")
    TRUTH["s8"] = {"cutoff": cut6.isoformat(), "fixing": fix6.isoformat(), "settlement": set6.isoformat(),
                   "net_eur": fmt_pos(pos6), "carried_forward": sorted(i["invoice"] for i in carried + jun_disp),
                   "credit_note": cn["invoice"], "credit_note_amount": str(cn["amount"]), "bad_invoice": bad["invoice"],
                   "settle_local": {k: str(v) for k, v in sorted(sett6.items())}}
    # ---- s9: archived BAI2 for the US accounts Jan-Feb (and the March files already in statements/2025-03)
    arch_books = {c: Book(next(e for e in ENT if e[0] == c), random.Random(900 + k), q(Decimal(900000 + 100000 * k)))
                  for k, c in enumerate(["US01", "US02", "US03"])}
    a1 = write_month(arch_books, 2025, 1, "statements/archive/bai2/2025-01", {})
    a2 = write_month(arch_books, 2025, 2, "statements/archive/bai2/2025-02", {})
    TRUTH["s9"] = {"archive": {c: {"lines_jan": a1[c]["lines"], "lines_feb": a2[c]["lines"], "files": a1[c]["files"] + a2[c]["files"],
                                   "closing_feb": a2[c]["closing"]} for c in arch_books},
                   "archive_total_lines": sum(a1[c]["lines"] + a2[c]["lines"] for c in arch_books),
                   "march_bai2_lines": tr["bai2_total_lines"]}

    # ---- s10: July: CH01 joins (camt.053.001.08, structured creditor reference); NL01's bank moves to .08 on 15 July
    codes7 = codes4 + ["CH01"]
    func7 = dict(func4)
    books["CH01"] = Book(CH, random.Random(sum(map(ord, "CH01"))), Decimal("750000.00"))
    for c in ("US01", "US02", "US03"):
        books[c].fmt = "camt"
    jul = make_invoices(random.Random(207), codes7, (2025, 7), 150, 1)
    r7 = random.Random(707)
    for i in r7.sample([x for x in jul if "CH01" not in (x["creditor"], x["debtor"])], 5):
        i["creditor"] = "CH01"
        i["invoice"] = i["invoice"].replace(i["invoice"].split("-")[1], "CH01")
        i["currency"] = "CHF"
    # CH01 pays two invoices directly in July with a structured creditor reference (SCOR = invoice number)
    direct7 = r7.sample([x for x in jul if x["debtor"] == "CH01" or x["creditor"] == "CH01"], 2)
    for i in direct7:
        d = date(2025, 7, 9)
        for who, sign in ((i["debtor"], -1), (i["creditor"], 1)):
            ccy = func7[who]
            rr = R[d.isoformat()]
            to_eur = Decimal(1) if i["currency"] == "EUR" else rr[i["currency"]]
            amt = i["amount"] if ccy == i["currency"] else (i["amount"] / to_eur) * (Decimal(1) if ccy == "EUR" else rr[ccy])
            e = {"amt": q(sign * amt, MINOR[ccy]), "text": f"Intercompany settlement", "ref": f"CH{r7.randrange(10**8):08d}",
                 "kind": "TRF", "ustrd": who not in ("CH01", "NL01"), "scor": i["invoice"]}
            if e["ustrd"]:
                e["text"] = f"IC INV {i['invoice']}"
            books[who].days.setdefault(d, []).append(e)
    write_register("register/IC_invoices_2025-07.csv", jul)
    ccys7 = sorted(set(func7[c] for c in codes7))
    cut7, fix7, set7 = cycle_dates(2025, 7, ccys7)
    in7 = [i for i in jul if i not in direct7]
    pos7, sett7, resid7 = net(in7, R[fix7.isoformat()], func7, include_disputed=False, policy=True)
    w_jul = write_month(books, 2025, 7, "statements/2025-07", seqs,
                        camt_version={"NL01": lambda d: "camt08" if d >= date(2025, 7, 15) else "camt",
                                      "CH01": lambda d: "camt08"})
    TRUTH["s10"] = {"cutoff": cut7.isoformat(), "fixing": fix7.isoformat(), "settlement": set7.isoformat(),
                    "direct_paid": sorted(i["invoice"] for i in direct7), "net_eur": fmt_pos(pos7),
                    "settle_local": {k: str(v) for k, v in sorted(sett7.items())}, "ch01_lines": w_jul["CH01"]["lines"],
                    "ch01_closing": w_jul["CH01"]["closing"], "nl01_lines": w_jul["NL01"]["lines"], "nl01_closing": w_jul["NL01"]["closing"],
                    "calendar_dec": dict(zip(("cutoff", "fixing", "settlement"), (x.isoformat() for x in cycle_dates(2025, 12, ccys7))))}
    TRUTH["s6"]["calendar_dec_with_chf"] = TRUTH["s10"]["calendar_dec"]

    # ---- notes and policy files
    w("notes/entities.csv", "Entity;Name;Country;FunctionalCurrency;StatementFormat;BIC;Account\n" +
      "".join(f"{e[0]};{NAMES[e[0]]};{e[1]};{e[2]};{ {'camt': 'camt.053', 'mt940': 'MT940', 'bai2': 'BAI2'}[e[3]] };{e[4]}XXX;{ACCT[e[0]]}\n"
              for e in ENT), crlf=True)
    w("notes/new_entities_2025.csv", "Entity;Name;Country;FunctionalCurrency;StatementFormat;BIC;Account;JoinsCycle\n"
      f"JP01;{NAMES['JP01']};JP;JPY;MT940;{JP[4]}XXX;{ACCT['JP01']};2025-04\n"
      f"CH01;{NAMES['CH01']};CH;CHF;camt.053.001.08;{CH[4]}XXX;{ACCT['CH01']};2025-07\n", crlf=True)
    w("policy/netting_agreement_2025_extract.txt", """Group netting agreement 2025 (extract, clauses 6-8)

6.1 Net positions are computed in the base currency EUR at the ECB euro reference rate published on the rate-fixing
    date. Each participant's net position is rounded to the cent, half away from zero.
6.2 The netting centre (NL01) takes any difference that rounding leaves, so that all positions sum to exactly zero.
    The difference is shown as its own line in the cycle report.
7.1 Each participant settles its net position in its functional currency. The settlement amount is the rounded EUR
    position multiplied by the reference rate, rounded to the currency's minor unit (ISO 4217: JPY 0 decimals,
    all other participating currencies 2), half away from zero.
8.1 The netting centre's bank rejects settlement instructions with more decimals than the currency allows.
""")
    w("policy/calendar_rules.txt", """Cycle calendar (agreed with the controllers, May 2025)

cut-off      the 25th of the month; if that is not a TARGET business day, the TARGET business day before it
rate fixing  the second TARGET business day after the cut-off (ECB reference rates of that day)
settlement   the second business day after rate fixing that is a business day for EVERY settlement currency in the
             cycle (bank holiday lists in calendar/)
A cycle is locked after the settlement report is sent: its inputs and outputs may not change afterwards.
""")
    hl = ["Currency,Date"]
    for c in sorted(HOL):
        hl += [f"{c},{d.isoformat()}" for d in sorted(HOL[c])]
    w("calendar/bank_holidays_2025.csv", "\n".join(hl) + "\n")
    w("notes/bai2_retirement.txt", """US banking change, July 2025

The last US bank switched our three US accounts to camt.053 from 1 July. The BAI2 files from January to June are
in statements/archive/bai2/ (and March in statements/2025-03/). Convert them once into our canonical statement
lines (write them to archive/bai2_canonical_lines.csv), keep that file, and then the BAI2 reader can go.
""")
    # check-only: a camt with a broken closing tag and a BAI2 with a wrong control total
    w("broken_camt.xml", (S / "statements/2025-03/NL02_camt053_20250303.xml").read_text()[:-40], base=C)
    bai = (S / "statements/2025-03" / sorted(p.name for p in (S / "statements/2025-03").glob("US01_*.bai"))[0]).read_text()
    lines = bai.splitlines()
    lines = [("49,1,9/" if l.startswith("49,") else l) for l in lines]
    w("bad_control_total.bai", "\n".join(lines) + "\n", base=C)
    a4 = (S / "register/IC_invoices_2025-04.csv").read_bytes().decode()
    rows = a4.split("\r\n")
    f = rows[5].split(";")
    f[4] = f"{Decimal(f[4]) + Decimal('1000.00'):.{MINOR[f[3]]}f}"
    rows[5] = ";".join(f)
    w("IC_invoices_2025-04_changed.csv", "\r\n".join(rows), base=C)
    src = S / "statements/2025-03/FR01_camt053_20250305.xml"
    w("FR01_camt053_20250305_resent.xml", src.read_text(), base=C)
    T.mkdir(parents=True, exist_ok=True)
    (T / "nettingrun.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n")


if __name__ == "__main__":
    main()
