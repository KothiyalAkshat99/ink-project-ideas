# adtrack — airworthiness directive compliance tracker for a small turboprop fleet (C# 12 / .NET 8, xUnit + CsvHelper from s1, YamlDotNet from s2, Spectre.Console from s4, Microsoft.Data.Sqlite from s9, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#15`, audit verdict PASS) · **Domain:**
aviation continuing airworthiness / technical records · **Depth:** 4/5 · **Card id:** `adtrack`

**Persona:** Ifeoma Hartley, 41, technical records engineer in the continuing-airworthiness office of a fictional
cargo feeder operator flying ten Cessna 208B Grand Caravans (fleet numbers CV01–CV10, PT6A-114A engines, Hartzell
propellers). The AD status list is a spreadsheet; at the last audit the inspector found two errors in it, and the
quality manager now wants every compliance entry backed by evidence. Before records she wrote the maintenance planning
department's small C# tools. She has transcribed each applicable FAA AD into a YAML file in her own layout from the
Federal Register text. Careful, literal about paragraph numbers, and she wants every next-due figure traceable to a log
line or a work card. The time is spring 2015.

**Framing:** a records and planning tool. It never decides release to service; it says what the records show.

**Why not an existing tool:** CAMO/MRO suites are priced for airlines; the spreadsheet cannot follow a component from
one aircraft to another, track hours, landings and dates together, or keep a frozen status per audit date.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK; solution `AdTrack.sln` with `AdTrack.Core`, `AdTrack.Cli` (console app
`adtrack`), `AdTrack.Tests` (xUnit). NuGet restores from a local folder `packages/` only.

| Library | Why (one line) | From |
|---|---|---|
| CsvHelper 33.0.1 | fleet files, monthly flight logs, compliance files | s1 |
| xunit 2.9.2 + xunit.runner.visualstudio 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| YamlDotNet 16.2.1 | her AD transcriptions | s2 |
| Spectre.Console 0.49.1 | the due-list screen | s4 |
| Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.10) | the imported history and review state | s9 |

**Kept hand-written (the measurable core):** utilisation totals by date, engine and component hours/landings by
installation history, applicability (model, serial ranges, part numbers, engine model, bolt lot), next-due by hours,
landings or date (first or later of several), repetitive intervals and terminating actions, supersession with credit,
the 90-day projection, the review list, the migration discrepancy rules, the audit package.

**System libraries:** none. **Size:** packages ≈ 40 MB, bin/obj ≈ 60 MB; her files 0.6 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK with a local NuGet folder |
| Run offline | PASS | CSV/YAML in, text and CSV out |
| Assets obtainable | PASS | **real** FAA ADs 2004-08-17, 2004-17-01, 2006-01-11R1, 2007-10-15, 2008-13-06, 2009-10-14, 2009-15-05, 2014-17-08, 2014-17-08R1 from the Federal Register API (public domain); fleet, logs and records synthetic |
| Testable objectively | PASS | next-due hours/landings, AD lists, record ids, discrepancy lines, package files |
| Size | PASS | ≈ 0.6 MB |
| Growth | PASS | fleet → ADs → compliance → due list → component transfer → supersession → forecasting → evidence rule → migration → audit package |

## Assets

