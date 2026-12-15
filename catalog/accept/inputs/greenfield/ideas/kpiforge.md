# kpiforge — RAN performance counter KPI compiler for a mobile operator (Python 3.12, lxml + pytest from s1, numpy from s3, pyarrow from s8, offline CLI)

**Status:** new (new50 card #27, carded 2026-12-12 from NEW50_PROPOSAL.md #27 with the NEW50_AUDIT fixes: s5 is new
storm-week data instead of a presumed zero-fill bug, s7 is the typed checker against the counter dictionaries instead
of an "eval-on-strings" refactor, the s9 output-layer refactor is replaced by dated KPI definitions, the arc ends on
a real removal of what s3 planted) · **Domain:** telecom / radio network performance · **Depth:** 4/5 · **Size:** M

**Persona:** Tereza Hájková, 31, RAN performance engineer in the four-person network performance team of Kvarta
Mobile (a fictional Czech national operator: about 3,600 LTE sites, a few hundred NR n78 sites arriving with the
southern RAN swap). She sits in Brno, owns the KPI formulas for LTE and is the one the regional managers ring when a
number in the Monday pack looks wrong. All KPI formulas live in Valtek PMX Analytics, the incumbent vendor's
reporting product; with the swap to Sorana its licence ends on 31 December 2026, and nobody has ever checked the PMX
formulas against the raw counters. She writes Python every day (notebooks over CSV exports), knows TS 32.425 counter
names by heart, has used lxml before, and has never written a parser or a columnar store. Mid-level, careful,
impatient with tools that hide how a number was made. Colleagues: Ondřej (integrity and mobility KPIs), Pavla
(capacity planning), the optimisation crew who turn her worst-cell list into tickets.

**Why not an existing tool:** the vendor tools only read their own vendor's files and keep the formulas inside the
tool. The open-source search found no TS 32.435 parser or KPI compiler (forum questions and vendor manuals only).
Spreadsheets over CSV exports cannot do ratio-of-sums aggregation over 10,000 cells, two vendors' counter names, or
dated definitions. She wants one offline tool whose formula files are plain text the team can review, fed by the raw
PM files the OSS already drops every 15 minutes.

## Stack

**Language / toolchain:** Python 3.12, project `.venv` built from local wheels (`pip install --no-index
--find-links wheels/`), `pyproject.toml` with a `kpiforge` console script, pytest. Standard library for CLI
(argparse), TOML (tomllib), time zones (zoneinfo, Europe/Prague), gzip/tarfile/lzma and multiprocessing.

| Library | Why (one line) | From |
|---|---|---|
| lxml 5.3.0 | streaming `iterparse` over measCollec XML (namespaced, gzip, consolidated files with many measData) | s1 |
| pytest 8.3.3 (+ iniconfig, pluggy, packaging) | her test suite: parser cases, formula cases, golden KPI values | s1 |
| tzdata 2024.2 | zoneinfo fallback when the box has no system time-zone database (Europe/Prague, the 25 Oct change) | s1 |
| numpy 2.1.3 | the compiled formula evaluates as array operations over a cell x quarter matrix | s3 |
| pyarrow 18.1.0 | partitioned Parquet store for the month of the whole network; the capacity team reads it | s8 |

**Kept hand-written (the measurable core):** the measCollec reader for both file flavours, the formula language
(tokenizer, parser, AST, compiler to numpy, later the type and unit checker), the aggregation engine (time then
space, by counter type), the coverage logic, the weekly review, the definition history. No pandas: Tereza's s1 intent
says why (the PMX exports went through three pandas notebooks and nobody could say which `groupby` produced a
number); the KPI engine is small, explicit array code she can read.

**System libraries:** none beyond the wheels (lxml and pyarrow wheels are self-contained manylinux builds).

**Growth set:** s1 lxml, pytest, tzdata. s3: the tester adds numpy (the s3 message says it is in `wheels/` for the
compiled evaluation). s8: the tester adds pyarrow (the s8 message says it is there for the store). Nothing else; no
prompt asks to install or download anything.

**Size:** `.venv` about 60 MB in s1-s2, about 95 MB from s3, about 230 MB from s8 (pyarrow); `wheels/` about 70 MB by
s8. Tracked repo < 3 MB. Tereza's folders (`pm/`, `kpi/`, `legacy/`, `topology/`, `review/`) sit in the project and
are gitignored; the s8 archive (about 270 MB of `.tar.xz`) is generated on the controller, never committed.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-Python project; lxml, numpy, pyarrow and tzdata are manylinux cp312 wheels, pinned in deps_by_session for the offline pack |
| Run offline | PASS | local files only; no network, no service |
| Assets obtainable | PASS | everything generated (seeded, stdlib): TS 32.435 measCollec files in both flavours, TS 32.425 counter names, two fictional vendors, the PMX exports, topology, thresholds, board minutes; the 3GPP specs are public and only their structure is used |
| Testable objectively | PASS | QA reference in `gen/qa/` (own reader, own `.kf` parser and evaluator, own aggregation) computes every truth value from the staged files; numeric checks with tolerances |
| Size | PASS | committed ≈ 2.4 MB; week sets ≈ 8-25 MB per session (generated); the s8 month archive ≈ 270 MB staged (≤ 300 MB cap), generated by `make` |
| Growth | PASS | numpy at s3 and pyarrow at s8 arrive with the sessions that need them; nothing earlier depends on them |

