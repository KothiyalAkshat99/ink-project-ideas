"""Writers for the bank and ERP files settletrace reads (stdlib only).

Formats: Dynamics 365 Finance vendor-payment export (CSV, London local time without offset, dd/mm/yyyy HH:MM:SS);
ISO 20022 pain.001.001.09, pain.002.001.10, camt.054.001.08, camt.053.001.08 (bank local time with offset); a SWIFT
gpi tracker export (CSV, UTC with Z). All banks, BICs, IBANs, companies and people are fictional; IBAN check digits
are valid (ISO 13616 mod 97); BICs use the fictional bank codes XINS (the insurer's bank) and others listed below.
"""
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

UTC = timezone.utc


def london_offset(dt_utc):
    """UK civil time: BST (+1) from 01:00 UTC on the last Sunday of March to 01:00 UTC on the last Sunday of October."""
    y = dt_utc.year
    def last_sunday(m):
        d = datetime(y, m, 31 if m in (3, 10) else 30, tzinfo=UTC)
        while d.weekday() != 6:
            d -= timedelta(days=1)
        return d.replace(hour=1)
    return 1 if last_sunday(3) <= dt_utc < last_sunday(10) else 0


def dublin_offset(dt_utc):
    return london_offset(dt_utc)


def local_iso(dt_utc, off_fn=london_offset, ms=False):
    h = off_fn(dt_utc)
    loc = dt_utc + timedelta(hours=h)
    s = loc.strftime("%Y-%m-%dT%H:%M:%S") + ("." + "%03d" % (loc.microsecond // 1000) if ms else "")
    return s + ("+01:00" if h else "+00:00")


def erp_time(dt_utc):
    loc = dt_utc + timedelta(hours=london_offset(dt_utc))
    return loc.strftime("%d/%m/%Y %H:%M:%S")


def utc_z(dt_utc):
    return dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")


def iban(country, bank, sort, acct):
    bban = bank + sort + acct
    num = "".join(str(int(c, 36)) for c in (bban + country + "00"))
    chk = 98 - int(num) % 97
    return "%s%02d%s" % (country, chk, bban)


def amt(v):
    return "%.2f" % v


NS = {"pain.001": "urn:iso:std:iso:20022:tech:xsd:pain.001.001.09",
      "pain.002": "urn:iso:std:iso:20022:tech:xsd:pain.002.001.10",
      "camt.054": "urn:iso:std:iso:20022:tech:xsd:camt.054.001.08",
      "camt.053": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"}


def pain001(msg_id, created_utc, debtor, pays, off_fn=london_offset):
    ctrl = sum(p["amount"] for p in pays)
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<Document xmlns="%s">' % NS["pain.001"], "  <CstmrCdtTrfInitn>",
         "    <GrpHdr>", "      <MsgId>%s</MsgId>" % msg_id, "      <CreDtTm>%s</CreDtTm>" % local_iso(created_utc, off_fn),
         "      <NbOfTxs>%d</NbOfTxs>" % len(pays), "      <CtrlSum>%s</CtrlSum>" % amt(ctrl),
         "      <InitgPty><Nm>%s</Nm></InitgPty>" % escape(debtor["name"]), "    </GrpHdr>"]
    groups = {}
    for p in pays:
        groups.setdefault((p["route"], p["currency"], p["exec_date"]), []).append(p)
    for k, ((route, ccy, d), ps) in enumerate(sorted(groups.items())):
        svc = {"FPS": ("", "GBP"), "SCT": ("SEPA", ""), "INST": ("SEPA", "INST"), "GPI": ("", "")}[route]
        x += ["    <PmtInf>", "      <PmtInfId>%s-%d</PmtInfId>" % (msg_id, k + 1), "      <PmtMtd>TRF</PmtMtd>",
              "      <NbOfTxs>%d</NbOfTxs>" % len(ps), "      <PmtTpInf>"]
        if svc[0]:
            x.append("        <SvcLvl><Cd>%s</Cd></SvcLvl>" % svc[0])
        if route == "FPS":
            x.append("        <LclInstrm><Prtry>FPS</Prtry></LclInstrm>")
        if route == "INST":
            x.append("        <LclInstrm><Cd>INST</Cd></LclInstrm>")
        if route == "GPI":
            x.append("        <SvcLvl><Cd>G001</Cd></SvcLvl>")
        x += ["      </PmtTpInf>", "      <ReqdExctnDt><Dt>%s</Dt></ReqdExctnDt>" % d,
              "      <Dbtr><Nm>%s</Nm></Dbtr>" % escape(debtor["name"]),
              "      <DbtrAcct><Id><IBAN>%s</IBAN></Id><Ccy>%s</Ccy></DbtrAcct>" % (debtor["iban"][ccy], ccy),
              "      <DbtrAgt><FinInstnId><BICFI>%s</BICFI></FinInstnId></DbtrAgt>" % debtor["bic"][ccy]]
        for p in ps:
            x += ["      <CdtTrfTxInf>", "        <PmtId>", "          <InstrId>%s</InstrId>" % p["instr_id"],
                  "          <EndToEndId>%s</EndToEndId>" % p["e2e"], "          <UETR>%s</UETR>" % p["uetr"],
                  "        </PmtId>", '        <Amt><InstdAmt Ccy="%s">%s</InstdAmt></Amt>' % (ccy, amt(p["amount"]))]
            if route == "GPI":
                x.append("        <ChrgBr>%s</ChrgBr>" % p["charge_bearer"])
            x += ["        <CdtrAgt><FinInstnId><BICFI>%s</BICFI></FinInstnId></CdtrAgt>" % p["creditor_bic"],
                  "        <Cdtr><Nm>%s</Nm></Cdtr>" % escape(p["vendor_name"]),
                  "        <CdtrAcct><Id>%s</Id></CdtrAcct>" % (("<IBAN>%s</IBAN>" % p["creditor_acct"]) if p["creditor_acct"][:2].isalpha() and p["creditor_acct"][2:4].isdigit() else "<Othr><Id>%s</Id></Othr>" % p["creditor_acct"]),
                  "        <RmtInf><Ustrd>%s</Ustrd></RmtInf>" % escape(p["invoice"] + " " + p["vendor_ref"]),
                  "      </CdtTrfTxInf>"]
        x.append("    </PmtInf>")
    x += ["  </CstmrCdtTrfInitn>", "</Document>"]
    return "\n".join(x) + "\n"


def pain002(msg_id, created_utc, orgnl_msg, items, off_fn=london_offset):
    """items: list of (p, status, time_utc, reason) -- status ACCP/ACSP/ACSC/PDNG/RJCT."""
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<Document xmlns="%s">' % NS["pain.002"], "  <CstmrPmtStsRpt>",
         "    <GrpHdr>", "      <MsgId>%s</MsgId>" % msg_id, "      <CreDtTm>%s</CreDtTm>" % local_iso(created_utc, off_fn),
         "    </GrpHdr>", "    <OrgnlGrpInfAndSts>", "      <OrgnlMsgId>%s</OrgnlMsgId>" % orgnl_msg,
         "      <OrgnlMsgNmId>pain.001.001.09</OrgnlMsgNmId>", "    </OrgnlGrpInfAndSts>", "    <OrgnlPmtInfAndSts>",
         "      <OrgnlPmtInfId>%s-1</OrgnlPmtInfId>" % orgnl_msg]
    for p, st, t, rsn in items:
        x += ["      <TxInfAndSts>", "        <OrgnlInstrId>%s</OrgnlInstrId>" % p["instr_id"],
              "        <OrgnlEndToEndId>%s</OrgnlEndToEndId>" % p["e2e"], "        <OrgnlUETR>%s</OrgnlUETR>" % p["uetr"],
              "        <TxSts>%s</TxSts>" % st]
        if rsn:
            code = "<Cd>%s</Cd>" % rsn[0] if rsn[0] else "<Prtry>%s</Prtry>" % rsn[1]
            x += ["        <StsRsnInf>", "          <Rsn>%s</Rsn>" % code]
            if len(rsn) > 2:
                x.append("          <AddtlInf>%s</AddtlInf>" % escape(rsn[2]))
            x.append("        </StsRsnInf>")
        x += ["        <AccptncDtTm>%s</AccptncDtTm>" % local_iso(t, off_fn), "      </TxInfAndSts>"]
    x += ["    </OrgnlPmtInfAndSts>", "  </CstmrPmtStsRpt>", "</Document>"]
    return "\n".join(x) + "\n"


def camt054(msg_id, created_utc, acct_iban, ccy, entries, off_fn=london_offset):
    """entries: list of (p, booked_utc, value_date, amount, charges)."""
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<Document xmlns="%s">' % NS["camt.054"], "  <BkToCstmrDbtCdtNtfctn>",
         "    <GrpHdr>", "      <MsgId>%s</MsgId>" % msg_id, "      <CreDtTm>%s</CreDtTm>" % local_iso(created_utc, off_fn),
         "    </GrpHdr>", "    <Ntfctn>", "      <Id>%s-N</Id>" % msg_id,
         "      <CreDtTm>%s</CreDtTm>" % local_iso(created_utc, off_fn),
         "      <Acct><Id><IBAN>%s</IBAN></Id><Ccy>%s</Ccy></Acct>" % (acct_iban, ccy)]
    for k, (p, booked, vd, a, chg) in enumerate(entries):
        x += ["      <Ntry>", "        <NtryRef>%s-%03d</NtryRef>" % (msg_id, k + 1),
              '        <Amt Ccy="%s">%s</Amt>' % (ccy, amt(a)), "        <CdtDbtInd>DBIT</CdtDbtInd>",
              "        <Sts><Cd>BOOK</Cd></Sts>", "        <BookgDt><DtTm>%s</DtTm></BookgDt>" % local_iso(booked, off_fn),
              "        <ValDt><Dt>%s</Dt></ValDt>" % vd, "        <NtryDtls><TxDtls>",
              "          <Refs><EndToEndId>%s</EndToEndId><UETR>%s</UETR></Refs>" % (p["e2e"], p["uetr"]),
              '          <Amt Ccy="%s">%s</Amt>' % (ccy, amt(a))]
        if chg:
            x += ["          <Chrgs><TtlChrgsAndTaxAmt Ccy=\"%s\">%s</TtlChrgsAndTaxAmt>" % (ccy, amt(chg)),
                  "            <Rcrd><Amt Ccy=\"%s\">%s</Amt><CdtDbtInd>DBIT</CdtDbtInd><ChrgInclInd>false</ChrgInclInd><Tp><Prtry>SWIFTCHG</Prtry></Tp><Br>DEBT</Br></Rcrd>" % (ccy, amt(chg)),
                  "          </Chrgs>"]
        x += ["        </TxDtls></NtryDtls>", "      </Ntry>"]
    x += ["    </Ntfctn>", "  </BkToCstmrDbtCdtNtfctn>", "</Document>"]
    return "\n".join(x) + "\n"


