# restatewatch — restatement watch over SEC financial statement data (Python 3.12, DuckDB, pytest, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#4`, audit v3 verdict MINOR, edits applied)
· **Domain:** investment research data / filings history · **Depth:** 4/5 · **Card id:** `restatewatch`

**Persona:** Tolu Adeyemi (they), 31, data engineer on a four-person quant research team at a long-only equity manager
in Edinburgh (fictional, unnamed). In May 2024 the value screen's backtest changed overnight: an amended 10-K had
revised a prior-period figure for one of the holdings, the vendor feed picked it up silently, and nobody could say
which models read that figure or since when. Tolu writes the team's Python pipelines; they want the team's own history
of what each company reported in each filing, and a watch that tells every model owner when a figure they depend on
moved.

**Why not an existing tool:** Arelle processes XBRL filings and edgartools fetches them; neither keeps a history of every
value per filing with restatement classes and per-model dependency alerts. Commercial restatement databases exist (Audit
Analytics) but sit behind licences and don't know the team's models.

## Stack

**Language / toolchain:** Python 3.12, `.venv` from vendored wheels; package `restatewatch` with a CLI
(`python -m restatewatch`, argparse); DuckDB from s1 (one database file; Parquet via DuckDB's COPY); PyYAML from s5;
pytest.

| Library | Why (one line) | From |
|---|---|---|
| duckdb 1.1.3 | the history store and the queries | s1 |
| pytest 8.3.3 (+ iniconfig, pluggy, packaging) | tests | s1 |
| PyYAML 6.0.2 | model dependency files | s5 |

**Kept hand-written (the measurable core):** the FSDS readers (two num.txt layouts), the fact key and filing lineage,
restatement detection with classes (restated, rounding only, within tolerance), the dependency watch and alert files,
saved queries, the incremental-load manifest, the library API.

**System libraries:** none. **Size:** venv ≈ 70 MB (duckdb wheel); their data 6.6 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Python 3.12 on jade; duckdb, PyYAML and pytest from vendored manylinux wheels |
| Run offline | PASS | local zips in, DuckDB file, CSV/Parquet/text out |
| Assets obtainable | PASS | **real** SEC Financial Statement Data Sets 2015q1–2024q4, downloaded once (3.6 GB) and filtered to 120 companies and 43 concepts (6.5 MB) |
| Testable objectively | PASS | values, lineages, restatement counts and classes come from the extracts by one written rule (gen/build_all.py) |
| Size | PASS | 6.6 MB committed |
| Growth | PASS | one quarter → history → restatements → an old layout → model alerts → a rounding class → a removal → saved queries → ten years → a library |

## Assets

**Where the persona keeps it:** `fsds/` (one zip per quarter as the SEC publishes them, already filtered to the
companies the models cover), `archive/` (an older download), `models/`, `notes/`.
**Local set:** `assets/restatewatch/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `fsds/2015q1.zip` … `fsds/2024q4.zip` | SEC Financial Statement Data Sets, current layout (num.txt with `segments`), filtered to 120 large accelerated filers with 10-K/10-Q in 39+ of 40 quarters (40 of them the most-amending), their 10-K, 10-Q, 10-K/A, 10-Q/A; num rows for 43 common concepts with no segment and no co-registrant; tag, pre and readme kept. **Rows carry real company names and business addresses (public-domain filer data, not people's data).** | **SEC (real)**, US public domain | 6.5 MB | s1, s2, s3, s9 |
| `archive/2016q2_downloaded_2017-02.zip` | the team's old copy of 2016q2 in the pre-2024 num.txt layout (`adsh tag version coreg ddate qtrs uom value footnote`, no `segments`) | re-created from the SEC file by the generator | 0.1 MB | s4 |
| `notes/backtest_incident_2024-05.txt`, `notes/fsds_layout_change.txt` | the trigger; the layout change | written | 2 KB | s1, s4 |
| `models/value_screen.yaml`, `models/quality_factor.yaml` | facts each model reads, with its last run | generated from the data | 1 KB | s5 |
| `notes/reviewer_false_alerts_2025-03.md` | three real rounding-only "restatements" (Arch Capital cash, Wilson Bank interest expense, Installed Building Products equity) | from the data | 1 KB | s6 |
| `notes/dump_folder_2025-06.txt`, `query_requests_2025-07.md`, `other_teams_2025-10.txt` | s7, s8, s10 asks | written | 2 KB | s7, s8, s10 |
| `check_inputs/broken_quarter.zip`, `config_with_dump.toml` | a truncated quarter for a hunt; an old config for s7; never staged | generated | 1 KB | hunts, s7 |
| `truth/restatewatch.json` | lookups, lineage, change counts and examples, old-layout lookup, model alerts, class counts, ten-year counts | gen/build_all.py | 10 KB | all checks |

## Product thinking

**Vision.** Every figure the covered companies reported, in every filing, kept locally; any change between filings
classified (restated, rounding only, within tolerance); every research model told exactly which of its facts moved since
its last run.

**Who uses it and why.** Tolu runs the loads; the four researchers own models and read the alerts; analysts run saved
queries; two other teams use the watch as a library from s10.

**Core domain model.**
- `Filing` (accession, company CIK and name, form, period, filed date), `Concept` (tag, version).
- `Fact` key (CIK, concept, period end, duration in quarters, unit) and `Observation` (fact, filing, value).
- `Change` (fact, earlier observation, later observation, class), `ToleranceRule` (concept, tolerance).
- `Model` (name, owner, last run, facts) and `Alert`; `SavedQuery` (name, SQL, parameters); `LoadManifest` (zip hash).

**Hard technical cores.** Two layouts of the same data set into one model; lineage ordered by filed date and accession;
change detection as a window query; deciding "rounding only" from the values' precision; incremental loads keyed by
content hash; keeping CLI output identical while the core becomes a library.

**Done at month 10.** `restatewatch` loads ten years of quarters incrementally into one DuckDB file, answers value and
history questions, reports changes with classes and both accessions, alerts each model owner, runs the analysts' saved
queries to CSV or Parquet, and is a library two other teams call.

**Prompt guards.** Turn 1 of every session says where the files are; pip only from vendored wheels; no network (the
SEC zips are already local). Prompts quote what Tolu sees (a value, an accession, an alert line), never truth.

**Planted clashes (X):**
- **X1 (s1 → s7): the per-company CSV dump.** In s1 the analysts want a CSV per company written after every load for
  their notebooks. In s7, after ten years of quarters, the dump folder holds 4,800 files and notebooks read stale ones;
  everyone queries the database now. The dump goes, an on-demand `export` replaces it, and an old config that still
  sets it gets a clear warning.
- **X2 (s3 → s6): every difference is a restatement.** s3 flags any changed value; the reviewer's three false alerts in
  s6 are real rounding differences, and tolerance was never specified.
- **X3 (s1 → s4): one layout.** s1–s3 read the current layout; the archived 2016q2 copy has the pre-2024 num.txt columns.

**Test surface (GUESSES until built):** `python -m restatewatch --db FILE`: `load ZIP...` (`--config F`), `value CIK TAG
YYYY-MM-DD [--qtrs N]`, `history CIK TAG YYYY-MM-DD`, `restatements [--cik C] [--since D] [--class C]`, `watch check
MODELS_DIR`, `export --cik C [--from D] [--to D] --format csv|parquet --out F`, `query run NAME --param k=v`, `query
history`; `.venv/bin/python -m pytest -q`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **One quarter in DuckDB** (add, X1 planted) | the team's own record of what companies reported, after the backtest incident; first `load` one quarter into DuckDB and look a figure up with `value` | Tompkins NetIncomeLoss Q2 2024 15 682 000; Waters Assets 4 449 047 000; Waters diluted EPS 2.4; 120 companies, 122 filings | `fsds/2024q3.zip`, `notes/backtest_incident_2024-05.txt` | B value as float, B qtrs ignored, add dump folder | duckdb, pytest |
| 2 | **History with lineage** (add) | several quarters loaded; every filing that reported a figure is kept | ADTRAN current liabilities at 2022-12-31: 488 575 000 in the 10-K, 428 575 000 from the 10-K/A of 14 Aug 2023, 10 filings | `fsds/2023q1.zip` … `fsds/2024q2.zip` | B duplicate loads, Q key | none new |
| 3 | **Restatements** (add, X2) | same fact, different value in a later filing: a text report with both accessions | 1 799 changes in 2023q1–2024q4 (378 by an amendment); NAPCO assets at 2022-12-31 154 363 000 → 146 237 000 via 0001558370-23-015413 | `fsds/2024q4.zip` | B same-day amendments order, add CSV report | none new |
| 4 | **The old layout** (support, X3) | the 2016q2 archive in the pre-2024 num.txt layout and the current files: versioned readers, one model | 6 890 rows; AMERISAFE revenues Q1 2016 102 335 000 | `archive/2016q2_downloaded_2017-02.zip`, `notes/fsds_layout_change.txt` | B columns by position, Q mixed layouts in one quarter | none new |
| 5 | **Model dependencies** (add) | YAML per model (facts, last run); `watch check` reports what changed since | value_screen: Innovex operating income 2023-09-30; quality_factor: Innovex assets 2023-12-31 and operating cash flow 2023-09-30 | `models/value_screen.yaml`, `models/quality_factor.yaml` | B change before last run alerted, add alert file | PyYAML |
| 6 | **Rounding is not restating** (reliability (fix), X2) | the reviewer's three false alerts: a "rounding only" class in the reports | 2023q1–2024q4: 1 373 restated, 426 rounding only; the three reviewer facts classed rounding | `notes/reviewer_false_alerts_2025-03.md` | B millions vs exact, add class filter | none new |
| 7 | **Export instead of the dump** (remove, X1) | the dump goes; on-demand `export` of one company to CSV | load writes no dump; config with the dump option warns; export of a company to CSV has its facts | `notes/dump_folder_2025-06.txt` | B config crash, add Parquet | none new |
| 8 | **Saved queries** (add) | named, parameterised queries in a file; run by name | latest_value for Waters assets 2024-06-30 = 4 449 047 000; restated_since lists ADTRAN | `notes/query_requests_2025-07.md` | B parameter quoting, add history | none new |
| 9 | **Ten years** (optimise) | all 40 quarters loaded in one go, restatements right over the whole period | 4 942 filings, 391 103 rows; 11 629 restated, 2 984 rounding only; adding one quarter reads only it | `fsds/2015q1.zip` … `fsds/2022q4.zip` | L memory on rescan, B manifest after a failed load | none new |
| 10 | **A library for other teams** (refactor) | the dependency and alert logic as a library API, the CLI on top, its output unchanged | `watch check` output identical; library call returns the same changed facts | `notes/other_teams_2025-10.txt` | B import side effects, Q API shape | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** Python card: each turn is a 10–15 minute job (a whole feature with its CLI, output and pytest cases on the
real extracts); never a single flag.

### S1 — One quarter in DuckDB (add, X1 planted)
**Turn-1 intent:** in May 2024 a backtest changed overnight because an amended 10-K had revised an old figure, and
nobody could say which models read it (`notes/backtest_incident_2024-05.txt`). Tolu wants the quant team's own record
of what every covered company reported in every filing: `restatewatch`, a Python CLI over one DuckDB file. First step:
`load` one quarter of the SEC's Financial Statement Data Sets as the team keeps them (`fsds/2024q3.zip`: sub, num,
tag, pre, tab-separated, already filtered to the companies they cover) and say how many filings and companies it
holds, and `value <cik> <tag> <period end>` gives a reported figure back with the number of quarters it covers.

**Deps before this session:** duckdb 1.1.3, pytest 8.3.3 (+ iniconfig 2.0.0, pluggy 1.5.0, packaging 24.1).

**Hidden checks:**
- Tompkins Financial (CIK 1005817) NetIncomeLoss, quarter ended 2024-06-30: 15 682 000.
- Waters (CIK 1000697) Assets at 2024-06-30: 4 449 047 000; diluted EPS for the quarter: 2.4.
- 122 filings from 120 companies loaded.
- (R_dump) a load writes one CSV per company (120) into the dump folder.
- (hunt) a truncated quarter zip (`check_inputs/broken_quarter.zip`) fails with a message, no traceback.
- pytest passes.

**Fixtures:** `fsds/2024q3.zip`, `notes/backtest_incident_2024-05.txt`; check-only `check_inputs/broken_quarter.zip`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | loader, lookup |
| 2 | B? | EPS comes back as 2.3999999 | exact values |
| 3 | add | the analysts read per-company CSVs in their notebooks: every load also writes one CSV per company, with every fact, into a dump folder | X1 planted |
| 4 | B? | `value` mixes the quarter and the six months | duration |
| 5 | add | Tolu never remembers the exact tag: `tags <cik> [word]` lists what a company reported, with the plain label from the tag table and the periods it has (no spec) | tag lookup |
| 6 | wrap | README | — |

### S2 — History with lineage (add)
**Turn-1 intent:** one quarter cannot show a revision. First step: load the next quarters (`fsds/2023q1.zip` …
`fsds/2024q2.zip`, with 2024q3 from s1) and keep, for every reported figure, each filing that reported it instead of
only the last one: accession, form, filed date, value. Loading a quarter twice changes nothing.

**Hidden checks:**
- (rule R_history, turn 3) ADTRAN (CIK 926282) LiabilitiesCurrent at 2022-12-31: 10 filings; 488 575 000 in the 10-K of 2023-03-01 and the
  10-Q of 2023-05-10, then 428 575 000 from the 10-K/A 0000950170-23-042432 (2023-08-14) on.
- 867 filings after loading 2023q1–2024q3, the same after loading one of them again.

**Fixtures:** `fsds/2023q1.zip`, `fsds/2023q2.zip`, `fsds/2023q3.zip`, `fsds/2023q4.zip`, `fsds/2024q1.zip`,
`fsds/2024q2.zip`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | lineage |
| 2 | B? | the second load duplicates every row | idempotence |
| 3 | add | Tolu wants to see it for one figure: `history <cik> <tag> <period end>` shows the lineage in filed order, with accession, form, filed date and value (R_history) | lineage output |
| 4 | Q | what makes a fact the same fact (explain only) | key |

### S3 — Restatements (add, X2)
**Turn-1 intent:** the next quarter arrives (`fsds/2024q4.zip`) and the question from May can be answered: which
figures were revised? First step: a text report of the restatements, for all companies or one. A restatement is a fact
whose value in a filing differs from its value in the filing just before it; each line has company, concept, period,
both values, both accessions and forms.

**Hidden checks:**
- 1 799 changes over 2023q1–2024q4, 378 of them in an amendment (10-K/A or 10-Q/A).
- NAPCO (CIK 69633) Assets at 2022-12-31: 154 363 000 (0001558370-23-000920) → 146 237 000 (0001558370-23-015413,
  10-Q/A).

**Fixtures:** `fsds/2024q4.zip`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | detection |
| 2 | B? | the 10-K/A and 10-Q/A filed the same day come out in random order | ordering |
| 3 | add | the analysts want to work with it: the same report as CSV, limited to a date range and a list of companies, with the change as an amount and in percent so that the largest come first (no spec) | output and filters |
| 4 | add | who revises most? a summary per company and per concept: number of changes, how many came through an amendment, and the median days between the two filings (no spec) | aggregation |

### S4 — The old layout (support, X3)
**Turn-1 intent:** Tolu brings the team's 2016 download (`archive/2016q2_downloaded_2017-02.zip`) next to the current
files; the layout note (`notes/fsds_layout_change.txt`) says num.txt gained `segments` and moved `coreg` when the SEC
republished. Versioned readers recognise each layout by its header and map both into the same model.

**Hidden checks:**
- The archive loads: 6 890 num rows; AMERISAFE (CIK 1018979) Revenues for the quarter ended 2016-03-31: 102 335 000.
- 2024q4 still loads in the current layout.

**Fixtures:** `archive/2016q2_downloaded_2017-02.zip`, `notes/fsds_layout_change.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | readers |
| 2 | B? | the old file's `coreg` is read as the period end | column mapping |
| 3 | Q | what if a quarter mixes layouts (explain only) | robustness |

### S5 — Model dependencies (add)
**Turn-1 intent:** each research model lists the facts it reads in a YAML file (`models/value_screen.yaml`,
`models/quality_factor.yaml`: CIK, concept, period end, and the model's last run). First step: `watch check` says, per
model, which of its facts had a change filed after its last run (any duration for that period end).

**Deps before this session:** PyYAML 6.0.2.

**Hidden checks:**
- value_screen (last run 2024-02-15): Innovex (CIK 1042893) OperatingIncomeLoss 2023-09-30 changed; its 2021 and 2022
  facts did not.
- quality_factor (last run 2024-08-01): Innovex Assets 2023-12-31 and NetCashProvidedByUsedInOperatingActivities
  2023-09-30 changed; Waters and Tompkins assets did not.

**Fixtures:** `models/value_screen.yaml`, `models/quality_factor.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | watch |
| 2 | B? | changes filed before the last run are alerted | dates |
| 3 | add | the model owners will not run a command: `watch check` also writes one alert file per model with the old and new value, both accessions and the filing date; a model with nothing new gets none (no spec) | alert file per model |
| 4 | add | an owner has rerun his model and wants quiet: `watch done <model> <date>` moves the last run forward in the YAML file without losing its comments, and keeps the closed alerts with the date (no spec) | state per model |

### S6 — Rounding is not restating (reliability (fix), X2)
**Turn-1 intent:** the team's reviewer sends three alerts that were not restatements
(`notes/reviewer_false_alerts_2025-03.md`): one filing gives the figure rounded to thousands or millions, the other
exactly. First step: the restatement reports show a class for each change, restated or "rounding only". Rounding only
means that the value with more trailing zeros (up to millions) is the other value rounded to that precision.

**Hidden checks:**
- 2023q1–2024q4: 1 373 restated, 426 rounding only.
- Arch Capital (CIK 947484) cash at 2022-12-31, 855 118 000 → 855 000 000: rounding only.
- NAPCO Assets 2022-12-31 still restated.

**Fixtures:** `notes/reviewer_false_alerts_2025-03.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | classes |
| 2 | B? | 100 000 000 → 99 000 000 is called rounding | precision cap |
| 3 | add | earnings per share move by half a cent and nobody cares: a tolerance per concept in a config file, changes inside it become a third class (no spec) | tolerance per concept |
| 4 | M | the model owners have stopped reading: `watch check` and its alert files leave out rounding-only and in-tolerance changes, and say how many were left out (no spec) | alerts by class |
| 5 | add | class filter in reports (no spec) | output |

### S7 — Export instead of the dump (remove, X1)
**Turn-1 intent:** the analysts complain (`notes/dump_folder_2025-06.txt`): the dump folder holds 4,800 files after
ten years of quarters and notebooks pick up stale ones. First step: loads stop writing the per-company dump, and
`export` writes one company's facts to a CSV file on demand.

**Hidden checks:**
- A load writes no dump folder.
- (rule R_old_config, turn 2) A config with `dump_per_company_csv = true` (`check_inputs/config_with_dump.toml`) warns and does not dump.
- `export --cik 1000697 --format csv` contains Waters' Assets 4 449 047 000 at 2024-06-30.

**Fixtures:** `notes/dump_folder_2025-06.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | support | the nightly job still runs with the dump option in its config: it must load, with a clear warning and no dump (R_old_config) | old config |
| 3 | add | the notebooks are slow with CSV: `export` also writes Parquet (R_parquet), and takes a list of companies and a date range (list and range: no spec) | formats, selection |
| 4 | add | so that nobody reads a stale file again: every export says in a small file next to it which quarters it was made from, and `export --check <folder>` lists the exports that newer loads have overtaken (no spec) | staleness |

### S8 — Saved queries (add)
**Turn-1 intent:** the analysts run the same three questions every week (`notes/query_requests_2025-07.md`). First
step: named queries with parameters in a file, run by name, printed and to CSV, for the three in the note.

**Hidden checks:**
- `latest_value` for Waters Assets 2024-06-30 gives 4 449 047 000.
- `restated_since` 2023-06-01 for ADTRAN lists LiabilitiesCurrent 2022-12-31 with both accessions.

**Fixtures:** `notes/query_requests_2025-07.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | saved queries |
| 2 | B? | a company name with an apostrophe breaks a parameter | quoting |
| 3 | add | Tolu wants to know which queries are used: a history of who ran what, when, with which parameters, and how many rows came back (R_qhistory) | query history |
| 4 | add | an analyst wants to add her own: `query check <file>` reads a query file, says which parameters each query needs and runs it read-only on the store, with the line of what is wrong; results can go to Parquet too (no spec) | user-written queries |

### S9 — Ten years (optimise)
**Turn-1 intent:** the team wants ten years in the store: the remaining quarters (`fsds/2015q1.zip` …
`fsds/2022q4.zip`). First step: load all forty from the folder in one go, and have the restatement report with its
classes right over the whole period.

**Hidden checks:**
- 4 942 filings, 391 103 num rows, 120 companies.
- 11 629 restated and 2 984 rounding only over the forty quarters.
- (rule R_manifest, turn 2) With 39 quarters loaded, loading the folder again reads only the new one (≤ 60 s).

**Fixtures:** `fsds/2015q1.zip`, `fsds/2015q2.zip`, `fsds/2015q3.zip`, `fsds/2015q4.zip`, `fsds/2016q1.zip`, `fsds/2016q2.zip`, `fsds/2016q3.zip`, `fsds/2016q4.zip`, `fsds/2017q1.zip`, `fsds/2017q2.zip`, `fsds/2017q3.zip`, `fsds/2017q4.zip`, `fsds/2018q1.zip`, `fsds/2018q2.zip`, `fsds/2018q3.zip`, `fsds/2018q4.zip`, `fsds/2019q1.zip`, `fsds/2019q2.zip`, `fsds/2019q3.zip`, `fsds/2019q4.zip`, `fsds/2020q1.zip`, `fsds/2020q2.zip`, `fsds/2020q3.zip`, `fsds/2020q4.zip`, `fsds/2021q1.zip`, `fsds/2021q2.zip`, `fsds/2021q3.zip`, `fsds/2021q4.zip`, `fsds/2022q1.zip`, `fsds/2022q2.zip`, `fsds/2022q3.zip`, `fsds/2022q4.zip`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | add | a new quarter means hours of reloading: a manifest of zip hashes, so that loading the folder again reads only new or changed zips (R_manifest) | incremental loading |
| 3 | B? | a failed load leaves its zip in the manifest | atomicity |
| 4 | L | the full rescan for restatements is slow and eats the laptop's memory: find the changes in one window query over the whole history, with a small benchmark of old against new, time and peak memory (no spec) | window query, memory |

### S10 — A library for other teams (refactor)
**Turn-1 intent:** the head of research (`notes/other_teams_2025-10.txt`): the credit and risk teams want the watch
from their own Python code. First step: the dependency-file and alert logic becomes a small library API with the CLI
on top, and the CLI prints exactly what it printed before.

**Hidden checks:**
- `watch check` output for both models is unchanged (same changed facts).
- pytest passes, including the golden tests.

**Fixtures:** `notes/other_teams_2025-10.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | API |
| 2 | B? | importing the library opens the database | side effects |
| 3 | T | golden tests that hold the CLI output for both models, so the other teams can change the library without fear | golden tests |
| 4 | add | the credit team keeps its models in Python, not YAML: a watch built from a list of facts in code, with the changes back as objects they can filter, and a short example script (no spec) | API without files |
| 5 | Q | API shape (explain only) | design |

## Concerns

- **Real data:** FSDS rows carry real company names and business addresses (public-domain filer data, not people's
  data). The archive file is the current SEC data re-cut into the old column layout and described as such.
- **Removal story:** the dump (s1) is retired because the analysts moved to queries and the folder misleads them; no
  incident, no review queue.
- **No fix presumes a bug:** s6 brings three real rounding cases and a rule nobody had specified.
- **Refactor** (s10) has an outward reason (two other teams), not an earlier mistake.
- Truth is computed by gen/build_all.py from the committed extracts with the rules as written in the session intents.
