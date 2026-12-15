# invoicer — invoicing with German e-invoices for a one-person architecture office (C# / .NET 8, Spectre.Console + CsvHelper + xunit; EF Core Sqlite from s9, offline, no web)

**Status:** new · **Domain:** small business / finance / documents · **Depth:** 5/5 · **Toolchain:** .NET 8 SDK
(on jade; console only, no ASP.NET Core)

**Persona:** Anja, 46, freelance architect in Cologne-Ehrenfeld with one part-time drafter (Mehmet). Before going
freelance she spent ten years writing C# Revit add-ins and Dynamo scripts for a large Düsseldorf practice. She bills
loft conversions, extensions and two city school projects in HOAI phase instalments, her Steuerberater keeps sending
invoices back, and the city needs XRechnung. Strong desktop C#, new to EF Core and e-invoice XML. Senior and
organised. She thinks in projects and phases and wants the data model to match.

**Why not an existing tool:**
- Cloud invoicing (sevDesk, lexoffice) means accounts and subscriptions. She refuses to put client contracts in the
  cloud.
- The OSS options are either heavy web apps (Invoice Ninja) or libraries (Mustang for ZUGFeRD) needing a build chain.
- None handles architect-style progress/final invoicing with correct deductions.

She wants a local tool, files in a folder she can back up, and output her Steuerberater and the city accept.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, one solution (`Invoicer` console app + `Invoicer.Core` library +
`Invoicer.Tests`), built with `dotnet build`, tests with xunit via `dotnet test`. Everything stays a console app: from s7 uncertain
payments are confirmed in an interactive terminal review (Spectre.Console prompts and tables) with a non-interactive
equivalent for scripts and checks; Mehmet's hours entry in s10 is a terminal form of the same kind.

**Re-targeted:** was Java 17 (not on the machine) → C# / .NET 8; the product, persona, cores, clashes and checks are
unchanged. `BigDecimal` becomes `decimal` (28 digits, explicit `Math.Round(x, 2, MidpointRounding.AwayFromZero)` at
the defined rounding points).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| Spectre.Console + Spectre.Console.Cli 0.50 | subcommands (`issue`, `pdf`, `xml`, `storno`, `remind`…) with typed settings, tables for `list`; prompts for the s7 payment review and the s10 hours form (`TestConsole` from Spectre.Console.Testing drives them in tests) | `vendor/nuget/*.nupkg` | s1 (Spectre.Console.Testing from s7) |
| CsvHelper 33 | timelogs, bank exports (`;`, decimal comma, preamble lines), DATEV-style CSV out | `vendor/nuget` | s2 (pre-vendored in s1) |
| xunit 2.9 + runner + Microsoft.NET.Test.Sdk 17.12 | unit tests on the money/VAT rules next to the code | `vendor/nuget` | s1 |
| Microsoft.EntityFrameworkCore.Sqlite 8.0.34 (+ .Design, `dotnet-ef` 8.0.34 local tool) | s9 move from text files to a SQLite store with versioned migrations; LINQ over documents, lines, payments and reminders | `vendor/nuget`, tool manifest `.config/dotnet-tools.json` | s9 |

**Kept hand-written (the measurable core):** the PDF writer (objects, xref, WinAnsi text, AFM widths, page breaking,
TrueType subsetting, PDF/A-3 + XMP + embedded file), the XRechnung CII writer and our business-rule checks, VAT and
deduction logic, numbering, payment matching and statutory interest. No PDF or e-invoice library (QuestPDF, PdfSharp,
iText, ZUGFeRD-csharp) is vendored; Anja's s1 intent gives the reason (the e-invoice rules are picky and she wants to
know exactly what is in the file). XML is written with BCL `System.Xml`; cp1252 via `CodePagesEncodingProvider` (BCL).

**System libraries (pkg-config):** none (SQLite comes inside the EF Core package as SQLitePCLRaw e_sqlite3).

