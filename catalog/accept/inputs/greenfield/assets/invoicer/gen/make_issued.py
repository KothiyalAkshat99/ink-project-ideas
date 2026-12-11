#!/usr/bin/env python3
"""Issued-document files Anja brings over from the old laptop (stdlib only, deterministic, no randomness).

The s7 bank exports and the s8 EU sales list refer to invoices 2026-011..020 and 2026-021..032. They were issued
before the office folder moved into this project, so she has them as issued-document files (the same layout as
office/s4/rechnung_2026-010.txt) and asks the tool to take them over unchanged. Values = the QA seeds in
truth/s7_issued_seed.csv and truth/s8_q2_seed.csv (written by make_office.py); gross = net + round(net x rate).

Usage: python3 -I gen/make_issued.py --out samples/office
"""
import argparse
import os
from decimal import Decimal as D, ROUND_HALF_UP

S7 = [  # number, client, date, net, rate, payment days, text
    ("2026-011", "K002", "02.03.2026", "2000.00", 19, 30, "Umbau Ladenlokal Ehrenfeld, Entwurf"),
    ("2026-012", "K005", "03.03.2026", "99.99", 19, 30, "Beratung Dachausbau, Vor-Ort-Termin"),
    ("2026-013", "K001", "09.03.2026", "3499.20", 19, 30, "Dachgeschoss Hoffmann, Genehmigungsplanung"),
    ("2026-014", "K002", "16.03.2026", "1580.00", 19, 30, "Umbau Ladenlokal Ehrenfeld, Ausführungsplanung"),
    ("2026-015", "K003", "23.03.2026", "3000.00", 19, 30, "Halle 2, Bauleitung März (1)"),
    ("2026-016", "K003", "30.03.2026", "1100.00", 19, 30, "Halle 2, Bauleitung März (2)"),
    ("2026-017", "K001", "06.04.2026", "2400.00", 19, 30, "Dachgeschoss Hoffmann, Ausschreibung"),
    ("2026-018", "K002", "20.04.2026", "1300.00", 19, 30, "Umbau Ladenlokal Ehrenfeld, Vergabe"),
    ("2026-019", "K004", "27.04.2026", "21000.00", 19, 30, "Sanierung GS Ehrenfeld, Abschlag LPH 8"),
    ("2026-020", "K005", "04.05.2026", "500.00", 19, 30, "Beratung Dachausbau, Kostenschätzung"),
]
S8 = [  # number, client, date, art, net, rate, qty/unit/price override, ref, text
    ("2026-021", "K007", "06.05.2026", "Rechnung", "4800.00", 0, None, None, "Tragwerksabstimmung Wijnhaven, Mai"),
    ("2026-022", "K001", "08.05.2026", "Rechnung", "1500.00", 19, None, None, "Dachgeschoss Hoffmann, Bauüberwachung"),
    ("2026-023", "K007", "12.05.2026", "Rechnung", "2150.00", 0, None, None, "Detailplanung Fassade Wijnhaven"),
    ("2026-024", "K003", "18.05.2026", "Rechnung", "2200.00", 19, None, None, "Halle 2, Bauleitung Mai"),
    ("2026-025", "K007", "26.05.2026", "Storno", "-2150.00", 0, None, "2026-023", "Storno zu 2026-023"),
    ("2026-026", "K007", "26.05.2026", "Rechnung", "2510.00", 0, None, "2026-023", "Detailplanung Fassade Wijnhaven (ersetzt 2026-023)"),
    ("2026-027", "K002", "02.06.2026", "Rechnung", "980.00", 19, None, None, "Umbau Ladenlokal, Abnahme"),
    ("2026-028", "K005", "03.06.2026", "Rechnung", "420.00", 19, None, None, "Beratung Dachausbau, Nachtrag"),
    ("2026-029", "K001", "05.06.2026", "Rechnung", "84.00", 7, None, None, "Plotkosten Pläne A1 (Druckerei)"),
    ("2026-030", "K006", "09.06.2026", "Rechnung", "1851.38", 0, ("12,5", "h", "148,11"), None, "Umbau Wohnung Hirzbrunnen, Entwurf"),
    ("2026-031", "K006", "10.06.2026", "Rechnung", "7000.00", 0, None, None, "Umbau Wohnung Hirzbrunnen, Pauschale"),
    ("2026-032", "K007", "22.06.2026", "Rechnung", "1275.50", 0, None, None, "Abstimmung Brandschutz Wijnhaven"),
]


def de(x):
    q = D(x).quantize(D("0.01"), ROUND_HALF_UP)
    s = f"{abs(q):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if q < 0 else "") + s


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for num, k, d, net, rate, days, text in S7:
        write(os.path.join(a.out, "s7", "ausgestellt_2026-03_05", f"rechnung_{num}.txt"),
              f"Nummer: {num}\nRechnungsdatum: {d}\nStatus: ausgestellt\nArt: Rechnung\nKunde: {k}\n"
              f"Zahlungsziel: {days}\nPosition: {text} | 1 | Pauschal | {de(net)} | {rate}\n")
    for num, k, d, art, net, rate, qup, ref, text in S8:
        line = (f"Position: {text} | {qup[0]} | {qup[1]} | {qup[2]} | {rate}\n" if qup
                else f"Position: {text} | 1 | Pauschal | {de(net)} | {rate}\n")
        write(os.path.join(a.out, "s8", "ausgestellt_2026-q2", f"rechnung_{num}.txt"),
              f"Nummer: {num}\nRechnungsdatum: {d}\nStatus: ausgestellt\nArt: {art}\n"
              + (f"Bezug: {ref}\n" if ref else "") + f"Kunde: {k}\n" + line)


if __name__ == "__main__":
    main()
