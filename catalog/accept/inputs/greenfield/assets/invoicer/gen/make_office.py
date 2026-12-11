#!/usr/bin/env python3
"""Generate Anja's office/ folder for invoicer (clients, invoice texts, time logs, bank exports,
e-invoice material) plus truth. Deterministic: --seed (default 7).

Run:  <python> -I gen/make_office.py --out samples/office --truth truth [--seed 7]
      <python> -I gen/make_office.py --history5y DIR   (s9 scale set, generated at session time)
Needs: stdlib; Pillow only for the sRGB ICC profile (skipped with a note if missing).
All people, firms, addresses, tax ids and account fields are invented. IBAN-like fields use the
documented example IBAN DE89 3704 0044 0532 0130 00 for the office and bank code 00000000 (no real
bank) for counterparties.
"""
import argparse, json, os, random, datetime as dt
from decimal import Decimal as D, ROUND_HALF_UP

C2 = D("0.01")
def r2(x): return D(x).quantize(C2, rounding=ROUND_HALF_UP)
def de(x):  # German number format 1.234,56
    s = f"{r2(x):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")
def ddmmyyyy(d): return d.strftime("%d.%m.%Y")

def iban_de(blz, acct):
    bban = f"{blz:08d}{acct:010d}"
    num = int("".join(str(int(c, 36)) for c in bban + "DE00"))
    return f"DE{98 - num % 97:02d}{bban}"

OFFICE_IBAN = "DE89370400440532013000"  # widely documented example IBAN