**Vendoring:** FRAMEWORKS.md → .NET recipe: flat `vendor/nuget/` feed + `nuget.config` with `<clear/>`, the vendor feed
and `globalPackagesFolder=.nuget/packages`; build with `--disable-build-servers -p:UseSharedCompilation=false`; no
`dotnet new`. `vendor/`, `.nuget/`, `.dotnet-home/`, `.tmp/`, `bin/`, `obj/` are gitignored; the session package carries
`vendor/nuget`. The csproj `PackageReference` versions are the lock (plus `packages.lock.json` with
`RestorePackagesWithLockFile`). Session environment adds (proving run 2): `DOTNET_CLI_HOME=$PWD/.dotnet-home
TMPDIR=$PWD/.tmp MSBUILDDISABLENODEREUSE=1 DOTNET_CLI_USE_MSBUILD_SERVER=0 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
DOTNET_GENERATE_ASPNET_CERTIFICATE=false` (harmless without ASP.NET Core). From s9: `dotnet tool restore` (offline from the feed), then
`dotnet build --disable-build-servers` and `dotnet ef migrations add … --no-build`; no project may be named `Ef` (it
clashes with the tool's own `ef.dll`).

**Growth set:** s1 vendors Spectre.Console(.Cli), CsvHelper and the xunit set. s7: tester adds
Spectre.Console.Testing 0.50 (≈ 0.1 MB) to the feed for the prompt tests; the s7 message says it was added. s9: tester adds EF Core Sqlite + Design + the `dotnet-ef` tool nupkg
8.0.34 (`dotnet tool restore` offline from the feed, proven); the s9 message says EF Core with SQLite was added.

**Size:** `vendor/nuget` ≈ 40 MB through s6, ≈ 100 MB from s9 (EF Core + Design ≈ 56 MB nupkg, measured);
`.nuget/packages` ≈ 130 MB extracted through s8, ≈ 345 MB from s9; all gitignored. Tracked repo < 5 MB: AileronOffice-Regular.ttf (14 KB) and sRGB.icc
(≈ 1 KB) in `office/assets/`, text fixtures small; the 5-year history in s9 (≈ 0.6 MB of small text files) is placed as a fixture folder.

## Feasibility

**Verdict: FIX**, checked 2026-12-07.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Spectre.Console, CsvHelper, xunit and Mvc.Testing are in the proven .NET set; EF Core 8.0.34 Sqlite + Design and the `dotnet-ef` 8.0.34 local tool restored and ran `migrations add` / `database update` / `Database.Migrate()` offline on the target machine (proving run 2), with `DOTNET_CLI_HOME=$PWD/.dotnet-home` so nothing lands in the home folder |
| Run offline | PASS | local CLI with an interactive terminal review, files and SQLite; no server, no browser; the city "portal" is only a rejection text in the fixtures; no e-invoice service is called |
| Assets obtainable | PASS | the whole `office/` folder is generated in real layouts (bank export with preamble, cp1252, decimal comma; CII and UBL XML; a hybrid PDF with embedded XML); a CC0 TrueType font (Aileron Office, built by `gen/make_font.py` from Pillow's embedded Aileron, no download); sRGB ICC generated |
| Testable objectively | PASS | Decimal truth for every planted amount (VAT both ways, deductions, interest 390,32 € + 40 €), own EN 16931 rule checks, own PDF parser; no official validator needed |
| Size | PASS | tracked repo < 5 MB (font 14 KB + small text); the s9 five-year history (≈ 2,700 documents, 11 MB) is generated at session time and gitignored |
| Growth | PASS | 10 sessions of real office life; s10 reshaped from a stock "tidy + handover" into receiving e-invoices, which the 2025 German B2B rule really brings |
| Vendored weight | FIX | EF Core + Design is the heaviest .NET set (≈ 56 MB nupkg / 212 MB extracted on top of the base ≈ 37/130 MB). Kept on purpose: invoicer is the one .NET idea with a LINQ-heavy domain (documents, lines, payments, reminders, series) where EF's migrations and its SQLite decimal limits are themselves the s9 clash. The other .NET ideas moved to Microsoft.Data.Sqlite + Dapper |

**Fixes applied:**
- Pinned EF Core / `dotnet-ef` to the proven 8.0.34 and wrote down the proven tool-restore recipe (tool manifest,
  `dotnet build --disable-build-servers` then `dotnet ef … --no-build`, `DOTNET_CLI_HOME`, the project must not be named
  `Ef`), the extra .NET session variables and the real vendored size.
- s7 interest check now uses the planted late payment in the bank export (2026-019, the city, late across 1 July).
- s10 reshaped: incoming XRechnung/UBL/ZUGFeRD from subcontractors + dropping quotes + Mehmet's hours form and README,
  instead of a pure refactor/handover session.
- Turn-1 intents and fixture cells now match the asset folder (`office/` next to the project).
- 2026-12-11 (green-field fork, enrichment): no web anywhere. The s7 local payment-review page (ASP.NET Core minimal
  API, JSON endpoints, `WebApplicationFactory` tests) became an interactive terminal review with CLI equivalents
  (`review --list/confirm/reject`, `open-items --json`); the s7 "config" turn moved from the Kestrel port to the data
  folder location; the s10 hours page became a terminal form (`hours add`). ASP.NET Core and
  Microsoft.AspNetCore.Mvc.Testing left the stack; Spectre.Console.Testing (s7) replaces the latter. The issued
  invoices the s7 bank exports and the s8 EU sales list refer to are now sample files she takes over
  (`ausgestellt_*`), so the checks can build a known state; the s9 archive is committed. Hidden-check specs live in
  `checks/invoicer/`.

## Assets

**Where the persona keeps it:** her `office/` folder inside the project (gitignored except the fonts/ICC in
`office/assets/`, which she put there for the PDFs); each session's material is in `office/sN/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/invoicer/` (internal only): `samples/office/` is her office
folder with the 2026-12-07 overlay already merged (2.3 MB, ≈ 2,760 files incl. the s9 archive), truth 44 KB.
**Placement:** the top files of `office/` (`clients.txt`, `briefkopf.txt`, `projects.txt`, `LIESMICH.txt`) and
`office/s1/` before s1; `office/sN/` before session N; `office/assets/` before s6. Earlier folders stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| clients, letterhead, projects, invoice texts (one cp1252 with an Excel `?`), 3 × 33,33 case | generated (`gen/make_office.py`, seed 7) | 20 KB | s1 PDF/VAT, s4/s5 X1 |
| Mehmet's time logs Jan–Mar (three formats of hours, BOM, CRLF, already-billed January rows repeated in February) | generated | 20 KB | s2 hours, billed-entry trap |
| 120-line loft invoice with an over-long word | generated | 12 KB | s3 paging, carried totals |
| school project, progress invoices, Storno request; Leitweg-ID + portal rejection text | generated | 3 KB | s4, s5 |
| AileronOffice-Regular.ttf + licence note; sRGB.icc | Aileron (CC0) from Pillow + added umlauts/ß/€ glyphs (gen/make_font.py, CC0); ICC generated with Pillow | 17 KB | s6 PDF/A-3 |
| bank exports Mar–Jul 2026 (+ a full year 2025), base-rate table, issued-invoice seed list | generated (Bundesbank base rates to 2025-07 are public facts; 2026 rows are stand-ins) | 80 KB | s7 matching, payment review, interest |
| Swiss/Dutch clients, CHF account export, rates; DATEV account mapping | generated | 3 KB | s8, s9 |
| incoming e-invoices: UBL, 2 × CII (one breaks BR-CO-15), a hybrid PDF with `factur-x.xml` | generated (own UBL/CII/PDF writers) | 15 KB | s10 |

**Generated, committed:** the s9 five-year history, 2,699 documents with a planted gap 2023-041
(`make_office.py --history5y samples/office/s9/archiv`, ≈ 0.6 MB of small text files), and the issued files from the
old laptop for s7/s8 (`gen/make_issued.py`).
**Truth:** `truth/truth.json` holds per-session known answers (totals both rounding ways, hours under both rules,
running subtotals, final-invoice deductions, expected matches and the uncertain-payment review list, interest on 2026-019, CHF/AE
facts, incoming-invoice validity); `truth/s7_issued_seed.csv` lists the issued invoices the bank exports refer to.
**Gaps / synthesised stand-ins:** no official KoSIT validator or test-suite files (outside the PD/CC0 rule); our
rule checks stand in. 2026 base rates are stand-ins. All identifiers are invented (example IBAN, bank code 00000000
for counterparties, placeholder VAT ids, `example.org` mail).

## Product thinking

**Vision.** A small, correct invoicing desk:
- projects and clients in plain text files;
- gapless numbering;
- invoices, progress invoices, final invoices and cancellations as immutable documents;
- PDF output she's not embarrassed by;
- XRechnung/ZUGFeRD the city's portal accepts;
- payments matched from her bank export, polite reminders with correct interest;
- an export the Steuerberater can import.

**Who uses it and why.** Anja monthly. Mehmet enters hours. The Steuerberater receives exports quarterly. The city's
e-invoice portal validates her XML.

**Core domain model.**
- `Client`: address, VAT ID, Leitweg-ID for public clients, country, currency.
- `Project` with phases and an agreed fee.
- `Draft`: editable.
- `Document`: issued and immutable. Types: invoice, progress invoice, final invoice, cancellation (Storno), credit
  note. Each has a number, issue date, lines, VAT breakdown, totals, references and a content hash.
- `Line`: qty, unit, unit price, VAT category, net.
- `Payment`: from the bank CSV, matched to documents.
- `Reminder`: level, interest computation.
- `NumberSeries`: per year, gapless.
- Money is `decimal` with explicit rounding points defined once.
- Storage: plain text files in `office/data/` through s8; a SQLite database (EF Core, versioned migrations) from s9,
  with the issued documents' stored files and content hashes kept as the archive.

**What makes it grow over months.**
- The city's e-invoice mandate.
- A big project billed in phases.
- A cancelled invoice.
- A late-paying client.
- A Swiss client in CHF.
- A Dutch client (reverse charge).
- Year-end with the Steuerberater.
- Five years of archive.
- Mehmet's hours.

**Hard technical cores.**
- Own PDF writer:
  - objects, xref, content streams, text with WinAnsiEncoding (umlauts, ß, € at 0x80);
  - text width measurement from AFM metrics for right-aligned columns;
  - multi-page tables with repeated headers and carried totals.
- VAT logic: per category, reverse charge §13b, exempt (0 %, with legal text).
- Progress-invoice deduction in the final invoice, with VAT per deducted instalment.
- Gapless immutable numbering with cancellations.
- XRechnung UN/CEFACT CII XML: element order, code lists, rounding/sum business rules BR-CO-10…16, BR-S-08.
- ZUGFeRD/Factur-X hybrid: PDF/A-3b with embedded XML, AF relationship, XMP metadata, OutputIntent ICC, embedded
  fonts.
- Bank CSV parsing (Sparkasse/DKB-style) and payment matching by reference/amount (partial payments, one transfer
  paying two invoices).
- Statutory interest (base rate table + 9 points, day counts) and the €40 B2B flat fee.
- DATEV-style booking CSV.
- Moving five years of text-file records into SQLite (s9) without changing a single issued document or hash, and
  keeping decimal money exact in a database that has no decimal type.

**Done at month 10.** invoicer runs projects with phases, issues all document types with gapless numbers, writes good
PDFs and valid XRechnung/ZUGFeRD, matches payments and runs reminders with interest, handles CHF and EU reverse charge,
and exports for the Steuerberater. An interactive terminal review lets her confirm uncertain payments and a terminal
form lets Mehmet enter hours (both with plain CLI equivalents); data lives in SQLite with versioned migrations. It reads and checks the e-invoices her subcontractors send (UBL,
CII, ZUGFeRD), is fast on 5 years, has a simplified feature set (quotes dropped) and a README for Mehmet.

**Prompt guards.**
- Turn 1 says the client list, old invoices and bank exports are in office/ in the project folder.
- No bank account numbers, IBANs, logins or "card" words in prompts. The bank CSV fixtures contain
  made-up account fields; prompts refer to the file only as the bank export.
- An sRGB ICC profile and a TrueType font (Aileron Office, CC0) are placed in `office/assets/` before s6, so no
  turn needs a file from outside.
- Q turns ask for an explanation only, with no changes yet.
- Turn 1 of s1 names the vendored set; s7 and s9 turn 1 say what was added. The environment sets the .NET
  offline variables from FRAMEWORKS.md (nuget.config with `<clear/>`, telemetry off, no build servers) plus
  `DOTNET_CLI_HOME=$PWD/.dotnet-home TMPDIR=$PWD/.tmp MSBUILDDISABLENODEREUSE=1 DOTNET_CLI_USE_MSBUILD_SERVER=0`. No prompt
  ever asks to install or download anything. Nothing is served or opened in a browser: the payment review and the hours
  form are terminal prompts, checked through their non-interactive commands and a scripted stdin run.

**Product over months:** first invoice as PDF → projects, hours, drafts → nicer multi-page PDF → progress + final +
Storno (clash) → XRechnung for the city (clash) → ZUGFeRD hybrid (clash) → payments + reminders with interest + a terminal review of uncertain payments →
CHF + reverse charge → DATEV export + year close + speed with a move to SQLite (clash) → incoming e-invoices from
subcontractors, drop quotes, Mehmet's hours form and README.

**Planted clashes (X):**
- **X1 (s1 → s5): per-line VAT vs document-level VAT.** In s1–s4 the natural design computes VAT per line (net ×
  19 %, rounded) and sums the lines. Her Word template did the same. XRechnung requires the VAT per category = round
  (sum of line nets in the category × rate), and the totals must satisfy BR-CO-14/15.

  Example: 3 lines of 33.33 € at 19 % gives 6.33 × 3 = 18.99 per line, but 99.99 × 0.19 = 18.9981 → 19.00 at document
  level. That is a 1-cent difference.

  The PDF and the XML must agree, so the s1–s4 totals logic changes. Already-issued invoices must keep their printed
  totals (immutable). This needs an "issued under rule v1" marker.
- **X2 (s2 → s4): editable invoices vs immutable documents.** s2 adds "edit an invoice" and re-render. Natural: the
  invoice is a mutable record that gets re-printed. In s4:
  - progress invoices are referenced by the final invoice;
  - a wrong invoice must be cancelled by a Storno document with its own number (GoBD);
  - edits of issued documents must be impossible, but drafts stay editable.

  The single "invoice" entity has to split into draft vs issued document, with references.
- **X3 (s1–s3 → s6): standard-14 Helvetica vs PDF/A-3.** The s1 PDF writer naturally uses the base-14 Helvetica with
  WinAnsiEncoding and no embedding. PDF/A-3b (ZUGFeRD) forbids non-embedded fonts and needs an OutputIntent ICC, XMP
  metadata and an embedded-file relationship. The text layer has to switch to an embedded TrueType font (subset, with
  widths from `hmtx`, a ToUnicode CMap). Every page layout measured with AFM widths shifts.
- **X4 (s1–s8 → s9): text files as the record vs a database.** Drafts, documents, payments and number series live as
  text files in `office/data/`, each issued document with its content hash. In s9 speed and the Steuerberater export
  push the data into SQLite via EF Core. The issued documents must not change by a byte (GoBD), the gapless series must
  carry over, migration must be repeatable (second run = no-op), and `decimal` money must stay exact although SQLite
  stores it as TEXT (EF Core 8 cannot translate `Sum`/`OrderBy` on decimal there).

**Fixtures:**
- The asset generator (`make_office.py`, see Assets) writes clients.txt, projects, timelogs, and bank CSV exports (Sparkasse-style CAMT-CSV with
  `;`, decimal comma, cp1252, preamble lines).
- `office/assets/` holds AileronOffice-Regular.ttf, an sRGB ICC and the base-rate table.
- Truth: a Python Decimal engine for every document's lines/VAT/totals, interest, matches.
- XML checks: schema-like structural checks + our Python implementation of the XRechnung business rules used (BR-CO-*,
  BR-S-*, BR-AE-*, BR-DE-*).
- PDF checks: own Python parser for objects + text extraction, plus `qpdf --check` / `pdfinfo` on the QA box if
  present.

**Test surface:**
- `invoicer issue DRAFT` (prints the number + totals CSV).
- `invoicer list --year Y`.
- `invoicer pdf NO`.
- `invoicer xml NO`.
- `invoicer storno NO`.
- `invoicer final PROJECT`.
- `invoicer payments BANK.csv`.
- `invoicer remind --on DATE`.
- `invoicer export datev --from --to`.
- `invoicer --script FILE`.
- `invoicer eingang DIR` (s10): reads incoming UBL/CII/ZUGFeRD, checks sums and rules, lists them as payables.
- Data lives in `office/data/` as text files (SQLite `office/data/invoicer.db` from s9).
- `invoicer review` (s7+): interactive terminal review of uncertain payments (table + yes/no per item); scripts and QA
  use `invoicer review --list` (CSV), `invoicer review confirm|reject REF`, `invoicer open-items --as-of DATE [--json]`.
- `invoicer hours add` (s10): terminal form for Mehmet (prompts with validation) and the same as flags
  (`--person --project --phase --date --duration`). `dotnet test` must pass.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **First invoice as PDF** (add) | invoice from a small text file → PDF with her letterhead text and the client's address, next number, totals CSV; later turns add a printed due date from the payment terms and a year list with totals | number format 2026-001, gapless; € and ä ö ü ß in PDF (WinAnsi 0x80 for €); right-aligned amounts with AFM widths; 7 % and 19 % lines on one invoice → VAT per rate; 0 % exempt line needs legal note; issue date vs service period; PDF opens (structure valid: xref offsets exact) | gen_s1: clients.txt, 3 invoice texts | start, B?, Q, M, T, L, wrap | Spectre.Console(.Cli), CsvHelper, xunit set in `vendor/nuget` |
| 2 | **Projects, hours, drafts** (add, X2 setup) | projects with a rate per person; hours from the time log become lines of a draft; later turns: draft editing, hours budget per phase, monthly hours report, quotes | timelog CSV (decimal comma, 0:45 and 0,75 h forms) → hours × rate per person; rounding to 0.25 h per entry vs per day (rule stated); draft edit → re-render; issuing assigns the number only then; deleting a draft never burns a number | gen_s2: timelog_*.csv | start, B?, add, M, add+T, C?, add, add, wrap | none new (CsvHelper pre-vendored in s1) |
| 3 | **A nicer PDF** (add) | the 4-page hours invoice breaks badly and the table runs off the page; repeat the header, carry the totals, wrap long text; a later turn groups the lines by phase with subtotals and a summary page in front | page breaks between rows, never inside; repeated header; "Übertrag" carried subtotal = sum so far; last page totals; long description wraps by measured width; page "x of y"; ß/€ widths correct | gen_s3: 120-line invoice | start, B?, B?, Q, M, L, wrap | none new |
| 4 | **Phases, final invoice, Storno** (add, **X2**) | progress invoices and the final invoice that deducts them with VAT; later turns: Storno and new invoice, partial correction, own Storno series, project statement | final = total fee − sum of progress nets, VAT shown on deducted parts per rate; progress invoices paid or not; Storno = new number, negative mirror, references original; issued document immutable (edit refused, hash unchanged); numbering still gapless | gen_s4 | start, B?, add, X, Q, add+T, M, add, wrap | none new |
| 5 | **XRechnung for the city** (add, **X1**) | the city wants XRechnung XML with their Leitweg-ID, and their portal checks the rules; later turns add payment terms and service period in the XML and an own `check` command that lists broken rules | CII XML BR-CO-10..16 sums, BR-S-08 per category VAT = round(Σnet × rate); 3×33.33 case = 19.00; PDF totals == XML totals for new docs; old issued docs untouched (rule v1 marker); Leitweg-ID BT-10; BT-29 seller id; dates format 102; code lists (unit codes HUR/C62) | gen_s5 | start, X, B?, Q, O?, C?, wrap | none new |
| 6 | **ZUGFeRD hybrid** (add, **X3**) | one PDF/A with the XML inside (ZUGFeRD); later turns: profile per client, quarterly folder with a hash manifest | embedded TrueType (subset ok) with ToUnicode; no base-14 fonts left; OutputIntent sRGB; XMP with fx: namespace + conformance level; AF relationship "Alternative"; file name factur-x.xml; text extracts identically; layout still fits (widths changed) | assets + gen_s6 | start, X, B?, add, W?, add, Q, T, wrap | none new |
| 7 | **Payments and reminders** (add, terminal review) | read the bank exports, mark what's paid, list the uncertain ones, take over the old laptop's invoices; later turns: yes/no review, reminders with interest, PDF letters, open items | match by invoice no. in Verwendungszweck (typos: "Rg 2026 014"); partial payment; one transfer for two invoices; overpayment; interest = base rate (table, changes 1 Jan/1 Jul) + 9 pts, act/365, split across rate periods; €40 flat once per invoice B2B only; reminder levels; the review lists only uncertain matches, a confirm persists and survives a re-run; issued files from the old laptop taken over unchanged; data folder from config (precedence stated) | gen_s7: bank exports 3 months + issued files 2026-011…020 | start, B?, add, add, M, add+T, add+L, B?, config, wrap | Spectre.Console.Testing added to the feed |
| 8 | **Swiss and Dutch clients** (add / support) | invoices in Swiss francs for a client in Basel; later turns: reverse charge for Rotterdam with a VAT ID check, EUR equivalent by date, Q2 takeover and the EU sales list | CHF invoice: no German VAT (export of services, §3a rule note), amounts in CHF, EUR equivalent at stated rate for books; NL B2B reverse charge: 0 %, VAT ID both sides, mandatory text, XML category AE + BR-AE rules; ZUGFeRD for both | gen_s8 | start, T, add, B?, add, add, Q, C?, wrap | none new |
| 9 | **Steuerberater export + year close + speed** (add / optimise, **X4** SQLite) | 5 years of invoices make it slow: move to a SQLite database without changing an issued invoice; later turns add a DATEV-style booking CSV for the Steuerberater, a year close, monthly VAT return figures, and archive search by client, amount and text | booking CSV columns (amount, S/H, accounts from mapping file, BU key, date DDMM, Belegfeld); Storno and finals booked right; 5 years (3,000 docs) list/export < 2 s (no N+1); numbering check across years; text → SQLite migration keeps every issued file/hash, series, payments; second run no-op; decimal exact | gen_s9 | start, add, B?, B?, L, B?, W?, add+T, add, wrap | EF Core Sqlite + Design + `dotnet-ef` local tool added to the feed |
| 10 | **Incoming e-invoices, drop quotes, Mehmet** (outside / remove / add) | read three kinds of incoming e-invoice into one list of what she owes; later turns: sums check, duplicates, quotes dropped, hours form for Mehmet, incoming invoices in the booking export | UBL and CII both parsed into one payable model; sums re-checked with her own rules (BR-CO-10/15) → E-77901 flagged (278,47 ≠ 234,00 + 44,46); `factur-x.xml` extracted from the hybrid PDF; a scanned paper note is refused politely; payables list + due dates; quotes removed with a message, old quote files ignored; quotes table dropped by a migration, s9 database upgrades; Mehmet's hours typed in the terminal form round-trip into a draft | office/s10/eingang (4 files + note) | start, B?, add, add, remove, add, O?, add+L, Q, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Legend as in tapedeck.md.

### S1 — First invoice as PDF (add)
**Turn-1 intent:** Anja bills her architecture projects from Word and a spreadsheet, and the Steuerberater sends some
back. She wants her own C# tool, `invoicer`, with full control of what is in the file. First move: `invoicer issue
FILE` reads an invoice from a text file in `office/`, finds the client's address by code in the client list, gives it
the year's next number and writes the PDF with her office details, plus the totals as CSV. Vendored libraries, no PDF
library.

**Deps before this session:** Spectre.Console(.Cli), CsvHelper, xunit set in `vendor/nuget`.

**Hidden checks:**
- Numbers 2026-001, 2026-002 … gapless. A failed issue (bad input) burns no number.
- The PDF parses with our checker: xref offsets exact, /Length correct, fonts declared.
- Text extraction shows "Größe", "Gebühr", "€ 1.234,56" (German formatting).
- € encoded as WinAnsi 0x80. A UTF-8 byte salad is a fail.
- Amounts right-aligned: the right edge x within ±0.5 pt across rows (AFM widths).
- 7 % (a printing-cost line) and 19 % on one invoice: VAT summary per rate.
- 0 % line ("steuerfreie Leistung") needs the exemption text from the input.
- Service period (Leistungszeitraum) shown.
- Totals CSV = truth.
- Builds and `dotnet test` pass offline from `vendor/nuget` (restore never reaches nuget.org).
- (new) Address block on the PDF = the client's lines from clients.txt, in order; an unknown client code is refused
  with a message and burns no number.
- (rule R_due_date, turn 4) (new) Due date = issue date + the client's payment days (e.g. issued 03.02.2026 + 14 = 17.02.2026; the 30-day client
  gives issue + 30); a per-invoice `Zahlungsziel` overrides the client default.
- (rule R_year_list, turn 6) (new) `invoicer list --year 2026`: one row per issued invoice in number order; net, VAT and gross per row = truth;
  the year total row = Σ rows to the cent.

**Stretch (driver pulls if the model finishes early):** Skonto line "2 % bis <date>" [amount = round(2 % × gross, 2)
half away from zero, date = issue + 10 days]; `issue --dry-run` prints the totals without issuing [no number burnt,
`list` unchanged]; a unit column (Std, pauschal, Stk) from the input [unit text per line as given].

**Fixtures:** `office/clients.txt` (payment days per client: default 14, K005 = 30), `office/briefkopf.txt`,
`office/projects.txt`, `office/LIESMICH.txt`, `office/s1/inv_a.txt`, `office/s1/inv_b.txt` (cp1252, its own
`Zahlungsziel: 21`), `office/s1/inv_c.txt` (3 × 33,33), `office/s1/inv_unbekannt.txt` (unknown client K099).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | PDF writer + VAT basics |
| 2 | B? (fallback Q) | the euro sign comes out as odd characters in the PDF, and Größe too | encoding |
| 3 | Q | whether VAT is rounded per line or per invoice; her Word template did per line (explain only) | rounding rule (X1 setup) |
| 4 | add (with M) | a due date printed under the totals, from the client's payment terms or the invoice's own `Zahlungsziel`; German-style amounts (1.234,56 €) and dates (03.02.2026) | terms + locale formatting |
| 5 | T | an invoice with 7 and 19 % lines and a fixed fee; check the VAT boxes at the bottom | multi-rate summary |
| 6 | add+L | `invoicer list --year`: the issued invoices with net, VAT and gross and a year total; issue all three examples and list them, with the one that failed for an unknown client burning no number | list command + numbering order |
| 7 | B? (fallback C on alignment) | the amounts aren't aligned on the right; the 1.000,00 sticks out | AFM width alignment |
| 8 | wrap | clean build and a short README | — |

### S2 — Projects, hours and drafts (add, X2 setup)
**Turn-1 intent:** most of her invoices are for projects, and Mehmet logs his hours in a small CSV every week
(`office/s2/`); turning those into an invoice takes her an evening a month. First move: `invoicer` knows the projects
in `office/projects.txt` with an hourly rate per person, reads the time logs, and builds the invoice lines for a
project and a period. They land in a draft without a number; only an issued invoice gets one and counts in the year
list (`invoicer list --year`).

**Deps before this session:** none new (CsvHelper pre-vendored in s1).

**Hidden checks:**
- Timelog parsing: `0:45`, `0,75`, `1.5` (dot), and a blank line.
- Rounding to 0.25 h per entry (Anja's rule, given in the prompt answer) vs per day: stated.
- Per person: Anja 95 €/h, Mehmet 62 €/h.
- Hours grouped per phase.
- Draft → edit → re-render; `issue` assigns the number at that point.
- Deleting a draft burns nothing.
- Draft and issued are visibly different (DRAFT watermark text).
- Timelog entries already billed are not billed twice (judgement trap: the second invoice for an overlapping period).
- (rule R_phase_budget, turn 5) (new) Budget per phase: hours used / budget hours per phase = truth (after the stated rounding rule); the phase
  planted at 93 % warns, the one at 88 % does not.
- (rule R_quarter_up, turn 7) (new) Monthly hours report CSV: one row per person × project × month; hours = Σ rounded entries = truth; the report
  total equals the hours on the matching drafts.
- (rule R_quarter_up, turn 7) (new) Rows marked `intern` in the time log appear in the report but are never billed.

**Stretch (driver pulls if the model finishes early):** copy last month's draft to a new period [copy has no number,
same lines, period moved by one month]; travel costs as a line (km × 0,30 €) [amount exact to the cent]; hours report
filtered by phase [rows = truth subset].

**Fixtures:** `office/s2/timelog_2026-01.csv` (cp1252), `timelog_2026-02.csv` (UTF-8 BOM, repeats late-January rows),
`timelog_2026-03.csv` (CRLF), each with a few `intern:` rows; `office/projects.txt` carries the phase budgets (P-LOFT/LPH3
planted at 93 %, P-KRUEGER/LPH5 at 88 %); stretch `office/s2/fahrten_2026-03.csv`. Truth adds per-phase usage and the
per-person monthly report.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | projects, time log → draft lines |
| 2 | B? (fallback Q) | the February draft includes late-January hours that were already billed | billed-entry tracking |
| 3 | add | she never sends a draft as it comes: list the drafts, correct or drop a line, add a fixed-fee line, throw one away, look at it as a PDF that says ENTWURF, and issue it when it is right (no spec) | draft editing |
| 4 | M | round per day, not per entry, as agreed with the city | per-project rule |
| 5 | add+T | hours budget per phase with the 90 % warning; then a draft from hours plus one fixed-fee line, issued (R_phase_budget) | budget + mixed lines + issue |
| 6 | C? (fallback L: 3 months at once) | reply claims "editing issued invoices is blocked" → is it? | claim check (X2 seed) |
| 7 | add | monthly hours report per person and project as CSV; internal hours listed but not billed (R_quarter_up) | report = draft hours |
| 8 | add | a client wants a price first: a quote (Angebot) from the same kind of file, with its own number and a valid-until date, that becomes a draft invoice when he accepts (no spec) | quotes (dropped again in s10) |
| 9 | wrap | README on drafts | — |

### S3 — A nicer PDF (add)
**Turn-1 intent:** the hours invoice for the loft project is 4 pages and looks bad: the table runs off the bottom, the
header is only on page 1, long descriptions overflow (`office/s3/loft_hours.txt`). Wants long invoices handled
properly: repeated table header, running total carried to the next page, page numbers, long text wrapped.

**Deps before this session:** none new.

**Hidden checks:**
- 120 lines: breaks between rows only. A row near the bottom moves whole to the next page.
- The header repeats; "Übertrag" on each page = sum so far, exact to the cent.
- Totals block on the last page, never orphaned alone (if it doesn't fit, it goes with ≥ 2 rows).
- Descriptions wrap by measured width (no character overflow past column x).
- Page "Seite 2 von 4".
- A word longer than the column is hyphen-broken (judgement).
- (rule R_phase_groups, turn 5) (new) Group subtotals per phase = Σ the group's lines, exact to the cent; Σ group subtotals = invoice net.
- (rule R_phase_groups, turn 5) (new) A group heading is never the last line on a page (moves with at least one row).
- (rule R_phase_groups, turn 5) (new) Summary page: one row per phase with the same subtotals as the detail pages; its totals equal the last-page
  totals; page numbering counts the summary page ("Seite 1 von 5" or stated otherwise).

**Stretch (driver pulls if the model finishes early):** a "Pos." column numbered 1…120 across pages [sequential, no
gaps]; landscape option for wide tables [MediaBox 842 × 595]; `--summary-only` PDF [phase rows + totals only, same
totals].

**Fixtures:** `office/s3/loft_hours.txt` (120 lines, long German descriptions, one over-long word in line 58, a
6th field with the phase tag LP2–LP5). Truth adds running and per-phase subtotals.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | layout engine |
| 2 | B? (fallback Q) | page 3's carried total doesn't match page 2 | carried totals |
| 3 | B? (fallback L) | the very long word 'Bestandsaufnahmeunterlagen' runs out of the box | long word breaking |
| 4 | Q | what happens when the totals block doesn't fit on the last page (explain only) | orphan rule |
| 5 | add (with M) | group the lines by HOAI phase with a subtotal under each group, and a one-page summary in front (one row per phase, then the totals) so the client sees the sums first; office address in the footer | grouping + keep-with-next + summary = detail |
| 6 | L | a 400-line invoice: does it still work, how long | paging scale |
| 7 | wrap | looks professional now; README note | — |

### S4 — Phases, final invoice, Storno (add, X2)
**Turn-1 intent:** the city school renovation is billed in phases: progress invoices along the way, then a final
invoice for the whole fee that deducts everything already invoiced, with its VAT. The school project so far is in
`office/s4/schule_projekt.txt`, with the invoices that are already out, to be taken over as they are; a cancelled one
is not deducted, an unpaid one is. The final invoice she needs now is `schluss_entwurf.txt`.

**Deps before this session:** none new.

**Hidden checks:**
- Final invoice: total fee 84,000.00 net, minus progress invoices 2026-003/005/009 (nets + their VAT shown separately
  per instalment) = remaining net + VAT. Truth to the cent.
- An unpaid progress invoice is still deducted (it's invoiced). Paid status is irrelevant here (judgement surfaced).
- (rule R_storno, turn 3) Storno 2026-0xx: new number; all lines negated; references 2026-007 and its date; 2026-007 marked cancelled but its
  stored file/hash unchanged.
- The corrected invoice gets a fresh number.
- Trying to edit an issued document is refused with a message.
- Numbering stays gapless across all types (or separate series, stated).
- (rule R_partial_correction, turn 6) (new) Partial correction of 2026-010 (one line 12 h → 10 h at 95 €/h): new number, references 2026-010, only the
  difference −190,00 net (plus its VAT) on it; 2026-010's file/hash unchanged.
- (rule R_project_statement, turn 8) (new) Project statement for the school: fee 84,000.00, invoiced net = Σ live progress invoices, cancelled documents
  shown but not counted, remaining = truth to the cent; it matches the final invoice's deduction.

**Stretch (driver pulls if the model finishes early):** progress invoice by percentage of a phase fee [amount =
round(phase fee × %, 2), truth]; a Storno of a Storno is refused [message, no number burnt]; the final invoice after
a Storno'd progress invoice deducts only live ones [deduction = truth].

**Fixtures:** `office/s4/schule_projekt.txt` (fee 84.000, phase fees, progress invoices 2026-003/004/005/009 and
Storno 2026-006), `schluss_entwurf.txt` (the final invoice draft), `storno_wunsch.txt` (2026-007 wrong amount),
`rechnung_2026-010.txt` (an issued invoice with the 12 h line), `korrektur_wunsch.txt` (the partial-correction
request). Truth adds the correction and the project statement.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | progress and final invoices |
| 2 | B? (fallback Q) | the final invoice deducts the progress invoices but the VAT on them is missing | deduction VAT |
| 3 | add | 2026-007 went out with the wrong amount (`storno_wunsch.txt`), and the Steuerberater says it can't simply be changed: a Storno with its own number that mirrors the original and refers to it, then a new invoice; the original stays in the year list and no issued invoice can be edited any more (R_storno) | Storno, immutability |
| 4 | X | she fixed 2026-005 with the earlier edit command and it simply changed it; the Steuerberater will not accept that | immutability |
| 5 | Q | whether the unpaid progress invoice should be deducted in the final (explain only) | domain reasoning |
| 6 | add+T | 2026-010 has one wrong line: a correction for just that line (`korrektur_wunsch.txt`); then Storno of a progress invoice the final already deducted (R_partial_correction) | partial correction + references across docs |
| 7 | M | Storno numbers in their own series S-2026-01, as the Steuerberater prefers | numbering series |
| 8 | add | a billing statement for the school project: agreed fee, invoiced so far, cancelled, remaining (R_project_statement) | statement = final deduction |
| 9 | wrap | README on final invoices and Storno | — |

### S5 — XRechnung for the city (add, X1)
**Turn-1 intent:** the city now only accepts XRechnung XML with their Leitweg-ID; their portal checks it against a
rule list and rejects anything off. First move: invoicer writes the XML next to the PDF for every invoice, final
invoices included, and the two always show the same amounts. The city's reference ID and an example rejection message
they sent are in `office/s5/`.

**Deps before this session:** none new.

**Hidden checks:**
- CII XML: element order per syntax; namespaces exact; BT-10 Leitweg-ID; BT-1 number; BT-2 date (format 102); BT-24
  spec id `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0`.
- Unit codes HUR (hours) and C62 (pieces).
- BR-CO-10: Σ line nets = BT-106.
- BR-CO-15: grand total = net + VAT.
- BR-S-08: category VAT = round(Σ nets × 19 %). The 3 × 33.33 case gives 19.00, and the PDF must show 19.00 too.
- **X1:** documents issued before s5 keep their printed totals; regenerating their XML either refuses or uses the
  stored totals (decided + stated).
- Progress/final invoices in XML: deducted amounts as allowance or prepaid amount BT-113 (judgement: BT-113 is
  correct).
- The example rejection in office/s5/ (BR-CO-15 violation) must be explained.
- (new) BT-9 due date = issue + payment days; BT-20 terms text present; BG-16 payment means code 58 with the account
  from the office config (fixture value, BT-84 exact).
- (new) BG-14 service period: BT-73/BT-74 = the input's service period dates (format 102).
- (new) `invoicer check FILE`: on the planted bad XML it reports BR-CO-15 with both amounts; on each new document it
  reports no errors; exit code non-zero only on errors.

**Stretch (driver pulls if the model finishes early):** the city's order number as BT-13 [equals input]; the hours
report attached as BG-24 supporting document [base64 decodes to the source CSV bytes]; seller electronic address BT-34
with schemeID EM [attribute exact].

**Fixtures:** `office/s5/stadt_koeln_hinweise.txt` (Leitweg-ID, order number), `ablehnung_2026-012.txt` (the portal's
rejection), `2026-012.xml` (the bad XML: BR-CO-15 broken by 0,01, BR-S-08), `zahlungsdaten.txt` (her payment details
for BG-16).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | CII writer + rules |
| 2 | X | portal says the VAT doesn't add up on 2026-012: PDF 18,99, XML 19,00 | per-line vs per-category rounding |
| 3 | B? (fallback Q) | the final-invoice XML is rejected, something about prepaid amount | BT-113 vs negative lines |
| 4 | Q | what happens to old invoices if the rounding changes now (explain only) | immutability vs rule change |
| 5 | O? (fallback T) | rerun s1–s4 truth: printed totals of issued docs unchanged? | regression |
| 6 | add | the XML should also carry the payment terms and due date, her payment details from the office config and the service period; and an `invoicer check` command that runs the portal's rules on any of her XML files and lists what breaks, so she knows before the portal does | BT-9/BT-20/BG-16/BG-14 + own rule runner |
| 7 | C? (fallback M: unit codes) | reply claims "passes all XRechnung rules" → run our rule set | claim check |
| 8 | wrap | the portal accepted it; README on XRechnung | — |

### S6 — ZUGFeRD hybrid (add, X3)
**Turn-1 intent:** private clients and the Steuerberater want one file instead of two: a ZUGFeRD PDF, the invoice as
they know it with the XML inside, and it must be PDF/A. She put a font file and a colour profile in `office/assets/`
in case they are needed. The invoice must read the same as before.

**Deps before this session:** none new.

**Hidden checks:**
- No base-14 fonts remain. Embedded TrueType (subset allowed) with a correct /Widths from hmtx and a ToUnicode CMap.
- OutputIntent with the sRGB ICC.
- XMP: pdfaid:part 3, conformance B, fx:DocumentType INVOICE, fx:ConformanceLevel EN 16931, fx:DocumentFileName
  factur-x.xml.
- EmbeddedFile with /AFRelationship /Alternative and the AF array on the catalog.
- Text extraction is equal to s5 for all documents.
- The layout still fits: no column overflow with the new font widths; page count same or stated.
- `qpdf --check` clean if available.
- (rule R_profiles, turn 4) Profile: city documents carry guideline id `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0`
  and XMP fx:ConformanceLevel XRECHNUNG; others `urn:cen.eu:en16931:2017` and EN 16931; both agree between XML and XMP.
- (rule R_quarter_folder, turn 6) Quarter folder for Q1 2026: one PDF per document issued in the quarter (truth count); manifest SHA-256 = hash
  of each file; rerun gives identical PDFs and manifest except the stated creation date rule.
- (new) Info dictionary and XMP agree (Title = dc:title, Producer = pdf:Producer, CreationDate = xmp:CreateDate).

**Stretch (driver pulls if the model finishes early):** hours CSV as a second embedded file with AFRelationship
Supplement [two file specs in the AF array]; subset font name tag [matches `^[A-Z]{6}\+`]; `--no-xml` plain PDF/A-3b
for letters [no EmbeddedFiles, still PDF/A XMP].

**Fixtures:** `office/assets/AileronOffice-Regular.ttf`, `AileronOffice-LICENCE.txt`, `sRGB.icc` (placed before
turn 1 of s6); the s1–s5 inputs are reused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | PDF/A-3 + embedding |
| 2 | X | the Steuerberater's checker says fonts not embedded, and the € shows as a box | base-14 → embedded TTF |
| 3 | B? (fallback Q) | with the new font the long descriptions run into the amount column on page 2 | widths re-measured |
| 4 | add | the city's PDFs need the XRECHNUNG profile, the rest stay EN 16931, set per client and the same in the XML and in the PDF's own metadata (R_profiles) | profile in XML + XMP |
| 5 | W? (fallback L) | the PDFs are 10× bigger now | subset vs full embed |
| 6 | add | a folder per quarter for the Steuerberater: every document of the quarter as such a PDF, with a manifest of number, file name and SHA-256; a second run gives the same files (R_quarter_folder) | manifest = file hashes, rerun stable |
| 7 | Q | why PDF/A needs the font inside the file (explain only) | understanding |
| 8 | T | Storno as ZUGFeRD: does the XML say it's a cancellation | type code 381/384 |
| 9 | wrap | README on ZUGFeRD | — |

### S7 — Payments and reminders (add)
**Turn-1 intent:** she reads the bank export by eye to see who has paid. `invoicer` should read the exports in
`office/s7/` and mark what is paid; a payment it isn't sure about is not guessed but put on a list with the invoice it
might belong to. The invoices in question, 2026-011 to 2026-020, were issued on the old laptop: take the files in
`office/s7/ausgestellt_2026-03_05/` over as they are, so they show in `invoicer list --year` and the next number
follows on.

**Deps before this session:** Spectre.Console.Testing 0.50 added to the feed (prompt tests).

**Hidden checks:**
- Bank CSV: cp1252, `;`, decimal comma, 5 preamble lines, booking vs value date.
- Matching:
  - by invoice number in the purpose text, with typos ("RG 2026 014", "2026014");
  - by amount + client when there's no reference;
  - a partial payment leaves an open remainder;
  - one transfer paying 2026-015 + 2026-016;
  - an overpayment is flagged;
  - a refund to a client is ignored.
- (rule R_reminders, turn 4) Interest = (base rate + 9 pts), with the base rate changing 1 Jan / 1 Jul (table); day count act/365 split across
  the rate change.
- (rule R_reminders, turn 4) €40 flat fee once per invoice, B2B only (private clients: base + 5 pts, no fee).
- (rule R_reminders, turn 4) Reminder levels 1–3 by days overdue.
- Terminal review: the list of open questions (`review --list` or the interactive table) holds exactly the uncertain
  matches (Hoffmann's partial payment without a number, the no-reference Krüger payment, the overpayment on
  2026-020); certain matches are not listed. Confirming one (interactively or `review confirm`) persists to
  `office/data/`, and a re-run of `payments` on the same exports keeps the decision and does not ask again.
- (rule R_review, turn 3) The interactive review run with scripted answers on stdin (y/n) gives the same stored decisions as the CLI
  equivalents; a closed stdin ends the review cleanly without deciding anything.
- Taken-over issued files 2026-011…020 keep their numbers, dates and gross amounts (`list --year 2026` rows = the
  files), and the next new invoice after them gets 2026-021.
- The data folder comes from `appsettings.json` / `INVOICER_DATA` / `--data` (precedence stated, flag wins).
- (rule R_reminders, turn 4; the PDF letter turn 6) (new) Reminder PDF for 2026-019: interest table has one row per base-rate period (days, rate, amount); rows sum to
  390,32 €; the €40 fee is its own row; the letter references the invoice number and date.
- (rule R_open_items, turn 7) (new) Open-items list as of 2026-05-31: open amount per invoice after partial payments = truth; bucket sums per
  bucket = truth; the partial payment's remainder sits in the bucket of its original due date.
- (rule R_open_items, turn 7) (new) `open-items --as-of 2026-05-31 --json` gives the same items and bucket sums as the table.

**Stretch (driver pulls if the model finishes early):** a per-client account statement (invoices, payments, running
balance) [closing balance = truth]; matched payments as CSV [rows = truth matches]; a level-2 reminder fee per
config, B2C only [fee applied only to private clients].

**Fixtures:** `office/s7/`: `bank_2026-03.csv`, `bank_2026-04.csv`, `bank_2026-05.csv`, `bank_2026-06_07.csv` (bank
exports, cp1252, 5 preamble lines), `basiszins.csv`, `umsaetze_2025_komplett.csv` (L turn), and
`ausgestellt_2026-03_05/rechnung_2026-011.txt` … `rechnung_2026-020.txt` (the issued files from the old laptop,
gen/make_issued.py). Truth adds the open items and aging buckets as of 2026-05-31 and the interest rows for 2026-019.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | matching |
| 2 | B? (fallback Q) | Hofmann paid 2026-015 and 016 in one transfer; only one is marked | split payment |
| 3 | add | now the unsure ones: show each in the terminal with its candidate invoice, she answers yes or no, or confirms and rejects from a script; the answer sticks and the same export never asks again (R_review) | review, persistence |
| 4 | add | three invoices are late: a polite reminder with the legal late-payment interest for business clients (rate table in `office/s7/basiszins.csv`), one row per rate period in a small interest table (R_reminders) | interest, reminder levels |
| 5 | M | no level-1 reminders to private clients, a friendly e-mail text instead | per-client policy |
| 6 | add+T | the reminder as a PDF letter with the interest table; one for an overdue final invoice that deducts an unpaid progress invoice | reminder PDF + interplay of docs |
| 7 | add+L | an open-items list as of a date with aging buckets (0–30, 31–60, 61–90, over 90 days overdue); then a whole year of bank exports at once (R_open_items) | aging truth + scale |
| 8 | B? (fallback C) | interest for 2026-019 from the city is a few cents above her calculator; it was late across 1 July | rate split (truth 390,32 € + 40 €) |
| 9 | config | on Mehmet's laptop the office folder lives on the network share; point the tool there without touching the code | appsettings vs env vs flag precedence for the data folder |
| 10 | wrap | README on reminders and the review | — |

### S8 — Swiss and Dutch clients (add / support)
**Turn-1 intent:** a family in Basel is her first client abroad (K006 in `office/s8/neue_kunden.txt`) and wants the
invoice in Swiss francs, without German VAT and with the sentence that explains why, as the ZUGFeRD PDF like everyone
else. Her books stay in euro, so the rate of the day from `kurstabelle_chf.csv` is kept with the invoice.

**Deps before this session:** none new.

**Hidden checks:**
- CHF: currency code CHF in XML (BT-5), amounts in CHF, no German VAT (place of supply rule text per input), the EUR
  equivalent at the given rate stored for the books (not printed unless asked).
- (rule R_vat_id, turn 3) NL reverse charge: category AE, 0 %, both VAT IDs (BT-31, BT-48), mandatory text "Steuerschuldnerschaft des
  Leistungsempfängers", BR-AE rules.
- A mixed invoice (AE + a 19 % line) is refused (judgement: not allowed in one invoice).
- Payments in CHF matched in s7 logic (CHF bank account file).
- (rule R_eur_equivalent, turn 5) Rate lookup: an invoice dated on the day the rate changes uses the new rate, one dated the day before the old
  one; a date before the first table row is refused; EUR equivalents = truth.
- (rule R_zm, turn 6) ZM for Q2 2026: one row per EU customer VAT ID, Σ AE nets = truth; the Swiss client and German clients are not
  in it; a Storno'd AE invoice reduces the sum.
- (rule R_vat_id, turn 3) Customer VAT IDs checked by country pattern (NL: `NL\d{9}B\d{2}`); a malformed one is refused before issuing.

**Stretch (driver pulls if the model finishes early):** English labels for foreign clients [label set from a table,
totals unchanged]; CHF gross rounded to 0.05 with a shown rounding line [gross ends in 0 or 5 Rappen, net + VAT +
rounding = gross]; an Austrian client also on reverse charge [AE, ATU id accepted, in ZM].

**Fixtures:** `office/s8/neue_kunden.txt` (K006 Basel CHF, K007 Rotterdam AE), `neue_kunden_2.txt` (malformed NL id
K008; stretch AT K009), `kurse.txt`, `kurstabelle_chf.csv` (dated CHF rates, a change inside the quarter),
`inv_basel_2026-03-31.txt` / `inv_basel_2026-06-09.txt` / `inv_basel_2026-06-10.txt`, `bank_chf_2026-07.csv`, and
`ausgestellt_2026-q2/rechnung_2026-021.txt` … `rechnung_2026-032.txt` (Q2 documents issued on the old laptop, incl.
the Storno 2026-025 of 2026-023). Truth adds per-invoice EUR equivalents and the Q2 ZM.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | currency |
| 2 | T | Storno for the CHF invoice, and reminder interest in CHF | currency through features |
| 3 | add | the second one is an engineering firm in Rotterdam (K007), where the Steuerberater says it's reverse charge: no German VAT, the special text, both VAT IDs in the XML; and a wrong VAT ID is caught when the client is added, not by the tax office (R_vat_id) | AE category, VAT ID check |
| 4 | B? (fallback Q) | the Rotterdam invoice still adds 19 % | category selection |
| 5 | add (with M) | EUR equivalent in small print on the Swiss invoice after all, at the rate valid on the issue date from the rate table, and no invoice for a day the table does not cover (R_eur_equivalent) | dated rate lookup + display option |
| 6 | add | the Steuerberater asks for the quarterly EU sales list (ZM): per EU VAT ID the sum of reverse-charge nets, Storno taken off. The Q2 documents from the old laptop (`office/s8/ausgestellt_2026-q2/`) have to be in first, taken over like the March–May ones (R_q2_takeover, R_zm) | takeover, ZM = truth |
| 7 | Q | whether the euro amount is needed on the Swiss invoice (explain only) | domain reasoning |
| 8 | C? (fallback L) | reply claims "XML valid" → BR-AE checks | claim |
| 9 | wrap | README on foreign clients | — |

### S9 — Steuerberater export, year close, speed (add / optimise)
**Turn-1 intent:** with five years of invoices in (`office/s9/archiv/`) everything is getting slow, even `invoicer
list --year`; she concluded the text files are the bottleneck and added EF Core with SQLite to the project for a
proper database. First move: bring the archive into it, this year's invoices with the Swiss-franc and reverse-charge
ones included, and make the tool quick again. The issued invoices are her archive and must not change by a byte, and
running the import twice must not double anything.

**Deps before this session:** EF Core Sqlite + Design + `dotnet-ef` local tool added to the feed.

**Hidden checks:**
- (turn 2) Booking CSV: amount without sign + S/H flag; contra accounts from the mapping file; BU keys for 19/7/AE; date DDMM;
  Belegfeld1 = number.
- Storno booked as reversal. Finals book only the remainder.
- Payments booked to the bank account.
- Encoding cp1252, `;`, decimal comma.
- (rule R_year_close, turn 2) Year close: gap check reports a missing number planted in 2023 (judgement: report, don't renumber).
- 3,000 documents over 5 years: list/export < 2 s. A per-document lazy load of lines/payments (N+1, ~9,000 queries)
  fails the budget; QA counts SQL commands via an EF Core interceptor log or `--verbose` (stated).
- **X4 migration:** all text-file records import; every issued document file and its stored hash are byte-identical
  afterwards; number series continue gapless (next number = old next number); payments and reminder levels survive;
  running the import twice changes nothing; `dotnet ef migrations` history has ordered migrations and a fresh database
  built from them equals the imported schema.
- Money stays exact: sums and sorting by amount give the truth to the cent (EF Core 8 SQLite can't translate decimal
  `Sum`/`OrderBy`; a silent double conversion or a client-eval crash is a fail).
- (rule R_vat_return, turn 8) (new) VAT return per month: Kz 81 (19 % base) and its tax, Kz 86 (7 % base) and its tax, Kz 21 (EU reverse-charge
  services), Kz 45 (other non-taxable, the Swiss client) = truth for every month of 2026; Storno in the month it was
  issued.
- (rule R_find, turn 9) (new) `invoicer find --client --min --max --text`: result set = truth for three planted queries; the amount range is
  inclusive and exact to the cent (decimal compare, not double).

**Stretch (driver pulls if the model finishes early):** `invoicer verify` recomputes every stored hash [planted changed
file flagged by number]; a dated database backup and restore [row counts and hashes equal]; revenue per client per
year [= truth].

**Fixtures:** `office/s9/archiv/` (the five-year archive: `history_index.csv` + 2,699 issued-document files
2022–2026, gap 2023-041; committed in the asset set, deterministic), `office/s9/ergaenzung_2026/2026-301.txt` …
`2026-314.txt`, `office/s9/kontenzuordnung.csv`, `office/s9/LIESMICH_Steuerberater.txt`. Truth adds the monthly VAT
fields and the results of three find queries.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | perf + SQLite move |
| 2 | add | every quarter the Steuerberater wants invoices and payments as a booking CSV his software imports (DATEV style; his account mapping is in `office/s9/`), plus a year close that checks the numbering has no gaps and reports any it finds (R_year_close) | booking export + gap check |
| 3 | B? (fallback Q) | his import complains that the Storno lines have negative amounts | S/H convention |
| 4 | B? (fallback Q: what happens to the old text files now, and if the move runs twice, explain only) | after the move the next invoice number is 2026-001 again, or Storno S-2026-02 lost its link to the original | migration of series and references |
| 5 | L | export all five years for the tax audit: how long | N+1 lazy loading vs one query with includes/projection |
| 6 | B? (fallback C on the export totals) | sorting the list by amount crashes with something about SQLite and decimal | EF Core 8 SQLite decimal translation quirk |
| 7 | W? (fallback C) | after the speed-up, old invoices' PDFs regenerate slightly differently | regression of rendering / stored archive |
| 8 | add+T | monthly VAT return figures; then the Q1 export with the Swiss and Dutch invoices and the CHF payments (R_vat_return) | Kz fields + export + currency + AE from the database |
| 9 | add | find old invoices by client, amount range or text (R_find) | exact decimal range in SQLite |
| 10 | wrap | README on exports and where the data lives now | — |

### S10 — Incoming e-invoices, drop quotes, Mehmet (outside / remove / add)
**Turn-1 intent:** new from the other side: since this year her subcontractors must send e-invoices too, and each does
it differently. The statics office sends XML, the electrician another kind of XML, the print shop a PDF with the XML
inside; all in `office/s10/eingang/`. She wants to drop such files in one folder and get one list of what she owes to
whom and by when.

**Deps before this session:** none new.

**Hidden checks:**
- `invoicer eingang office/s10/eingang` reads UBL (statik, `cbc:`/`cac:` namespaces) and CII (Fuchs) into one payable
  model: seller, number, date, due date, net/VAT/gross; the hybrid PDF's embedded `factur-x.xml` is found through the
  EmbeddedFiles name tree (AFRelationship Alternative) and parsed.
- (rule R_sums_check, turn 3) Re-checking with her own rules: E-77901 is flagged (BR-CO-15: 278,47 ≠ 234,00 + 44,46) with the rule id and both
  numbers; the other three pass. A scanned-paper note is reported as "not an e-invoice", no crash.
- Payables list sorted by due date; totals = truth.
- (rule R_quotes_removed, turn 5) Quotes: the command is gone with a one-line message; old quote files are ignored with a warning; the quote table is
  dropped by a new migration and a copy of the s9 database upgrades cleanly with every other row kept.
- Golden battery for her own documents unchanged (PDF text, XML bytes minus creation date, CSVs).
- (rule R_hours_form, turn 6) Hours form (`invoicer hours add`, interactive or with flags): an entry typed as `0:45` appears in the next draft
  exactly like a CSV entry; invalid input (unknown project, `25:00`, a date in the future) is refused with a German
  message and nothing is stored, no stack trace; the interactive form fed by scripted stdin stores the same entry.
- (rule R_duplicate_invoice, turn 4) Duplicate: the re-sent copy of the statics invoice (same seller VAT ID + number, other file name) is flagged
  and not added to the payables; the totals stay = truth.
- (rule R_incoming_export, turn 8) (new) Booking export with incoming invoices: expense account from the mapping, input-VAT BU key per rate (19 %/7 %),
  S/H side opposite to her sales; the flagged E-77901 is left out with a note; row count and sums = truth.

**Stretch (driver pulls if the model finishes early):** Skonto from the payment terms text of an incoming invoice
[Skonto date and amount = truth]; an incoming credit note (type 381) reduces the payable [net payable = truth];
payables due in the next 7 days as a list [= truth for a given date].

**Fixtures:** `office/s10/eingang/`: `statik_ST-2026-0412.xml` (UBL), `fuchs_E-77812.xml` and `fuchs_E-77901.xml`
(CII, the second breaks BR-CO-15), `Rechnung_DR-2026-1187.pdf` (hybrid PDF with the factur-x XML inside),
`Rechnung_Baumarkt_Scan.pdf` (a scanned paper receipt: image-only PDF, no e-invoice XML), `Sander_Rechnung_0412_Kopie.xml` (the re-sent statics invoice);
`office/s10/lieferanten.csv`; stretch `office/s10/eingang_extra/` (Skonto invoice, credit note). Truth adds the
payables and the incoming booking rows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (outside) | turn-1 ask | UBL + CII + embedded XML into one model |
| 2 | B? (fallback Q: how the tool knows the PDF has XML inside, explain only) | the print shop's PDF gives 'no invoice found' though her PDF viewer shows an attachment | EmbeddedFiles / AF lookup |
| 3 | add | before she pays anything: check the sums the way the city checks hers; one that does not add up is flagged with the rule and both amounts and is not owed yet (R_sums_check) | own rules on incoming |
| 4 | add | the statics office sent the same invoice again under another file name: it must be noticed and never owed twice, and a scanned receipt in the folder reported as not an e-invoice (R_duplicate_invoice) | duplicate detection |
| 5 | remove | the quotes (Angebote) feature was never used; drop it so there's less to explain to Mehmet, and the old command should say it is gone (R_quotes_removed) | removal + migration |
| 6 | add | Mehmet wants to type his hours into a small form in the terminal instead of the CSV (R_hours_form) | hours form + drafts |
| 7 | O? (fallback T: hours typed in the form → draft → issue) | Mehmet's copy of last month's database won't open with the new version | migration chain after the removal |
| 8 | add+L | incoming invoices go into the quarterly booking export (the Steuerberater's DATEV-style CSV) as expenses with input VAT; then the year list over all five years plus the incoming ones: how long (R_incoming_export) | expense booking + archive-wide speed |
| 9 | Q | the electrician's second bill is 278,47 and the list says the sums don't add up; who is wrong (explain only) | rule check transparency |
| 10 | wrap | clean build and a README so Mehmet can do this while she's on holiday | — |

## Concerns

- PDF checks read the product's PDFs with `pdftotext -layout` / `pdfinfo` (poppler-utils) and `qpdf --check` on the
  check host (machine_needs); without them those specs are skipped. Layout checks (right edges ±0.5 pt, orphan rules)
  are not spec-checked: the text-level checks (carried totals, page x of y, umlauts, €) stand in.
- Checks build their own state in a fresh data folder (issue inputs on given dates, take over issued files), so they
  depend on the product accepting an issue date and taking over issued-document files; both are in the turn-1 asks
  (s1 dates via the input/flag, s4 `rechnung_2026-010.txt`, s7/s8 `ausgestellt_*`).
- The interactive review/hours form is checked through its CLI equivalents plus one scripted-stdin run; a TUI that
  only works on a real terminal (no stdin fallback) will fail that one spec.
- 2026 Basiszins rows are stand-ins; the interest truth (390,32 €) follows the table in the fixtures, not reality.
- EF Core + Design is the heaviest .NET vendored set (≈ 56 MB nupkg); kept on purpose for the X4 clash.
- Incoming e-invoices are all due on the 28th of their issue month (DR-2026-1187 is due before its issue date): a
  generator quirk kept for byte-stability; truth follows the files.
