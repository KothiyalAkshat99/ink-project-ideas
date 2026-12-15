# rivercover — coverage, eligibility and open-data release for a volunteer river-monitoring programme (Python 3.12, pytest, openpyxl s4, shapely s6, matplotlib s10, offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of `ranked-community-monitoring-coverage`;
the file id is kept, the product is `rivercover`) · **Domain:** citizen science / water quality · **Depth:** 3/5 ·
**Platform:** CLI (CSV, XLSX, PNG outputs)

**Persona:** Rhiannon Walsh, 31, data and evidence officer at a rivers trust in the English Midlands (the trust,
the River Lenning catchment and all volunteers are invented). Former environmental-science MSc who writes Python.
Eighty volunteers test phosphate with Hanna HI713 Checkers (plus nitrate-N and a conductivity pen) at 40 sites and
submit through an Epicollect5 form; she has cleaned the export in Excel every quarter before the catchment partnership
publishes it, and funders keep asking "how much of the catchment did you actually cover?". Tools: Epicollect5 CSV
downloads, QGIS with the reach layer (GeoJSON), Excel, the calibration logbook spreadsheet, the consent register.

**Why not an existing tool:** Epicollect5 exports raw entries; it knows nothing about the sampling plan, windows,
calibration or consent. Excel cleaning is manual and differs each quarter. She wants the rules written once and an
audit trail for every exclusion.

## Stack

**Language / toolchain:** Python 3.12, a `.venv` built offline from vendored wheels (`pip install --no-index
--find-links vendor/wheels`), pytest. Stdlib `csv`, `datetime`, `json` first.

| Library (pinned) | Why (one line) | Vendored as | From |
|---|---|---|---|
| pytest 8.3.3 (+ iniconfig 2.0.0, pluggy 1.5.0, packaging 24.1) | her rule tests | wheels in `vendor/wheels` | s1 |
| openpyxl 3.1.5 (+ et_xmlfile 2.0.0) | the calibration logbook `.xlsx` (dates as serials and as typed text) | wheels | s4 |
| shapely 2.0.6 (+ numpy 2.1.3) | distance to site, nearest reach within 50 m (points vs reach lines) | wheels (manylinux, GEOS bundled) | s6 |
| matplotlib 3.9.2 (+ contourpy 1.3.0, cycler 0.12.1, fonttools 4.54.1, kiwisolver 1.4.7, pillow 11.0.0, pyparsing 3.2.0, python-dateutil 2.9.0.post0, six 1.16.0) | coverage chart (PNG) in the release pack, Agg backend | wheels | s10 |

**Kept hand-written (the measurable core):** date parsing of the mixed formats, window and plan logic, site-code
normalisation, calibration window, coverage, consent matching, version/deletion/resend resolution, the release writer.

**System libraries:** none (all wheels are self-contained manylinux; matplotlib uses Agg, no display).

**Vendoring:** `requirements.txt` pinned, wheels for cp312 manylinux x86_64 in `vendor/wheels/`; s4, s6 and s10 wheels are
added by the tester before those sessions (the s1 message says what is there; later messages say what was added).

**Growth set:** s1 pytest; s4 openpyxl; s6 shapely + numpy; s10 matplotlib. Nothing else.

**Size:** wheels ≈ 2 MB (s1–s5), ≈ 30 MB from s6, ≈ 50 MB from s10. Her `monitoring/` folder: 6.4 MB committed (the
partnership archive is 5.6 MB of it).

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cp312 manylinux wheels for every pin exist on PyPI; vendored |
| Run offline | PASS | local files only, Agg backend |
| Assets obtainable | PASS | `gen/rivergen.py` (stdlib, seed 2207); the logbook `.xlsx` is written by hand so bytes are reproducible |
| Testable objectively | PASS | the generator's `assess()` applies the README's rules; every planted case (dates, codes, calibration edges, edits, deletions, resends, locations) has a known answer |
| Size | PASS | 6.4 MB committed, largest file 1.9 MB |
| Growth | PASS | X1 (one export = truth), X2 (one plan), X3 (a record is a row) land on real asks |

## Assets