def camt053(msg_id, created_utc, acct_iban, ccy, day, opening, entries, off_fn=london_offset):
    """entries: list of (ref, e2e, booked_date, amount, kind, cdt_dbt) kind PAYMENT|CHARGE."""
    bal = opening
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<Document xmlns="%s">' % NS["camt.053"], "  <BkToCstmrStmt>",
         "    <GrpHdr>", "      <MsgId>%s</MsgId>" % msg_id, "      <CreDtTm>%s</CreDtTm>" % local_iso(created_utc, off_fn),
         "    </GrpHdr>", "    <Stmt>", "      <Id>%s-S</Id>" % msg_id,
         "      <Acct><Id><IBAN>%s</IBAN></Id><Ccy>%s</Ccy></Acct>" % (acct_iban, ccy),
         '      <Bal><Tp><CdOrPrtry><Cd>OPBD</Cd></CdOrPrtry></Tp><Amt Ccy="%s">%s</Amt><CdtDbtInd>CRDT</CdtDbtInd><Dt><Dt>%s</Dt></Dt></Bal>' % (ccy, amt(opening), day)]
    body = []
    for ref, e2e, bd, a, kind, cd in entries:
        bal += a if cd == "CRDT" else -a
        body += ["      <Ntry>", "        <NtryRef>%s</NtryRef>" % ref, '        <Amt Ccy="%s">%s</Amt>' % (ccy, amt(a)),
                 "        <CdtDbtInd>%s</CdtDbtInd>" % cd, "        <Sts><Cd>BOOK</Cd></Sts>",
                 "        <BookgDt><Dt>%s</Dt></BookgDt>" % bd, "        <ValDt><Dt>%s</Dt></ValDt>" % bd,
                 "        <BkTxCd><Prtry><Cd>%s</Cd></Prtry></BkTxCd>" % ("CHRG" if kind == "CHARGE" else "PMNT"),
                 "        <NtryDtls><TxDtls><Refs><EndToEndId>%s</EndToEndId></Refs></TxDtls></NtryDtls>" % e2e,
                 "      </Ntry>"]
    x += ['      <Bal><Tp><CdOrPrtry><Cd>CLBD</Cd></CdOrPrtry></Tp><Amt Ccy="%s">%s</Amt><CdtDbtInd>CRDT</CdtDbtInd><Dt><Dt>%s</Dt></Dt></Bal>' % (ccy, amt(bal), day)]
    x += body + ["    </Stmt>", "  </BkToCstmrStmt>", "</Document>"]
    return "\n".join(x) + "\n"


