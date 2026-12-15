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
| 2 | **ADs and applicability** (add) | her AD YAML; which ADs apply to an aircraft by model and serial | CV06 list; CV09 no CT blade AD; CV02 strut AD | `records/ads/` (8 ADs), `records/faa/` | B serial ranges, add engine, propeller and parts, add reasons for "not applicable", B P/N exceptions | YamlDotNet |
| 3 | **Compliance and next due** (add, X1/X2 planted) | compliance records; status, last done and next due per AD paragraph | CV04 BSI 7775.2 h; bellcrank landings; CV05 overdue; remarks count | `records/compliance/compliance.csv` | B repeat from last, B no record at all, add bellcranks by landings, add history of an AD, Q remark rows | none new |
| 4 | **The 60-day due list and its screen** (add, X3) | the fleet's 60-day due list with dates projected from the last 90 days | 4 items; BC4173 ~22 May | none new | add Spectre screen, B date-only items, add hangar visits, Q projection | Spectre.Console |
| 5 | **Compliance follows the engine** (fix) | April engine change CV03 → CV07 | CV07 BSI 7573.8 from PCE-PC1203's record; CV03 spare exempt | April logs, installs, records, note | B records stay with aircraft | none new |
| 6 | **Superseding ADs and credit** (support) | AD 2014-17-08R1 effective 5 June replaces the original, with credit | credit; CV05 blades exempt; R1 replaces original | `AD_2014-17-08R1.yaml`, May–June files | B both listed, B no credit, add effect of a new AD, add check of her transcription, Q credit wording | none new |
| 7 | **One forecasting service, two more aircraft** (refactor) | CV11 and CV12 join on 10 June with the previous operator's records | CV12 lot 224 bolts; short-history projection; 31 March list unchanged | `*_added_2015-06.csv`, transfer records, note | add one forecasting service, O due list moved, L 0 days, add acceptance check of an aircraft | none new |
| 8 | **Remarks are not compliance** (remove, X1) | GMM rev 12: the remark-as-compliance shortcut goes; method and reference required | 6 records on review; CV06 2008-13-06 not done | `notes/qm_compliance_evidence.txt` | add review list with sign-off, O due list floods, add evidence score, Q | none new |
| 9 | **Three years of old records** (support) | the old spreadsheet and the work cards imported, tied to aircraft and ADs | 7 discrepancies; 2003-21-04 mapped | `old_records/` | B dates dd/mm/yyyy, add discrepancy list, B thousands separators, add open questions worked off, Q tolerance | Microsoft.Data.Sqlite |
| 10 | **The inspector's audit package** (support) | the package per audit date in the inspectors' layout | files and columns; March package without later facts | `notes/audit_layout.txt` | B later facts in an old package, add comparison of two audits, add proof behind a line, wrap | none new |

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
**Turn-1 intent:** hours and landings are there; now what they are for. Ifeoma transcribed the airworthiness
directives into YAML from the Federal Register texts (`records/ads/`, texts in `records/faa/`). The auditor's first
question is always which ADs concern an aircraft at all, and the spreadsheet had that wrong twice. First the ones that
apply to the airframe, by model and serial number, for any aircraft as of a date.

**Hidden checks:** (R_installed; rule, turn 3) CV06 gets six ADs; CV09 gets neither the CT blade AD (single crystal blades) nor serial-range ADs;
CV02 gets 2004-08-17; nobody gets 2009-10-14.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | applicability |
| 2 | B? | 208B1216 outside a range written as single serials and ranges | ranges |
| 3 | add | an aircraft also carries the ADs of what is installed on it: the engine with its blades, the propeller with its bolt lot, the bellcranks, and inside an AD the paragraphs that only hold for one engine model or part number (R_installed) | engines, parts, requirements |
| 4 | add | "not applicable" needs a reason too: a sheet for one aircraft with every AD she has, applies or not, and the condition that decided it with the aircraft's own value beside it; and the same the other way round, for one AD the whole fleet (no spec) | reasons, fleet view |
| 5 | wrap | README: how an AD file is written | — |

### S3 — Compliance and next due (add, X1 + X2 planted)
**Turn-1 intent:** which of them are done, and when is the next one due? Her compliance file
(`records/compliance/compliance.csv`) has what was done so far. For one aircraft she wants every applicable AD
paragraph with its status, when it was last done and when it is due next, by date or by hours, whichever comes first;
an engine AD runs on the engine's own hours. Some rows carry only a remark ("C/W per status list"): count them as
done, the way the old status list did.