**Where the persona keeps it:** `monitoring/` next to the project (gitignored): `plan/` (sites, windows, reaches
GeoJSON, assignments, the February plan change and note), `epicollect/` (the April download; `monthly/` the February
and March downloads), `logbook/calibration_log.xlsx`, `consent_register.csv`, `partnership_release_template.csv`,
`README_programme.txt` (the programme's rules), `archive/` (the partnership's 2023–2025 exports, sites, windows and
logbook).
**Local set:** `assets/ranked-community-monitoring-coverage/` (this repo): 19 sample files, 1 check-time file, 15 truth
files, generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| plan/sites.csv (42 sites: 30 fortnightly, 12 monthly; S041 proposed, S042 retired; S023's reach id has a trailing space; CRLF) | generated, own (CC0) | 3 KB | s1– |
| plan/windows_2026Q1.csv (W01–W06, 14 days each, inclusive) | generated | 0.2 KB | s1– |
| plan/reaches.geojson (12 reaches: main stem + 6 tributaries, WGS84 LineStrings) | generated | 8 KB | s6 |
| plan/assignments.csv (lead + backup volunteers per site) | generated | 2 KB | s3 |
| epicollect/form-1__river-sample_2026-04-01.csv (201 entries, Epicollect5 columns, dd/mm/yyyy before 10 Feb then ISO, typed site codes, typed serials, 5 resends) | generated | 47 KB | s2– |
| logbook/calibration_log.xlsx (CAL Check per checker, title rows, Y/N in spec, some dates typed as text) | generated | 13 KB | s4– |
| consent_register.csv (80 volunteers; 22 without a returned Yes) | generated | 5 KB | s5, s10 |
| plan/plan_changes_2026-02-16.csv + closures_note.txt (S017/S018 closed, S041 opens from W04) | generated, own words | 0.6 KB | s7– |
| epicollect/monthly/ Feb and Mar downloads (edited entries in old form, 3 entries later deleted) | generated | 50 KB | s8– |
| archive/ 2023–2025 exports (31,016 rows, 480 sites of six trusts), sites, windows, logbook | generated | 5.9 MB | s9 |
| partnership_release_template.csv, README_programme.txt | own words | 2 KB | all / s10 |

**Truth:** plan, per-submission decisions per session (s2, s4, s8), coverage, gaps, published names, location flags,
plan comparison, archive monthly totals, release records/exclusions/gaps (`truth/`).
**Gaps:** no real Epicollect project; the reach network is synthetic; nitrate and conductivity values are plausible
ranges, not modelled.

## Product thinking

**Vision.** Each quarter Rhiannon runs one command and gets the partnership's release: which samples count and why
the rest do not, how much of each reach was covered, where the gaps are, and names published only where consent
allows.

**Who uses it and why.**
- Rhiannon every quarter and when funders ask about coverage.
- Volunteer coordinators: the gap list with who was assigned.
- The catchment partnership: the release files in their template.
- Her successor: the README and rules in one place.

**Core domain model.**
- `Site` (code, reach, frequency, status), `Window` (id, start, end), `Plan` (+ changes from a window).
- `Submission` (uuid, versions, login, site as typed, date sampled, readings, serial, location).
- `Decision` (counted / excluded + reason), `Flag` (location).
- `Coverage` (reach × window: planned, covered), `Release`.

**Hard technical cores.**
- Mixed date formats; the date sampled, not created_at, decides the window; inclusive ends.
- Monthly vs fortnightly sites; inactive vs unknown sites; typed codes.
- Calibration within 30 days *before or on* the sample day, in-spec checks only, text dates in the logbook.
- Consent matched on login email, not the typed name.
- Distance and reach membership with a buffer; swapped coordinates.
- A plan that changes mid-quarter; coverage under both.
- Versions across downloads, deletions, resends; never double count.
- 31,000 rows in seconds.

**Done at month 10.** `rivercover` reads the plan, downloads, logbook, consent and reaches; decides and explains every
sample; reports coverage and gaps under any plan version; flags locations; resolves versions and resends; runs the
three-year archive in seconds; builds the release folder with records, exclusions, gaps, a chart and a README.

**Prompt guards.**
- Turn 1 says the files are in `monitoring/` next to the project and which wheels are in `vendor/wheels` (no internet).
- Rules come from `monitoring/README_programme.txt`; prompts point there instead of restating numbers.
- Q turns ask for an explanation only, no changes.
- No web map or dashboard; outputs are files.

**Product over months:** plan → submissions in windows → coverage and gaps → calibration → consent → locations →
plan change (clash) → downloads with edits (clash) → archive (clash) → release pack.

**Planted clashes (X):**
- **X1 (s2 → s8): one export is the truth.** s2–s7 read the April download; s8 brings the monthly downloads she has
  been concatenating: the same uuid in several files with older versions, entries deleted later, and offline resends.
  The submission model gains versions and a resolution step before any rule runs.
- **X2 (s1 → s7): there is one plan.** The plan is a table read once; the February change closes two sites and opens
  one from W04, and coverage must be reported under both. Plan becomes versioned with an effective window.
- **X3 (s2 → s9): a record is a dict in a list.** The quarter fits anywhere; the 31,000-row archive with 480 sites and
  a 17,000-row logbook needs indexed calibration lookup and one pass.

**Fixtures:** `gen/rivergen.py` (seed 2207) writes the folder and the truth; `assess()` there is the rule reference.

**Test surface:**
- `rivercover plan|assess|coverage|records|flags|compare --sites … --windows … --export … [--calibration …]
  [--plan-changes …] [--consent …] [--reaches …] [--json]`.
- `rivercover monthly … -o FILE`.
- `rivercover release … --template … -o DIR`.
- `pytest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Plan** (add) | the programme rules written once, because funders ask what was covered; first the plan: per reach, which sites should be sampled in each fortnightly window this quarter | 72 reach-windows; monthly sites only in odd windows; retired/proposed out; S023's trailing space | monitoring/plan/sites.csv, monitoring/plan/windows_2026Q1.csv, monitoring/plan/reaches.geojson, README_programme.txt | start, Q, B?, M, add, add, T, wrap | pytest wheels |
| 2 | **Submissions** (add) | attach the April download to the plan; anything outside its window does not count but is listed | 201 decisions; late-entered sample counts; "s14 " = S014; out-of-window listed | monitoring/epicollect/form-1__river-sample_2026-04-01.csv | start, B?, Q, M, T, add, wrap | none new |
| 3 | **Coverage gaps** (add) | coverage per reach and window, as the README defines it | coverage table; 6 zero reach-windows | monitoring/plan/assignments.csv | start, B?, Q, add, T, add, wrap | none new |
| 4 | **Calibration** (add) | the README's calibration rule from the logbook: samples without a valid check no longer count | 10 excluded; day 0/30 count, day 31 not (hidden); typed serials | monitoring/logbook/calibration_log.xlsx | start, B?, Q, B?, T, add, add, wrap | openpyxl, et_xmlfile |
| 5 | **Consent** (add) | the counted samples for publication, with names by the README's consent rule | names per register by login email; 22 withheld names never appear | monitoring/consent_register.csv | start, B?, Q, add, add, wrap | none new |
| 6 | **Wrong place** (add) | flag points in the wrong place by the README's location rule; records stay as they are | 13 records flagged right (far, wrong reach, swapped, missing); kept | (reaches.geojson from s1) | start, B?, Q, B?, T, add, add, wrap | shapely, numpy |
| 7 | **Schedule changes** (support, **X2**) | the plan changed from W04 after the floods; coverage per reach under both | per-reach planned/covered/% under v1 and v2 | monitoring/plan/plan_changes_2026-02-16.csv, closures_note.txt | start, X, B?, support, Q, add, wrap | none new |
| 8 | **Edited submissions** (reliability, **X1**) | several downloads at once, resolved by the README's downloads rule, each sample once | 204 uuids → 181 counted, 3 deleted, 5 duplicates; order of files irrelevant | monitoring/epicollect/monthly/ | start, X, B?, T, add, add, Q, wrap | none new |
| 9 | **Three years** (optimise, **X3**) | the partnership archive 2023-2025 through the same rules: totals per month | monthly totals == truth; ≤ 10 s; same bytes twice | monitoring/archive/ | start, L, B?, Q, refactor, add, wrap | none new |
| 10 | **Release pack** (support) | a release folder; first the counted records in the partnership's template | records/exclusions/gaps == truth; README + PNG present | monitoring/partnership_release_template.csv | start, add, add, add, B?, add, Q, wrap | matplotlib + deps |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Plan (add)
**Turn-1 intent:** Rhiannon's rivers trust has eighty volunteers testing the river at 40 sites, and funders keep
asking how much of the catchment they actually covered; until now she has cleaned the data in Excel every quarter, a
bit differently each time. She wants the rules written once in a Python command-line tool, `rivercover`. Start with
the plan: from `monitoring/plan/sites.csv` and `windows_2026Q1.csv`, print per reach which sites should be sampled in
each fortnightly window of Q1 2026. How sites get into the plan is in the "Sites and reaches" part of
`monitoring/README_programme.txt`; only that part for now. pytest is in `vendor/wheels`, no internet; stdlib for the
rest.

**Deps before this session:** pytest 8.3.3 + iniconfig, pluggy, packaging wheels.

**Hidden checks:**
- Plan table == truth for all 72 reach-windows (monthly sites only in W01/W03/W05; S041 proposed and S042 retired
  absent; S023 kept despite `"R11 "`). Unmissable.
- Every reach × window listed, including empty ones.
- pytest passes.

**Stretch:** `--reach` filter [one reach]; plan as CSV for Excel [same rows]; warn on sites whose reach is not in
reaches.geojson [none].

**Fixtures:** monitoring/plan/sites.csv, monitoring/plan/windows_2026Q1.csv, monitoring/plan/reaches.geojson, monitoring/README_programme.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | CSV load, plan rules |
| 2 | Q | how monthly sites are handled and why odd windows (explain only) | rule reading |
| 3 | B? (fallback M) | S023 is missing from R11 | whitespace in ids |
| 4 | M | count of planned site-windows per reach for the quarter | aggregate |
| 5 | add | the site list has been edited by many hands: a check of the plan files that names sites whose reach is not in `monitoring/plan/reaches.geojson`, codes used twice, missing or impossible coordinates, and windows that overlap or leave a gap, with the line, before anything is planned from them (no spec) | validation across three files |
| 6 | add | the coordinators need it the other way round: a sheet for Excel with one line per site, its name and reach, and the dates of every window in which it has to be sampled, plus how many visits each fortnight asks for in total (no spec) | same plan, second view |
| 7 | T | retired and proposed sites never appear | status filter |
| 8 | wrap | README: how to run | — |

### S2 — Submissions (add)
**Turn-1 intent:** attach the April Epicollect download (`monitoring/epicollect/form-1__river-sample_2026-04-01.csv`)
to the plan: a sample counts if its date sampled falls in a window where its site is planned; anything else is listed
with the reason. The form's date format changed in February; volunteers type site codes.

**Deps before this session:** none new.

**Hidden checks:**
- Decision per uuid == truth (201 rows; reasons unknown-site, inactive-site, outside-window). Unmissable.
- The sample entered the day after W03 closed (date sampled 15/02) counts.
- `s14 ` → S014 counts.
- 3 January and the monthly site's W02 visit are listed as outside-window.

**Stretch:** reasons summary counts [per reason]; a `--since` filter on date sampled; warn about future dates.

**Fixtures:** monitoring/epicollect/form-1__river-sample_2026-04-01.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | date parsing, window matching |
| 2 | B? (fallback Q) | February samples with ISO dates all come out outside-window | mixed formats |
| 3 | Q | why the date sampled and not created_at (explain only) | rule |
| 4 | M | distinguish a retired site from a code nobody knows | reasons |
| 5 | T | the last day of a window counts | inclusive end |
| 6 | add | volunteers can only fix what they hear about: a list per login email of the samples that did not count, with the reason, what they typed, and for a wrong site code the planned sites it was most likely meant to be, never applied on its own (no spec) | grouping, suggestions |
| 7 | wrap | README part | — |

### S3 — Coverage gaps (add)
**Turn-1 intent:** Now the number the funders ask for. First step: coverage per reach and window, as the README
defines it, the planned site-windows that have a counted sample out of all planned ones, as a table she can put next
to the plan.

**Deps before this session:** none new.

**Hidden checks:**
- Coverage table == truth (unmissable).
- (rule, turn 4) Zero reach-windows == {R02 W02, R04 W06, R05 W05, R06 W04, R09 W03, R11 W05}.
- Decisions unchanged.

**Stretch:** overall quarter coverage % [one number]; assigned lead/backup names in the gap list; CSV for the
coordinators.

**Fixtures:** monitoring/plan/assignments.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | coverage aggregation |
| 2 | B? (fallback Q) | a site sampled twice shows 2/1 covered | set, not count |
| 3 | Q | whether an unplanned visit should raise coverage (explain only) | definition |
| 4 | add | the coordinators want to chase: the reach-windows nobody sampled, by window and then reach, each with its sites and who was assigned as lead and backup (`monitoring/plan/assignments.csv`) (R_gap_list) | empty reach-windows, join with assignments |
| 5 | T | a reach with no planned sites in a window is not a gap | denominator |
| 6 | add | one missed window is bad luck, three are a problem: per site the windows missed in a row up to the end of the quarter, the last counted sample, and lead and backup, longest silence first, so the coordinators know whom to ring (no spec) | runs over windows, monthly sites |
| 7 | wrap | README part | — |

### S4 — Calibration (add)
**Turn-1 intent:** A phosphate reading from a checker that nobody has checked is worth little, and until now she
compared the logbook by eye. First step: rivercover applies the "Calibration" rule of the README, with the programme's
logbook (`monitoring/logbook/calibration_log.xlsx`, a sheet people fill in by hand), and lists the samples that no
longer count with the reason. openpyxl is now in `vendor/wheels`.

**Deps before this session:** openpyxl 3.1.5 + et_xmlfile 2.0.0 wheels.

**Hidden checks:**
- Decisions == truth with 10 no-calibration (unmissable): out-of-spec checks do not count; checks after the sample do
  not count; serials typed as `71312345` or `713 12345` match.
- Hidden edge file: on the check day and day 30 count, day 31 does not.
- Coverage with calibration == truth; without the logbook the s2 decisions are unchanged.

**Stretch:** list checkers overdue for a check today [names]; days since last check per sample in the audit; warn on
logbook rows with unknown serials.

**Fixtures:** monitoring/logbook/calibration_log.xlsx; hidden `check_inputs/form-1__river-sample_edgecases.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | xlsx reading, date window |
| 2 | B? (fallback Q) | the text-typed dates in the logbook are skipped | mixed cell types |
| 3 | Q | does a failed CAL Check reset the 30 days (explain only) | rule |
| 4 | B? (fallback Q) | a serial typed without the dash is not found in the logbook | normalisation |
| 5 | T | a check on the sample day counts | inclusive |
| 6 | add | she hands out reminders at the next meeting: per checker its last in-spec check, until when that is good, a failed check since then, who sampled with it, and how many samples it has cost this quarter, the most urgent first (no spec) | logbook read the other way round |
| 7 | add | the partnership talks about 45 days instead of 30: for a list of limits such as 14, 30 and 45 days, the counted samples and the coverage per reach side by side, with the sites that change (no spec) | rule as a parameter, whole pipeline rerun |
| 8 | wrap | README part | — |

### S5 — Consent (add)
**Turn-1 intent:** The partnership publishes the records, and a name may only be there if its owner agreed. First
step: the list of counted samples for publication with a volunteer column, filled by the "Consent" part of the README
from `monitoring/consent_register.csv`.

**Deps before this session:** none new.

**Hidden checks:**
- Published name per counted record == truth (unmissable).
- (rule R_consent) none of the 22 withheld names appears anywhere in the records output.

**Stretch:** a list of volunteers whose form is missing [for chasing]; consent changes over time [form date vs sample
date]; refuse to run without the register.

**Fixtures:** monitoring/consent_register.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | consent join |
| 2 | B? (fallback Q) | a volunteer who typed their name in lower case is published though their form says No | email join, not name |
| 3 | Q | what counts as consent when the form date is after the sample (explain only) | edge |
| 4 | add | names hide in other places too, in the free-text notes or an old spreadsheet: a command that checks any file or folder before it leaves the office for the names and emails of people who did not agree, also in lower case or with first and last name swapped, and says where (no spec) | search over foreign files, false alarms |
| 5 | add | many forms never came back: a list of the volunteers who sampled this quarter without a returned form, how many of their records now show a code, and a short letter for each from a text template she can edit (no spec) | register joined with the records |
| 6 | wrap | README part on consent | — |

### S6 — Wrong place (add)
**Turn-1 intent:** Some phone points lie hundreds of metres from their site or next to another stream. First step:
flag them by the "Location" part of the README, with the reaches in `monitoring/plan/reaches.geojson`, in a list of
their own; the records stay as they are. shapely and numpy are now in `vendor/wheels`.

**Deps before this session:** shapely 2.0.6 + numpy 2.1.3 wheels.

**Hidden checks:**
- Flags == truth: 6 far-from-site, 3 far-from-site + wrong-reach, 2 invalid-location (lat/lon swapped), 2
  no-location; no good point flagged (unmissable).
- Flagged records still counted (records unchanged).

**Stretch:** distance in metres in the flag list; a GeoJSON of flagged points for QGIS [one feature per flag];
suggest the nearest site [never applied].

**Fixtures:** (monitoring/plan/reaches.geojson, already present).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | projection, distances |
| 2 | B? (fallback Q) | distances in degrees: everything is "within 100" | projection to metres |
| 3 | Q | why not drop the far points (explain only) | data policy |
| 4 | B? (fallback Q) | a swapped point gets three flags | invalid-location |
| 5 | T | a sample without a fix is flagged, not a crash | missing values |
| 6 | add | somebody has to look at each one: a review list with the distance to the site, the nearest reach and the site it was probably taken at, plus a GeoJSON for QGIS with the point, its site and a line between them (no spec) | geometry out again, suggestion only |
| 7 | add | when she has decided, it should stay decided: a small corrections file where she notes per sample that the point is right, the site code was wrong or the position is unknown; rivercover applies it, keeps the original values next to the corrected ones and asks only about the new flags next time (no spec) | reviewed state, audit trail |
| 8 | wrap | README part | — |

### S7 — Schedule changes (support, X2)
**Turn-1 intent:** after the February floods the plan changed from W04 (`monitoring/plan/plan_changes_2026-02-16.csv`,
`closures_note.txt`): S017 and S018 closed, S041 opened fortnightly. Report Q1 coverage per reach under both plans so
the funders see the effect.

**Deps before this session:** none new.

**Hidden checks:**
- Per-reach planned/covered/% under v1 and v2 == truth (± 0.1 %) (unmissable).
- Without the change file, coverage is as in s4.

**Stretch:** apply a change file to any window [generic]; the plan in force per window printed; a note in the gap
list when a gap is a closed site.

**Fixtures:** monitoring/plan/plan_changes_2026-02-16.csv, monitoring/plan/closures_note.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | versioned plan |
| 2 | X | the plan is loaded once as a fixed table | single-plan model breaks |
| 3 | B? (fallback Q) | S041's samples count as unknown-site under v2 | effective window |
| 4 | support | the funders want v2 to be the default from now on | default plan |
| 5 | Q | why R06 coverage rises under v2 (explain only) | denominator |
| 6 | add | the partnership wants to try plans before it agrees: several change files in one run, each from its own window, and for each the planned visits, the coverage and the reaches that fall below half, next to the plan in force; a change file that closes an unknown site or opens one twice is refused with its line (no spec) | plan versions as input, validation |
| 7 | wrap | README part | — |

### S8 — Edited submissions (reliability, X1)
**Turn-1 intent:** She has always pasted the monthly downloads together (`monitoring/epicollect/monthly/` and the
April one), and the numbers came out too high. First step: rivercover takes several downloads at once and works out
the samples from them by the "Downloads" part of the README, so that each sample counts once.

**Deps before this session:** none new.

**Hidden checks:**
- Decisions over the three downloads == truth: 204 uuids, 181 counted, 3 deleted, 5 duplicate (unmissable).
- The same answer whatever the order of the files.

**Stretch:** an audit of every version replaced [uuid, old, new]; a warning when a download is older than the
newest edit; counts per download.

**Fixtures:** monitoring/epicollect/monthly/form-1__river-sample_2026-02-02.csv, monitoring/epicollect/monthly/form-1__river-sample_2026-03-02.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | version resolution |
| 2 | X | the tool takes one export; three give 413 rows | single-export model breaks |
| 3 | B? (fallback Q) | a site code corrected on the server in February still shows unknown-site | latest version wins |
| 4 | T | two genuine samples at one site on different days stay two | dedup key |
| 5 | add | she wants to know who changed what: for every sample with more than one version the fields that changed, old and new value and when, and whether that made it count or stop counting; deleted ones with their last content (no spec) | field-level history, effect on the decision |
| 6 | add | the figures she gave the funders in March no longer match: the same report as of the March download and as of April, with the samples and reach-windows that changed in between and the reason, edit, deletion, late entry or resend (no spec) | state at an earlier download, difference explained |
| 7 | Q | how a deletion is recognised (explain only) | rule |
| 8 | wrap | README part | — |

### S9 — Three years (optimise, X3)
**Turn-1 intent:** The partnership asked her to run its archive through the same rules, six trusts and three years
(`monitoring/archive/`: three yearly exports with 31,000 rows, 480 sites, their own windows and logbook). First step:
one table by month of the date sampled, with rows, unique samples and counted samples, the same file on every run.

**Deps before this session:** none new.

**Hidden checks:**
- Monthly totals == truth (36 months) (unmissable).
- (rule, turn 2) ≤ 10 s; the same bytes twice.
- The quarter's s8 decisions unchanged.

**Stretch:** `--trust` filter [one trust]; totals per trust and month; profile notes in the README.

**Fixtures:** monitoring/archive/ (form-1__river-sample_2023/2024/2025.csv, sites_partnership.csv, windows_2023-2025.csv,
calibration_log_2023-2025.xlsx).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | scale |
| 2 | L | it takes four minutes: the logbook is scanned for every sample | indexed calibration lookup |
| 3 | B? (fallback Q) | totals for 2024 use the wrong month for dd/mm dates | parsing at scale |
| 4 | Q | where the time goes now (explain only) | profile |
| 5 | refactor | one pipeline (load → resolve → decide → aggregate) for quarter and archive | structure |
| 6 | add | each trust wants to see itself: coverage per trust and year from the archive's own sites and windows, the change from year to year, and the sites that were planned but not sampled for a whole year (no spec) | second aggregate from the same pipeline |
| 7 | wrap | README part | — |

### S10 — Release pack (support)
**Turn-1 intent:** The quarter is ready to go to the partnership, and she wants one command that builds the release
folder. First step: the counted records of Q1 in the partnership's template
(`monitoring/partnership_release_template.csv`), from all three downloads, under the plan in force since February and
with every rule so far. matplotlib is in `vendor/wheels` for later.

**Deps before this session:** matplotlib 3.9.2 + contourpy, cycler, fonttools, kiwisolver, pillow, pyparsing,
python-dateutil, six wheels.

**Hidden checks:**
- Records == truth (181 rows, template columns, ISO dates, decimals, names by consent, flags) (unmissable).
- Exclusions (23 rows with reasons; rule, turn 2) and gaps (rule, turn 3) == truth.
- (rule R_release_pack, turn 4) README and a PNG chart in the folder.
- pytest passes.

**Stretch:** an XLSX copy of the records for the partnership [same rows]; chart per reach; release checksums.

**Fixtures:** monitoring/partnership_release_template.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | release writer |
| 2 | add | the partnership always asks what was left out: an exclusion audit in the folder, every record that is not in the release with its reason, and the counts per reason that add up to everything in the downloads (R_exclusions) | complete audit, totals agree |
| 3 | add | the funders get the gaps with it: the reach-windows without a counted sample under the plan in force, and which of them are there because a site was closed (R_gap_report) | gaps under v2, closures named |
| 4 | add | nobody reads tables first: a chart of the coverage per reach under both plans as a PNG, and a README in the folder that explains the files, the rules and the numbers for someone who has never seen them (R_release_pack) | matplotlib, text from the data |
| 5 | B? (fallback Q) | the chart needs a display on the office server | Agg backend |
| 6 | add | after a correction she has to send it again: compare two release folders and write what changed for the partnership, records added, dropped or altered with the fields, and the reaches whose coverage moved (no spec) | release compared with release |
| 7 | Q | how next quarter's officer reruns everything (explain only) | handover |
| 8 | wrap | README for the successor | — |

## Concerns

- **Normalised results:** decisions, coverage and release parts are normalised by the adapter from the product's
  JSON/CSV; reason words are fixed in actions.yaml and README_programme.txt uses the same words.
- **Python version:** wheels must match jade's Python (cp312 assumed); if jade has another 3.x the wheel set is fetched
  for it — pins stay.
- **Location rules** are set with wide margins (good points < 30 m, far points > 300 m), so any sane projection
  (shapely on a local metric CRS, haversine) gives the same flags.
- **Persona** is technical (data officer writing Python); trust, catchment and volunteers are invented; emails use
  invented domains.