def gpi_csv(rows):
    """rows: (uetr, time_utc, status, reason, from_bic, to_bic, ccy, instructed, confirmed, charges_ccy, charges)."""
    out = ["UETR,Event Time (UTC),Transaction Status,Status Reason,From BIC,To BIC,Instructed Currency,Instructed Amount,"
           "Confirmed Amount,Deducted Charges Currency,Deducted Charges"]
    for u, t, st, rs, fb, tb, ccy, ins, conf, cc, ch in rows:
        out.append(",".join([u, utc_z(t), st, rs, fb, tb, ccy, amt(ins), "" if conf is None else amt(conf), cc,
                             "" if ch is None else amt(ch)]))
    return "\n".join(out) + "\n"


def erp_csv(pays):
    out = ["JournalNum,Voucher,InvoiceId,VendorAccount,VendorName,AmountCur,CurrencyCode,MethodOfPayment,PaymentReference,"
           "ApprovedDateTime,PaymentStatus,LegalEntity"]
    for p in pays:
        name = p["vendor_name"]
        if "," in name:
            name = '"%s"' % name
        out.append(",".join([p["journal"], p["voucher"], p["invoice"], p["vendor"], name, amt(p["amount"]), p["currency"],
                             {"FPS": "FPS", "SCT": "SEPA", "INST": "SEPAINST", "GPI": "SWIFT"}[p["route"]], p["e2e"],
                             erp_time(p["t"]["approved"]), p.get("erp_status", "Sent"), p["entity"]]))
    return "\n".join(out) + "\n"