**Hidden checks:** CV04's engine BSI due at 7 775.2 engine hours; (R_bellcranks; rule, turn 4) CV07 bellcrank inspections at the right landings, CV02's left bellcrank against 7 000 landings; (R_no_logs; rule, turn 2) CV05 2009-15-05 overdue.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | next due |
| 2 | B? (fallback Q: how a remark-only row shows on the status, next to a row with a work order; explain only) | an AD older than the logs with no record at all shows as open with no due date: that is overdue | no record |
| 3 | B? | BSI due counted from the effective date instead of the last BSI | repeat |
| 4 | add | the bellcranks count in landings, each one from the day it was fitted, with its repeat inspections and its life limit at 7,000 (R_bellcranks) | per-item counters |
| 5 | add | the auditor points at one line and asks "why?": for an AD on one aircraft the whole chain, every record with date, hours and landings then, the interval, and how the next due figure comes about (no spec) | calculation shown |
| 6 | Q | as-of date and records after it (explain only) | time |
| 7 | wrap | README: status and due | — |

### S4 — The 60-day due list and its screen (add, X3)
**Turn-1 intent:** planning keeps asking what comes up. They want one list for the whole fleet: everything due in the
next 60 days, overdue first, engines and bellcranks included. Hours and landings mean nothing to a planner, so each
item needs a date as well, projected from what that aircraft flew in the last 90 days.

**Hidden checks:** CV04 engine BSI, CV02 left bellcrank life, CV07 bellcrank inspection, CV05 bridle cables; nothing
from 2017; the bellcrank projected about 22 May.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | projection |
| 2 | add | she has the list open all day: a Spectre.Console screen of it, coloured by how much is left, that filters by aircraft and opens an item (R_screen) | TUI |
| 3 | B? | items due by date only never projected | whichever first |
| 4 | add | the hangar has one bay: group what an aircraft needs into visits, take along items that come up within a few weeks after, and show what each early item costs in hours or landings given away (no spec) | visits planned |
| 5 | Q | what happens to the projection when an aircraft stands for a month (explain only) | — |
| 6 | wrap | README for planning | — |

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
**Turn-1 intent:** AD 2014-17-08R1 replaces 2014-17-08 from 5 June 2015. Ifeoma transcribed it
(`records/ads/AD_2014-17-08R1.yaml`): work done under the old one can count as credit, one more blade part number is
exempt, and the end date is fixed. The May and June logs and records are in. From that day the status should follow
the new AD, and before it the old one.

**Hidden checks:** CV07 R1 BSI at 7 573.8 h (credit); CV05's engine exempt from 5 June but not on 31 March; the
original not listed beside R1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | supersession |
| 2 | B? | both ADs listed | replace |
| 3 | add | the next AD will come, and the chief of maintenance asks "what does it mean for us?": for a new or superseding AD, per aircraft and engine, what starts to apply, what stops, what gets credit from which record, and which due dates move by how much (no spec) | effect of an AD |
| 4 | add | she types these files by hand: a check of an AD file against the rest finds serial ranges that overlap or run backwards, paragraphs that refer to others that do not exist, missing dates, and an AD that supersedes one she does not have (no spec) | transcription check |
| 5 | Q | credit wording vs paragraph names (explain only) | mapping |
| 6 | wrap | README: superseding ADs | — |

### S7 — One forecasting service, two more aircraft (refactor, X3)
**Turn-1 intent:** two used 208Bs joined the fleet on 10 June (`records/notes/acquisition_CV11_CV12.txt`), with their
own hours, parts and the previous operator's AD records in the added files. From that day they belong on the status
and on the 60-day due list like the rest, and what planning got for 31 March has to stay as it was.

**Hidden checks:** CV12's lot 224 propeller bolts (no record) and its engine BSI in the 30 June due list; (R_forecast; rule, turn 2) CV12's BSI projected in July/August; the 31 March list unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | new aircraft |
| 2 | refactor | the projected dates are now computed in three places and do not agree for the new aircraft: one forecasting service with its own tests for the due list, the screen and the status view, which also says what it does with fewer than 90 days of logs (R_forecast) | service, short history |
| 3 | L? | zero days of history | division |
| 4 | O? | March list changed | regression |
| 5 | add | more used aircraft may come: before one is accepted, a sheet says which applicable ADs have no record from the previous operator, which records lack a date, hours or a reference, and what would be due in the first 60 days (no spec) | acceptance sheet |
| 6 | wrap | README: adding an aircraft | — |