**Audit fixes applied (NEW50_AUDIT #27 + M1-M4):**
- M3: s3 already compiles formulas to array code, so s7 is not "replace eval": s7 is the typed checker against the
  vendor counter dictionaries (unknown counters with suggestions, unit and dimension mismatches, per-vendor and
  per-object-class availability, cycles), motivated by growth (48 formulas in six files edited by three people, two
  vendors, a nightly run that must refuse a broken formula before it computes a month).
- M2: s5 does not presume a zero-fill bug. It brings the storm week: whole ROPs lost, a re-delivered batch with
  duplicates, a truncated upload, NIL values after an upgrade, suspect quarters after a restart, a cell locked over a
  weekend, a site that sent nothing for a day. The s1-s4 data had complete ROPs; the hidden checks test the cases.
- s9 "one tidy table instead of a script per report" is dropped (no growth motivated it). s9 is now dated KPI
  definitions (valid-from and decided-on dates, as-published reproduction), which the board minutes make real.
- M1: the s10 removal removes what s3 asked for in its intent: the PMX comparison, the PMX legacy aggregation mode
  and the PMX column names in the daily export. The reason: the PMX licence ends and the parallel run is signed off.
- Shape: add, add, add, support, reliability, add, refactor, optimise, add, remove: five non-add sessions, a support
  at s4 where the swap really lands, and the card ends on a removal.
- Persona: a RAN performance engineer at a national operator (not "small regional"), triggered by a vendor licence
  ending, not by a spreadsheet or an incident.

## Assets

**Where the persona keeps it:** in the project folder (gitignored): `pm/` (the OSS drop: `valtek/BRNO-JIH/`,
`valtek/JMK-VENKOV/<day>/`, `sorana/ZLN/<UTC day>/`, `archive/2026-11/`), `kpi/` (her formula files, the team's files,
the Sorana mapping, board minutes), `legacy/` (PMX exports and column names), `topology/cells.csv`, `review/`.
**Local set:** `assets/kpiforge/` — samples (staged), check_inputs (check-time only, never staged), truth, gen,
MANIFEST.json. Details and the full file table: `assets/kpiforge/ASSETS.md`.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| Valtek BRNO-JIH, 12 sites / 36 cells, 24-25 Oct 2026 (DST end, 196 ROP files, list flavour, gzip) + a stale `.part` | generated (gen/make_samples.py), own work | 1.6 MB | s1, s2 |
| Valtek counter list (68 counters, unit, type CC/GAUGE/MAX), LANGUAGE.md, kpis.kf | hand-written / generated | 12 KB | s2 |
| Valtek JMK-VENKOV, 30 sites / 90 cells, weeks 45, 47 (3 days), 48 (storm), 49 | generated | 8 MB per week | s3-s6, s9, s10 |
| PMX daily cell exports W45 and W49 (cp1250, `;`, decimal comma), pmx_columns.csv | generated by the QA reference with PMX's rules | 110 KB | s3, s10 |
| Sorana ZLN, 20 sites (60 LTE + 60 NR NSA cells), 16-18 Nov and week 49 (p flavour, numeric ids, UTC) | generated | 14 MB | s4, s6, s9 |
| Sorana counter reference, sorana_lte.csv mapping draft, nr.kf | generated / hand-written | 10 KB | s4 |
| topology/cells.csv, review/thresholds.toml, exclusions.csv, HOW_WE_REVIEW.md | hand-written | 8 KB | s5, s6 |
| kpi/team/*.kf (48 KPIs, six files) + capacity_draft.kf | hand-written | 10 KB | s7 |
| November archive: 10,000 cells x 96 ROPs x 30 days, KPI PM job, one `.tar.xz` per vendor per day | generated (gen/make_scale.py, committed: false) | ≈ 270 MB | s8 |
| kpi/board/ minutes (KPI-26-14, KPI-26-17) | hand-written | 2 KB | s9 |
| check_inputs/broken_syntax.kf, typed_broken.kf | hand-written | 1 KB | s2, s7 checks |

**Truth:** `truth/s1.json` ... `truth/s10.json` from `gen/make_truth.py`, `truth/s8_scale.json` accumulated by
`gen/make_scale.py` while it writes the archive. All values come from the QA reference, none are typed by hand.
**Gaps / synthesised stand-ins:** no real operator data exists in the open; the vendors, the operator, the PMX tool
and every site name are fictional. The file structure follows TS 32.435 (both the measTypes/measResults list form
and the measType/r with `p` form), file names follow TS 32.432, counter names follow TS 32.425.

## Product thinking

**Vision.** KPIs you can audit. Every number in a report traces back to a formula in a text file the team reviews,
to counters in named PM files, and to the definition that was in force that day. Missing data is shown as missing,
never as zero.

**Who uses it and why.**
- Tereza writes and owns the formulas and runs the daily and weekly reports.
- Ondřej and Pavla edit their own formula files (integrity, mobility, capacity).
- The optimisation crew imports the Monday worst-cell list as tickets.
- The regional managers and the KPI board read the Markdown packs; the capacity team reads the Parquet store.

**Core domain model.**
- `PmFile` / `Rop` (15-minute reporting period with UTC begin and local offset), `MeasInfo`, `Counter` (vendor id,
  standard name, unit, type CC/GAUGE/MAX), `MeasuredObject` (cell LDN → cell, site, vendor, technology).
- `CounterDictionary` per vendor and `VendorMapping` (standard name → vendor counter, factor).
- `Formula` (AST), `Kpi` (name, title, unit, versions with valid_from and decided), `CompiledKpi` (array program).
- `Aggregation` (time then space, by counter type), `Period` (rop/hour/day/week in Europe/Prague), `Level`
  (cell/site/cluster/network).
- `Coverage` (expected vs received quarters, NIL, suspect, duplicates, broken files), `Topology`.
- `Store` (partitioned Parquet by day and vendor, ingest ledger).

**What makes it grow over months.** The swap adds a vendor with a different file flavour and units; the NR layer
adds object classes; storms and upgrades break the data; the team's formula files multiply; the archive grows to the
whole network; the KPI board changes definitions; the old tool goes away.

**Hard technical cores.**
- TS 32.435 parsing at scale: namespaced XML, two flavours, `p` indexes that are not positions, NIL, suspect,
  consolidated files with many NEs, gzip and xz streams, bounded memory.
- Time: ROPs keyed by UTC with local display; local days of 92/96/100 quarters; hours that occur twice.
- A small language: tokenizer with hyphenated names, precedence, families that exclude `.Sum`, KPI references,
  safe division, then a compiler to numpy and a static type/unit checker.
- Aggregation semantics: ratio of sums, gauges averaged, maxima maxed, time before space, missing ≠ zero.
- Bitemporal definitions: valid-from vs decided-on, per-period reporting across a definition change.

**Done at month 10.** `kpiforge` reads both vendors' PM files and the archive, computes a reviewed catalogue of 48
LTE/NR KPIs per cell, site, cluster and network for any period, reports coverage honestly, runs the Monday review,
refuses broken formulas with clear messages, keeps a month of the whole network in a Parquet store that updates
incrementally, knows which definition was in force and which was published, and has dropped the PMX parallel-run
machinery after a signed-off final comparison.

**Prompt guards.**
- Turn 1 of s1 says the files are in `pm/` and that lxml, pytest and tzdata are the only wheels; s3 says numpy was
  added, s8 says pyarrow was added. No prompt asks to install or download anything.
- No turn mentions the hidden traps by name before the persona would know them (the `.Sum` rule and hyphen rule are
  in her own LANGUAGE.md; the storm-week facts come as field facts in s5).
- Q turns ask for explanations only.

**Product over months:** read the drop → a formula language → the catalogue, rollups and the PMX parallel run (X3
plant) → the swap vendor (X1) → the storm week (X2) → the Monday review → typed formulas → the whole network for a
month (X3) → dated definitions → the end of the parallel run.

**Planted clashes (X):**
- **X1 (s1-s3 → s4): a counter is a name in a list.** Valtek files carry counter names in a `measTypes` list and
  values by position, in the operator's units and local time. Sorana's files carry numeric ids in `measType p="n"`
  elements whose order is not the p order, volumes in bytes, UTC timestamps, NR object classes and no `.Sum` or
  re-attempt counters. The reader must resolve ids through a dictionary, map vendor counters to standard names with a
  factor, place UTC quarters into Prague days, and say "not available" for a KPI whose counters a vendor lacks.
- **X2 (s1-s4 → s5): every quarter is there.** Until s5 every cell has every ROP, so "count rows", "sum what you
  have" and "average the gauge over 96" all give the right answer. The storm week has lost and re-delivered ROPs,
  duplicates, a truncated file, NIL measInfos, suspect quarters, a locked cell and a silent site. Coverage needs the
  topology (a cell with no data at all must still appear), period_s must count only received quarters, and a gauge
  must be averaged over the quarters that exist.
- **X3 (s3 → s8): a week fits in memory.** The s3 engine builds a dense cell x quarter matrix for 90 cells x 672
  quarters. The month archive is 10,000 cells x 2,880 quarters from `.tar.xz` streams: it needs streaming parse,
  partitioned Parquet output, an ingest ledger for incremental days, and bounded memory.

**Fixtures:**
- `gen/make_samples.py` writes every staged file; `gen/make_scale.py` writes the archive; `gen/make_truth.py` computes
  truth with the QA reference from exactly those files.
- Planted, all with a real-world reason: the DST day (100 quarters, 02:00 twice); Valtek's `.Sum` subcounters (with
  causes not listed separately); the `RelAbnormalEnb` vs `RelAbnormalEnbAct` family prefixes; a near-silent indoor
  cell with zero-attempt quarters; a cell outage for cell availability; PMX's MME-less drop rate and averaged
  throughput; Sorana's shuffled `p` order and byte volumes; the storm week; the Monday offenders and decoys.

**Test surface:**
- `kpiforge inventory PMDIR`, `kpiforge value --cell C --counter N --rop ISO PMDIR` (s1).
- `kpiforge kpi --formulas F.kf --kpi K --level cell|site|cluster|network [--objects ...] --period rop|hour|day|week
  --from D [--to D] PMDIR...` (s2+), `kpiforge check F.kf...` (s2, typed from s7).
- `kpiforge compare`, `kpiforge export-daily` (s3), `kpiforge coverage` (s5), `kpiforge review` (s6),
  `kpiforge ingest` / store queries (s8), `kpiforge explain`, `--as-published` (s9), `kpiforge signoff` (s10).
- `python3 -m pytest -q` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the PM drop** (add) | an auditable KPI tool to replace PMX: read the Valtek test-cluster drop and print an inventory; later turns: lookup of one counter, one cell's day as a long CSV with Prague and UTC times | 196 ROPs / 36 cells / 12 sites / 68 counters; `.part` skipped with a note; both 02:30 quarters of 25 Oct distinct; pytest passes | pm/README.txt, pm/valtek/BRNO-JIH/ | start, B?, add, Q, add, L, wrap | lxml, pytest, tzdata wheels |
| 2 | **Formula language** (add) | `.kf` formulas per her LANGUAGE.md: parser, ROP/hour/day evaluation with type-aware aggregation (checker later) | family excludes `.Sum`; `RelAbnormalEnb.*` ≠ `RelAbnormalEnbAct.*`; 100-quarter day; CSSR from day KPIs; gauge mean, MAX max; empty not inf; errors on lines 3, 5, 8; 02:00 hour twice | kpi/LANGUAGE.md, kpi/kpis.kf, pm/valtek/Valtek_PM_Counters_L26.2.csv | start, B?, Q, add+T, C?, wrap | none new |
| 3 | **Network catalogue and the PMX parallel run** (add) | the catalogue for the region with site/network rollups (PMX compare, legacy mode, numpy speed and PMX column names later in the session) | site/network ratio of sums; cell availability with an outage; compare: erab_drop and dl_ue_thp disagree, others agree, JMK0030 new-only; legacy mode reproduces PMX throughput; week in seconds | kpi/catalogue.kf, legacy/..., pm/valtek/JMK-VENKOV/2026110x/ | start, B?, Q, add, L, M, wrap | tester adds numpy |
| 4 | **Sorana files and vendor mapping** (support, **X1**) | the swap region's Sorana files (p flavour, numeric ids, UTC, bytes) through her mapping draft; later turns: one network report over both vendors, NR | lookup by p not position; bytes × 0.008; UTC quarters into Prague days; combined network SR; NR SgNB SR; n/a for re-attempts on Sorana | pm/sorana/..., kpi/mapping/sorana_lte.csv, kpi/nr.kf | start, X, B?, add, Q, support, wrap | none new |
| 5 | **Storm week data** (reliability (fix), **X2**) | the storm week: missing ≠ zero, duplicates, re-delivery; later turns: coverage report against the topology, broken files, suspect quarters | network attempts not doubled; 84 of 96 quarters with re-delivery; silent site listed; truncated file named; suspect excluded; gauge over present quarters; locked availability empty | topology/cells.csv, pm/valtek/JMK-VENKOV/2026112x/, redelivered/ | start(field facts), B?, add, Q, reliability, C?, wrap | none new |
| 6 | **Monday worst-cell review** (add) | weekly review from thresholds.toml and exclusions: persistence, impact ranking (busy hour and tickets, Markdown later) | offenders exactly JMK0028-2, ZLN0009-N2, ZLN0004-L1, JMK0017-3; decoys out; top row JMK0028-2; 5 bad days; busy hour 15; cluster SR | review/..., week 49 both vendors | start, B?, Q, add+T, M, wrap | none new |
| 7 | **Typed formulas** (refactor) | the team's 48 formulas: a `check` of the counter names against both dictionaries; later turns: typed formulas with units and cycles, availability per vendor | draft errors on lines 5, 7, 10 with the suggestion RRU.PrbTotDl; check-time file all 7 lines; clean files pass; KPI values unchanged | kpi/team/*.kf | start, Q, X, refactor, refactor, wrap | none new |
| 8 | **A month of the whole network** (optimise, **X3**) | the November archive (10,000 cells, `.tar.xz` per vendor-day) into a partitioned Parquet store, streaming, bounded memory; later turns: incremental days, the monthly pack | 3 days under 15 min and 2 GB; day 4 alone fast; re-ingest does not double; network KPIs = truth; Parquet files | kpi/monthly.kf, pm/archive/2026-11/ | start, B?, L, optimise, M, wrap | tester adds pyarrow |
| 9 | **Dated KPI definitions** (add) | the board's decisions: definitions with valid-from and decided-on dates; reports split by definition period (as-published, explain later) | erab_drop v1 on 30 Nov, v2 from 1 Dec; dl_ue_thp current vs as published 7 Dec; week split in two periods; explain | kpi/board/*.md | start, B?, Q, add, T, wrap | none new |
| 10 | **End of the PMX parallel run** (remove) | final sign-off report over both PMX exports with the v1 definitions (removal of compare, legacy mode and PMX names at turn 3) | sign-off agreement per KPI; compare and the legacy option refused with a clear message; export uses catalogue names; values unchanged | legacy/PMX_...W45, legacy/PMX_...W49 | start, Q, remove, B?, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Read the PM drop (add)
**Turn-1 intent:** Tereza wants her own Python tool `kpiforge` that turns the OSS drop's PM files into KPIs she can
audit: the formulas live in Valtek PMX, whose licence ends in December, and nobody has ever checked them against the
raw counters. First step: read the Brno south test cluster's files (`pm/valtek/BRNO-JIH/`, notes in `pm/README.txt`)
and print an `inventory` of the folder, meaning which sites, cells, quarters and counters are in it and which files
were skipped. Wheels in `wheels/`, pytest tests, no internet, no pandas.

**Deps before this session:** lxml 5.3.0, pytest 8.3.3 (+ iniconfig, pluggy, packaging), tzdata 2024.2 as wheels.

**Hidden checks:**
- Inventory: 196 ROPs (96 on 24 Oct, 100 on 25 Oct), 36 cells, 12 sites, 68 counters, 8 measInfo groups; the stale
  `A20261025.2345+0100-0000+0100_BRNO-JIH.xml.gz.part` is skipped with a note, not a crash and not an extra ROP.
- (R_lookup; rule, turn 3) BRN0104-2 `RRC.ConnEstabAtt.mo-Data` in the ROP beginning 2026-10-25 02:30+01:00 is 23 and in the one beginning
  02:30+02:00 is 22 (the two quarters an hour apart that share a wall-clock time stay apart).
- (R_lookup; rule, turn 3) A GAUGE with decimals reads exactly (BRN0108-1 `RRC.ConnMean` at 24 Oct 19:45 is 42.81).
- `pytest` passes offline.

**Stretch (driver pulls if the model finishes early):** a `--utc` view [same rows, UTC keys]; listing files whose
header `beginTime` disagrees with the file name [none in this drop, the command says so]; reading a whole folder of
.gz with a progress line [same inventory].

**Fixtures:** pm/README.txt; pm/valtek/BRNO-JIH/ (196 ROP files + one stale `.part`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | measCollec reader, inventory |
| 2 | B? (fallback Q) | the inventory says 99 ROPs on the 25th | DST, ROP keys |
| 3 | add | she has two files open in an editor and wants to check the tool against them: the value of one counter for one cell in one quarter, the quarter given with its offset | lookup, both 02:30 quarters, decimals |
| 4 | Q | what the `suspect` element and `repPeriod` mean (explain only) | spec reading |
| 5 | add | one cell's day as a CSV for a colleague: one long table of all its counters, with the quarter in Prague time (with offset) and in UTC | long table, export (no spec) |
| 6 | L | how long would a week of the region take | throughput |
| 7 | wrap | README on the drop folder and the commands | — |

### S2 — Formula language (add)
**Turn-1 intent:** KPI formulas as plain text files the team can review, as sketched in `kpi/LANGUAGE.md`; her first
set is `kpi/kpis.kf` (13 KPIs ported from the PMX screens). Evaluate a KPI for a cell per ROP, per hour and per day:
counters aggregated over the period first, then the formula (ratio of sums), and non-count counters handled by their
type from `pm/valtek/Valtek_PM_Counters_L26.2.csv`. Output as CSV, empty where there is no value.

**Deps before this session:** none new.

**Hidden checks:**
- `rrc_att` for BRN0107-2 on 25 Oct is 6,221: the family leaves out `.Sum` (12,507 with it) and the day has 100
  quarters (6,182 if it stops at 96).
- `erab_abn_rel` for BRN0109-3 on 24 Oct counts `ERAB.RelAbnormalEnb.*` only, not `ERAB.RelAbnormalEnbAct.*` (a
  prefix match without the dot adds them).
- `erab_drop` BRN0109-3 24 Oct and `rrc_setup_sr` BRN0103-1 24 Oct match truth (ratio of sums).
- `call_setup_sr` BRN0102-2 25 Oct is 99.26 from the day's KPIs (the mean of quarter values would be 99.51).
- `prb_util_dl` BRN0105-1 24 Oct is the mean of the quarters (12.60), `rrc_users_max` the maximum (24).
- BRN0111-3 per ROP at night: zero-attempt quarters are empty, never 0, inf or NaN, and nothing crashes.
- (rule, turn 4) The check-time file with an unclosed bracket (line 3), an unknown function `avg` (line 5) and a dangling operator
  (line 8) is refused with all three line numbers and a non-zero exit.
- (rule) The hour beginning 02:00+01:00 on 25 Oct has 29 attempts for BRN0107-2 and the one beginning 02:00+02:00
  has 36: the repeated hour is two hours.
- (rule) The re-attempt share works on the vendor-specific counter (BRN0110-2, 24 Oct).

**Stretch:** `explain KPI` printing the parsed formula with the counters it uses [lists the family members];
per-hour output in UTC [same values].

**Fixtures:** kpi/LANGUAGE.md; kpi/kpis.kf; pm/valtek/Valtek_PM_Counters_L26.2.csv; check-time
`check_inputs/broken_syntax.kf` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, evaluator |
| 2 | B? (fallback Q) | the attempts for the 25th are about double what PMX shows | `.Sum` in the family |
| 3 | Q | why a day's success rate is not the average of the quarters (explain only) | aggregation |
| 4 | add+T | the night quarters of the lift-lobby cell; and a `check` command, since a broken copy of the file got as far as the numbers: read formula files and report every mistake with file, line and what is wrong, before anything is computed | safe division, check |
| 5 | C? (fallback L) | it says "handles the clock change": check the 02:00 hour | DST hour |
| 6 | wrap | formula reference in the README | — |

### S3 — Network catalogue and the PMX parallel run (add)
**Turn-1 intent:** the network catalogue `kpi/catalogue.kf` for the rural JMK region (90 cells, week 45 in
`pm/valtek/JMK-VENKOV/20261102/` ... `20261108/`). First step: its KPIs per cell, site and the whole region, per day
and per week, with site and network values from summed counters like days. This is also the week PMX ran in parallel,
which comes next.

**Deps before this session:** the tester adds numpy 2.1.3 to `wheels/` (the message says so).

**Hidden checks:**
- Site JMK0005 `dl_ue_thp` 3 Nov = 13.27 (ratio of summed volume and time over its three cells).
- Network `erab_drop` 5 Nov = 0.269; network `dl_traffic_gb` 7 Nov = 308.5; network `prb_util_dl` 2 Nov = 28.2.
- `cell_avail` JMK0008-2 4 Nov = 88.125 (a 3-hour fault outage plus a partial quarter); JMK0019-1 6 Nov = 99.84.
- Week `rrc_setup_sr` JMK0014-1 = 99.148.
- (rule, turn 4) Compare: 609 cell-days compared per KPI; `erab_drop` agrees on 203 (PMX leaves MME releases out), `dl_ue_thp` on 0;
  RRC, E-RAB, CSSR, traffic and availability agree on all; JMK0030-1..3 only in kpiforge.
- (rule) Legacy mode: JMK0010-2 throughput on 4 Nov = 33.65 (PMX's figure) instead of 13.48.
- (rule) The daily export header carries `LTE_RRC_SR(%)` etc.
- (minor) The whole catalogue for the week takes well under two minutes.

**Stretch:** `compare --worst 10` listing the largest differences [JMK cells with RelMme > 0 first]; the weekly pack
as Markdown [one table per KPI group].

**Fixtures:** kpi/catalogue.kf; legacy/pmx_columns.csv; legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv;
pm/valtek/JMK-VENKOV/20261102/ ... 20261108/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask (catalogue + rollups first) | rollups |
| 2 | B? (fallback Q) | the region's drop rate is lower than PMX for most cells | PMX definition difference |
| 3 | Q | why a site's throughput is not the average of its cells (explain only) | ratio of sums |
| 4 | add | the parallel run with PMX: a `compare` against `legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv` (cp1250, `;`, decimal comma) saying per KPI how many cell-days agree within 0.01 after PMX's rounding, which disagree, and cells only one side has; and, since Ondřej remembers PMX averaged the quarter-hour `DRB.UEThpDl` (skipping empty quarters), a PMX legacy aggregation mode for throughput | compare, legacy |
| 5 | L | the full region will be ten times these 90 cells and the week already takes too long: numpy is now in `wheels/`, so compile each formula once into array code over cells x quarters, same values (R_week_speed) | compiled evaluation |
| 6 | M | a daily cell export with PMX's column names from `legacy/pmx_columns.csv`, so the regional teams' report templates keep working | aliases |
| 7 | wrap | parallel-run notes in the README | — |

### S4 — Sorana files and vendor mapping (support, X1)
**Turn-1 intent:** the swap has started: Zlín region (20 sites, LTE and NR n78 EN-DC) now comes from Sorana's OMC in
`pm/sorana/ZLN/<UTC day>/`, same standard but numeric counter ids resolved through
`pm/sorana/Sorana_Counter_Reference_SRN24.3.csv` and timestamps in UTC. First step: the same LTE catalogue works on
Zlín. Her draft from the vendor workshop, `kpi/mapping/sorana_lte.csv`, maps each standard counter to a Sorana counter
with a factor; the one-counter lookup should read these files as well.

**Deps before this session:** none new.

**Hidden checks:**
- ZLN0003-L2 `ERAB.RelNormalEnb.QCI9` in the ROP 2026-11-17 09:00Z is 172 (read by `p`; pairing by position
  gives 1).
- ZLN0011-L1 `dl_ue_thp` 17 Nov = 14.37 Mbit/s (bytes × 0.008; 1,796 if bytes are taken as kbit).
- ZLN0002-L3 `rrc_att` on local day 17 Nov = 15,039 (15,043 on the UTC day).
- (rule, turn 4) Network `rrc_setup_sr` 16 Nov over both vendors = 99.462 (Valtek alone 99.450).
- (NR: rule, turn 6) ZLN0006-N1 `endc_sgnb_add_sr` 17 Nov = 98.62; ZLN0014-N3 `nr_dl_thp` 16 Nov = 158.07; ZLN LTE `dl_traffic_gb` 18
  Nov = 211.41.
- (rule, turn 4) `rrc_reatt_share` for a Sorana cell is n/a, never 0.

**Stretch:** `mapping check` listing KPIs not computable per vendor [rrc_reatt_share for Sorana]; a per-vendor
column in network output.

**Fixtures:** pm/sorana/Sorana_Counter_Reference_SRN24.3.csv; kpi/mapping/sorana_lte.csv; kpi/nr.kf;
pm/sorana/ZLN/20261115/ ... 20261118/; pm/valtek/JMK-VENKOV/20261116/ ... 20261118/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X1) | turn-1 ask | p flavour, mapping |
| 2 | X | the mapping and the dictionary disagree on one name: how the product shows it | mapping errors |
| 3 | B? (fallback Q) | Zlín throughput is a thousand times too high | byte factor |
| 4 | add | one network report over both vendors (Valtek JMK for the same days is in the drop): network values from the summed counters of both, per vendor beside it; where a vendor has no counter for a KPI its cells say n/a and the report names what is left out (R_both_vendors, R_na_vendor) | combined network |
| 5 | Q | why the Sorana day starts at 23:00 in the file names (explain only) | UTC vs local |
| 6 | support | the NR KPIs in `kpi/nr.kf` (Sorana's names directly) in the combined network report | NR, both vendors |
| 7 | wrap | README: adding a vendor | — |

### S5 — Storm week data (reliability (fix), X2)
**Turn-1 intent:** field facts from the storm week 23-29 Nov in JMK-VENKOV: the OSS link was down on the 25th
14:00-20:00 and the first three hours were re-delivered next day into `pm/valtek/JMK-VENKOV/redelivered/` (with four
files that had arrived already); sites lost power, a cell was locked for a mast inspection, a site sent nothing on the
27th. First step: KPI values she can trust for that week: a missing quarter is missing, not zero, KPIs run over the
quarters that exist, and duplicates count once.

**Deps before this session:** none new.

**Hidden checks:**
- Network `rrc_att` on 25 Nov = 1,270,700: the duplicated quarters count once and the re-delivered ones count.
- (rule, turn 3) Coverage 25 Nov: 84 of 96 quarters per cell (72 without the re-delivered folder).
- (rule, turn 3) Coverage 27 Nov lists JMK0021-1..3 as incomplete (no data at all that day) and no other cell.
- (rule, turn 5) The truncated `A20261128.0945+0100-1000+0100_JMK-VENKOV.xml.gz` is named; the run carries on.
- (rule, turn 5) JMK0013-2 `dl_ue_thp` 26 Nov leaves the two suspect quarters out (11.13 vs 12.67 with them).
- JMK0012-1 `prb_util_dl` 26 Nov is the mean over the quarters that arrived (67.95).
- (rule, turn 3) JMK0003-1 on 24 Nov: 96 quarters received, DRB values in 40 (the NIL quarters are counted as NIL, not as zeros).
- JMK0007-2 `cell_avail` on 28 Nov is empty / n/a (locked all day), never 0 or 100; its traffic that day is a real 0.

**Stretch:** `coverage --since` over the week [a matrix of days x incomplete cells]; a warning when a day folder
holds a file whose name belongs to another day [none here].

**Fixtures:** topology/cells.csv; pm/valtek/JMK-VENKOV/20261123/ ... 20261129/; pm/valtek/JMK-VENKOV/redelivered/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (field facts) | turn-1 ask | missing ≠ zero |
| 2 | B? (fallback Q) | the 25th looks like a normal day in attempts but the evening is gone | re-delivery, duplicates |
| 3 | add | a good KPI over half a day is worth little: a coverage report per cell and day against `topology/cells.csv`, quarters received, NIL and missing, with a list of only the incomplete cells, also those that sent nothing at all (R_coverage) | coverage, topology |
| 4 | Q | what PMX did with a locked cell's availability (explain only) | 0/0 |
| 5 | reliability | one upload broke, and quarters after the power came back are flagged `suspect` (TS 32.435): name and skip broken files; leave suspect quarters out unless asked | robustness |
| 6 | C? (fallback T) | "the silent site is in the report" | topology |
| 7 | wrap | README: what coverage means | — |

### S6 — Monday worst-cell review (add)
**Turn-1 intent:** the Monday review for week 49 (30 Nov-6 Dec, both regions, both vendors). First step, only the list
at the top of `review/HOW_WE_REVIEW.md`: KPI limits and minimum traffic are in `review/thresholds.toml`, planned work
in `review/exclusions.csv`. A cell is listed for a KPI when it was bad on at least three days, with how many, ranked
by impact (the KPI's failure count over the week). Cluster values roll up like site values, clusters from
`topology/cells.csv`. Busy hours, the crew's tickets and the managers' summary come later.

**Deps before this session:** none new.

**Hidden checks:**
- The listed cells are exactly JMK0028-2 (RRC, 3 days), ZLN0009-N2 (SgNB, 4 days), ZLN0004-L1 (drop, 3 days) and
  JMK0017-3 (RRC, 5 days).
- Not listed: JMK0025-1 (bad one day), JMK0002-3 (bad but below 500 attempts a day), JMK0012-1 (bad only during the
  excluded antenna swap).
- Ranked by impact: JMK0028-2 first (2,613 failed setups), JMK0017-3 last (375) despite the most bad days.
- JMK0017-3's busy hour on 2 Dec is 15:00, with an RRC success rate of 93.96 in that hour.
- Cluster Vyškov `rrc_setup_sr` for the week = 99.213.
- (rule) The Markdown summary exists with the cluster table.

**Stretch:** week-over-week change per offender [needs week 48: n/a for new cells]; `--top` from the TOML.

**Fixtures:** review/thresholds.toml; review/exclusions.csv; review/HOW_WE_REVIEW.md; pm/valtek/JMK-VENKOV/20261130/
... 20261206/; pm/sorana/ZLN/20261129/ ... 20261206/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | thresholds, persistence |
| 2 | B? (fallback Q) | the antenna-swap cell is on the list | exclusions |
| 3 | Q | why the cell with five bad days is last (explain only) | impact ranking |
| 4 | add+T | what the crew needs to start: the busy hour of every listed cell per day with the KPI in that hour, and the ticket CSV of `review/HOW_WE_REVIEW.md`, one row per cell and KPI (R_busy_hour) | busy hour, tickets |
| 5 | M | the regional managers want a Markdown summary: the per-cluster table on top, then the listed cells in their cluster, as short as a mail (R_markdown) | report |
| 6 | wrap | README: the Monday routine | — |

### S7 — Typed formulas (refactor)
**Turn-1 intent:** the formulas have grown: 48 KPIs in six files under `kpi/team/`, three editors, two vendors, two
technologies, and the nightly run should refuse a broken formula before it computes a month. First step: a `check`
command that reads formula files without computing anything and checks every counter name against the Valtek list and
the Sorana reference (through the mapping), each error with file, line, column and a suggestion for a close name.
Pavla's `kpi/team/capacity_draft.kf` is the first customer. KPI values must not change.

**Deps before this session:** none new.

**Hidden checks:**
- (units: rule, turn 4) capacity_draft.kf: errors on line 5 (`dl_gb_per_user` declared GB, gives data per user), line 7 (`RRU.PrbTotDL`
  unknown, suggests `RRU.PrbTotDl`) and line 10 (`busy_load` adds kbit to ms); a non-zero exit.
- `reatt_pressure` (line 11) is valid but Valtek-only: a warning, not an error.
- (rule, turn 4) The check-time file `typed_broken.kf`: lines 2 (unknown family, suggests `RRC.ConnEstabSucc`), 3 (time declared as
  %), 4 (kbit − ms), 5 (NR and LTE counters in one formula: no object class has both), 6 (unknown KPI
  `rrc_setup_rate`), 7-8 (cycle a6/a7) are all reported.
- The six team files pass with exit 0.
- Regression: site JMK0005 `dl_ue_thp` 3 Nov = 13.27 and network `erab_drop` 5 Nov = 0.269 from the team files.

**Stretch:** an availability matrix KPI x vendor/object class as CSV [rrc_reatt_share n/a for Sorana LTE; NR KPIs
only on NRCellDU]; `check --explain-units K` [the unit derivation].

**Fixtures:** kpi/team/access.kf; kpi/team/retain.kf; kpi/team/integrity.kf; kpi/team/mobility.kf;
kpi/team/availability.kf; kpi/team/nr.kf; kpi/team/capacity_draft.kf; check-time `check_inputs/typed_broken.kf`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | formula AST, dictionary |
| 2 | Q | how a typo like PrbTotDL is caught and suggested (explain only) | suggestions |
| 3 | X | the units for `period_s` and percentages: what the checker should accept | unit design |
| 4 | refactor | two of the mistakes in Pavla's draft are not names: `busy_load` adds a volume to a time. Make formulas typed: units carried through the arithmetic and checked against the declared unit, KPIs that use each other in a circle or do not exist refused, all in the same `check` (R_units) | dimensions, cycles |
| 5 | refactor | for every KPI, the vendors and object classes it can be computed on, in the check output | coverage of counters |
| 6 | wrap | README: formula rules for colleagues | — |

### S8 — A month of the whole network (optimise, X3)
**Turn-1 intent:** the board wants the monthly network pack from kpiforge. The OSS archive team exported November for
the rest of the network: about 10,000 cells (Valtek 7,500, Sorana 2,500), the KPI PM job only, one `.tar.xz` per
vendor per day in `pm/archive/2026-11/` (≈ 270 MB, ≈ 11 GB unpacked); the KPIs are in `kpi/monthly.kf`. First step:
pyarrow is now in `wheels/`, so ingest days into a partitioned Parquet store the capacity team can open, streaming
from the archives without unpacking to disk, in bounded memory. The usual KPI values, for a cell or the network over
both vendors, can then be asked from the store.

**Deps before this session:** the tester adds pyarrow 18.1.0 to `wheels/` (the message says so).

**Hidden checks:**
- Ingesting 1-3 Nov finishes within 15 minutes and under 2 GB peak memory (a naive load of three days into Python
  objects needs several GB).
- Day 4 alone ingests in under 5 minutes; ingesting day 2 again does not double it (network `rrc_att` 2 Nov
  unchanged).
- Network `rrc_setup_sr` 2 Nov, `dl_ue_thp` 3 Nov (Sorana bytes mapped) and `dl_traffic_gb` 4 Nov equal truth.
- A cell from the store (OVA0333-1, 3 Nov) equals truth.
- The store directory holds `.parquet` files.

**Stretch:** `--jobs N` ingest across days [same store bytes]; the full month under 30 minutes [timing].

**Fixtures:** kpi/monthly.kf; pm/archive/2026-11/ (60 archives, committed: false, generated by `make`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise, X3) | turn-1 ask | streaming, store |
| 2 | B? (fallback Q) | the box swapped and died on the first three days | memory |
| 3 | L | the whole month: how long | throughput |
| 4 | optimise | a new day every morning without re-reading the month; ingesting a day again replaces it | incremental |
| 5 | add | the board's pack from the store: every KPI of `kpi/monthly.kf` for the month, whole network and per vendor, with the daily course and the worst day, as one file she can hand over; days not yet ingested are named (no spec) | pack, queries |
| 6 | wrap | README: the store layout for the capacity team | — |

### S9 — Dated KPI definitions (add)
**Turn-1 intent:** the KPI board changes definitions (minutes in `kpi/board/`): KPI-26-14 (decided 20 Nov) changes
`erab_drop` from 1 December; KPI-26-17 (decided 9 Dec) changes `dl_ue_thp` backdated to 1 December. Every KPI keeps
its versions with a valid-from date and the date it was decided; any report uses the definition in force for each day,
and a period crossing a change is reported per definition period, never mixed.

**Deps before this session:** none new.

**Hidden checks:**
- Network `erab_drop` (LTE, both vendors) 30 Nov = 0.259 (v1) and 2 Dec = 0.510 (v2; v1 would give 0.262).
- JMK0020-1 `dl_ue_thp` 3 Dec = 34.78 now (QCI 9 only), 15.44 as published on 7 Dec.
- Week 49 network `erab_drop` comes as two periods: 30 Nov (v1) 0.259 and 1-6 Dec (v2) 0.500.
- `explain dl_ue_thp` for 3 Dec shows the QCI 9 formula; as of 7 Dec the family formula.

**Stretch:** recompute in the store only the days a decision touches [other partitions unchanged]; a changelog
section in the monthly pack.

**Fixtures:** kpi/board/2026-11-20_kpi_board.md; kpi/board/2026-12-09_kpi_board.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | versions, valid-from |
| 2 | B? (fallback Q) | the week 49 drop rate is one number mixing two definitions | period split |
| 3 | Q | valid-from vs decided-on (explain only) | bitemporal |
| 4 | add | the week 49 pack sent on 7 December must stay reproducible as sent: "as published on D" reproduces what was known then | as-of |
| 5 | T | `explain` shows which definition applies to a day | — |
| 6 | wrap | README: changing a definition | — |

### S10 — End of the PMX parallel run (remove)
**Turn-1 intent:** PMX is switched off on 31 December. Before the parallel-run features go: a final sign-off report
over both PMX exports (week 45 and week 49, `legacy/`) with the definitions PMX used (version 1 throughout), per KPI
cell-days compared, agreeing and the explanation for the two that never agreed; it goes to the KPI board.

**Deps before this session:** none new.

**Hidden checks:**
- Sign-off: 1,218 cell-days per KPI; `erab_drop` agrees on 428 (35.1 %), `dl_ue_thp` on 0, the other five on all.
- (rule, turn 3) `compare` and the legacy throughput option answer with a message that says they were removed (non-zero
  exit, no traceback).
- (rule, turn 3) The daily export uses `rrc_setup_sr` etc., no `LTE_RRC_SR(%)`.
- Values unchanged: JMK0020-1 `rrc_setup_sr` 3 Dec = 99.411.

**Stretch:** an archive of the sign-off inputs (hashes of both exports in the report) [present]; a deprecation note in
`--help` [absent options listed as removed].

**Fixtures:** legacy/PMX_DailyCell_JMK-VENKOV_20261130-20261206.csv; legacy/PMX_DailyCell_JMK-VENKOV_20261102-20261108.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add then remove) | turn-1 ask (sign-off first) | sign-off |
| 2 | Q | what to tell the board about throughput (explain only) | definition difference |
| 3 | remove | the sign-off is sent: remove what was only there for the parallel run (`compare`, the PMX legacy aggregation mode, the PMX column names in the daily export) and give the regional teams the rename list | removal |
| 4 | B? (fallback T) | a regional colleague's saved export still asks for PMX names: saved settings get a clear message, not a crash | migration message |
| 5 | wrap | README cleaned of PMX | — |

## Concerns

- **Fictional vendors.** Valtek and Sorana are fictional; their file habits mirror real TS 32.435 variants (list vs
  `p` form, local vs UTC times, numeric ids) without copying any real vendor's counter dictionary. Counter names on
  the Valtek side are TS 32.425 names; `VS.*` names are vendor-specific by 3GPP convention.
- **Scale set size.** 10,000 cells x 96 x 30 days only fits the 300 MB staging cap as `.tar.xz` with the KPI PM job's
  six counters (≈ 270 MB); the full counter set would be several GB. Generating it takes ≈ 15 minutes on 8 cores
  (`gen/make_scale.py`, parallel by day, deterministic).
- **lzma/gzip determinism.** MANIFEST hashes assume the same zlib/liblzma behaviour on the controller; a zlib-ng based
  Python would change the `.gz` bytes (the content is still identical).
- **Pinned wheels** (lxml 5.3.0, numpy 2.1.3, pyarrow 18.1.0, tzdata 2024.2) were not confirmed on jade from this pass
  (no ssh); all have manylinux cp312 x86_64 wheels.
- **Check budgets** in s8 assume a 4-core check host; the plan's streaming ingest does three days in about 2 minutes.
- **Output:** CLI and files only (CSV, Markdown, Parquet).