**Where the persona keeps it:** `records/` (fleet/, flight_logs/, ads/, faa/, compliance/, notes/) and
`old_records/` (spreadsheet export and work card transcription). **Local set:** `assets/adtrack/`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `records/faa/AD_*.txt` (9 AD extracts) | **real**, Federal Register (public domain), FAA contacts omitted | 80 KB | s2–s10 |
| `records/ads/AD_*.yaml` | her transcriptions of the real ADs (applicability, paragraphs, thresholds, supersession, credit) | 20 KB | s2 (R1 in s6) |
| `records/fleet/aircraft.csv`, `engines.csv`, `propellers.csv`, `components.csv`, `installs.csv` | synthetic | 4 KB | s1–s2 |
| `records/flight_logs/flight_log_2012-01.csv` … `2015-03.csv` (three tech log pages entered twice) | synthetic | 380 KB | s1 |
| `records/compliance/compliance.csv` (79 records, six remark-only) | synthetic | 10 KB | s3 |
| `records/flight_logs/flight_log_2015-04.csv`, `fleet/installs_2015-04.csv`, `compliance/compliance_2015-04.csv`, `notes/engine_change_2015-04.txt` | synthetic | 12 KB | s5 |
| `records/ads/AD_2014-17-08R1.yaml`, logs and records for May–June | real AD + synthetic | 25 KB | s6 |
| `records/fleet/*_added_2015-06.csv`, `compliance/transfer_CV11_CV12.csv`, `notes/acquisition_CV11_CV12.txt` | synthetic | 3 KB | s7 |
| `records/notes/qm_compliance_evidence.txt` | synthetic | 1 KB | s8 |
| `old_records/AD_status_list_2014-12.csv` (74 lines), `work_cards_2003-2014.csv` (114 cards) | synthetic | 14 KB | s9 |
| `records/notes/audit_layout.txt` | synthetic (the inspectors' column list) | 1 KB | s10 |
| `check_inputs/broken_log/` | synthetic, never staged | 1 KB | s1 |
| `truth/adtrack.json` | reference calculation in `gen/build_all.py` | 60 KB | all |

## Product thinking

**Vision.** One place where every AD paragraph on every aircraft, engine and life-tracked part has a status, a next due
and the evidence behind it, as of any date.

**Who uses it and why.** Ifeoma updates records daily; planning reads the 60-day due list; the quality manager signs
off the review list; inspectors receive the audit package.

**Core domain model.** `Aircraft`, `Engine`, `Propeller`, `Component` (P/N, serial), `Installation` (dated),
`LogEntry` (tech log page), `Ad` with `Requirement` (paragraph, one-time/repetitive/on-condition, thresholds,
repeat, terminates, applies-if), `ComplianceRecord` (item, AD, paragraph, values at the time, method, reference),
`DueItem` (status, next due, projected date).

**Hard technical cores.** Values as of a date from logs plus installation history; per-item counters (engine hours,
bellcrank landings) that move with the part; first-due vs repeat; credit across superseding ADs; projections with
short histories; separating evidence from remarks; reconciling three sources (spreadsheet, cards, logs); deterministic
dated packages.

**Done at month 10.** A trusted daily status and due list, the history migrated with signed-off discrepancies, and an
audit package the inspectors accept.

**Prompt guards.** Files only; dates as `YYYY-MM-DD`; no release-to-service wording. Prompts quote what Ifeoma sees (a
log line, a card, the AD paragraph, the inspector's request), never truth values.

**Planted clashes (X):**
- **X1 (s3 → s8): remarks as compliance.** In s3 she accepts remark-only records ("the status list did it that way");
  in s8 the revised General Maintenance Manual (records chapter aligned with 14 CFR 135.439(a)(2)) removes that.
- **X2 (s3 → s5): compliance tied to the aircraft.** Records carry the fleet number where the work was done; s5's
  engine change shows compliance must follow the engine.
- **X3 (s4 → s7): projection inside the view.** The 60-day list is the first place that projects; two aircraft with
  short histories in s7 force one forecasting service.

**Test surface (GUESSES until built):** `adtrack fleet|ads|status|due|tui|review|migrate|audit --data DIR --as-of
DATE ...`; `dotnet test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Fleet, engines, flight logs** (add) | AD status spreadsheet replaced by her own tool; first each aircraft's hours and landings as of a date from the monthly logs | CV01 totals; duplicate tech log pages counted once; engine hours | `records/fleet/`, `records/flight_logs/` (to 2015-03) | B page twice, add engine hours, add log pages behind a total, Q installs | CsvHelper, xunit |
| 2 | **ADs and applicability** (add) | read her AD YAML; applicable ADs per aircraft and installed parts | CV06 list; CV09 no CT blade AD; CV02 strut AD | `records/ads/` (8 ADs), `records/faa/` | B serial ranges, B P/N exceptions | YamlDotNet |
| 3 | **Compliance and next due** (add, X1/X2 planted) | compliance records; next due by hours/landings/date | CV04 BSI 7775.2 h; bellcrank landings; CV05 overdue; remarks count | `records/compliance/compliance.csv` | B repeat from last, Q remark rows | none new |
| 4 | **The 60-day due list and its screen** (add, X3) | due list with projection from the last 90 days; Spectre screen | 4 items; BC4173 ~22 May | none new | add colour by margin, Q projection | Spectre.Console |
| 5 | **Compliance follows the engine** (fix) | April engine change CV03 → CV07 | CV07 BSI 7573.8 from PCE-PC1203's record; CV03 spare exempt | April logs, installs, records, note | B records stay with aircraft | none new |
| 6 | **Superseding ADs and credit** (support) | AD 2014-17-08R1 effective 5 June | credit; CV05 blades exempt; R1 replaces original | `AD_2014-17-08R1.yaml`, May–June files | B both listed, B no credit | none new |
| 7 | **One forecasting service, two more aircraft** (refactor) | CV11/CV12 join 10 June; projections everywhere from one service | CV12 lot 224 bolts; short-history projection; 31 March list unchanged | `*_added_2015-06.csv`, transfer records, note | O due list moved, L 0 days | none new |
| 8 | **Remarks are not compliance** (remove, X1) | GMM rev 12: method + reference required; remark-only rows to review | 6 records on review; CV06 2008-13-06 not done | `notes/qm_compliance_evidence.txt` | M sign-off flow | none new |
| 9 | **Three years of old records** (support) | import spreadsheet + cards; discrepancy list | 7 discrepancies; 2003-21-04 mapped | `old_records/` | B dates dd/mm/yyyy, B thousands separators | Microsoft.Data.Sqlite |
| 10 | **The inspector's audit package** (support) | package per audit date in the inspectors' layout, frozen | files and columns; March package without later facts | `notes/audit_layout.txt` | B regenerated differently, Q sort order | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Fleet, engines, flight logs (add)
**Turn-1 intent:** Ifeoma is building `adtrack`, her own .NET command-line tool, to replace the spreadsheet that holds
the fleet's AD status list: the last audit found two errors in it, and the quality manager now wants every entry
backed by evidence. Everything in it will rest on hours and landings, so the first step is a .NET solution (core, CLI,
xUnit tests; NuGet from the local `packages/` folder) that reads `records/fleet/aircraft.csv` (hours and landings at 1
January 2012) and the monthly flight logs and prints each aircraft's total hours and landings as of a date.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2 (+ runner, Test.Sdk).

**Hidden checks:** CV01 23 849.8 h / 33 577 landings on 31 March 2015; CV06 and CV09 not inflated by pages entered
twice; (rule, turn 3) engine hours for PCE-PC1203 and PCE-PC1129.

**Fixtures:** `records/fleet/aircraft.csv`, `engines.csv`, `propellers.csv`, `components.csv`, `installs.csv`,
`records/flight_logs/flight_log_2012-01.csv` … `2015-03.csv`. Check-only `check_inputs/broken_log/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | totals |
| 2 | B? | a tech log page appears twice in February | dedupe by page |
| 3 | add | each engine's hours too, from its starting figure and the aircraft it is fitted to (`engines.csv`) | installs |
| 4 | add | show where a total comes from: for one aircraft between two dates, the tech log pages with their hours and landings | traceability (no spec) |
| 5 | Q | spare engine at the shop (explain only) | model |

### S2 — ADs and applicability (add)
**Turn-1 intent:** read her AD files (`records/ads/`, transcribed from the Federal Register texts in `records/faa/`):
which ADs apply to each aircraft and to its engine, propeller and bellcranks, by model, serial ranges, part numbers,
engine model and bolt lot.

**Hidden checks:** CV06 gets six ADs; CV09 gets neither the CT blade AD (single crystal blades) nor serial-range ADs;
CV02 gets 2004-08-17; nobody gets 2009-10-14.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | applicability |
| 2 | B? | 208B1216 outside a range written as single serials and ranges | ranges |
| 3 | add | paragraph-level conditions (engine model, P/N) | requirements |

### S3 — Compliance and next due (add, X1 + X2 planted)
**Turn-1 intent:** her compliance file (`records/compliance/compliance.csv`): status per applicable AD paragraph,
last done, next due in hours, landings or date (whichever first), repetitive items from the last record, per-item
counters for engines (hours) and bellcranks (landings). An AD older than the logs with no record at all is overdue.
Some rows carry only a remark ("C/W per status list"): count them as done, the way the old status list did.

**Hidden checks:** CV04's engine BSI due at 7 775.2 engine hours; CV07 bellcrank inspections at the right landings;
CV02's left bellcrank against 7 000 landings; CV05 2009-15-05 overdue.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | next due |
| 2 | B? | BSI due counted from the effective date instead of the last BSI | repeat |
| 3 | Q | how a remark-only row shows on the status, next to a row with a work order (explain only) | remarks |
| 4 | Q | as-of date and records after it (explain only) | time |

### S4 — The 60-day due list and its screen (add, X3)
**Turn-1 intent:** planning wants a due list for the next 60 days, overdue first, with a projected date from each
aircraft's average hours and landings over the last 90 days; and a Spectre.Console screen coloured by margin.

**Hidden checks:** CV04 engine BSI, CV02 left bellcrank life, CV07 bellcrank inspection, CV05 bridle cables; nothing
from 2017; the bellcrank projected about 22 May.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | projection |
| 2 | add | screen, colour by margin | TUI |
| 3 | B? | items due by date only never projected | whichever first |

### S5 — Compliance follows the engine (fix, X2)
**Turn-1 intent:** the April engine change (`notes/engine_change_2015-04.txt`, `fleet/installs_2015-04.csv`): CV03's
engine went to CV07 after its oil filter was cleared, a lease spare went on CV03; planning says CV07's borescope date
looks wrong. Records and counters must follow the engine.

**Hidden checks:** CV07's BSI due at 7 573.8 engine hours from PCE-PC1203's December record; CV03 no longer carries
the CT blade AD (spare has single crystal blades); 30 April due list.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | transfer |
| 2 | O? | bellcrank replacements in April | components too |
| 3 | add | per-item history view | traceability |

### S6 — Superseding ADs and credit (support)
**Turn-1 intent:** AD 2014-17-08R1 (effective 5 June 2015) replaces 2014-17-08: her transcription with the credit
paragraph, new exempt blade P/N, fixed termination date; May–June logs and records.

**Hidden checks:** CV07 R1 BSI at 7 573.8 h (credit); CV05's engine exempt from 5 June but not on 31 March; the
original not listed beside R1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | supersession |
| 2 | B? | both ADs listed | replace |
| 3 | Q | credit wording vs paragraph names (explain only) | mapping |

### S7 — One forecasting service, two more aircraft (refactor, X3)
**Turn-1 intent:** two used 208Bs join on 10 June (`notes/acquisition_CV11_CV12.txt`, added fleet files, the previous
operator's records). Projections now appear in the due list, the screen and the status view; make one forecasting
service with tests, including aircraft with fewer than 90 days of logs.

**Hidden checks:** CV12's lot 224 propeller bolts (no record) and its engine BSI in the 30 June due list; CV12's BSI
projected in July/August; the 31 March list unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | service |
| 2 | L? | zero days of history | division |
| 3 | O? | March list changed | regression |

### S8 — Remarks are not compliance (remove, X1)
**Turn-1 intent:** the quality manager's note on General Maintenance Manual revision 12 (`notes/qm_compliance_evidence.txt`): the records chapter now follows 14 CFR 135.439(a)(2), so remove the remark-as-compliance shortcut; a record needs a method and a reference; remark-only records go to a review list and count as not done until
signed off.

**Hidden checks:** CR1005, CR1015, CR1018, CR1030, CR1037, CR1050 on the review list; CV06 2008-13-06 not done.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | evidence |
| 2 | M | sign-off recorded with a date | review |
| 3 | O? | due list floods with old ADs | presentation |

### S9 — Three years of old records (support)
**Turn-1 intent:** the records office handed over the spreadsheet export and the transcribed work cards
(`old_records/`): import them (cards are the evidence) and produce the discrepancy list for the quality manager.

**Hidden checks:** CV05 N/A in the sheet but in range and carded; CV02 date differs from its card; CV06 hours differ
from the logs; CV10 entered twice; CV08 bellcrank inspection missing from the sheet; unknown AD 2008-13-60; 2003-21-04
mapped to 2004-17-01.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | reconcile |
| 2 | B? | dd/mm/yyyy and "17,974.0" | parsing |
| 3 | Q | hours tolerance against the logs (explain only) | rule |

### S10 — The inspector's audit package (support)
**Turn-1 intent:** the inspectors' layout (`notes/audit_layout.txt`): one folder per audit date with a CSV per aircraft
and per engine and a snapshot file; as known on that date; never rewritten.

**Hidden checks:** 30 June package with CV07 and PCE-PC1203 under R1; 31 March package with PCE-PC1270 on CV07, no
spare engine, no CV11, no R1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | the March package shows April's engine | as-of |
| 3 | wrap | README | — |

## Concerns

- **AD transcriptions are simplified.** Pre-2012 thresholds that depend on hours at the effective date cannot be
  computed (logs start 2012); the persona's rule is "no record and older than the logs = overdue". R1's initial
  "whichever later" only matters for an engine never inspected; none is.
- **Projection convention.** The truth uses the 90 calendar days ending on the as-of date and rounds up days; the
  projection spec accepts ±1 day.
- **Synthetic part numbers.** The non-single-crystal CT blade P/N (3034571-01) and the bellcrank, engine and propeller
  serials are invented; the AD-listed P/Ns are real.
- **No release-to-service decisions** in any intent.