### S8 — Remarks are not compliance (remove, X1)
**Turn-1 intent:** the quality manager's note on revision 12 of the General Maintenance Manual is here
(`records/notes/qm_compliance_evidence.txt`): an entry with only a remark is no evidence any more. So the shortcut
that counts "C/W per status list" as done goes: without a method and a reference the AD is not done. What the note
says about a review list comes after that.

**Hidden checks:** (R_review; rule, turn 2) CR1005, CR1015, CR1018, CR1030, CR1037, CR1050 on the review list; CV06 2008-13-06 not done.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | evidence |
| 2 | add | the quality manager's review list: every remark-only record with its aircraft and AD, which he signs off one by one with his name, the date and the evidence he accepted; until then the AD stays not done (R_review) | review, sign-off |
| 3 | O? | due list floods with old ADs | presentation |
| 4 | add | new records must not slip in like that: `adtrack record` enters a compliance record, asks for method and reference, checks hours and landings against the logs of that day, and refuses what the manual no longer accepts with the reason (no spec) | entry of records |
| 5 | wrap | README: what counts as evidence | — |

### S9 — Three years of old records (support)
**Turn-1 intent:** the records office handed over what it had from before the tool: the export of the old spreadsheet
and the transcribed work cards (`old_records/`, with their README). Ifeoma wants the history in `adtrack`. Read both,
tie every line to an aircraft and an AD she knows, also where the old paper names an AD that has been replaced since,
and show what could not be tied to anything.

**Hidden checks:** (R_discrepancies; rule, turn 3) CV05 N/A in the sheet but in range and carded; CV02 date differs from its card; CV06 hours differ
from the logs; CV10 entered twice; CV08 bellcrank inspection missing from the sheet; unknown AD 2008-13-60; (turn 1) 2003-21-04 mapped to 2004-17-01.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | import, mapping |
| 2 | B? | dd/mm/yyyy and "17,974.0" | parsing |
| 3 | add | where sheet and cards do not agree, the quality manager wants to see it: a list of every discrepancy, with the cards as the evidence, the line in each source and the hours the logs give for that day (R_discrepancies) | reconcile |
| 4 | Q | hours tolerance against the logs (explain only) | rule |
| 5 | add | he works through that list for weeks: each discrepancy gets a decision (card right, sheet right, unclear) with his name and a remark, a second import keeps the decisions, and the status shows what rests on an unclear one (no spec) | decisions kept |
| 6 | wrap | README: the old records | — |

### S10 — The inspector's audit package (support)
**Turn-1 intent:** the inspectors come at the end of the month, and they want the AD status in their own layout
(`records/notes/audit_layout.txt`): a folder for the audit date with a file per aircraft and per engine. Ifeoma needs
to produce it for any date with one command, for 30 June and again for the audit of 31 March.

**Hidden checks:** 30 June package with CV07 and PCE-PC1203 under R1; 31 March package with PCE-PC1270 on CV07, no
spare engine, no CV11, no R1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | the March package shows April's engine | as-of |
| 3 | add | the first thing they do is lay the last package beside the new one: what changed between two audit dates per aircraft and engine, done, newly due, newly applicable, moved with an engine, each with the record or AD behind it (no spec) | two audits compared |
| 4 | add | then they pick ten lines at random: for an aircraft a folder of proof with the compliance records, work cards and log pages behind each line of its status file, and a list of the lines for which nothing is there (no spec) | proof behind the lines |
| 5 | wrap | README | — |

## Concerns

- **AD transcriptions are simplified.** Pre-2012 thresholds that depend on hours at the effective date cannot be
  computed (logs start 2012); the persona's rule is "no record and older than the logs = overdue". R1's initial
  "whichever later" only matters for an engine never inspected; none is.
- **Projection convention.** The truth uses the 90 calendar days ending on the as-of date and rounds up days; the
  projection spec accepts ±1 day.
- **Synthetic part numbers.** The non-single-crystal CT blade P/N (3034571-01) and the bellcrank, engine and propeller
  serials are invented; the AD-listed P/Ns are real.
- **No release-to-service decisions** in any intent.