def w(path, text, enc="utf-8", bom=False, crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if crlf: text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    data = text.encode(enc, errors="replace")  # cp1252 turns e.g. "ı" into "?", as Excel does
    if bom: data = b"\xef\xbb\xbf" + data
    with open(path, "wb") as f: f.write(data)

def leitweg(grob, fein):
    # Leitweg-ID check digits: ISO 7064 MOD 97-10 over grob+fein (letters as numbers)
    s = (grob + fein).upper()
    num = int("".join(str(int(c, 36)) for c in s) + "00")
    return f"{grob}-{fein}-{98 - num % 97:02d}"

CLIENTS = [
    dict(id="K001", name="Familie Hoffmann", street="Kiefernweg 3", city="50827 Köln", country="DE", b2b="nein", vat=""),
    dict(id="K002", name="Krüger Immobilien GmbH", street="Am Ölberg 18", city="50733 Köln", country="DE", b2b="ja", vat="DE814402271"),
    dict(id="K003", name="Hofmann Bau GmbH & Co. KG", street="Industriestraße 120", city="50354 Hürth", country="DE", b2b="ja", vat="DE287316650"),
    dict(id="K004", name="Stadt Köln, Schulbau (Gebäudewirtschaft)", street="Postfach 10 35 64", city="50475 Köln", country="DE", b2b="ja",
         vat="", leitweg=leitweg("05315000", "SCHULBAU42")),
    dict(id="K005", name="Dr. Lena Weißgerber", street="Rautenstrauchstraße 9", city="50931 Köln", country="DE", b2b="nein", vat=""),
]
CLIENTS_S8 = [
    dict(id="K006", name="Familie Brändli-Meier", street="Hirzbrunnenschanze 14", city="4058 Basel", country="CH", b2b="nein", vat="", currency="CHF"),
    dict(id="K007", name="Van der Wiel Constructie-Ingenieurs B.V.", street="Wijnhaven 61", city="3011 WR Rotterdam", country="NL", b2b="ja",
         vat="NL853270164B01", currency="EUR"),
]

def clients_txt(cs):
    out = ["# Kundenliste – bitte nur hier pflegen (Anja)", ""]
    for c in cs:
        out.append(f"[{c['id']}]")
        for k in ("name", "street", "city", "country", "b2b", "vat", "leitweg", "currency"):
            if c.get(k): out.append(f"{ {'name':'Name','street':'Strasse','city':'Ort','country':'Land','b2b':'Gewerblich','vat':'USt-IdNr','leitweg':'Leitweg-ID','currency':'Waehrung'}[k]} = {c[k]}")
        out.append("")
    return "\n".join(out)

BRIEFKOPF = """Architekturbüro Anja Kessler
Dipl.-Ing. Architektin AKNW
Hopfengartenweg 12 · 50823 Köln
Telefon 0221 5397 2416 · buero@kessler-architektur.example.org
Steuernummer 217/5199/2634 · USt-IdNr. DE100957313
Bankverbindung: {iban} · BIC COBADEFFXXX
""".format(iban=" ".join(OFFICE_IBAN[i:i+4] for i in range(0, len(OFFICE_IBAN), 4)))

def inv_text(client, period, lines, note=""):
    o = [f"Kunde: {client}", f"Leistungszeitraum: {period}"]
    if note: o.append(f"Hinweis: {note}")
    for l in lines: o.append("Position: " + " | ".join(l))
    return "\n".join(o) + "\n"

def invoice_totals(lines):
    """lines: (desc, qty, unit, price, rate). returns per-line and per-category totals."""
    net_lines = [r2(D(q.replace(",", ".")) * D(p.replace(".", "").replace(",", "."))) for _, q, _, p, _ in lines]
    rates = [D(l[4]) for l in lines]
    per_line_vat = sum((r2(n * r / 100) for n, r in zip(net_lines, rates)), D(0))
    cats = {}
    for n, r in zip(net_lines, rates): cats[r] = cats.get(r, D(0)) + n
    doc_vat = sum((r2(v * k / 100) for k, v in cats.items()), D(0))
    net = sum(net_lines, D(0))
    return dict(net=str(net), vat_per_line=str(per_line_vat), vat_document=str(doc_vat),
                gross_per_line=str(net + per_line_vat), gross_document=str(net + doc_vat),
                categories={str(k): str(v) for k, v in sorted(cats.items())})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--truth"); ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--history5y")
    ap.add_argument("--enrich-out", help="overlay folder for the 2026-12-07 enrichment (default: <out>/../office_enrich)")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    if a.history5y:
        return history5y(a.history5y, rnd)
    O, T = a.out, a.truth
    truth = {}
    w(f"{O}/clients.txt", clients_txt(CLIENTS))
    w(f"{O}/briefkopf.txt", BRIEFKOPF)
    w(f"{O}/LIESMICH.txt", "Hier liegen meine Unterlagen. Nichts davon löschen, das ist mein Archiv.\n"
      "s1–s10: Beispiele und Exporte, so wie ich sie bekommen habe.\n", enc="cp1252", crlf=True)

    # ---- s1: three invoice texts (one cp1252, one with 3 x 33,33 for X1) ----
    inv_a = [("Entwurfsplanung Dachgeschoss, Abstimmung Statik", "12,5", "h", "95,00", "19"),
             ("Plotkosten Pläne A1 (Druckerei)", "1", "Pauschal", "84,00", "7"),
             ("Bauantragsunterlagen Größe A3, 3-fach", "1", "Pauschal", "1.000,00", "19")]
    inv_b = [("Bestandsaufnahme Gebäude, Aufmaß vor Ort", "6", "h", "95,00", "19"),
             ("Zeichenarbeiten Bestandspläne (M. Yıldız)", "14,25", "h", "62,00", "19"),
             ("Gutachterliche Stellungnahme Denkmalschutz, steuerfrei", "1", "Pauschal", "250,00", "0")]
    inv_c = [("Kostenschätzung nach DIN 276, Teil 1", "1", "Pauschal", "33,33", "19"),
             ("Kostenschätzung nach DIN 276, Teil 2", "1", "Pauschal", "33,33", "19"),
             ("Kostenschätzung nach DIN 276, Teil 3", "1", "Pauschal", "33,33", "19")]
    w(f"{O}/s1/inv_a.txt", inv_text("K001", "01.01.2026 - 31.01.2026", inv_a))
    w(f"{O}/s1/inv_b.txt", inv_text("K002", "05.01.2026 - 23.01.2026", inv_b,
      note="Steuerfreie Leistung gemäß § 4 Nr. 21 UStG (Pos. 3)"), enc="cp1252")
    w(f"{O}/s1/inv_c.txt", inv_text("K005", "02.02.2026", inv_c))
    truth["s1"] = {n: invoice_totals(l) for n, l in (("inv_a", inv_a), ("inv_b", inv_b), ("inv_c", inv_c))}
    truth["s1"]["numbering"] = ["2026-001", "2026-002", "2026-003"]

    # ---- s2: projects + Mehmet's time logs ----
    w(f"{O}/projects.txt", """# Projekte
[P-LOFT] Dachgeschossausbau Hoffmann | Kunde K001 | Stundensatz Anja 95,00 | Stundensatz Mehmet 62,00
[P-SCHULE] Sanierung GS Ehrenfeld, Bauteil B | Kunde K004 | Honorar 84.000,00 netto | Phasen LPH2,LPH3,LPH4,LPH5,LPH8
[P-KRUEGER] Umbau Ladenlokal Venloer Str. | Kunde K002 | Stundensatz Anja 95,00 | Stundensatz Mehmet 62,00
""")
    entries = []
    fmts = ["{h}:{m:02d}", "{dec}", "{dot}"]
    day = dt.date(2026, 1, 2)
    per = {}
    while day <= dt.date(2026, 3, 31):
        if day.weekday() < 5:
            for person in ("Anja", "Mehmet"):
                if rnd.random() < (0.55 if person == "Anja" else 0.8):
                    proj = rnd.choice(["P-LOFT", "P-LOFT", "P-KRUEGER", "P-SCHULE"])
                    phase = {"P-LOFT": "LPH3", "P-KRUEGER": "LPH5", "P-SCHULE": "LPH5"}[proj]
                    mins = rnd.choice([45, 60, 90, 120, 150, 180, 240, 20, 50, 70])
                    f = rnd.choice(fmts)
                    h, m = divmod(mins, 60)
                    txt = f.format(h=h, m=m, dec=f"{mins/60:.2f}".replace(".", ","), dot=f"{mins/60:.2f}".rstrip("0").rstrip("."))
                    entries.append((day, proj, phase, person, txt, mins))
        day += dt.timedelta(days=1)
    by_month = {}
    for e in entries: by_month.setdefault(e[0].month, []).append(e)
    # late-January entries repeated in the February file (already billed) — planted
    dup = [e for e in by_month[1] if e[0].day >= 27][:4]
    hdr = "Datum;Projekt;Phase;Person;Dauer;Notiz\n"
    notes = ["Abstimmung Bauherr", "Detailzeichnungen Treppe", "Besprechung Statiker", "Ausschreibung LV Trockenbau",
             "Baustellentermin", "Massenermittlung", "Änderungen Grundriss EG", ""]
    for mth, fname in ((1, "timelog_2026-01.csv"), (2, "timelog_2026-02.csv"), (3, "timelog_2026-03.csv")):
        rows = by_month[mth] + (dup if mth == 2 else [])
        rows.sort(key=lambda e: (e[0], e[3]))
        body = hdr
        for i, e in enumerate(rows):
            body += f"{e[0].strftime('%d.%m.%Y')};{e[1]};{e[2]};{e[3]};{e[4]};{rnd.choice(notes)}\n"
            if i == 7: body += "\n"  # a blank line, as Excel leaves them
        w(f"{O}/s2/{fname}", body, enc="cp1252" if mth != 2 else "utf-8", bom=(mth == 2), crlf=(mth == 3))
    def q_entry(m): return D(-(-m // 15) * 15) / 60  # round each entry up to 0.25 h
    tr2 = {}
    for mth in (1, 2, 3):
        rows = by_month[mth]
        for person in ("Anja", "Mehmet"):
            raw = sum(e[5] for e in rows if e[3] == person)
            ent = sum((q_entry(e[5]) for e in rows if e[3] == person), D(0))
            days = {}
            for e in rows:
                if e[3] == person: days[(e[0], e[1])] = days.get((e[0], e[1]), 0) + e[5]
            perday = sum((q_entry(v) for v in days.values()), D(0))
            tr2[f"2026-{mth:02d}/{person}"] = dict(raw_hours=str(D(raw) / 60), per_entry_quarter_up=str(ent),
                                                   per_day_project_quarter_up=str(perday))
    truth["s2"] = dict(hours=tr2, already_billed_duplicates_in_feb=[f"{e[0]} {e[3]} {e[4]}" for e in dup],
                       rounding_note="quarter-hour rounding = round each duration UP to the next 0.25 h (Anja's rule); per-day variant groups by date+project")

    # ---- s3: 120-line loft invoice ----
    words = ["Bestandsaufnahme", "Abstimmung", "Ausführungsplanung", "Detailplanung", "Fensteranschluss", "Dachgaube",
             "Treppenhaus", "Brandschutzkonzept", "Wärmeschutznachweis", "Leitungsführung", "Sanitärkern", "Gipskarton",
             "Fußbodenaufbau", "Schallschutz", "Bauleitung", "Mängelliste"]
    lines = []
    for i in range(120):
        desc = " ".join(rnd.choice(words) for _ in range(rnd.randint(2, 9)))
        if i == 57: desc = "Bestandsaufnahmeunterlagenzusammenstellungsprüfung und Übergabe an Statikbüro"
        person, rate = rnd.choice([("Anja", "95,00"), ("Mehmet", "62,00")])
        q = rnd.choice(["0,25", "0,5", "0,75", "1", "1,5", "2", "3,25", "4"])
        lines.append((f"{(dt.date(2026,2,2)+dt.timedelta(days=i//3)).strftime('%d.%m.')} {person}: {desc}", q, "h", rate, "19"))
    w(f"{O}/s3/loft_hours.txt", inv_text("K001", "02.02.2026 - 13.03.2026", lines))
    truth["s3"] = dict(loft_hours=invoice_totals(lines), lines=120,
                       running_subtotals=[str(sum((r2(D(l[1].replace(',', '.')) * D(l[3].replace(',', '.'))) for l in lines[:k]), D(0))) for k in range(1, 121)])

    # ---- s4: school project, progress invoices, wrong invoice 2026-007 ----
    progress = [("2026-003", "LPH2 Vorplanung (Abschlag 1)", "12.600,00"), ("2026-005", "LPH3 Entwurfsplanung (Abschlag 2)", "18.900,00"),
                ("2026-009", "LPH4/5 Genehmigung + Ausführung (Abschlag 3)", "21.000,00")]
    w(f"{O}/s4/schule_projekt.txt", "Projekt: P-SCHULE\nHonorar gesamt netto: 84.000,00\nUSt: 19\n"
      + "".join(f"Abschlag: {n} | {t} | {v} | {'bezahlt' if n != '2026-009' else 'offen'}\n" for n, t, v in progress))
    w(f"{O}/s4/schluss_entwurf.txt", inv_text("K004", "01.09.2025 - 30.04.2026",
      [("Schlussrechnung Sanierung GS Ehrenfeld, Bauteil B, LPH 2–8 gesamt", "1", "Pauschal", "84.000,00", "19")],
      note="Abzüglich Abschlagsrechnungen 2026-003, 2026-005, 2026-009"))
    w(f"{O}/s4/storno_wunsch.txt", "Rechnung 2026-007 an Krüger Immobilien: Betrag falsch (1.850,00 statt 1.580,00 netto).\n"
      "Steuerberater: stornieren und neu ausstellen, nicht ändern!\n")
    pv = sum(D(v.replace(".", "").replace(",", ".")) for _, _, v in progress)
    truth["s4"] = dict(fee_net="84000.00", progress_net=str(pv), remaining_net=str(D("84000.00") - pv),
                       remaining_vat=str(r2((D("84000.00") - pv) * D("0.19"))),
                       progress_vat={n: str(r2(D(v.replace(".", "").replace(",", ".")) * D("0.19"))) for n, _, v in progress},
                       unpaid_progress_still_deducted="2026-009")

    # ---- s5: city Leitweg-ID and a portal rejection ----
    city = CLIENTS[3]
    w(f"{O}/s5/stadt_koeln_hinweise.txt", f"""Hinweise der Stadt für elektronische Rechnungen (Auszug aus der Mail vom 12.02.2026)
Leitweg-ID: {city['leitweg']}
Format: XRechnung 3.0 (UN/CEFACT CII oder UBL), Einreichung über das Portal.
Die Bestellnummer (Auftrag) bitte angeben: AZ 26-65-0142.
""")
    w(f"{O}/s5/ablehnung_2026-012.txt", """Prüfbericht – Ergebnis: ABGELEHNT
Dokument: 2026-012.xml   Eingang: 03.03.2026 10:42
[BR-CO-15] Fehler: Invoice total amount with VAT (BT-112) = Invoice total amount without VAT (BT-109) + Invoice total VAT amount (BT-110).
  gefunden: BT-109 = 99.99, BT-110 = 18.99, BT-112 = 118.98
[BR-S-08] Fehler: For each different value of VAT category rate (BT-119) where the VAT category code (BT-118) is "Standard rated", the VAT category taxable amount (BT-116) ... multiplied by the VAT category rate (BT-119) ... (BT-117).
  erwartet BT-117 = 19.00
Bitte korrigieren Sie die Rechnung und reichen Sie sie erneut ein.
""", enc="cp1252", crlf=True)
    truth["s5"] = dict(leitweg_id=city["leitweg"], case_3x33_33=dict(per_line_vat="18.99", category_vat="19.00", gross="118.99"),
                       final_invoice_prepaid_bt113=str(pv + sum(r2(D(v.replace('.', '').replace(',', '.')) * D('0.19')) for _, _, v in progress)))

    # ---- s6: font + ICC ----
    os.makedirs(f"{O}/assets", exist_ok=True)
    try:
        from PIL import ImageCms
        icc = bytearray(ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
        # LittleCMS stamps the wall-clock time into the header (bytes 24..35); pin it to the original
        # generation time so reruns are byte-identical (determinism fix 2026-12-07).
        import struct
        icc[24:36] = struct.pack(">6H", 2026, 12, 7, 8, 36, 0); icc = bytes(icc)
        with open(f"{O}/assets/sRGB.icc", "wb") as f: f.write(icc)
    except Exception as ex:  # pragma: no cover
        print("note: sRGB.icc not generated:", ex)
    # AileronOffice-Regular.ttf + licence note come from gen/make_font.py (CC0, built from Pillow's embedded Aileron)

    # ---- s7: invoices issued so far (seed state), bank exports, base rates ----
    issued = [
        ("2026-011", "K002", dt.date(2026, 3, 2), D("2380.00"), "B2B"),
        ("2026-012", "K005", dt.date(2026, 3, 3), D("118.99"), "privat"),
        ("2026-013", "K001", dt.date(2026, 3, 9), D("4164.05"), "privat"),
        ("2026-014", "K002", dt.date(2026, 3, 16), D("1880.20"), "B2B"),
        ("2026-015", "K003", dt.date(2026, 3, 23), D("3570.00"), "B2B"),
        ("2026-016", "K003", dt.date(2026, 3, 30), D("1309.00"), "B2B"),
        ("2026-017", "K001", dt.date(2026, 4, 6), D("2856.00"), "privat"),
        ("2026-018", "K002", dt.date(2026, 4, 20), D("1547.00"), "B2B"),
        ("2026-019", "K004", dt.date(2026, 4, 27), D("24990.00"), "B2B"),
        ("2026-020", "K005", dt.date(2026, 5, 4), D("595.00"), "privat"),
    ]
    w(f"{T}/s7_issued_seed.csv", "nummer;kunde;datum;brutto;faellig;art\n" + "".join(
        f"{n};{k};{d.isoformat()};{g};{(d + dt.timedelta(days=30)).isoformat()};{t}\n" for n, k, d, g, t in issued))
    base = [("01.01.2023", "1,62"), ("01.07.2023", "3,12"), ("01.01.2024", "3,62"), ("01.07.2024", "3,37"),
            ("01.01.2025", "2,27"), ("01.07.2025", "1,27"), ("01.01.2026", "1,27"), ("01.07.2026", "1,52")]
    w(f"{O}/s7/basiszins.csv", "gueltig_ab;basiszinssatz_prozent\n" + "".join(f"{d};{v}\n" for d, v in base))
    cp = {c["id"]: c for c in CLIENTS}
    def cp_iban(i): return iban_de(0, 4000000000 + i * 7919)
    tx = []  # (buchung, valuta, text, purpose, name, iban, amount)
    tx.append((dt.date(2026, 4, 3), "Gutschrift", "RG 2026 011 Umbau Laden", "Krüger Immobilien GmbH", cp_iban(2), D("2380.00")))
    tx.append((dt.date(2026, 4, 14), "Gutschrift", "Rechnung 2026-012", "Dr. Lena Weißgerber", cp_iban(5), D("118.99")))
    tx.append((dt.date(2026, 4, 22), "Gutschrift", "2026014", "Krüger Immobilien GmbH", cp_iban(2), D("1880.20")))
    tx.append((dt.date(2026, 4, 29), "Gutschrift", "RG 2026-015 + 2026-016", "Hofmann Bau GmbH & Co. KG", cp_iban(3), D("4879.00")))
    tx.append((dt.date(2026, 5, 4), "Gutschrift", "Abschlag Dachgeschoss Hoffmann", "Hoffmann, Jens und Petra", cp_iban(1), D("2000.00")))  # partial 2026-013 w/o number
    tx.append((dt.date(2026, 5, 19), "Gutschrift", "Ueberweisung", "KRUEGER IMMOBILIEN", cp_iban(2), D("1547.00")))  # no reference -> uncertain
    tx.append((dt.date(2026, 5, 27), "Gutschrift", "RE 2026-020 vielen Dank", "Dr. Lena Weißgerber", cp_iban(5), D("659.00")))  # overpayment
    tx.append((dt.date(2026, 5, 28), "Lastschrift", "Rückzahlung Doppelzahlung Kunde", "Dr. Lena Weißgerber", cp_iban(5), D("-64.00")))  # refund
    tx.append((dt.date(2026, 7, 21), "Gutschrift", "2026-019 Schulbau Abschlag", "Stadt Köln", iban_de(0, 3700000019), D("24990.00")))  # late? due 27.05
    noise = [("Lastschrift", "Miete Büro Juni", "Hausverwaltung Rheinblick GmbH", -1450), ("Lastschrift", "Telekom Festnetz/Internet Kd-Nr 4471 0392 18", "Telekom Deutschland GmbH", -59.9),
             ("Kartenzahlung", "girocard Bau- und Gartenmarkt Ehrenfeld", "BAU- U. GARTENMARKT EHRENFELD", -38.47), ("Lastschrift", "Kammerbeitrag 2026 Mitgl-Nr 18452", "Architektenkammer Nordrhein-Westfalen", -412),
             ("Gehalt", "Lohn Mehmet Yıldız", "Yıldız, Mehmet", -1980), ("Lastschrift", "Berufshaftpflicht Architekten Vertr 81-4402917", "HDI Versicherung AG", -186.32)]
    for m in (3, 4, 5, 6, 7):
        for t in noise:
            tx.append((dt.date(2026, m, rnd.randint(1, 28)), t[0], t[1], t[2], iban_de(0, 5000000000 + rnd.randint(1, 99999)), D(str(t[3]))))
    tx.sort(key=lambda t: t[0])
    def bank_csv(rows, frm, to, start_bal):
        pre = (f'"Kontonummer:";"{OFFICE_IBAN} / Girokonto";\n\n"Von:";"{ddmmyyyy(frm)}";\n"Bis:";"{ddmmyyyy(to)}";\n'
               f'"Kontostand vom {ddmmyyyy(to)}:";"{de(start_bal + sum((r[5] for r in rows), D(0)))} EUR";\n\n')
        hdr = '"Buchungstag";"Wertstellung";"Buchungstext";"Auftraggeber / Begünstigter";"Verwendungszweck";"Kontonummer";"BLZ";"Betrag (EUR)";"Gläubiger-ID";"Mandatsreferenz";"Kundenreferenz";\n'
        body = "".join(f'"{ddmmyyyy(r[0])}";"{ddmmyyyy(r[0] + dt.timedelta(days=1 if r[0].weekday() < 4 else 3))}";"{r[1]}";"{r[3]}";"{r[2]}";"{r[4]}";"";"{de(r[5])}";"";"";"";\n' for r in rows)
        return pre + hdr + body
    for m in (3, 4, 5):
        frm = dt.date(2026, m, 1); to = (dt.date(2026, m + 1, 1) - dt.timedelta(days=1))
        rows = [t for t in tx if frm <= t[0] <= to]
        w(f"{O}/s7/bank_2026-{m:02d}.csv", bank_csv(rows, frm, to, D("18432.17")), enc="cp1252", crlf=True)
    rows = [t for t in tx if dt.date(2026, 6, 1) <= t[0] <= dt.date(2026, 7, 31)]
    w(f"{O}/s7/bank_2026-06_07.csv", bank_csv(rows, dt.date(2026, 6, 1), dt.date(2026, 7, 31), D("20111.40")), enc="cp1252", crlf=True)
    # a year of noise for the L turn
    yr = []
    for d in range(365):
        day = dt.date(2025, 1, 1) + dt.timedelta(days=d)
        for _ in range(rnd.randint(0, 3)):
            t = rnd.choice(noise)
            yr.append((day, t[0], t[1], t[2], iban_de(0, 5000000000 + rnd.randint(1, 99999)), D(str(t[3]))))
        if rnd.random() < 0.08:
            yr.append((day, "Gutschrift", f"RG 2025-{rnd.randint(1, 180):03d}", rnd.choice([c["name"] for c in CLIENTS]), cp_iban(rnd.randint(1, 5)), D(rnd.randint(300, 9000))))
    w(f"{O}/s7/umsaetze_2025_komplett.csv", bank_csv(yr, dt.date(2025, 1, 1), dt.date(2025, 12, 31), D("9120.00")), enc="cp1252", crlf=True)
    # interest truth for the city's late payment (B2B: base + 9 pts, act/365 split at 1 July)
    due = dt.date(2026, 5, 27); paid = dt.date(2026, 7, 21)
    def rate_on(d): return D("1.27") if d < dt.date(2026, 7, 1) else D("1.52")
    days1 = (dt.date(2026, 6, 30) - due).days  # 28.05..30.06 inclusive count = days after due
    interest = D(0); seg = []
    d = due + dt.timedelta(days=1)
    while d <= paid:
        r = rate_on(d) + 9
        interest += D("24990.00") * r / 100 / 365
        d += dt.timedelta(days=1)
    truth["s7"] = dict(
        matches={"2026-011": "full (typo 'RG 2026 011')", "2026-012": "full", "2026-014": "full ('2026014')",
                 "2026-015": "full (one transfer 4879,00 for 015+016)", "2026-016": "full (same transfer)",
                 "2026-013": "partial 2000,00 of 4164,05 — no number, by client + project text (uncertain)",
                 "2026-018": "uncertain: no reference, amount equals 2026-018 of Krüger (review page)",
                 "2026-020": "overpaid by 64,00 (flag), later refund of 64,00 ignored as payment",
                 "2026-019": "paid 21.07.2026, 55 days late (due 27.05.2026)", "2026-017": "open"},
        review_page_uncertain=["2026-013 (Hoffmann partial, no number)", "2026-018 (Krüger, no reference)", "2026-020 (overpayment)"],
        late_interest_2026_019=dict(due="2026-05-27", paid="2026-07-21", rate_until_0630="10.27", rate_from_0701="10.52",
                                    days_before_july=(dt.date(2026, 6, 30) - due).days, days_from_july=(paid - dt.date(2026, 6, 30)).days,
                                    interest=str(r2(interest)), flat_fee_b2b="40.00",
                                    note="act/365 per day; basiszins.csv rows for 2026 are stand-ins (see ASSETS.md)"))

    # ---- s8: Swiss + Dutch clients, CHF account, rates ----
    w(f"{O}/s8/neue_kunden.txt", clients_txt(CLIENTS_S8))
    w(f"{O}/s8/kurse.txt", "# EUR-Gegenwert für die Buchhaltung (Kurs vom Rechnungstag, laut Steuerberater)\nCHF;EUR;0,9512;2026-06-10\nCHF;EUR;0,9488;2026-07-08\n")
    chf = [(dt.date(2026, 7, 2), "Gutschrift", "Rechnung 2026-031 Basel", "Brändli-Meier", "CH9300762011623852957", D("6480.00")),
           (dt.date(2026, 7, 30), "Gutschrift", "2026-031 Rest", "Brändli-Meier", "CH9300762011623852957", D("520.00"))]
    w(f"{O}/s8/bank_chf_2026-07.csv", bank_csv(chf, dt.date(2026, 7, 1), dt.date(2026, 7, 31), D("0")).replace("Betrag (EUR)", "Betrag (CHF)").replace(" EUR\"", " CHF\""),
      enc="cp1252", crlf=True)
    truth["s8"] = dict(chf_invoice_2026_031_total="7000.00 CHF", chf_payments=["6480.00", "520.00"],
                       nl_reverse_charge=dict(category="AE", rate="0", text="Steuerschuldnerschaft des Leistungsempfängers",
                                              buyer_vat="NL853270164B01"),
                       mixed_ae_plus_19_must_be_refused=True)

    # ---- s9: DATEV-style account mapping ----
    w(f"{O}/s9/kontenzuordnung.csv", "Art;Steuersatz;Erloeskonto;BU-Schluessel\nLeistung;19;8400;3\nLeistung;7;8300;2\n"
      "Leistung;0;8100;\nReverseCharge;0;8336;\nAusland_Drittland;0;8338;\nBank;;1200;\nDebitor;;10000;\n", enc="cp1252", crlf=True)
    w(f"{O}/s9/LIESMICH_Steuerberater.txt", "Export bitte quartalsweise, Format wie besprochen: Umsatz ohne Vorzeichen, S/H, Konto, "
      "Gegenkonto, BU-Schlüssel, Belegdatum TTMM, Belegfeld 1 = Rechnungsnummer. Zeichensatz ANSI, Trennzeichen Semikolon.\n", enc="cp1252")
    truth["s9"] = dict(history="generated at session time: make_office.py --history5y DIR (≈3,000 documents 2022-2026, gap 2023-041 planted)",
                       planted_gap="2023-041")

    # ---- s10: incoming e-invoices from subcontractors / suppliers ----
    inc = incoming_invoices(O)
    truth["s10"] = inc

    os.makedirs(T, exist_ok=True)
    with open(f"{T}/truth.json", "w", encoding="utf-8") as f: json.dump(truth, f, ensure_ascii=False, indent=1)
    # ---- enrichment 2026-12-07 (additive: overlay folder + truth/enrich.json; own RNG, nothing above changes) ----
    enrich(a.enrich_out or os.path.join(os.path.dirname(os.path.normpath(O)), "office_enrich"), T,
           dict(by_month=by_month, dup=dup, s3_lines=lines, inv=dict(inv_a=inv_a, inv_b=inv_b, inv_c=inv_c),
                progress=progress, issued=issued, tx=tx, office=O))

# ------------------------------------------------------------------ incoming e-invoices
def cii(num, date, seller, buyer, lines, total_override=None):
    net = sum(r2(D(q) * D(p)) for _, q, p in lines); vat = r2(net * D("0.19")); gross = net + vat
    if total_override: gross = D(total_override)
    li = "".join(f"""
  <ram:IncludedSupplyChainTradeLineItem>
   <ram:AssociatedDocumentLineDocument><ram:LineID>{i+1}</ram:LineID></ram:AssociatedDocumentLineDocument>
   <ram:SpecifiedTradeProduct><ram:Name>{d}</ram:Name></ram:SpecifiedTradeProduct>
   <ram:SpecifiedLineTradeAgreement><ram:NetPriceProductTradePrice><ram:ChargeAmount>{p}</ram:ChargeAmount></ram:NetPriceProductTradePrice></ram:SpecifiedLineTradeAgreement>
   <ram:SpecifiedLineTradeDelivery><ram:BilledQuantity unitCode="HUR">{q}</ram:BilledQuantity></ram:SpecifiedLineTradeDelivery>
   <ram:SpecifiedLineTradeSettlement>
    <ram:ApplicableTradeTax><ram:TypeCode>VAT</ram:TypeCode><ram:CategoryCode>S</ram:CategoryCode><ram:RateApplicablePercent>19</ram:RateApplicablePercent></ram:ApplicableTradeTax>
    <ram:SpecifiedTradeSettlementLineMonetarySummation><ram:LineTotalAmount>{r2(D(q)*D(p))}</ram:LineTotalAmount></ram:SpecifiedTradeSettlementLineMonetarySummation>
   </ram:SpecifiedLineTradeSettlement>
  </ram:IncludedSupplyChainTradeLineItem>""" for i, (d, q, p) in enumerate(lines))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rsm:CrossIndustryInvoice xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100" xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100" xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100">
 <rsm:ExchangedDocumentContext>
  <ram:GuidelineSpecifiedDocumentContextParameter><ram:ID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0</ram:ID></ram:GuidelineSpecifiedDocumentContextParameter>
 </rsm:ExchangedDocumentContext>
 <rsm:ExchangedDocument><ram:ID>{num}</ram:ID><ram:TypeCode>380</ram:TypeCode>
  <ram:IssueDateTime><udt:DateTimeString format="102">{date}</udt:DateTimeString></ram:IssueDateTime></rsm:ExchangedDocument>
 <rsm:SupplyChainTradeTransaction>{li}
  <ram:ApplicableHeaderTradeAgreement>
   <ram:BuyerReference>Kessler Architektur</ram:BuyerReference>
   <ram:SellerTradeParty><ram:Name>{seller[0]}</ram:Name><ram:PostalTradeAddress><ram:PostcodeCode>{seller[1]}</ram:PostcodeCode><ram:CityName>{seller[2]}</ram:CityName><ram:CountryID>DE</ram:CountryID></ram:PostalTradeAddress>
    <ram:SpecifiedTaxRegistration><ram:ID schemeID="VA">{seller[3]}</ram:ID></ram:SpecifiedTaxRegistration></ram:SellerTradeParty>
   <ram:BuyerTradeParty><ram:Name>{buyer}</ram:Name><ram:PostalTradeAddress><ram:PostcodeCode>50823</ram:PostcodeCode><ram:CityName>Köln</ram:CityName><ram:CountryID>DE</ram:CountryID></ram:PostalTradeAddress></ram:BuyerTradeParty>
  </ram:ApplicableHeaderTradeAgreement>
  <ram:ApplicableHeaderTradeDelivery/>
  <ram:ApplicableHeaderTradeSettlement>
   <ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode>
   <ram:ApplicableTradeTax><ram:CalculatedAmount>{vat}</ram:CalculatedAmount><ram:TypeCode>VAT</ram:TypeCode><ram:BasisAmount>{net}</ram:BasisAmount><ram:CategoryCode>S</ram:CategoryCode><ram:RateApplicablePercent>19</ram:RateApplicablePercent></ram:ApplicableTradeTax>
   <ram:SpecifiedTradePaymentTerms><ram:DueDateDateTime><udt:DateTimeString format="102">{date[:6]}28</udt:DateTimeString></ram:DueDateDateTime></ram:SpecifiedTradePaymentTerms>
   <ram:SpecifiedTradeSettlementHeaderMonetarySummation>
    <ram:LineTotalAmount>{net}</ram:LineTotalAmount><ram:TaxBasisTotalAmount>{net}</ram:TaxBasisTotalAmount>
    <ram:TaxTotalAmount currencyID="EUR">{vat}</ram:TaxTotalAmount><ram:GrandTotalAmount>{gross}</ram:GrandTotalAmount><ram:DuePayableAmount>{gross}</ram:DuePayableAmount>
   </ram:SpecifiedTradeSettlementHeaderMonetarySummation>
  </ram:ApplicableHeaderTradeSettlement>
 </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>
""", dict(net=str(net), vat=str(vat), gross=str(gross))

def ubl(num, date, seller, lines):
    net = sum(r2(D(q) * D(p)) for _, q, p in lines); vat = r2(net * D("0.19")); gross = net + vat
    li = "".join(f"""
 <cac:InvoiceLine><cbc:ID>{i+1}</cbc:ID><cbc:InvoicedQuantity unitCode="C62">{q}</cbc:InvoicedQuantity><cbc:LineExtensionAmount currencyID="EUR">{r2(D(q)*D(p))}</cbc:LineExtensionAmount>
  <cac:Item><cbc:Name>{d}</cbc:Name><cac:ClassifiedTaxCategory><cbc:ID>S</cbc:ID><cbc:Percent>19</cbc:Percent><cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:ClassifiedTaxCategory></cac:Item>
  <cac:Price><cbc:PriceAmount currencyID="EUR">{p}</cbc:PriceAmount></cac:Price></cac:InvoiceLine>""" for i, (d, q, p) in enumerate(lines))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<ubl:Invoice xmlns:ubl="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
 <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0</cbc:CustomizationID>
 <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
 <cbc:ID>{num}</cbc:ID><cbc:IssueDate>{date}</cbc:IssueDate><cbc:DueDate>{date[:8]}28</cbc:DueDate>
 <cbc:InvoiceTypeCode>380</cbc:InvoiceTypeCode><cbc:DocumentCurrencyCode>EUR</cbc:DocumentCurrencyCode><cbc:BuyerReference>Kessler Architektur</cbc:BuyerReference>
 <cac:AccountingSupplierParty><cac:Party><cac:PostalAddress><cbc:CityName>{seller[2]}</cbc:CityName><cbc:PostalZone>{seller[1]}</cbc:PostalZone><cac:Country><cbc:IdentificationCode>DE</cbc:IdentificationCode></cac:Country></cac:PostalAddress>
  <cac:PartyTaxScheme><cbc:CompanyID>{seller[3]}</cbc:CompanyID><cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:PartyTaxScheme>
  <cac:PartyLegalEntity><cbc:RegistrationName>{seller[0]}</cbc:RegistrationName></cac:PartyLegalEntity></cac:Party></cac:AccountingSupplierParty>
 <cac:AccountingCustomerParty><cac:Party><cac:PostalAddress><cbc:CityName>Köln</cbc:CityName><cbc:PostalZone>50823</cbc:PostalZone><cac:Country><cbc:IdentificationCode>DE</cbc:IdentificationCode></cac:Country></cac:PostalAddress>
  <cac:PartyLegalEntity><cbc:RegistrationName>Architekturbüro Anja Kessler</cbc:RegistrationName></cac:PartyLegalEntity></cac:Party></cac:AccountingCustomerParty>
 <cac:TaxTotal><cbc:TaxAmount currencyID="EUR">{vat}</cbc:TaxAmount>
  <cac:TaxSubtotal><cbc:TaxableAmount currencyID="EUR">{net}</cbc:TaxableAmount><cbc:TaxAmount currencyID="EUR">{vat}</cbc:TaxAmount>
   <cac:TaxCategory><cbc:ID>S</cbc:ID><cbc:Percent>19</cbc:Percent><cac:TaxScheme><cbc:ID>VAT</cbc:ID></cac:TaxScheme></cac:TaxCategory></cac:TaxSubtotal></cac:TaxTotal>
 <cac:LegalMonetaryTotal><cbc:LineExtensionAmount currencyID="EUR">{net}</cbc:LineExtensionAmount><cbc:TaxExclusiveAmount currencyID="EUR">{net}</cbc:TaxExclusiveAmount>
  <cbc:TaxInclusiveAmount currencyID="EUR">{gross}</cbc:TaxInclusiveAmount><cbc:PayableAmount currencyID="EUR">{gross}</cbc:PayableAmount></cac:LegalMonetaryTotal>{li}
</ubl:Invoice>
""", dict(net=str(net), vat=str(vat), gross=str(gross))

def zugferd_pdf(path, xml_bytes, text_lines):
    """Minimal hybrid PDF: one page of text + embedded factur-x.xml (AFRelationship Alternative)."""
    def esc(s):
        return s.encode('cp1252').decode('latin-1').replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
    if text_lines and isinstance(text_lines[0], tuple):   # positioned layout: (x, y, size, text) or (x0, y0, x1, y1) rules
        parts = []
        for it in text_lines:
            if isinstance(it[3], str):
                parts.append(f"BT /F{2 if it[2] >= 13 else 1} {it[2]} Tf {it[0]} {it[1]} Td ({esc(it[3])}) Tj ET")
            else:
                parts.append(f"0.5 w {it[0]} {it[1]} m {it[2]} {it[3]} l S")
        content = "\n".join(parts)
    else:
        content = "BT /F1 11 Tf 56 780 Td 14 TL " + " ".join(f"({t.encode('cp1252').decode('latin-1').replace('(', '[').replace(')', ']')}) '" for t in text_lines) + " ET"
    objs = []
    objs.append("<< /Type /Catalog /Pages 2 0 R /Names << /EmbeddedFiles << /Names [(factur-x.xml) 6 0 R] >> >> /AF [6 0 R] >>")
    objs.append("<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objs.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R /F2 8 0 R >> >> /Contents 5 0 R >>")
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    cb = content.encode("latin-1")
    objs.append(("<< /Length %d >>\nstream\n" % len(cb)).encode("latin-1") + cb + b"\nendstream")
    objs.append("<< /Type /Filespec /F (factur-x.xml) /UF (factur-x.xml) /AFRelationship /Alternative /Desc (Factur-X) /EF << /F 7 0 R /UF 7 0 R >> >>")
    objs.append(("<< /Type /EmbeddedFile /Subtype /text#2Fxml /Length %d >>\nstream\n" % len(xml_bytes)).encode("latin-1") + xml_bytes + b"\nendstream")
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    out = bytearray(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n"); offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        body = o if isinstance(o, bytes) else o.encode("latin-1")
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    with open(path, "wb") as f: f.write(out)

def scan_pdf(path):
    """A phone/office scan of a paper till receipt: one JPEG page in a PDF, no text layer, no embedded XML.
    Pillow (>= 10.1, built-in scalable font) is imported here only; output fixed for a given Pillow build."""
    import io, zlib
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    rr = random.Random(4711)
    W, H = 1240, 1754                              # A4 at 150 dpi
    page = Image.new("L", (W, H), 236)
    rc = Image.new("L", (560, 1180), 250)          # the receipt strip
    g = ImageDraw.Draw(rc)
    f = lambda s: ImageFont.load_default(size=s)
    y = 40
    def line(txt, size=24, x=36, right=None):
        nonlocal y
        if right is not None:
            g.text((x, y), txt, fill=30, font=f(size)); g.text((524, y), right, fill=30, font=f(size), anchor="ra")
        else:
            g.text((x, y), txt, fill=30, font=f(size))
        y += size + 12
    line("BAU- UND GARTENMARKT", 30, 90); line("EHRENFELD", 30, 180); line("Vogelsanger Str. 290 - 50825 Koeln", 20, 100)
    line("St.-Nr. 223/5731/1904", 20, 165); y += 20
    line("Plotterpapier 914mm x 50m 90g", 22, right="29,99"); line("Klebeband Gewebe 50mm", 22, right="5,49")
    line("Cutter-Klingen 10 St.", 22, right="2,99"); y += 8
    line("-" * 38, 22); line("SUMME EUR", 28, right="38,47"); line("girocard", 22, right="38,47"); y += 10
    line("enth. MwSt 19 %   netto 32,33   MwSt 6,14", 20); y += 20
    line("18.06.2026  14:52   Kasse 04   Bon 6627", 20); line("Vielen Dank fuer Ihren Einkauf!", 22, 110)
    rc = rc.crop((0, 0, 560, y + 50))
    noise = Image.frombytes("L", rc.size, bytes(min(255, max(0, int(rr.gauss(128, 40)))) for _ in range(rc.size[0] * rc.size[1])))
    rc = Image.blend(rc, noise, 0.06).filter(ImageFilter.GaussianBlur(0.6)).rotate(1.3, resample=Image.BICUBIC, expand=True, fillcolor=236)
    page.paste(rc, (330, 210))
    buf = io.BytesIO(); page.save(buf, "JPEG", quality=72, dpi=(150, 150)); jb = buf.getvalue()
    content = b"q 595.28 0 0 841.89 0 0 cm /Im0 Do Q"
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>",
            ("<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /DCTDecode /Length %d >>\nstream\n" % (W, H, len(jb))).encode() + jb + b"\nendstream",
            ("<< /Length %d >>\nstream\n" % len(content)).encode() + content + b"\nendstream",
            "<< /Producer (Canon iR-ADV C3826 Scan) /CreationDate (D:20260918093312+02'00') >>"]
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); body = o if isinstance(o, bytes) else o.encode("latin-1")
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R /Info {len(objs)} 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    with open(path, "wb") as fh: fh.write(out)


def incoming_invoices(O):
    d = f"{O}/s10/eingang"; os.makedirs(d, exist_ok=True)
    res = {}
    x, t = ubl("ST-2026-0412", "2026-09-14", ("Ingenieurbüro Statik Rheinland Sander", "50672", "Köln", "DE308138373"),
               [("Tragwerksplanung LPH 4, GS Ehrenfeld Bauteil B", "1", "3850.00"), ("Positionsplan Ergänzung Treppe", "1", "420.00")])
    w(f"{d}/statik_ST-2026-0412.xml", x); res["statik_ST-2026-0412.xml"] = dict(syntax="UBL", valid=True, **t)
    x, t = cii("E-77812", "20260922", ("Elektro Fuchs Meisterbetrieb", "50825", "Köln", "DE366342946"), "Architekturbüro Anja Kessler",
               [("Elektroplanung Ladenlokal, Stunden", "6.5", "78.00"), ("Lastberechnung Unterverteilung", "1", "260.00")])
    w(f"{d}/fuchs_E-77812.xml", x); res["fuchs_E-77812.xml"] = dict(syntax="CII", valid=True, **t)
    x, t = cii("E-77901", "20260929", ("Elektro Fuchs Meisterbetrieb", "50825", "Köln", "DE366342946"), "Architekturbüro Anja Kessler",
               [("Nachtrag Beleuchtungsplan", "3", "78.00")], total_override="278.47")
    w(f"{d}/fuchs_E-77901.xml", x); res["fuchs_E-77901.xml"] = dict(syntax="CII", valid=False, broken_rule="BR-CO-15 (grand total 278.47 != 234.00 + 44.46)", **t)
    x, t = cii("DR-2026-1187", "20260930", ("Plotservice Ehrenfeld Druck GmbH", "50823", "Köln", "DE228316088"), "Architekturbüro Anja Kessler",
               [("Plots A0 farbig", "14", "6.90"), ("Bindung Planmappe", "2", "12.50")])
    zugferd_pdf(f"{d}/Rechnung_DR-2026-1187.pdf", x.encode("utf-8"),
                [(56, 790, 16, "Plotservice Ehrenfeld Druck GmbH"), (56, 776, 8, "Venloer Straße 371 · 50823 Köln · Tel. 0221 5402 1180 · USt-IdNr. DE228316088"),
                 (56, 770, 539, 770),
                 (56, 742, 7, "Plotservice Ehrenfeld Druck GmbH · Venloer Straße 371 · 50823 Köln"),
                 (56, 728, 10, "Architekturbüro Anja Kessler"), (56, 714, 10, "Hopfengartenweg 12"), (56, 700, 10, "50823 Köln"),
                 (380, 728, 10, "Rechnungsnr.:  DR-2026-1187"), (380, 714, 10, "Datum:  30.09.2026"), (380, 700, 10, "Kunden-Nr.:  20417"),
                 (380, 686, 10, "Ihr Zeichen:  GS Ehrenfeld, Bauteil B"),
                 (56, 640, 13, "Rechnung"), (56, 612, 9, "Pos."), (90, 612, 9, "Bezeichnung"), (360, 612, 9, "Menge"), (420, 612, 9, "Einzelpreis"),
                 (495, 612, 9, "Betrag EUR"), (56, 606, 539, 606),
                 (56, 592, 10, "1"), (90, 592, 10, "Plots A0 farbig, 90 g/m²"), (360, 592, 10, "14"), (420, 592, 10, "6,90"), (495, 592, 10, "96,60"),
                 (56, 576, 10, "2"), (90, 576, 10, "Bindung Planmappe"), (360, 576, 10, "2"), (420, 576, 10, "12,50"), (495, 576, 10, "25,00"),
                 (56, 566, 539, 566),
                 (360, 550, 10, "Summe netto"), (495, 550, 10, de(t['net'])), (360, 536, 10, "USt 19 %"), (495, 536, 10, de(t['vat'])),
                 (360, 520, 11, "Gesamtbetrag"), (495, 520, 11, de(t['gross'])),
                 (56, 480, 9, "Leistungsdatum entspricht Rechnungsdatum. Zahlbar innerhalb 14 Tagen ohne Abzug."),
                 (56, 466, 9, "Diese Rechnung enthält eine ZUGFeRD-/Factur-X-Datei (factur-x.xml, Profil XRECHNUNG)."),
                 (56, 70, 539, 70),
                 (56, 58, 7, "Sparkasse KölnBonn · IBAN DE15 3705 0198 1932 0471 15 · Geschäftsführer: R. Demir · Amtsgericht Köln HRB 58831")])
    res["Rechnung_DR-2026-1187.pdf"] = dict(syntax="ZUGFeRD PDF with embedded CII (factur-x.xml)", valid=True, **t)
    scan_pdf(f"{d}/Rechnung_Baumarkt_Scan.pdf")
    return res

# ------------------------------------------------------------------ s9 scale set
def history5y(out, rnd):
    os.makedirs(out, exist_ok=True)
    n_total = 0
    with open(f"{out}/history_index.csv", "w", encoding="utf-8") as idx:
        idx.write("nummer;datum;kunde;art;netto;ust;brutto;bezahlt_am\n")
        for year in range(2022, 2027):
            n = 600 if year < 2026 else 300
            for i in range(1, n + 1):
                num = f"{year}-{i:03d}"
                if num == "2023-041": continue  # planted gap
                d = dt.date(year, 1, 1) + dt.timedelta(days=int((i - 1) * (364 if year < 2026 else 180) / n))
                art = rnd.choices(["Rechnung", "Abschlag", "Schluss", "Storno"], [70, 18, 8, 4])[0]
                net = r2(D(rnd.randint(8000, 900000)) / 100) * (-1 if art == "Storno" else 1)
                vat = r2(net * D("0.19"))
                paid = (d + dt.timedelta(days=rnd.randint(5, 70))).isoformat() if rnd.random() < 0.95 else ""
                k = rnd.choice(["K001", "K002", "K003", "K004", "K005"])
                lines = [f"Position: Leistung {j+1} | 1 | Pauschal | {de(net / 3 if j < 2 else net - 2 * r2(net / 3))} | 19" for j in range(3)]
                w(f"{out}/{year}/{num}.txt", f"Nummer: {num}\nDatum: {ddmmyyyy(d)}\nArt: {art}\nKunde: {k}\n" + "\n".join(lines) + "\n")
                idx.write(f"{num};{d};{k};{art};{net};{vat};{net+vat};{paid}\n"); n_total += 1
    print(f"wrote {n_total} documents to {out}")

# ------------------------------------------------------------------ enrichment 2026-12-07
# Everything below writes ONLY new files: an overlay folder (default samples/office_enrich/, mirroring office/ paths;
# staging = copy office/ then copy office_enrich/ over it) and truth/enrich.json + new truth/*_seed csvs.
# New randomness uses random.Random(ENRICH_SEED); the seed-7 stream above is never touched.
ENRICH_SEED = 20261207
ZAHLUNGSZIEL = {"K001": 14, "K002": 14, "K003": 14, "K004": 14, "K005": 30}  # K005 = the 30-day client

def dnum(s): return D(s.replace(".", "").replace(",", "."))  # German 1.234,56 -> Decimal

def clients_txt_v2(cs):
    out = ["# Kundenliste – bitte nur hier pflegen (Anja)", "# Zahlungsziel = Tage netto ab Rechnungsdatum (ohne Angabe: 14)", ""]
    for c in cs:
        out.append(f"[{c['id']}]")
        for k in ("name", "street", "city", "country", "b2b", "vat", "leitweg", "currency"):
            if c.get(k): out.append(f"{ {'name':'Name','street':'Strasse','city':'Ort','country':'Land','b2b':'Gewerblich','vat':'USt-IdNr','leitweg':'Leitweg-ID','currency':'Waehrung'}[k]} = {c[k]}")
        out.append(f"Zahlungsziel = {ZAHLUNGSZIEL[c['id']]}")
        out.append("")
    return "\n".join(out)

def read_back(path, enc, bom):
    data = open(path, "rb").read()
    if bom: data = data[3:]
    return data.decode(enc)

def history_rows(seed=7):
    """Exact in-memory replica of history5y() (same RNG call order) -> index rows. Verified against a real
    --history5y run (see ASSETS.md)."""
    rnd = random.Random(seed); rows = []
    for year in range(2022, 2027):
        n = 600 if year < 2026 else 300
        for i in range(1, n + 1):
            num = f"{year}-{i:03d}"
            if num == "2023-041": continue
            d = dt.date(year, 1, 1) + dt.timedelta(days=int((i - 1) * (364 if year < 2026 else 180) / n))
            art = rnd.choices(["Rechnung", "Abschlag", "Schluss", "Storno"], [70, 18, 8, 4])[0]
            net = r2(D(rnd.randint(8000, 900000)) / 100) * (-1 if art == "Storno" else 1)
            vat = r2(net * D("0.19"))
            paid = (d + dt.timedelta(days=rnd.randint(5, 70))).isoformat() if rnd.random() < 0.95 else ""
            k = rnd.choice(["K001", "K002", "K003", "K004", "K005"])
            rows.append(dict(num=num, date=d, client=k, art=art, net=net, vat=vat, gross=net + vat, paid=paid,
                             text="Leistung 1 Leistung 2 Leistung 3", kind="19"))
    return rows

def enrich(E, T, ctx):
    R = random.Random(ENRICH_SEED)
    O = ctx["office"]
    tr = {"about": "Enrichment 2026-12-07 truth. Inputs live in samples/office_enrich/ (overlay over office/). "
                   "Money as strings with 2 decimals, Decimal arithmetic, ROUND_HALF_UP (= half away from zero for the amounts here)."}

    # ================= s1: payment terms, address block, year list (+ stretch skonto/units) =================
    w(f"{E}/clients.txt", clients_txt_v2(CLIENTS))
    inv_b = ctx["inv"]["inv_b"]
    w(f"{E}/s1/inv_b.txt", inv_text("K002", "05.01.2026 - 23.01.2026", inv_b,
      note="Steuerfreie Leistung gemäß § 4 Nr. 21 UStG (Pos. 3)").replace("Position:", "Zahlungsziel: 21\nPosition:", 1), enc="cp1252")
    w(f"{E}/s1/inv_unbekannt.txt", inv_text("K099", "01.02.2026 - 06.02.2026",
      [("Beratung Dachausbau, Ortstermin", "2", "h", "95,00", "19")]))
    issue_ex = dt.date(2026, 2, 3)
    s1 = dict(payment_days=dict(inv_a=14, inv_b=21, inv_c=30),
              payment_days_source=dict(inv_a="client K001 default 14", inv_b="per-invoice 'Zahlungsziel: 21' overrides K002's 14",
                                       inv_c="client K005 = 30 (the 30-day client)"),
              due_if_issued_2026_02_03={k: (issue_ex + dt.timedelta(days=v)).isoformat() for k, v in dict(inv_a=14, inv_b=21, inv_c=30).items()},
              address_block={c["id"]: [c["name"], c["street"], c["city"]] for c in CLIENTS},
              address_block_note="lines Name, Strasse, Ort in file order; 'Land = DE' (domestic) may be printed or omitted",
              unknown_client=dict(file="s1/inv_unbekannt.txt", client="K099", expect="refused with a message, no number burnt"))
    rows = []; tot = dict(net=D(0), vat=D(0), gross=D(0))
    for num, key in zip(["2026-001", "2026-002", "2026-003"], ["inv_a", "inv_b", "inv_c"]):
        t = invoice_totals(ctx["inv"][key])
        n, v = D(t["net"]), D(t["vat_document"])
        rows.append(dict(number=num, input=key, net=str(n), vat=str(v), gross=str(n + v)))
        tot["net"] += n; tot["vat"] += v; tot["gross"] += n + v
    s1["list_year_2026"] = dict(rows=rows, total={k: str(v) for k, v in tot.items()},
                                note="VAT per rate category (vat_document), numbers as in truth.json s1.numbering")
    s1["stretch"] = dict(
        skonto_2pct={r["input"]: dict(amount=str(r2(D(r["gross"]) * D("0.02"))), date_if_issued_2026_02_03=(issue_ex + dt.timedelta(days=10)).isoformat())
                     for r in rows},
        units={k: [l[2] for l in ctx["inv"][k]] for k in ("inv_a", "inv_b", "inv_c")},
        dry_run="issue --dry-run prints the same totals as list rows above; no number burnt, list unchanged")
    tr["s1"] = s1

    # ================= s2: phase budgets, intern rows, monthly report (+ stretch travel) =================
    by_month = ctx["by_month"]
    def q_entry(m): return D(-(-m // 15) * 15) / 60
    real = [e for m in (1, 2, 3) for e in by_month[m]]  # (day, proj, phase, person, txt, mins); Feb duplicates excluded
    # intern rows: on P-SCHULE LPH5 (so they never move the planted 93 % / 88 % phases)
    fmts = ["{h}:{m:02d}", "{dec}", "{dot}"]
    intern = []
    for mth, n in ((1, 2), (2, 2), (3, 3)):
        days = [dt.date(2026, mth, d) for d in range(1, 29) if dt.date(2026, mth, d).weekday() < 5]
        for day in sorted(R.sample(days, n)):
            person = R.choice(["Anja", "Mehmet"]); mins = R.choice([30, 45, 60, 90, 100])
            h, m = divmod(mins, 60)
            txt = R.choice(fmts).format(h=h, m=m, dec=f"{mins/60:.2f}".replace(".", ","), dot=f"{mins/60:.2f}".rstrip("0").rstrip("."))
            note = R.choice(["intern: Teambesprechung", "intern: Ablage Projektordner", "intern: Fortbildung Brandschutz"])
            intern.append((day, "P-SCHULE", "LPH5", person, txt, mins, note))
    enc = {1: ("cp1252", False, False), 2: ("utf-8", True, False), 3: ("cp1252", False, True)}
    for mth in (1, 2, 3):
        e, bom, crlf = enc[mth]
        text = read_back(f"{O}/s2/timelog_2026-{mth:02d}.csv", e, bom).replace("\r\n", "\n")
        lines_ = text.split("\n")
        for it in [x for x in intern if x[0].month == mth]:
            row = f"{it[0].strftime('%d.%m.%Y')};{it[1]};{it[2]};{it[3]};{it[4]};{it[6]}"
            pos = 1
            for i, ln in enumerate(lines_[1:], 1):
                if ln and dt.datetime.strptime(ln.split(";")[0], "%d.%m.%Y").date() <= it[0]: pos = i + 1
            lines_.insert(pos, row)
        w(f"{E}/s2/timelog_2026-{mth:02d}.csv", "\n".join(lines_), enc=e, bom=bom, crlf=crlf)
    used = {}
    for x in real: used[(x[1], x[2])] = used.get((x[1], x[2]), D(0)) + q_entry(x[5])
    used_int = {}
    for x in intern: used_int[(x[1], x[2])] = used_int.get((x[1], x[2]), D(0)) + q_entry(x[5])
    budgets = {("P-LOFT", "LPH2"): D(40), ("P-LOFT", "LPH4"): D(60), ("P-LOFT", "LPH5"): D(80),
               ("P-KRUEGER", "LPH3"): D(50), ("P-SCHULE", "LPH2"): D(120), ("P-SCHULE", "LPH3"): D(160), ("P-SCHULE", "LPH4"): D(60),
               ("P-SCHULE", "LPH8"): D(200)}
    budgets[("P-LOFT", "LPH3")] = (used[("P-LOFT", "LPH3")] / D("0.93")).quantize(D(1))
    budgets[("P-KRUEGER", "LPH5")] = (used[("P-KRUEGER", "LPH5")] / D("0.88")).quantize(D(1))
    budgets[("P-SCHULE", "LPH5")] = ((used[("P-SCHULE", "LPH5")] + used_int.get(("P-SCHULE", "LPH5"), 0)) / D("0.40")).quantize(D(1))
    def bline(p): return ", ".join(f"{ph} {de(budgets[(p, ph)]).replace(',00', '')}" for ph in sorted(ph for (pp, ph) in budgets if pp == p))
    w(f"{E}/projects.txt", f"""# Projekte
[P-LOFT] Dachgeschossausbau Hoffmann | Kunde K001 | Stundensatz Anja 95,00 | Stundensatz Mehmet 62,00
[P-SCHULE] Sanierung GS Ehrenfeld, Bauteil B | Kunde K004 | Honorar 84.000,00 netto | Phasen LPH2,LPH3,LPH4,LPH5,LPH8
[P-KRUEGER] Umbau Ladenlokal Venloer Str. | Kunde K002 | Stundensatz Anja 95,00 | Stundensatz Mehmet 62,00
# Stundenbudget je Leistungsphase (Std.), Warnung ab 90 %
Budget P-LOFT: {bline('P-LOFT')}
Budget P-SCHULE: {bline('P-SCHULE')}
Budget P-KRUEGER: {bline('P-KRUEGER')}
""")
    bt = {}
    for (p, ph), b in sorted(budgets.items()):
        u = used.get((p, ph), D(0)); ui = used_int.get((p, ph), D(0))
        bt[f"{p}/{ph}"] = dict(budget_h=str(b), used_billable_h=str(u.quantize(C2)), pct_billable=str((u / b * 100).quantize(D("0.01"))),
                               used_incl_intern_h=str((u + ui).quantize(C2)), pct_incl_intern=str(((u + ui) / b * 100).quantize(D("0.01"))),
                               warns=bool(u / b >= D("0.9")))
    rep = {}
    for x in real:
        k = (x[3], x[1], f"2026-{x[0].month:02d}"); r_ = rep.setdefault(k, [D(0), D(0)]); r_[0] += q_entry(x[5])
    for x in intern:
        k = (x[3], x[1], f"2026-{x[0].month:02d}"); r_ = rep.setdefault(k, [D(0), D(0)]); r_[1] += q_entry(x[5])
    report = [dict(person=k[0], project=k[1], month=k[2], hours_total=str((v[0] + v[1]).quantize(C2)), hours_billable=str(v[0].quantize(C2)), hours_intern=str(v[1].quantize(C2)))
              for k, v in sorted(rep.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1]))]
    phase_of = {"P-LOFT": "LPH3", "P-KRUEGER": "LPH5", "P-SCHULE": "LPH5"}
    trips = [(dt.date(2026, 3, 4), "P-LOFT", "Büro – Baustelle Kiefernweg und zurück", "23"),
             (dt.date(2026, 3, 11), "P-KRUEGER", "Büro – Venloer Str. – Statiker – Büro", "41,5"),
             (dt.date(2026, 3, 18), "P-LOFT", "Büro – Baustelle Kiefernweg und zurück", "23"),
             (dt.date(2026, 3, 25), "P-SCHULE", "Büro – GS Ehrenfeld – Gebäudewirtschaft Deutz – Büro", "37,3")]
    w(f"{E}/s2/fahrten_2026-03.csv", "Datum;Projekt;Strecke;km\n" + "".join(f"{d.strftime('%d.%m.%Y')};{p};{s};{k}\n" for d, p, s, k in trips),
      enc="cp1252", crlf=True)
    trip_tot = {}
    for _, p, _, k in trips: trip_tot[p] = trip_tot.get(p, D(0)) + dnum(k) * D("0.30")
    tr["s2"] = dict(
        rounding="each entry rounded UP to 0.25 h (truth.json s2 rule); Feb-file duplicates of January rows not counted again",
        intern_rows=[dict(date=x[0].isoformat(), project=x[1], phase=x[2], person=x[3], duration_text=x[4], minutes=x[5], note=x[6]) for x in intern],
        intern_marker="Notiz column starts with 'intern:'; rows sit on P-SCHULE/LPH5 so they never move the planted 93 %/88 % phases",
        phase_budget=bt, warn_planted=dict(at_93="P-LOFT/LPH3", at_88_no_warn="P-KRUEGER/LPH5"),
        monthly_report=report,
        monthly_report_billable_total=str(sum((D(r["hours_billable"]) for r in report), D(0)).quantize(C2)),
        note_report="hours_billable per person x project x month = the hours on the matching drafts; truth.json s2 per-person month totals = Σ hours_billable over projects",
        stretch=dict(travel_km_rate="0.30", travel_amount_per_project={p: str(r2(v)) for p, v in sorted(trip_tot.items())},
                     travel_rows=[dict(date=d.isoformat(), project=p, km=str(dnum(k)), amount=str(r2(dnum(k) * D('0.30')))) for d, p, _, k in trips],
                     report_filter_LPH5=[r for r in report if phase_of[r["project"]] == "LPH5"],
                     copy_draft="copy has no number, same lines, period moved by one month"))

    # ================= s3: phase tags LP2–LP5, group subtotals, summary page =================
    L3 = ctx["s3_lines"]
    tags = ["LP2" if i < 25 else "LP3" if i < 60 else "LP4" if i < 85 else "LP5" for i in range(120)]
    for i in sorted(R.sample(range(1, 119), 12)):  # a few lines logged out of phase order -> grouping must reorder
        tags[i] = R.choice(["LP2", "LP3", "LP4", "LP5"])
    w(f"{E}/s3/loft_hours.txt", inv_text("K001", "02.02.2026 - 13.03.2026", [l + (tags[i],) for i, l in enumerate(L3)]))
    lnet = [r2(D(l[1].replace(",", ".")) * D(l[3].replace(",", "."))) for l in L3]
    groups = {}
    for i, t in enumerate(tags): groups.setdefault(t, []).append(i)
    order = [i for t in sorted(groups) for i in groups[t]]
    run = []; acc = D(0)
    for i in order: acc += lnet[i]; run.append(str(acc))
    net3 = sum(lnet, D(0))
    tr["s3"] = dict(line_format="Position: desc | qty | h | rate | 19 | LPn  (6th field = phase tag)",
                    tags=tags, group_line_counts={t: len(v) for t, v in sorted(groups.items())},
                    group_subtotals={t: str(sum((lnet[i] for i in v), D(0))) for t, v in sorted(groups.items())},
                    net=str(net3), vat=str(r2(net3 * D("0.19"))), gross=str(net3 + r2(net3 * D("0.19"))),
                    grouped_order_1based=[i + 1 for i in order], running_subtotals_grouped_order=run,
                    summary_page="one row per phase LP2..LP5 = group_subtotals, then net/vat/gross; counted in 'Seite x von y'",
                    stretch=dict(pos_numbers="1..120 sequential in printed order", landscape_mediabox=[0, 0, 842, 595]))

    # ================= s4: partial correction of 2026-010, project statement (+ stretch phase fees) =================
    inv010 = [("Bauleitung Rohbau Halle 2 (A. Kessler)", "12", "h", "95,00", "19"),
              ("Bauüberwachung Terminabstimmung (M. Yıldız)", "8", "h", "62,00", "19"),
              ("Fotodokumentation Baufortschritt", "1", "Pauschal", "180,00", "19")]
    w(f"{E}/s4/rechnung_2026-010.txt", "Nummer: 2026-010\nRechnungsdatum: 26.02.2026\nStatus: ausgestellt\n"
      + inv_text("K003", "01.02.2026 - 20.02.2026", inv010))
    w(f"{E}/s4/korrektur_wunsch.txt", "Rechnung 2026-010 an Hofmann Bau: Pos. 1 waren 10 Stunden, nicht 12. Nur diese Position korrigieren,\n"
      "der Rest stimmt. Steuerberater: Korrekturrechnung mit Bezug auf 2026-010, nur die Differenz.\n")
    t010 = invoice_totals(inv010)
    phase_fee = [("LPH2", "12.600,00"), ("LPH3", "18.900,00"), ("LPH4", "6.300,00"), ("LPH5", "25.200,00"), ("LPH8", "21.000,00")]
    progress = ctx["progress"]
    w(f"{E}/s4/schule_projekt.txt", "Projekt: P-SCHULE\nHonorar gesamt netto: 84.000,00\nUSt: 19\n"
      + "".join(f"Phasenhonorar: {p} | {v}\n" for p, v in phase_fee)
      + f"Abschlag: {progress[0][0]} | {progress[0][1]} | {progress[0][2]} | bezahlt\n"
      + "Abschlag: 2026-004 | LPH3 Entwurfsplanung (Abschlag 2, falscher Betrag) | 19.800,00 | storniert durch 2026-006\n"
      + f"Abschlag: {progress[1][0]} | {progress[1][1]} | {progress[1][2]} | bezahlt\n"
      + "Storno: 2026-006 | Storno zu 2026-004 | -19.800,00 | \n"
      + f"Abschlag: {progress[2][0]} | {progress[2][1]} | {progress[2][2]} | offen\n")
    live = sum((dnum(v) for _, _, v in progress), D(0))
    assert sum((dnum(v) for _, v in phase_fee), D(0)) == D("84000.00")
    tr["s4"] = dict(
        invoice_2026_010=dict(t010, number="2026-010", client="K003"),
        partial_correction=dict(references="2026-010", line="Pos. 1 Bauleitung 12 h -> 10 h at 95,00", net="-190.00",
                                vat=str(r2(D("-190.00") * D("0.19"))), gross=str(D("-190.00") + r2(D("-190.00") * D("0.19"))),
                                corrected_effective_net=str(D(t010["net"]) - 190), note="2026-010 file/hash unchanged; correction gets its own new number"),
        project_statement=dict(fee_net="84000.00", invoiced_net_live=str(live),
                               live_documents=[n for n, _, _ in progress],
                               cancelled_shown_not_counted=[dict(number="2026-004", net="19800.00", cancelled_by="2026-006"),
                                                            dict(number="2026-006", net="-19800.00", storno_of="2026-004")],
                               remaining_net=str(D("84000.00") - live), equals_truth_json_s4_remaining_net=True),
        stretch=dict(phase_fees={p: str(dnum(v)) for p, v in phase_fee},
                     percent_examples={"60 % LPH8": str(r2(D("21000.00") * D("0.60"))), "37,5 % LPH5": str(r2(D("25200.00") * D("0.375"))),
                                       "33,3 % LPH4": str(r2(D("6300.00") * D("0.333")))},
                     storno_of_storno="refused (2026-006 is a Storno), no number burnt",
                     final_deduction_after_storno=str(live)))

    # ================= s5: bad XML matching the rejection, payment data, BT-9/20/BG-16/BG-14 =================
    city = CLIENTS[3]
    xml, _ = cii("2026-012", "20260303", ("Architekturbüro Anja Kessler", "50823", "Köln", "DE100957313"), city["name"],
                 [("Kostenschätzung nach DIN 276, Teil 1", "1", "33.33"), ("Kostenschätzung nach DIN 276, Teil 2", "1", "33.33"),
                  ("Kostenschätzung nach DIN 276, Teil 3", "1", "33.33")])
    # the old (rule v1) generator: VAT summed per line (18.99) but gross from the category VAT (99.99 + 19.00)
    xml = (xml.replace('unitCode="HUR"', 'unitCode="C62"')
              .replace("<ram:CalculatedAmount>19.00</ram:CalculatedAmount>", "<ram:CalculatedAmount>18.99</ram:CalculatedAmount>")
              .replace('<ram:TaxTotalAmount currencyID="EUR">19.00</ram:TaxTotalAmount>', '<ram:TaxTotalAmount currencyID="EUR">18.99</ram:TaxTotalAmount>')
              .replace("<ram:BuyerReference>Kessler Architektur</ram:BuyerReference>", f"<ram:BuyerReference>{city['leitweg']}</ram:BuyerReference>"))
    assert "<ram:GrandTotalAmount>118.99</ram:GrandTotalAmount>" in xml and "18.99</ram:CalculatedAmount>" in xml
    w(f"{E}/s5/2026-012.xml", xml)
    w(f"{E}/s5/ablehnung_2026-012.txt", """Prüfbericht – Ergebnis: ABGELEHNT
Dokument: 2026-012.xml   Eingang: 03.03.2026 10:42
[BR-CO-15] Fehler: Invoice total amount with VAT (BT-112) = Invoice total amount without VAT (BT-109) + Invoice total VAT amount (BT-110).
  gefunden: BT-109 = 99.99, BT-110 = 18.99, BT-112 = 118.99
[BR-S-08] Fehler: For each different value of VAT category rate (BT-119) where the VAT category code (BT-118) is "Standard rated", the VAT category taxable amount (BT-116) ... multiplied by the VAT category rate (BT-119) ... (BT-117).
  erwartet BT-117 = 19.00
Bitte korrigieren Sie die Rechnung und reichen Sie sie erneut ein.
""", enc="cp1252", crlf=True)
    w(f"{E}/s5/zahlungsdaten.txt", f"# Büro-Konfiguration Zahlungsdaten (für Rechnung und XRechnung)\nKontoinhaber = Anja Kessler\n"
      f"IBAN = {OFFICE_IBAN}\nBIC = COBADEFFXXX\nZahlungsart = Überweisung\nE-Mail = buero@kessler-architektur.example.org\n")
    tr["s5"] = dict(
        bad_xml=dict(file="s5/2026-012.xml", BT_109="99.99", BT_110="18.99", BT_112="118.99", BT_116="99.99", BT_117="18.99",
                     check_errors=[dict(rule="BR-CO-15", expected_BT_112="118.98", found_BT_112="118.99", diff="0.01"),
                                   dict(rule="BR-S-08", expected_BT_117="19.00", found_BT_117="18.99")],
                     exit_code="non-zero (errors)",
                     note="rejection text in office_enrich/s5 replaces the original, whose 'gefunden' line (99.99 + 18.99 = 118.98) did not actually break BR-CO-15"),
        payment=dict(BG_16_means_code="58", BT_84=OFFICE_IBAN, BT_86_bic="COBADEFFXXX", BT_85="Anja Kessler",
                     BT_9_rule="issue date + client payment days (city K004 = 14)", BT_9_example=dict(issue="20260504", due="20260518"),
                     BT_20="free text with the payment days / due date, must be present"),
        service_period=dict(schluss_entwurf=dict(BT_73="20250901", BT_74="20260430"),
                            inv_c=dict(BT_73="20260202", BT_74="20260202", note="single day; BT-72 delivery date 20260202 is also acceptable")),
        new_documents_check="no errors, exit 0",
        stretch=dict(BT_13="AZ 26-65-0142", BT_34=dict(value="buero@kessler-architektur.example.org", schemeID="EM"),
                     BG_24="base64 of the attached hours CSV decodes to that CSV's exact bytes (tool-produced; compare by sha256)"))

    # ================= s6: profiles, Q1 quarter folder seed =================
    q1 = [("2026-001", "2026-01-14", "K001", "Rechnung"), ("2026-002", "2026-01-21", "K002", "Rechnung"),
          ("2026-003", "2026-01-28", "K004", "Abschlag"), ("2026-004", "2026-02-02", "K004", "Abschlag"),
          ("2026-005", "2026-02-09", "K004", "Abschlag"), ("2026-006", "2026-02-10", "K004", "Storno"),
          ("2026-007", "2026-02-16", "K002", "Rechnung"), ("2026-008", "2026-02-20", "K003", "Rechnung"),
          ("2026-009", "2026-02-24", "K004", "Abschlag"), ("2026-010", "2026-02-26", "K003", "Rechnung")]
    q1 += [(n, d.isoformat(), k, "Rechnung") for n, k, d, _, _ in ctx["issued"]]
    w(f"{T}/s6_issued_2026_seed.csv", "nummer;datum;kunde;art\n" + "".join(f"{n};{d};{k};{a}\n" for n, d, k, a in q1))
    q1_docs = [n for n, d, _, _ in q1 if d <= "2026-03-31"]
    tr["s6"] = dict(
        profiles=dict(city=dict(guideline="urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0", xmp_conformance="XRECHNUNG"),
                      others=dict(guideline="urn:cen.eu:en16931:2017", xmp_conformance="EN 16931")),
        quarter_q1_2026=dict(seed="truth/s6_issued_2026_seed.csv (QA seeds the tool's archive with these)", count=len(q1_docs), documents=q1_docs,
                             not_in_q1=[n for n, d, _, _ in q1 if d > "2026-03-31"]),
        info_xmp="Title = dc:title, Producer = pdf:Producer, CreationDate = xmp:CreateDate (same instant)")

    # ================= s7: reminder interest rows, open items / aging (+ stretch statements) =================
    issued = {n: dict(client=k, date=d, gross=g, due=d + dt.timedelta(days=30)) for n, k, d, g, _ in ctx["issued"]}
    rows7 = []
    for frm, to, rate in ((dt.date(2026, 5, 28), dt.date(2026, 6, 30), D("10.27")), (dt.date(2026, 7, 1), dt.date(2026, 7, 21), D("10.52"))):
        days = (to - frm).days + 1
        rows7.append(dict(period=f"{frm.isoformat()}..{to.isoformat()}", days=days, rate=str(rate),
                          amount=str(r2(D("24990.00") * rate / 100 * days / 365))))
    sum7 = sum((D(r["amount"]) for r in rows7), D(0))
    # payments by construction (bank rows in office/s7), after the review page confirms the uncertain ones
    pay = {"2026-011": [("2026-04-03", D("2380.00"))], "2026-012": [("2026-04-14", D("118.99"))], "2026-014": [("2026-04-22", D("1880.20"))],
           "2026-015": [("2026-04-29", D("3570.00"))], "2026-016": [("2026-04-29", D("1309.00"))], "2026-013": [("2026-05-04", D("2000.00"))],
           "2026-018": [("2026-05-19", D("1547.00"))], "2026-020": [("2026-05-27", D("659.00")), ("2026-05-28", D("-64.00"))],
           "2026-019": [("2026-07-21", D("24990.00"))]}
    def open_items(asof, confirmed=True):
        res = []; buckets = {"not_due": D(0), "0-30": D(0), "31-60": D(0), "61-90": D(0), "over_90": D(0)}
        for n, iv in sorted(issued.items()):
            paid = sum((a for d, a in pay.get(n, []) if d <= asof.isoformat() and (confirmed or n not in ("2026-013", "2026-018"))), D(0))
            op = iv["gross"] - paid
            if op <= 0: continue
            od = (asof - iv["due"]).days
            b = "not_due" if od <= 0 else "0-30" if od <= 30 else "31-60" if od <= 60 else "61-90" if od <= 90 else "over_90"
            buckets[b] += op
            res.append(dict(number=n, client=iv["client"], due=iv["due"].isoformat(), days_overdue=max(od, 0), open=str(op), bucket=b))
        return dict(items=res, buckets={k: str(v.quantize(C2)) for k, v in buckets.items()}, total=str(sum(buckets.values(), D(0)).quantize(C2)))
    asof = dt.date(2026, 5, 31)
    stmt = {}
    for k in sorted({iv["client"] for iv in issued.values()}):
        bal = D(0); lines_ = []
        ev = [(iv["date"].isoformat(), "Rechnung " + n, iv["gross"]) for n, iv in issued.items() if iv["client"] == k]
        ev += [(d, "Zahlung " + n if a > 0 else "Rückzahlung " + n, -a) for n, iv in issued.items() if iv["client"] == k for d, a in pay.get(n, [])]
        for d, t, a in sorted(ev):
            if d <= asof.isoformat(): bal += a; lines_.append(dict(date=d, text=t, amount=str(a), balance=str(bal)))
        stmt[k] = dict(closing_2026_05_31=str(bal), rows=lines_)
    tr["s7"] = dict(
        reminder_2026_019=dict(invoice="2026-019", invoice_date="2026-04-27", due="2026-05-27", rows=rows7, rows_sum=str(sum7),
                               equals_truth_json_interest=True, flat_fee_row="40.00 (own row, B2B)"),
        open_items_2026_05_31=dict(open_items(asof), assumption="review page confirmed 2026-013 (partial 2000,00) and 2026-018 (Krüger, no reference); 2026-020 overpayment refunded 28.05",
                                   due_rule="due = issue + 30 days (truth/s7_issued_seed.csv faellig)",
                                   bucket_rule="days overdue = as-of − due; ≤0 not_due, 1–30, 31–60, 61–90, >90"),
        open_items_2026_05_31_if_unconfirmed=open_items(asof, confirmed=False),
        api="GET /api/open-items?asOf=2026-05-31 returns the same items/buckets as the CLI",
        stretch=dict(client_statements=stmt,
                     matched_payments_note="9 incoming credits; 2026-015+016 share one transfer -> 8 bank rows, 9 invoice links; refund row not a payment",
                     level2_fee_b2c_only=["K001", "K005"]))

    # ================= s8: dated CHF rates, Basel inputs, ZM Q2 (+ stretch AT, 0.05 rounding) =================
    rates = [("01.04.2026", "0,9431"), ("15.05.2026", "0,9467"), ("10.06.2026", "0,9512"), ("08.07.2026", "0,9488"), ("03.08.2026", "0,9455")]
    w(f"{E}/s8/kurstabelle_chf.csv", "# 1 CHF = x EUR, gültig ab (Steuerberater-Tabelle)\ngueltig_ab;eur_je_chf\n" + "".join(f"{d};{v}\n" for d, v in rates),
      enc="cp1252", crlf=True)
    basel = [("2026-06-09", "09.06.2026", [("Entwurf Umbau Wohnung, Abstimmung per Video", "12,5", "h", "148,11", "0")]),
             ("2026-06-10", "10.06.2026", [("Bauantragsplanung Basel, Pauschalhonorar", "1", "Pauschal", "7.000,00", "0")]),
             ("2026-03-31", "31.03.2026", [("Erstberatung Basel", "2", "h", "148,00", "0")])]
    for iso, ger, ls in basel:
        w(f"{E}/s8/inv_basel_{iso}.txt", f"Rechnungsdatum: {ger}\n" + inv_text("K006", ger, ls))
    def rate_for(iso):
        best = None
        for d, v in rates:
            di = dt.datetime.strptime(d, "%d.%m.%Y").date().isoformat()
            if di <= iso: best = (di, dnum(v))
        return best
    chf = {}
    for iso, _, ls in basel:
        n = sum((r2(dnum(q) * dnum(p)) for _, q, _, p, _ in ls), D(0))
        rf = rate_for(iso)
        chf[iso] = (dict(chf_net=str(n), refused=True, reason="date before the first table row (01.04.2026)") if rf is None else
                    dict(chf_net=str(n), rate_from=rf[0], rate=str(rf[1]), eur=str(r2(n * rf[1])),
                         stretch_chf_rounded_005=str((n / D("0.05")).quantize(D(1), rounding=ROUND_HALF_UP) * D("0.05")),
                         stretch_rounding_line=str((n / D("0.05")).quantize(D(1), rounding=ROUND_HALF_UP) * D("0.05") - n)))
    w(f"{E}/s8/neue_kunden_2.txt", clients_txt([
        dict(id="K008", name="Bouwbureau De Smet B.V.", street="Oudegracht 210", city="3511 NV Utrecht", country="NL", b2b="ja", vat="NL85327016B01", currency="EUR"),
        dict(id="K009", name="Planungsbüro Leitner GmbH", street="Getreidegasse 40", city="5020 Salzburg", country="AT", b2b="ja", vat="ATU99999990", currency="EUR")]))
    q2 = [("2026-021", "2026-05-06", "K007", "AE", "4800.00", ""), ("2026-022", "2026-05-08", "K001", "19", "1500.00", ""),
          ("2026-023", "2026-05-12", "K007", "AE", "2150.00", ""), ("2026-024", "2026-05-18", "K003", "19", "2200.00", ""),
          ("2026-025", "2026-05-26", "K007", "AE", "-2150.00", "Storno 2026-023"), ("2026-026", "2026-05-26", "K007", "AE", "2510.00", "ersetzt 2026-023"),
          ("2026-027", "2026-06-02", "K002", "19", "980.00", ""), ("2026-028", "2026-06-03", "K005", "19", "420.00", ""),
          ("2026-029", "2026-06-05", "K001", "7", "84.00", ""), ("2026-030", "2026-06-09", "K006", "Drittland", chf["2026-06-09"]["chf_net"], "CHF"),
          ("2026-031", "2026-06-10", "K006", "Drittland", "7000.00", "CHF"), ("2026-032", "2026-06-22", "K007", "AE", "1275.50", "")]
    hdr8 = "nummer;datum;kunde;steuer;netto;hinweis\n"
    w(f"{T}/s8_q2_seed.csv", hdr8 + "".join(";".join(r) + "\n" for r in q2))
    w(f"{T}/s8_q2_seed_stretch_at.csv", hdr8 + "2026-033;2026-06-29;K009;AE;1320.00;\n")
    zm = {}
    for n, d, k, s, v, _ in q2:
        if s == "AE": zm["NL853270164B01"] = zm.get("NL853270164B01", D(0)) + D(v)
    tr["s8"] = dict(
        rate_table="s8/kurstabelle_chf.csv (1 CHF = x EUR; row valid from its date inclusive); agrees with s8/kurse.txt rows 10.06/08.07",
        chf_invoices=chf, rate_change_day="2026-06-10 uses 0.9512 (new); 2026-06-09 uses 0.9467 (old)",
        zm_q2_2026=dict(seed="truth/s8_q2_seed.csv", rows={k: str(v) for k, v in zm.items()},
                        excluded=["K006 (CH, Drittland)", "German clients"], storno_reduces="2026-025 (-2150.00) offsets 2026-023"),
        vat_id_check=dict(pattern_NL=r"NL\d{9}B\d{2}", K007="NL853270164B01 valid", K008="NL85327016B01 malformed (8 digits) -> refused before issuing"),
        stretch=dict(zm_q2_with_at={**{k: str(v) for k, v in zm.items()}, "ATU99999990": "1320.00"}, at_seed="truth/s8_q2_seed_stretch_at.csv",
                     at_pattern=r"ATU\d{8}"))

    # ================= s9: 2026 supplement (7 %, AE, Drittland, Storno), VAT return, find queries =================
    sup_specs = [  # (date, client, kind, lines[(text, net, rate)], extra)
        ("2026-07-03", "K001", "mixed", [("Ausführungsplanung Dachgeschoss", "2400.00", "19"), ("Plotkosten Pläne A1", "126.50", "7")], {}),
        ("2026-07-15", "K007", "AE", [("Entwurfsberatung Brandschutzkonzept Lagerhalle", "1234.56", "0")], {}),
        ("2026-07-28", "K006", "CH", [("Planungsleistung Umbau Basel", "3200.00", "0")], {"Waehrung": "CHF", "Kurs": "0,9488"}),
        ("2026-08-04", "K004", "mixed", [("Objektüberwachung LPH8, Abschlag", "8000.00", "19")], {}),
        ("2026-08-12", "K002", "mixed", [("Brandschutz-Nachweis Ladenlokal", "650.00", "19"), ("Kopien Bauakte", "48.20", "7")], {}),
        ("2026-08-26", "K003", "mixed", [("Ausschreibung Trockenbau", "1980.00", "19")], {}),
        ("2026-09-02", "K003", "Storno", [("Ausschreibung Trockenbau", "-1980.00", "19")], {"Bezug": "2026-306"}),
        ("2026-09-09", "K003", "mixed", [("Ausschreibung Trockenbau (korrigiert)", "1890.00", "19")], {}),
        ("2026-09-21", "K007", "AE", [("Statikabstimmung Rotterdam", "2875.00", "0")], {}),
        ("2026-10-06", "K005", "mixed", [("Beratung Wintergarten, Brandschutzabstand", "380.00", "19"), ("Plotkosten", "22.40", "7")], {}),
        ("2026-10-20", "K006", "CH", [("Bauantrag Basel, Ergänzung", "1100.00", "0")], {"Waehrung": "CHF", "Kurs": "0,9455"}),
        ("2026-11-04", "K004", "mixed", [("Objektüberwachung LPH8, Abschlag", "6500.00", "19")], {}),
        ("2026-11-18", "K001", "mixed", [("Kostenfeststellung", "740.00", "19"), ("Fotodokumentation Druck", "35.70", "7")], {}),
        ("2026-12-02", "K007", "AE", [("Nachtrag Fassadenplanung", "980.00", "0")], {}),
    ]
    sup = []
    for i, (d, k, kind, ls, extra) in enumerate(sup_specs):
        num = f"2026-{301 + i:03d}"
        art = "Storno" if kind == "Storno" else "Rechnung"
        body = f"Nummer: {num}\nDatum: {ddmmyyyy(dt.date.fromisoformat(d))}\nArt: {art}\nKunde: {k}\n" + "".join(f"{a}: {b}\n" for a, b in extra.items())
        body += "".join(f"Position: {t} | 1 | Pauschal | {de(D(n))} | {r}\n" for t, n, r in ls)
        w(f"{E}/s9/ergaenzung_2026/{num}.txt", body)
        cats = {}
        for _, n, r in ls: cats[r] = cats.get(r, D(0)) + D(n)
        vat = sum((r2(v * D(r) / 100) for r, v in cats.items()), D(0)); net = sum(cats.values(), D(0))
        rate = dnum(extra["Kurs"]) if "Kurs" in extra else None
        sup.append(dict(num=num, date=dt.date.fromisoformat(d), client=k, art=art, kind=kind, cats=cats, net=net, vat=vat, gross=net + vat,
                        eur_net=r2(net * rate) if rate else net, text=" ".join(t for t, _, _ in ls)))
    hist = history_rows(7)
    vr = {}
    def addm(m, key, v):
        vr.setdefault(m, {k: D(0) for k in ("Kz81_base", "Kz81_tax_documents", "Kz86_base", "Kz86_tax_documents", "Kz21", "Kz45")})[key] += v
    for h in hist:
        if h["date"].year == 2026:
            m = h["date"].strftime("%Y-%m"); addm(m, "Kz81_base", h["net"]); addm(m, "Kz81_tax_documents", h["vat"])
    for s in sup:
        m = s["date"].strftime("%Y-%m")
        if s["kind"] == "AE": addm(m, "Kz21", s["net"])
        elif s["kind"] == "CH": addm(m, "Kz45", s["eur_net"])
        else:
            for r, v in s["cats"].items():
                if r == "19": addm(m, "Kz81_base", v); addm(m, "Kz81_tax_documents", r2(v * D("0.19")))
                if r == "7": addm(m, "Kz86_base", v); addm(m, "Kz86_tax_documents", r2(v * D("0.07")))
    vat_return = {m: {**{k: str(v.quantize(C2)) for k, v in f.items()}, "Kz81_tax_on_base": str(r2(f["Kz81_base"] * D("0.19"))),
                      "Kz86_tax_on_base": str(r2(f["Kz86_base"] * D("0.07")))} for m, f in sorted(vr.items())}
    allx = [dict(num=h["num"], client=h["client"], gross=h["gross"], text=h["text"], year=h["date"].year, net=h["net"]) for h in hist] + \
           [dict(num=s["num"], client=s["client"], gross=s["gross"] if s["kind"] != "CH" else s["eur_net"], text=s["text"], year=2026,
                 net=s["eur_net"]) for s in sup]
    k4 = sorted({x["gross"] for x in allx if x["client"] == "K004"})
    qa_min, qa_max = k4[len(k4) // 2], k4[len(k4) // 2 + 6]
    queries = [dict(args=f"--client K004 --min {qa_min} --max {qa_max}", f=lambda x: x["client"] == "K004" and qa_min <= x["gross"] <= qa_max),
               dict(args="--min 1234.56 --max 1234.56", f=lambda x: x["gross"] == D("1234.56")),
               dict(args="--text brandschutz", f=lambda x: "brandschutz" in x["text"].lower())]
    found = [dict(args=q["args"], numbers=sorted(x["num"] for x in allx if q["f"](x))) for q in queries]
    rev = {}
    for x in allx: rev.setdefault(x["client"], {}).setdefault(str(x["year"]), D(0)); rev[x["client"]][str(x["year"])] += x["net"]
    tr["s9"] = dict(
        supplement="office_enrich/s9/ergaenzung_2026/2026-301..314.txt continue the 5-year history (whose 2026 ends with 2026-300 in June)",
        history_replica="history_rows(7) in make_office.py reproduces --history5y index exactly (checked)",
        vat_return_by_month=vat_return,
        vat_return_rules="Kz81/86 base = Σ net per rate (Storno negative, in its own month); tax_documents = Σ per-document per-rate VAT; tax_on_base = base × rate (the form's way); "
                         "Kz21 = AE nets (K007); Kz45 = Swiss nets in EUR at the document's Kurs (K006); months 2026-01..06 come from the history, 07..12 from the supplement",
        find_queries=found, find_rules="amount = gross (EUR, CHF docs at their Kurs); min/max inclusive, decimal compare; text = case-insensitive substring over position texts; whole archive 2022–2026",
        stretch=dict(revenue_net_per_client_year={k: {y: str(v) for y, v in sorted(ys.items())} for k, ys in sorted(rev.items())}))

    # ================= s10: duplicate, booking export with incoming invoices (+ stretch skonto / credit note) =================
    src = open(f"{O}/s10/eingang/statik_ST-2026-0412.xml", "rb").read().decode("utf-8")
    dupx = src.replace('<?xml version="1.0" encoding="UTF-8"?>\n', '<?xml version="1.0" encoding="UTF-8"?>\n<!-- erneut gesendet am 02.10.2026 -->\n', 1)
    w(f"{E}/s10/eingang/Sander_Rechnung_0412_Kopie.xml", dupx)
    w(f"{E}/s9/kontenzuordnung.csv", "Art;Steuersatz;Erloeskonto;BU-Schluessel\nLeistung;19;8400;3\nLeistung;7;8300;2\n"
      "Leistung;0;8100;\nReverseCharge;0;8336;\nAusland_Drittland;0;8338;\nBank;;1200;\nDebitor;;10000;\n"
      "Eingang_Fremdleistung;19;3100;9\nEingang_Fremdleistung;7;3100;8\nEingang_Sachkosten;19;4930;9\nEingang_Sachkosten;7;4930;8\nKreditor;;70000;\n",
      enc="cp1252", crlf=True)
    w(f"{E}/s10/lieferanten.csv", "USt-IdNr;Name;Art\nDE308138373;Ingenieurbüro Statik Rheinland Sander;Eingang_Fremdleistung\n"
      "DE366342946;Elektro Fuchs Meisterbetrieb;Eingang_Fremdleistung\nDE228316088;Plotservice Ehrenfeld Druck GmbH;Eingang_Sachkosten\n"
      "DE240140601;Vermessungsbüro Kranz;Eingang_Fremdleistung\n", enc="cp1252", crlf=True)
    inc = [("ST-2026-0412", "2026-09-14", "DE308138373", "Eingang_Fremdleistung", D("4270.00")),
           ("E-77812", "2026-09-22", "DE366342946", "Eingang_Fremdleistung", D("767.00")),
           ("DR-2026-1187", "2026-09-30", "DE228316088", "Eingang_Sachkosten", D("121.60"))]
    acct = {"Eingang_Fremdleistung": "3100", "Eingang_Sachkosten": "4930"}
    brows = []
    for num, d, vid, art, net in inc:
        vat = r2(net * D("0.19"))
        brows.append(dict(belegfeld1=num, belegdatum=dt.date.fromisoformat(d).strftime("%d%m"), umsatz=str(net + vat), sh="H",
                          konto="70000", gegenkonto=acct[art], bu="9", net=str(net), input_vat=str(vat)))
    # stretch files: kept apart in eingang_extra/ so the main payables truth is not disturbed
    xk, tk = cii("VK-2026-118", "20261002", ("Vermessungsbüro Kranz", "50667", "Köln", "DE240140601"), "Architekturbüro Anja Kessler",
                 [("Amtlicher Lageplan GS Ehrenfeld, Aufmaß", "1", "1450.00")])
    xk = xk.replace("<ram:SpecifiedTradePaymentTerms>", "<ram:SpecifiedTradePaymentTerms><ram:Description>Zahlbar bis 02.11.2026 netto; "
                    "bei Zahlung bis 12.10.2026 2 % Skonto</ram:Description>", 1).replace(">20261028<", ">20261102<")
    w(f"{E}/s10/eingang_extra/kranz_VK-2026-118.xml", xk)
    xc, tc = cii("GS-77812-1", "20261005", ("Elektro Fuchs Meisterbetrieb", "50825", "Köln", "DE366342946"), "Architekturbüro Anja Kessler",
                 [("Gutschrift Stundenkorrektur zu E-77812", "1", "78.00")])
    xc = xc.replace("<ram:TypeCode>380</ram:TypeCode>", "<ram:TypeCode>381</ram:TypeCode>", 1).replace(
        "<ram:SpecifiedTradePaymentTerms>", "<ram:InvoiceReferencedDocument><ram:IssuerAssignedID>E-77812</ram:IssuerAssignedID></ram:InvoiceReferencedDocument>\n   <ram:SpecifiedTradePaymentTerms>", 1)
    w(f"{E}/s10/eingang_extra/fuchs_GS-77812-1_gutschrift.xml", xc)
    g812 = D("912.73")
    pay10 = [dict(file=f, number=n, due="2026-09-28", gross=g) for f, n, g in
             (("statik_ST-2026-0412.xml", "ST-2026-0412", "5081.30"), ("fuchs_E-77812.xml", "E-77812", "912.73"), ("Rechnung_DR-2026-1187.pdf", "DR-2026-1187", "144.70"))]
    tr["s10"] = dict(
        duplicate=dict(file="s10/eingang/Sander_Rechnung_0412_Kopie.xml", same_as="statik_ST-2026-0412.xml", key="seller VAT DE308138373 + number ST-2026-0412",
                       note="bytes differ (an XML comment line), so a file-hash check alone does not catch it"),
        payables=dict(rows=pay10, total_gross=str(sum((D(p["gross"]) for p in pay10), D(0))),
                      excluded=["fuchs_E-77901.xml (BR-CO-15 flagged)", "Sander_Rechnung_0412_Kopie.xml (duplicate)", "Rechnung_Baumarkt_Scan.pdf (image-only scan, no e-invoice XML)"]),
        booking_export_q3_2026=dict(rows=brows, row_count=len(brows), sum_umsatz=str(sum((D(b["umsatz"]) for b in brows), D(0))),
                                    sum_net=str(sum((D(b["net"]) for b in brows), D(0))), sum_input_vat=str(sum((D(b["input_vat"]) for b in brows), D(0))),
                                    left_out="E-77901 with a note (BR-CO-15)",
                                    convention="Konto = Kreditor 70000, side H (her sales: Debitor 10000 side S); Gegenkonto = expense account by supplier Art (s10/lieferanten.csv); BU 9 = 19 % Vorsteuer, 8 = 7 %"),
        stretch=dict(skonto=dict(file="eingang_extra/kranz_VK-2026-118.xml", gross=tk["gross"], skonto_date="2026-10-12",
                                 skonto_amount=str(r2(D(tk["gross"]) * D("0.02"))), pay_with_skonto=str(D(tk["gross"]) - r2(D(tk["gross"]) * D("0.02"))), net_due="2026-11-02"),
                     credit_note=dict(file="eingang_extra/fuchs_GS-77812-1_gutschrift.xml", type="381", references="E-77812", gross=tc["gross"],
                                      net_payable_fuchs_E_77812=str(g812 - D(tc["gross"]))),
                     due_next_7_days={"as_of_2026-09-21": [p["number"] for p in pay10], "as_of_2026-09-20": [],
                                      "rule": "due within [as_of, as_of+7] inclusive; main eingang/ files only"},
                     note_due_dates="all incoming files carry due date 28th of the issue month (existing generator); DR-2026-1187 is thus due 28.09 before its 30.09 issue date"))

    with open(f"{T}/enrich.json", "w", encoding="utf-8") as f: json.dump(tr, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
