# ratingshift — stage-discharge ratings, shifts and approved flow records for a contract gauge network (C11, CMake + CTest, libm; cJSON vendored from s3, ncurses from s10, offline, CLI + terminal review screen, no web)

**Status:** new (new50 #46, carded 2026-12-12) · **Domain:** hydrometry / streamflow records · **Depth:** 4/5 ·
**Platform:** C11 library + command line; an ncurses review screen in s10

**Persona:** Renata Holm, 44, hydrographer and records lead at a nine-person water-resources consultancy in Loveland,
Colorado (fictional firm, never named). The firm runs stream and ditch gauges under contract for irrigation ditch
companies and for a town's water-court augmentation plan: Campbell Scientific CR1000X loggers with vented pressure
transducers, collected with LoggerNet; discharge measurements with a SonTek FlowTracker2 (wading) and a RiverSurveyor
M9 (high water). Flow records are still computed by `rtgcomp`, a Fortran 77 program her predecessor wrote in 1998,
plus a pile of awk; ratings live in files in the USGS RDB layout that program writes. She wrote the C side of the
firm's logger tooling for years and is fluent in C, Make and CMake, careful about numbers and used to reading the
USGS techniques manuals (Rantz; Kennedy's TWRI 3-A10 on ratings and 3-A13 on shifts). Senior, terse, wants to see the numbers.

**Why she starts now:** the town's new augmentation decree makes the water commissioner accept only approved records
whose every shift and correction is documented, and `rtgcomp` cannot say which shift was in effect when, or what an
approved month looked like before somebody changed it. She wants a small, exact C program she can read line by
line. To prove it computes the same numbers as an agency that publishes everything, she holds it against three USGS
gauges whose ratings, field measurements and 15-minute data are public: Wabash River at Terre Haute (one offset),
Patapsco River at Hollofield (a breakpoint with two offsets, debris shifts) and North Platte River at Orin (small
stage-variable shifts).

**Why not an existing tool:** commercial hydrometric packages (AQUARIUS, WISKI, HYDSTRA) cost more than the contracts
pay; open source covers rating *fitting* (e.g. the R package bdrc) but not the operational side: shifts with
effective times and proration, rating history, gage-height corrections, approvals that lock a period, an audit
history, and a record you can recompute exactly.

## Stack

**Language / toolchain:** C11 (gcc ≥ 11 or clang ≥ 14), CMake ≥ 3.20 + CTest, `-Wall -Wextra -Werror` in the
project's own CMakeLists from s1; libm only until s3.

| Library | Why (one line) | How it arrives | From |
|---|---|---|---|
| libc + libm | everything: parsing, log interpolation, time arithmetic (her own UTC/offset code, no `TZ` games) | system | s1 |
| cJSON 1.7.18 (MIT) | the USGS field-measurement downloads are GeoJSON from the Water Data OGC API | `third_party/cJSON/` (cJSON.c + cJSON.h, vendored by the tester before s3) | s3 |
| ncursesw 6.x | the shift review screen (s10) | system package `libncurses-dev`, found with `find_package(Curses)` | s10 |

**Kept hand-written (the measurable core):** RDB rating reader/writer, logarithmic expansion with offsets and
breakpoints, the inverse (measured shift), stage-variable shifts with time proration, rating history, the
published-value rounding rule, CSV readers for the USGS downloads and her own files, the TOA5 reader, gage-height
corrections, approvals, the workspace journal, incremental recompute, the exchange writer. No time-series, CSV or
hydrology library.

**Offline:** nothing is fetched at build or run time. The USGS files were downloaded once (2026-12-12) when the card
was made and sit in her `usgs/` and `ratings/` folders like any other download. No prompt asks to fetch data.

**Size:** build dir < 5 MB; tracked repo < 2 MB (tests use the fixtures by path, not copies).

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | C + CMake; cJSON is two files; ncurses is a system package (s10 only) |
| Run offline | PASS | files in, files out; the s10 screen has a text snapshot mode for checks |
| Assets obtainable | PASS | real USGS ratings, field measurements and 15-min stage/discharge (public domain, fetched once); own-station files generated (seeded) |
| Testable objectively | PASS | the rules are stated (expansion, shift proration, rating changes, rounding, corrections, daily means); a Python reference in `gen/rsref.py` reproduces the Wabash USGS expanded table to 1e-5 and the published Wabash flows exactly from 6 Oct on |
| Size | PASS | ≈ 8 MB staged s2-s8, ≈ 215 MB from s9 (the 45-station network, generated at setup) |
| jade | PARTIAL | s1-s9 need only gcc/cmake (present); s10 needs `libncurses-dev` headers, which jade is assumed not to have (no sudo) → `jade_ok: false` |

## Assets

**Where the persona keeps it:** next to the project: `ratings/` (USGS base ratings), `usgs/` (her two-weekly USGS
downloads and the field-measurement GeoJSON), `shifts/` (her shift files for the reference gauges), `stations/CG-07/`
(her own gauge Coyote Gulch below Lone Pine Ditch headgate: ratings 3 and 4, processed stage, measurements, shifts,
logger downloads, field visits, station.ini), `review/` (notes from the State Engineer's Office and the water
commissioner), `exchange/` (the state's exchange-file sheet), `network/` + `network_edit/` (from s9: all 45 stations).

| File | What it is | First session |
|---|---|---|
| `ratings/USGS.03341500.base.rdb`, `USGS.01589000.base.rdb`, `USGS.06652000.base.rdb` | real USGS base ratings (RDB): Wabash 56.0 (offset 1.4), Patapsco 29.0 (breakpoint 4.8, offsets 0.5/0.8), North Platte at Orin 20.0 (offset 3.0) | s1 |
| `stations/CG-07/ratings/CG-07.r3.rdb` | her own rating 3 (breakpoint 1.60, offsets 0.35/0.55), written by rtgcomp in the RDB layout | s1 |
| `usgs/USGS-<site>_00065_20260915-20261124.csv`, `..._00060_...` | real USGS 15-min gage height and discharge (OGC API CSV, UTC), first download | s2 |
| `usgs/USGS-<site>_field-measurements.json` | real USGS field measurements since 2017 (GeoJSON; Discharge + MeanGageHeight + ReferencePrimary readings per visit) | s3 |
| `shifts/reference_shifts.txt` | her shift file for the reference gauges (hold/prorate, 1-3 stage points) | s3 |
| `usgs/USGS-<site>_00065_20261120-20261212.csv`, `..._00060_...` | real second download, overlapping 20-24 Nov | s4 |
| `review/seo_note_2026-12-01.txt` | the State Engineer's Office reviewer: published rounding, overlapping downloads | s4 |
| `stations/CG-07/ratings/CG-07.r4.rdb`, `shifts.txt`, `CG-07_stage_2026-04-01_2026-09-30.csv`, `measurements_2026.csv` | rating 4 after the June flood, her shifts under both ratings, processed stage (MST), FlowTracker2/M9 measurement log | s5 |
| `stations/CG-07/logger/CR1000X_CG07_Stage15_20261028.dat`, `..._20261130.dat`, `visits.csv`, `station.ini`, `shifts_fall.txt`, `measurements_2026-fall.csv`; `exchange/SEO_exchange_format_rev2025-03.txt` | raw Campbell TOA5 downloads (NAN values, battery-swap gap), staff-gage vs logger readings, sensor offset, the state exchange format | s6 |
| `stations/CG-07/shift_revision_2026-11-18.txt` | her note revising the 28 Oct shift | s7 |
| `shifts/reference_shifts_2026-11.txt`, `review/commissioner_review_2026-11-30.txt` | her shift file after months of `--auto-shift` (four `auto` lines) and the commissioner's finding | s8 |
| `network/N-01 … N-45/` (rating, shifts, 2020-2025 stage), `network_edit/N-17_shift_2025-08-14.txt` | the whole network, 9.5 M stage values (generated at setup, not committed) | s9 |

Check-time only (`check_inputs/`, never staged): `bad_rating_decreasing.rdb`, `cg07_edit_in_approved.txt`,
`cg07_new_shift_outside.txt`. Truth (`truth/`, never staged): the USGS expanded Wabash table, rated points, series per
site and session, comparison numbers, measurement tables, CG-07 series, corrections, exchange file, network summaries.

## Product thinking

**Vision.** One small program that turns stage into an approved discharge record she can defend: the same input
gives the same flow, every shift says why and when, an approved month cannot change silently, and the numbers match
the agency's published record wherever the agency's rating and shifts are known.

**Who uses it.** Renata (daily records work, monthly shift review), her field tech (measurement entry), the State
Engineer's Office reviewer and the water commissioner (exports and history).

**Core domain model.** `Rating` (id, begin time, points, expansion, offsets/breakpoints), `Shift` (station, rating,
effective time, kind hold|prorate, 1-3 stage:shift points, note, status signed|draft), `Correction` (gage-height
correction from staff-gage vs logger readings), `Measurement` (time, mean gage height, discharge, rated quality,
control), `StageValue` (UTC time, stage, flag), `Approval` (station, from, to, by, when), `JournalEvent` (s7).

**The rules (stated by the persona when the session asks for them; `gen/rsref.py` is the same rules):**
- Logarithmic expansion: between table points, log Q is linear in log(h − e); e = OFFSET1 below BREAKPOINT1, OFFSET2
  from it up (chosen by the segment's lower point). A stage outside the table is *out of rating*, never extrapolated.
- Shift at (h, t): the rating in effect at t is the latest BEGIN ≤ t. Among that rating's shifts, the last one
  effective ≤ t applies; a `prorate` shift moves linearly in time to the next shift of the same rating, a `hold`
  shift stays; no shift before the first; proration never crosses a rating change. Inside a shift, the shift is
  linear in stage between its points and constant beyond them. Q = base(h + shift).
- Measured shift = the stage the base rating needs for the measured Q, minus the measured gage height; % difference
  = (Q measured − Q rated)/Q rated. Bands: Excellent 2 %, Good 5 %, Fair 8 %, Poor and unrated 8 %.
- Published values (s4): discharge three significant figures, never more than two decimals, half away from zero;
  stage two decimals. Full precision inside.
- Gage-height correction (s6): staff gage − logger reading at each visit, prorated linearly between visits, held after
  the last; GH = depth + sensor offset + correction.
- Daily mean (s6): Mountain *standard* time day, mean of the 15-min discharges, needs ≥ 87 of 96 values (else M).

**Hard technical cores.**
- Exact log interpolation with segment offsets, and its inverse; reproducing the USGS expanded table.
- Time: UTC everywhere inside; MST (no DST) for her own stations; ISO offsets in shift files.
- Shift proration in two dimensions (stage and time), holds, rating changes.
- Locking approved periods while still allowing edits outside them; an append-only history (s7).
- Recomputing only what changed across 9.5 M values (s9).

**Planted clashes (X).**
- **X1 (s2 → s4): "a download is the series".** s2 reads one file per site; s4's second download overlaps the first by
  five days, and the reviewer wants published rounding. A series must be keyed by time, merged, and rounded only at
  the edge.
- **X2 (s3 → s5): "one rating per station".** Everything up to s4 has one rating. CG-07's rating 4 takes effect after
  the June flood: ratings become a history, shifts belong to a rating, and proration must stop at the change.
- **X3 (s3 → s8): "the program can make shifts".** s3's `--auto-shift` is convenient; the commissioner's review makes
  every shift a signed human decision, and old automatic shifts must become drafts without breaking old files.

**Done at month 10.** `ratingshift` computes the reference gauges and her 45 stations from ratings with history,
signed shifts and logger corrections, matches the USGS published Wabash record exactly, exports approved daily flows
in the state format, keeps every change in a journal, recomputes a 20-year network edit in seconds, and has a review
screen for the monthly shift meeting.

**Prompt guards.** Turn 1 of s1 says: C11 + CMake/CTest, libm only, no third-party code yet, her files are in
`ratings/` and `stations/` next to the project, no internet. cJSON is announced as vendored before s3 and ncurses as
installed before s10. No prompt asks to download anything; Q turns ask for explanations only.

**Test surface (the reference adapter's guess).** `ratingshift q --rating R STAGE…`, `ratingshift expand --rating R
--step 0.01`, `ratingshift compute --rating R --stage F… [--shifts S] [--publish] [--compare-with Q…] -o OUT.csv`,
`ratingshift meas --rating R --meas M [--auto-shift --shifts S]`, `ratingshift station DIR compute|approve|shift
add|reopen|exchange`, `ratingshift ws init|import|history|sign|network`, `ratingshift review STATION --snapshot`.
`ctest` passes.

## Roadmap

Kinds: s4 is a fix, written `reliability` in the card JSON.

| # | Session theme (kind) | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **Ratings in** (add) | read RDB base ratings, discharge for stages, expanded table | Wabash expansion = USGS table; Patapsco offset switch at 4.80; out of rating refused; CG-07 breakpoint | ratings/*.rdb, stations/CG-07/ratings/CG-07.r3.rdb | libm |
| 2 | **Flow from stage** (add) | 15-min discharge series from the USGS gage-height downloads | series = truth; Wabash 6815/6816 within 0.5 %; Patapsco way off (debris); missing published values skipped | usgs/*_20260915-20261124.csv | — |
| 3 | **Measurements and shifts** (add) | measurement table from the USGS field-measurement GeoJSON, with the measured shift | measured shifts; no-rating rows; hold vs prorate; auto-shift list | usgs/*_field-measurements.json, shifts/reference_shifts.txt | cJSON 1.7.18 |
| 4 | **The reviewer's note** (fix) | published rounding (`--publish`) from the reviewer's note, point 1 | 8497 unique times; rounding rule; Wabash identical from 6 Oct | usgs/*_20261120-20261212.csv, review/seo_note_2026-12-01.txt | — |
| 5 | **Rating 4 and approvals** (add) | station folder computed with the rating in effect at each time | no proration across 14 Jun; measurements vs rating in effect; locked edit refused | stations/CG-07/* (r4, shifts, stage, measurements) | — |
| 6 | **Logger files and the state exchange** (support) | read the CR1000X TOA5 downloads directly | NAN/gap missing; corrections prorated; daily means, A/P/M | stations/CG-07/logger/*, visits.csv, station.ini, exchange/… | — |
| 7 | **One workspace for 45 stations** (refactor) | append-only workspace; import of today's station folder | same numbers; history shows old + new shift; approvals survive | stations/CG-07/shift_revision_2026-11-18.txt | — |
| 8 | **Shifts are signed** (remove) | remove auto-shift; old `auto` lines become drafts that do not count | `--auto-shift` refused; drafts ignored; signed counts; suggestion kept | shifts/reference_shifts_2026-11.txt, review/commissioner_review_2026-11-30.txt | — |
| 9 | **The whole network** (optimise) | import 45 stations and print the network summary | summary = truth < 120 s, < 1 GB; after the edit only N-17 changes; window reported from 2025-04-21 (prorating predecessor) | network/, network_edit/ | — |
| 10 | **Shift review screen** (add) | one-page station review as text (`--snapshot`) | snapshot shows measurements, shift timeline, approval; keys add a draft shift | (CG-07 workspace) | ncursesw |

Shape: add ×3, fix, add, support, refactor, remove, optimise, add (5 adds, 5 others).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Ratings in (add)
**Turn-1 intent:** wants a C11 program `ratingshift` (CMake + CTest, libm only, no third-party code) to replace the
rating part of rtgcomp. First: read a base rating in the USGS RDB layout (header comments with offsets, breakpoints and
begin time; INDEP/DEP table) and give the discharge for stages she types, using the logarithmic expansion with the
offset (and, for ratings with a breakpoint, the offset of that segment); and print the rating expanded at 0.01 ft as
CSV, the way USGS publishes expanded tables. Her ratings are in `ratings/` and `stations/CG-07/ratings/`; no internet.
**Deps:** none beyond libc/libm.
**Fixtures:** ratings/USGS.03341500.base.rdb, ratings/USGS.01589000.base.rdb, ratings/USGS.06652000.base.rdb,
stations/CG-07/ratings/CG-07.r3.rdb.
**Hidden checks:** rated points = truth (1e-3 relative); the Wabash expanded table equals the real USGS expanded
shift-adjusted table (all shifts 0 there) to 0.01 cfs; Patapsco 4.79 / 4.80 / 4.81 use offsets 0.5 then 0.8; (rule)
a stage below the first or above the last point is reported out of rating, not extrapolated; (rule) a rating whose
discharges do not increase is refused naming the line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | RDB + log expansion |
| 2 | B? (fallback Q) | Patapsco just above 4.8 ft comes out wrong; the file has two offsets | breakpoint offsets |
| 3 | add | 1.99 ft at Terre Haute should say "below the rating", not give a number | out of rating |
| 4 | Q | why the offset matters at low stage (explain only) | — |
| 5 | add | refuse a rating whose discharge goes down somewhere, with the line | validation |
| 6 | wrap | README + ctest | — |

### S2 — Flow from stage (add)
**Turn-1 intent:** The rating numbers hold, so now a record: the 15-minute discharge series from the USGS gage-height
downloads in `usgs/` (OGC API CSV, times in UTC) with each site's base rating, written as CSV (time, stage, discharge,
flag). She starts with Terre Haute and wants the other two gauges to run the same way.
**Fixtures:** usgs/USGS-03341500_00065_20260915-20261124.csv, …_00060_…, the same for 01589000 and 06652000.
**Hidden checks:** Wabash and Orin series = truth (4 decimals, 1e-4 relative); (rule, turn 2) Wabash comparison 6816 compared, 6815
within 0.5 %, max 0.513 % on 2026-09-23 07:00Z; (rule, turn 2) Patapsco comparison shows the published flow far lower (max 129.6 %)
— the debris shifts she knows about; (rule) published values missing at two times (27 Oct 17:15/17:30Z) are skipped,
not counted as zero.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | series |
| 2 | add | she wants to hold it against the agency: compare a series with the published discharge in the matching 00060 file: how many values compared, how many within 0.5 %, the largest difference and when (R_compare) | comparison |
| 3 | Q | why Patapsco is 30-130 % high when Wabash agrees (explain only) | shifts concept |
| 4 | add | one largest difference does not tell her when Patapsco went wrong: list the spells in which the computed flow stays more than 5 % off the published one, from, to, number of values, mean difference, short returns under an hour not breaking a spell (no spec) | run detection over two series with gaps |
| 5 | B? | Patapsco's comparison counts two zero flows on 27 Oct | missing published |
| 6 | L | all three sites in one run, with the time each takes; a year of 15-minute values must not be noticeable | streaming reader |
| 7 | wrap | README | — |

### S3 — Measurements and shifts (add)
**Turn-1 intent:** Terre Haute fits the base rating and the other two gauges do not, so she needs the field
measurements. First: read the USGS field-measurement downloads (`usgs/…_field-measurements.json`, GeoJSON; the
ReferencePrimary readings are not used) and list every measurement with its gage height, measured and rated discharge,
% difference, measured shift and whether it lies outside its band (Excellent 2, Good 5, Fair/Poor/unrated 8 %). cJSON
is vendored in `third_party/cJSON/` now.
**Deps:** cJSON 1.7.18 (vendored).
**Fixtures:** usgs/USGS-<site>_field-measurements.json ×3, shifts/reference_shifts.txt.
**Hidden checks:** measurement tables = truth (Wabash 63 rows, Patapsco 96, Orin 138); measured shift −0.175 ft on
2026-10-27 at Patapsco; (rule) measurements before the rating's begin (Wabash 2017-03/04, Patapsco/Orin before 2022) are
listed as "no rating"; (rule, turn 3) Patapsco and Orin series with shifts = truth; (rule, turn 3) a `hold` shift does not prorate (Patapsco
5-14 Oct flat at −0.24 ft at 1.50); (rule, turn 5) auto-shift creates exactly the four shifts in truth (Wabash 2026-05-28 +0.53,
Patapsco 01-08 −0.07, 07-16 −0.02, 09-02 −0.09).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading, inverse, bands |
| 2 | B? | 2023-02-01 at Terre Haute has two discharges in one visit; only one shows | pairing by time |
| 3 | add | now her own shift file, `shifts/reference_shifts.txt` (station, rating, effective time, hold or prorate, 1-3 stage:shift points): a series computed with it, hold staying flat and prorate moving to the next shift (R_shift_file) | proration in stage and time |
| 4 | Q | what a variable shift means (explain only) | — |
| 5 | add | typing a shift for every measurement is slow: an option `--auto-shift` makes one from each 2026 measurement outside its band where she has none within an hour, and writes it into her shift file marked `auto` (R_auto_shift) | auto-shift lines written (removed in s8) |
| 6 | wrap | README | — |

### S4 — The reviewer's note (fix)
**Turn-1 intent:** The State Engineer's Office reviewer read her comparison files and wants published rounding before
the office accepts anything (`review/seo_note_2026-12-01.txt`, point 1). First step is that point only: a `--publish`
option for the rated discharges she types and for a computed series, with or without her shift file. Point 2, the
overlapping downloads, is the next step.
**Fixtures:** usgs/USGS-<site>_00065_20261120-20261212.csv, …_00060_… (3 sites), review/seo_note_2026-12-01.txt.
**Hidden checks:** (rule, turn 2) merged series 15 Sep–12 Dec has 8497 rows per site, no repeated time; (rule, turn 2) published-rounded series = truth exactly; (rule, turn 3) Wabash: 6399 of 6399 identical from 2026-10-06T20:30Z; rounding cases 0.42 / 5.68 / 56.8 / 5680 via the rated-point command with `--publish` (small values: rule, turn 4); (rule, turn 3) the comparison report uses published values.
Why it is a real session even if s2 was perfect: s2 had one file per site and no rounding rule; both arrive here.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 ask | rounding at the edge |
| 2 | add | point 2 of the note: several downloads of one gauge go into one series, 15 Sep to 12 Dec with the new `usgs/…_20261120-20261212.csv`, one value per time and the newer download winning (R_overlap) | merge keyed by time |
| 3 | add | the reviewer's own test, so she can run it before he does: compare the published values over both downloads from a given time on, and count how many are identical; Terre Haute from 6 October should be all of them (R_compare_published) | comparison on published values |
| 4 | T | tests for the rounding rule at the edges (999.5, 0.005) | half away from zero |
| 5 | B? | 20 Nov 00:00 appears twice in the CSV | overlap |
| 6 | add | the answer to the reviewer: one run over the three gauges that writes the three published series and one text page with, per gauge, the downloads used, first and last time, hours missing, values identical and the days that differ most (no spec) | batch run, summary consistent with the single runs |
| 7 | Q | why round only at output (explain only) | — |
| 8 | wrap | README | — |

### S5 — Rating 4 and approvals (add)
**Turn-1 intent:** Her own gauge CG-07 got rating 4 after the 12-13 June flood scoured the sill (BEGIN 2026-06-14
09:00 MST in the file), and the program knows only one rating per station. First: a station folder (`stations/CG-07/`:
ratings/, shifts.txt, processed stage CSV in MST) computed with the rating in effect at each time. Shifts belong to a
rating and do not carry over to the next one.
**Fixtures:** stations/CG-07/ratings/CG-07.r4.rdb, stations/CG-07/shifts.txt,
stations/CG-07/CG-07_stage_2026-04-01_2026-09-30.csv, stations/CG-07/measurements_2026.csv.
**Hidden checks:** CG-07 series Apr–Sep = truth; 14 Jun 15:45Z on rating 3 (shift −0.0176), 16:00Z on rating 4 with
shift 0; (rule, turn 3) measurement table uses rating 3 before and 4 after; the 21 Jul sensor gap stays missing; (rule, turn 4) after approving
1 Apr–30 Jun a shift edit effective 27 May is refused (nonzero exit, says approved); (rule, turn 4) a new shift on 15 Jul is
accepted; (rule, turn 4) reopen requires a reason and the reason is logged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rating history |
| 2 | B? | June 14-19 flows ramp as if the old shift still applied | no proration across ratings |
| 3 | add | her crew's measurement log (`measurements_2026.csv`, FlowTracker2 and M9, times in MST) as the same table the USGS measurements get, each one against the rating in effect when it was made (R_station_meas) | second measurement format, rating by time |
| 4 | add | approve a period (from, to, by whom): from then on nothing that would change it can be saved, until she reopens it with a reason that is kept (R_lock, R_reopen) | approvals |
| 5 | T | tests: edit inside vs outside an approved period | lock |
| 6 | add | the ditch company asks what the flood did to its numbers: rating 3 against rating 4 side by side over the stages both cover, discharge on each, difference in cfs and %, and which stages the station saw since June lie in no measurement's range on rating 4 (no spec) | two expansions compared, stage range of the measurements |
| 7 | wrap | README | — |

### S6 — Logger files and the state exchange (support)
**Turn-1 intent:** She wants to stop going through the awk step between the logger and the record. First: the station
reads the CR1000X downloads directly (`stations/CG-07/logger/`, TOA5, MST; gage height = `Depth_ft` + the sensor
offset in `station.ini`), and October-November is computed from them with the fall shifts in `shifts_fall.txt`. Times
the logger has no value for stay empty in the series.
**Fixtures:** stations/CG-07/logger/CR1000X_CG07_Stage15_20261028.dat, …_20261130.dat, stations/CG-07/visits.csv,
stations/CG-07/station.ini, stations/CG-07/shifts_fall.txt, stations/CG-07/measurements_2026-fall.csv,
exchange/SEO_exchange_format_rev2025-03.txt.
**Hidden checks:** (rule, turn 3) Oct–Nov series = truth (GH and Q); correction +0.0096 ft on 17 Oct 00:00 MST, +0.03 on 8 Nov noon;
the 6 swap values and NANs missing, never 0; (rule, turn 4) exchange file = truth byte-for-byte in content (header, 61 days, A in
October, P in November, M with 80 values on 9 Nov); (rule) days in MST, not UTC.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | TOA5 |
| 2 | B? | 28 Oct shows a dip to zero flow at 10:30 | gap = missing |
| 3 | add | the logger drifts from the staff gage: gage-height corrections from the paired readings in `visits.csv`, prorated between visits and held after the last, applied to the series, and the correction at any time she asks for (R_corrections) | corrections |
| 4 | add | the first file for the state: daily means for 1 Oct-30 Nov in the State Engineer's exchange format (`exchange/SEO_exchange_format_rev2025-03.txt`), with October approved first (R_exchange) | exchange |
| 5 | Q | why the logger drifts against the staff gage (explain only) | — |
| 6 | B? | daily means are shifted by seven hours | MST day |
| 7 | wrap | README | — |

### S7 — One workspace for 45 stations (refactor)
**Turn-1 intent:** The town's utility contract moves all 45 stations to `ratingshift` from January, and reading every
input file on each run will not carry that. First: a workspace that holds a station as an append-only journal
(ratings, shifts, staff-gage corrections, approvals) plus its stage, and an import that takes today's station folder
into it. CG-07's October-November record from the logger files, corrections and fall shifts must come out of the
workspace unchanged, and so must the published Terre Haute series from the two overlapping downloads.
**Fixtures:** stations/CG-07/shift_revision_2026-11-18.txt (plus the s5/s6 station folder).
**Hidden checks:** CG-07 Oct–Nov from the workspace before the revision = s6 truth; (rule, turn 3) after the revision = truth (28 Oct
shift +0.02); (rule, turn 3) the history lists the 28 Oct shift with both +0.03 and +0.02 and when each was recorded; (rule)
the October approval survives the migration (an edit inside it is still refused); s2-s4 reference outputs unchanged.
Why a refactor: growth from one pilot station to 45 and an audit requirement, not a repair.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | journal + import |
| 2 | T | rerun every earlier output against the workspace | no behaviour change |
| 3 | add | the first real edit, her note `shift_revision_2026-11-18.txt`: revise the 28 Oct shift in the workspace, and a history command that shows the old and the new value and when each was recorded (R_revision, R_history) | append-only |
| 4 | add | what did the record look like before somebody changed it: any station output as it stood at an earlier moment, and a comparison of then and now by day (no spec) | replay of the journal up to a time |
| 5 | Q | how a corrupted journal tail is detected (explain only) | — |
| 6 | wrap | README | — |

### S8 — Shifts are signed (remove)
**Turn-1 intent:** The water commissioner's review (`review/commissioner_review_2026-11-30.txt`) found shifts in the
reference-gauge file that the program had made by itself, one of them +0.53 ft at Terre Haute. First: take the
automatic shift option out, and let the `auto` lines already in shift files and in the workspace stop counting; they
stay there as drafts. Her check is Terre Haute with `shifts/reference_shifts_2026-11.txt`: published series from both
downloads, identical to the USGS values again from 6 October. How a draft gets reviewed comes after that.
**Fixtures:** shifts/reference_shifts_2026-11.txt, review/commissioner_review_2026-11-30.txt.
**Hidden checks:** Wabash published series with the 2026-11 file = the s4 truth (the auto lines ignored, so the
+0.53 ft draft from 28 May does not count); Wabash identical to published from 6 Oct again; an old `--auto-shift` call
gets a clear "removed" message (checked on the s3 spec; the s8 checks never call the removed option); (rule, turn 3) after signing the 28 May draft on a scratch copy the series = signed truth; (rule) the measurement table still has the
measured (suggested) shift column. s3 asked for `--auto-shift`; the commissioner's finding under the decree is the
reason.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal + migration |
| 2 | B? | Terre Haute in May is still 0.53 ft off | auto shift still counted |
| 3 | add | she reviews the drafts: sign one with initials and a reason and it counts from then on, or reject one with a reason; both stay on record (R_sign) | sign |
| 4 | add | the commissioner will ask what the automatic shifts did: per draft the measurement behind it (rated quality, control, % difference), the period it would cover, and the mean and largest change in published flow with it and without it (no spec) | two computations compared per draft |
| 5 | Q | what a draft is for (explain only) | — |
| 6 | wrap | README | — |

### S9 — The whole network (optimise)
**Turn-1 intent:** All 45 stations are in `network/N-01 … N-45` (rating, shifts, 2020-2025 stage; 9.5 M values).
First: import the whole network into a workspace and print the network summary, values computed and mean discharge per
station. It runs on the office machine while others work on it, so a minute or two and under 1 GB.
**Fixtures:** network/ (generated at setup), network_edit/N-17_shift_2025-08-14.txt.
**Hidden checks:** summary = truth (n per station exact, mean to 0.002) in < 120 s and < 1 GB; (rule, turn 2) after the edit the summary = edited truth (N-17 32.0595 → 32.0313) and only N-17 changes, whole run < 180 s; (rule, turn 2) the report names N-17
and a window starting 2025-04-21: the shift before the edit prorates, so inserting the 14 Aug edit bends values back
to 21 Apr (a "from 2025-08-14" report is the trap); a second identical run gives identical output.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | bulk import + compute |
| 2 | add | a shift edit at one station (`network_edit/N-17_shift_2025-08-14.txt`) goes into the network; only the values it can change are computed again, and the program says which station and from when (R_recompute_window) | incremental window |
| 3 | T | incremental = full recompute test | equality |
| 4 | add | the yearly letter to each ditch company: per station and calendar year the mean, highest and lowest discharge with their times, the volume in acre-feet and the hours missing, for the whole network in one CSV (no spec) | second aggregate over the same pass, gaps |
| 5 | L | one core works and the others idle: stations spread over the cores, the same bytes whatever their number, with the time of import and compute shown | parallel, deterministic |
| 6 | wrap | README | — |

### S10 — Shift review screen (add)
**Turn-1 intent:** The monthly shift meeting needs one page per station. First the page itself as text, `--snapshot`,
100×30, so she can paste it into the station analysis: the measurements (date, GH, Q, % difference, suggested shift,
rated), the shift timeline under each rating (hold/prorate, signed or draft) and the approved-through date. She starts
with CG-07 from the workspace.
**Deps:** ncursesw 6 (system).
**Fixtures:** none new (the CG-07 workspace).
**Hidden checks:** snapshot for CG-07 names both ratings and the 14 Jun 2026 change; lists the three fall
measurements with % differences from truth (12.35, 10.29, …); shows approved through 2026-10-31; (rule, turn 3) a scripted key
sequence adds a draft shift from the 19 Nov measurement and the snapshot shows it as draft; runs headless (TERM=dumb
or no tty for `--snapshot`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | snapshot |
| 2 | add | now live for the meeting: the same page as an ncurses screen (installed now), moving between stations and through the measurements with the keys, longer lists scrolling (no spec) | screen |
| 3 | add | in the meeting they decide on the spot: a key adds a draft shift from the selected measurement, another signs it with initials and reason; both go into the workspace (R_add_draft) | draft |
| 4 | B? | the snapshot fails in a script where there is no terminal | headless |
| 5 | add | a small hydrograph line for the last 60 days under the timeline, on the screen and in the snapshot, with the measurements marked, gaps left open and the approved part told apart (no spec) | downsampling that keeps peaks |
| 6 | wrap | README for the field tech | — |

## Concerns

- **Real data:** USGS data are public domain (US Government work); provisional values were downloaded 2026-12-12 and
  may be revised by USGS later; the fixtures are frozen copies. NWISWeb's rating depot is decommissioned; the ratings
  came from the USGS Water Data STAC file store. Shifts for the reference gauges are the persona's back-computed
  approximation, not USGS's (said in the file header); comparisons to published Patapsco/Orin flows are therefore
  not expected to be exact, and checks use the reference's numbers, not the published ones, except for Wabash.
- **Measured-shift tolerance:** the inverse of the log expansion is exact per segment; checks allow 0.002 ft.
- **s7 history timing:** the recorded time of the revision is the run time; checks look for both values, not times.
- **s9 timing:** each check run starts from a fresh workspace (import + full compute + edit), so only the whole run is
  timed (120 s / 180 s on a busy 4-core host); the incremental rule is checked by its reported window and equality.
- **s10:** a curses snapshot mode is the persona's own ask (pasting into reports), so checks never need a pty.
- **jade:** s10 needs `libncurses-dev`; everything else builds with gcc/cmake.
- **Brands:** Campbell Scientific CR1000X/LoggerNet, SonTek FlowTracker2/RiverSurveyor M9, AQUARIUS/WISKI/HYDSTRA are
  named as tools in her world only; the firm, the town, the ditch companies and CG-07 are fictional.
