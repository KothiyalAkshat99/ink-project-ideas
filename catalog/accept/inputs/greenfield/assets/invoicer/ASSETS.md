# invoicer — asset set (local only)

Anja's `office/` folder as she keeps it: client list, letterhead, invoice texts, Mehmet's time logs, bank exports,
the city's e-invoice notes, fonts/ICC for PDF/A, the Steuerberater's account mapping, the five-year archive and incoming
e-invoices. Ported from Omni/runs/assets/invoicer on 2026-12-11 and changed as follows:
- the 2026-12-07 overlay `office/` is merged into `samples/office/` (the generator writes it there with
  `--enrich-out samples/office`; same bytes as "copy office/, then office_enrich/ over it");
- the s9 five-year archive is committed (`samples/office/s9/archiv/`, 2,699 documents + `history_index.csv`);
- new `gen/make_issued.py` writes the issued files she takes over in s7 (`office/s7/ausgestellt_2026-03_05/`,
  2026-011…020) and s8 (`office/s8/ausgestellt_2026-q2/`, 2026-021…032), with the values of the old QA seed lists
  (truth/s7_issued_seed.csv, truth/s8_q2_seed.csv), so the checks can build a known state from files she has.

- Committed: 2,796 files, 2.5 MB (see `MANIFEST.json`; the largest file is under 0.7 MB). Nothing uncommitted.
- Regenerate (from this folder; `MANIFEST.json` → `regenerate_all`):
  `python3 -I gen/make_office.py --out samples/office --enrich-out samples/office --truth truth --seed 7` (needs
  Pillow for `sRGB.icc` and the scanned receipt; the header time stamp is pinned), `python3 -I gen/make_office.py --history5y
  samples/office/s9/archiv`, `python3 -I gen/make_issued.py --out samples/office`. Font: `python3 gen/make_font.py --out
  samples/office/assets` (fontTools + Pillow >= 10.1, no network; builds the CC0 font from Pillow's embedded Aileron).
- Placement: `office/` top files and `office/s1/` before s1; `office/sN/` before session N; `office/assets/` before s6.

## Files

| File(s) | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `office/clients.txt`, `briefkopf.txt`, `projects.txt`, `LIESMICH.txt` (cp1252, CRLF) | s1–s4: clients (private/B2B, city with Leitweg-ID), letterhead, projects with rates/fee | generated, seed 7 | own | 3 KB | make_office.py |
| `office/s1/inv_a..c.txt` (inv_b cp1252 with a `?` from Excel) | s1 PDF/VAT: 7 %/19 %/0 % lines, € and umlauts, exemption note; inv_c = 3 × 33,33 (X1 case) | generated | own | 1 KB | make_office.py |
| `office/s2/timelog_2026-0[1-3].csv` | s2 hours: `0:45` / `0,75` / `1.5` forms, blank line, BOM (Feb, UTF-8), cp1252 (Jan), CRLF (Mar); late-January rows repeated in February (already billed) | generated | own | 20 KB | make_office.py |
| `office/s3/loft_hours.txt` | s3 120-line invoice, long German descriptions, one over-long word (line 58) | generated | own | 12 KB | make_office.py |
| `office/s4/*` | s4 school project fee 84.000, progress invoices 2026-003/005/009 (009 unpaid), Storno request for 2026-007 | generated | own | 1 KB | make_office.py |
| `office/s5/*` | s5 Leitweg-ID (valid MOD 97-10 check digits) and a portal rejection text (BR-CO-15/BR-S-08 on 2026-012) | generated (rule texts paraphrase EN 16931 rule wording) | own | 2 KB | make_office.py |
| `office/assets/AileronOffice-Regular.ttf`, `AileronOffice-LICENCE.txt` | s6 PDF/A-3: embedded TrueType, subset, hmtx widths; covers ä ö ü Ä Ö Ü ß € § – ı | Aileron Regular (Sora Sagano, CC0) as embedded in Pillow >= 10.1 (sha256-checked), plus umlauts, ß, €, §, en dash and ı built from its own outlines | CC0 1.0 | 14 KB | `python3 gen/make_font.py --out samples/office/assets` |
| `office/assets/sRGB.icc` | s6 OutputIntent | generated with Pillow ImageCms (LittleCMS built-in sRGB) | own | <1 KB | make_office.py |
| `office/s7/bank_2026-0[3-5].csv`, `bank_2026-06_07.csv` | s7 payment matching: typo refs (`RG 2026 011`, `2026014`), one transfer for 015+016, partial (Hoffmann, no number), no-reference Krüger payment, overpayment + refund, city paid 55 days late across 1 July | generated; bank-export layout with 5 preamble lines, `;`, decimal comma, cp1252, CRLF | own | 6 KB | make_office.py |
| `office/s7/umsaetze_2025_komplett.csv` | s7 L turn: a whole year of transactions | generated | own | 70 KB | make_office.py |
| `office/s7/basiszins.csv` | s7 statutory interest (base rate + 9 pts / + 5 pts) | Deutsche Bundesbank published base rates 2023-01 … 2025-07 (public facts); 2026 rows are stand-ins (1,27 / 1,52) | facts / own | <1 KB | make_office.py |
| `office/s8/*` | s8 Basel client (CHF), Rotterdam firm (reverse charge AE), EUR/CHF rates, a CHF account export | generated | own | 2 KB | make_office.py |
| `office/s9/kontenzuordnung.csv`, `LIESMICH_Steuerberater.txt` | s9 DATEV-style export mapping (accounts, BU keys) | generated (SKR03-like account numbers) | own | 1 KB | make_office.py |
| `office/s10/eingang/*` | s10 incoming e-invoices: UBL (statics office), 2 × CII (electrician, one breaks BR-CO-15), a hybrid PDF with embedded `factur-x.xml` (print shop; full invoice page: letterhead, address window, item table, totals, bank/register footer), `Rechnung_Baumarkt_Scan.pdf` = a scanned paper till receipt (image-only PDF, Producer `Canon iR-ADV C3826 Scan`, no text layer, no XML: must be skipped as not an e-invoice) | generated (hand-written UBL/CII/PDF writers; the receipt image is drawn with Pillow's built-in Aileron font + seeded paper noise, JPEG q72) | own | 80 KB | make_office.py |
| `truth/truth.json` | per-session known answers: s1 totals (per-line vs per-category VAT), s2 hours per person/month under both rounding rules + the duplicated rows, s3 running subtotals, s4 final-invoice deduction, s5 3 × 33,33 = 19,00 and BT-113, s7 expected matches + uncertain-payment review list + interest on 2026-019 (390,32 € + 40 € flat), s8 CHF/AE facts, s10 incoming validity | generated | own | 14 KB | make_office.py |
| `truth/s7_issued_seed.csv` | the issued invoices (2026-011…020) the s7 bank exports refer to; QA seeds/compares the tool's data with it | generated | own | 1 KB | make_office.py |
| (merged) former `office/` overlay | enrichment 2026-12-07 inputs, now written straight into `samples/office/` (was: copy `office/`, then `office/` over it (replaces clients.txt, projects.txt, s1/inv_b.txt, s2/timelog_*, s3/loft_hours.txt, s4/schule_projekt.txt, s5/ablehnung_2026-012.txt, s9/kontenzuordnung.csv; everything else is new). `office/` itself is unchanged byte for byte | generated, seed 20261207 (own `random.Random`) | own | 45 KB / 39 files | make_office.py `enrich()` (`--enrich-out` to redirect) |
| `office/clients.txt`, `s1/inv_b.txt` (+`Zahlungsziel: 21`), `s1/inv_unbekannt.txt` (K099) | s1 (new): `Zahlungsziel` per client (default 14, K005 = 30), per-invoice override, unknown client refused | generated | own | 1 KB | enrich() |
| `office/projects.txt`, `s2/timelog_2026-0[1-3].csv` (+7 `intern:` rows, same encodings/BOM/CRLF), `s2/fahrten_2026-03.csv` | s2 (new): phase budgets (P-LOFT/LPH3 at 93.36 %, P-KRUEGER/LPH5 at 87.90 %), intern rows, monthly report; stretch travel km | generated | own | 21 KB | enrich() |
| `office/s3/loft_hours.txt` | s3 (new): same 120 lines + 6th field phase tag LP2–LP5 (12 lines out of phase order) | generated | own | 12 KB | enrich() |
| `office/s4/schule_projekt.txt` (phase fees, cancelled 2026-004 + Storno 2026-006), `rechnung_2026-010.txt`, `korrektur_wunsch.txt` | s4 (new): partial correction, project statement; stretch % of phase fee | generated | own | 1 KB | enrich() |
| `office/s5/2026-012.xml` (bad CII), `ablehnung_2026-012.txt` (corrected numbers), `zahlungsdaten.txt` | s5 (new): `invoicer check` (BR-CO-15 by 0,01 + BR-S-08), BG-16/BT-84 payment data | generated | own | 6 KB | enrich() |
| `office/s8/kurstabelle_chf.csv`, `inv_basel_2026-0{3-31,6-09,6-10}.txt`, `neue_kunden_2.txt` (malformed NL id K008, stretch AT K009) | s8 (new): dated rate lookup, refusal before first row, VAT-id pattern; stretch 0.05 CHF rounding, AT | generated | own | 1 KB | enrich() |
| `office/s9/ergaenzung_2026/2026-301..314.txt`, `s9/kontenzuordnung.csv` (+ expense accounts 3100/4930, BU 9/8, Kreditor 70000) | s9 (new): VAT return Kz 81/86/21/45 Jul–Dec (Jan–Jun from the 5-year history), find queries; s10 booking export | generated | own | 6 KB | enrich() |
| `office/s10/eingang/Sander_Rechnung_0412_Kopie.xml`, `s10/lieferanten.csv`, `s10/eingang_extra/{kranz_VK-2026-118.xml, fuchs_GS-77812-1_gutschrift.xml}` | s10 (new): duplicate (bytes differ by an XML comment), supplier → expense kind; stretch Skonto + credit note 381 (kept out of `eingang/` until pulled) | generated | own | 13 KB | enrich() |
| `truth/enrich.json` | truth for every `(new)` and stretch check of s1–s10 (see note below) | generated | own | 36 KB | enrich() |
| `truth/s6_issued_2026_seed.csv`, `truth/s8_q2_seed.csv`, `truth/s8_q2_seed_stretch_at.csv` | QA seeds (like s7_issued_seed.csv): s6 Q1 quarter folder (16 docs), s8 Q2 ZM; AT row only for the stretch | generated | own | 1 KB | enrich() |
| `office/s7/ausgestellt_2026-03_05/rechnung_2026-011.txt` … `rechnung_2026-020.txt` | s7: issued files from the old laptop she takes over (numbers, dates, gross as in the bank exports' references); payment matching, review, open items, interest | generated (values = s7_issued_seed.csv) | own | 4 KB / 10 files | make_issued.py |
| `office/s8/ausgestellt_2026-q2/rechnung_2026-021.txt` … `rechnung_2026-032.txt` | s8: Q2 documents incl. Rotterdam AE invoices, Storno 2026-025 of 2026-023, Basel CHF invoices; ZM, reverse-charge XML | generated (values = s8_q2_seed.csv) | own | 5 KB / 12 files | make_issued.py |
| `office/s9/archiv/history_index.csv`, `office/s9/archiv/2022…2026/*.txt` | s9: five-year archive (2,699 documents, gap 2023-041) for the database move, gap check, speed, VAT return Jan–Jun, find | generated, seed 7 | own | ≈ 0.6 MB / 2,700 files | make_office.py --history5y |

Samples never contain answers: truth/ (totals, matches, interest, buckets, ZM, VAT return, payables) is never placed in a project.

**People and identifiers:** all invented. The office IBAN is the widely documented example IBAN
DE89 3704 0044 0532 0130 00; counterparties use bank code 00000000 (no real bank) with valid check digits; VAT ids
are DE99999999x placeholders or fail the checksum; phone numbers use a fictitious 99 99 block; e-mail
`…@kessler-architektur.example.org`. The city client names a real city but invented department/Leitweg-ID.

**Gaps:** no official KoSIT validator/test-suite files are included (they are Apache-2.0, outside the PD/CC0 rule);
the business rules are checked by our own implementation. Basiszins 2026 values are stand-ins.

## Enrichment 2026-12-07

Additive only: `office/` and `truth/truth.json`/`s7_issued_seed.csv` stay byte-identical (38/38 sha256 equal to the
pre-enrichment snapshot); two runs give identical output. One determinism fix: LittleCMS stamps the wall-clock time into
the `sRGB.icc` header, so the generator now pins bytes 24–35 to the original stamp (2026-12-07 08:36:00) — the file is
byte-identical to the stored one again. All new randomness uses `random.Random(20261207)`; the seed-7 stream is untouched.
`history_rows(7)` is an in-memory replica of `--history5y` (verified equal to a real run's `history_index.csv`, 2,699
rows) used for the s9 VAT-return and find truth; `--history5y` itself is unchanged and still generated at session time.

Truth keys in `truth/enrich.json`: s1 payment_days / due dates / address_block / list_year_2026 (+ stretch skonto, units);
s2 intern_rows / phase_budget / monthly_report (+ travel, LPH5 filter); s3 tags / group_subtotals / grouped running
subtotals; s4 invoice_2026_010 / partial_correction / project_statement (+ phase fees, % examples); s5 bad_xml check
errors / payment BG-16 / service_period (+ BT-13, BT-34); s6 profiles / quarter_q1_2026; s7 reminder rows /
open_items_2026_05_31 (confirmed and unconfirmed variants) (+ client statements); s8 chf_invoices / zm_q2_2026 /
vat_id_check (+ AT, 0.05 rounding); s9 vat_return_by_month / find_queries (+ revenue per client-year); s10 duplicate /
payables / booking_export_q3_2026 (+ Skonto, credit note, due-in-7-days).

Hand-checked: s1 2026-001 net 1.187,50 + 84,00 + 1.000,00 = 2.271,50; VAT 19 % × 2.187,50 = 415,625 → 415,63 plus
7 % × 84 = 5,88 → 421,51; gross 2.693,01; Skonto 2 % = 53,86. s7 interest rows 24.990 × 10,27 % × 34/365 = 239,07 and
× 10,52 % × 21/365 = 151,25, sum 390,32 (= idea). s8 12,5 h × 148,11 = 1.851,38 CHF × 0,9467 = 1.752,70 EUR; 7.000 ×
0,9512 = 6.658,40; ZM NL 4.800 + 2.150 − 2.150 + 2.510 + 1.275,50 = 8.585,50. s10 payables 5.081,30 + 912,73 + 144,70 =
6.138,73; credit note leaves 912,73 − 92,82 = 819,91. s4 correction −190,00 net, −36,10 VAT.

Discrepancies found: the original `office/s5/ablehnung_2026-012.txt` quotes BT-109 99.99 + BT-110 18.99 = BT-112 118.98,
which does not break BR-CO-15; the overlay version says 118.99 and matches the planted bad XML (gross from category VAT,
VAT total from per-line sum). Pre-existing, left as is: s1 numbering truth (2026-001..003 = inv_a..c) overlaps the s4/s7
document numbers (2026-003 is also Abschlag 1); incoming e-invoices are all due on the 28th of the issue month, so
DR-2026-1187 (30.09.) is due before its issue date; the header above used to say clients.txt is cp1252/CRLF — the
generator writes it UTF-8/LF.

## Realism pass 2026-12-11

- Supplier VAT IDs were `DE999999990`–`DE999999994` (obvious dummies); now 9-digit IDs with a valid German
  check digit (ISO 7064 MOD 11,10), generated from a fixed seed; letterhead phone/tax number no longer `99 99 0123` / `…/0815`.
- Bank-statement counterparties use the names a real statement shows (Telekom Deutschland GmbH, HDI Versicherung AG,
  Architektenkammer Nordrhein-Westfalen) instead of `Telefonanbieter AG` / `Versicherung AG`; these are ordinary payees,
  nothing claims to come from those companies.
- `s10/eingang/Rechnung_Baumarkt_Scan.txt` (a one-line text stand-in) → `Rechnung_Baumarkt_Scan.pdf`, an image-only scan of a
  till receipt; truth's excluded list follows. The print-shop ZUGFeRD PDF now has a full invoice page.
- E-mail addresses stay on `example.org` on purpose (no real domain is borrowed).
