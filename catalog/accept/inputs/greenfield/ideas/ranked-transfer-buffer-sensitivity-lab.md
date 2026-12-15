# connbuf — feeder-bus to train connection analysis from GTFS and AVL actuals (Go 1.21+, cobra s1, yaml.v3 s4, gonum/stat s5, protobuf protowire s6, vendored modules, SVG to file)

**Status:** new (phase 2, 2026-12-11) · **Domain:** public transport planning · **Depth:** 4/5
**File id:** `ranked-transfer-buffer-sensitivity-lab` (product name `connbuf`; the id is kept).

**Persona:** Henrik Aasland, 39, service planner at a regional bus operator in western Norway (fictional,
Kvamsfjord Rutebil) whose feeder routes meet an hourly rail line at two interchanges. Customers complain about
watching the train leave; the commercial scheduling package exports GTFS but knows nothing about real delays. The
operator's small data team writes its AVL ingest in Go, so he does too; he reads GTFS files in a text editor, uses
QGIS and Excel, and wants a single binary the duty manager can run on Windows.

**Why not an existing tool:** GTFS validators check the files, not connections; trip planners assume the timetable;
the AVL vendor's portal reports punctuality per trip, never "the 07:50 train to the 07:55 bus broke 2 days out of 18".

## Stack

**Language / toolchain:** Go 1.21 or later (`go 1.21` in go.mod; jade's Go), modules vendored with `go mod vendor`
and built with `GOFLAGS=-mod=vendor GOTOOLCHAIN=local`; `go test ./...`; binary `bin/connbuf`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| github.com/spf13/cobra v1.8.1 (+ spf13/pflag v1.0.5, inconshreveable/mousetrap v1.1.0) | subcommands `trip`, `days`, `connections`, `reliability`, `compare`, `rebook`, `realtime`, `pathways`, `scenario`, `network`, `export` | vendor/ | s1 |
| gopkg.in/yaml.v3 v3.0.1 | buffer option and scenario files | vendor/ | s4 |
| gonum.org/v1/gonum v0.15.1 (stat) | delay quantiles (`stat.Quantile`, Empirical) | vendor/ | s5 |
| google.golang.org/protobuf v1.35.2 (encoding/protowire) | GTFS-Realtime TripUpdates decoded from the wire format (no protoc on jade, no generated bindings) | vendor/ | s6 |

**Kept hand-written (the measurable core):** GTFS reading (zip, BOM, service-day times past 24:00, calendar and
calendar_dates), the connection rule, transfer times (transfers.txt, house defaults, the 0-second export error),
joining bus AVL and rail actuals (train numbers, station names, clock times past midnight), break counting, delay
replay for options, rebooking, GTFS-RT field mapping, pathway shortest paths with one-way gates and step-free
rules, paired bootstrap scenarios, the year-scale network run, SVG charts and the decision note.

**System libraries:** none. **Vendoring:** `vendor/` (≈ 25 MB with gonum) committed; `bin/`, `out/` gitignored.

**Growth set:** cobra s1; yaml.v3 s4; gonum s5; protobuf s6.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go on jade; modules vendored; `GOTOOLCHAIN=local` so no toolchain download |
| Run offline | PASS | files in, files out (tables, JSON, CSV, Markdown, SVG) |
| Assets obtainable | PASS | all generated (`gen/make_connbuf.py`, seed 2207): GTFS zips, AVL and rail actuals, survey, 301 GTFS-RT snapshots hand-encoded in the protobuf wire format, pathways, a year of the 60-route network |
| Testable objectively | PASS | the reference in the generator re-reads the written files (incl. decoding the .pb snapshots) and applies the house rules |
| Size | PASS | 3 MB samples for s1–s8; s9 42 MB staged (40 MB of daily AVL .csv.gz not committed, `make`) |
| Growth | PASS | from one itinerary to a year of the whole network and a decision note |
| Vendored weight | PASS | ≈ 25 MB |

## Assets

**Where the persona keeps it:** the project folder is his `connbuf` repo with `gtfs/`, `avl/`, `rail/`, `survey/`,
`options/`, `notes/`, `rt/`, `scenarios/` next to the code.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-transfer-buffer-sensitivity-lab/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s3, s4, s6, s7, s8, s9); earlier files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `gtfs/rutedata-2026-vaar.zip`: rail line L4 (5 stations, hourly, a 23:45 late train) + bus 410, 412, 415; weekdays; 412 cancelled 13 March in calendar_dates; stops.txt with a BOM | generated, CC0 | 12 KB | s1 → |
| `gtfs/transfers.txt` (one 0-second row, one type 3) + `notes/CONNECTIONS.txt` (the house rule) | generated / own | 2 KB | s2 → |
| `avl/avl-2026-03.csv` (13,485 bus AVL rows, ISO local times, 58 blank rows, 25 duplicated rows) + `rail/togdata-2026-03.csv` (rail operator actuals by train number and station name, clock times) | generated | 1.4 MB | s3 → |
| `survey/overgang-telling-2026-02.csv` (riders per connection), `options/a-415-hold.yaml`, `options/b-412-hold.yaml`, `notes/MODEL.txt` | generated / own | 10 KB | s4 → |
| `rt/2026-04-14/tripupdates-<epoch>.pb` (301 snapshot files 06:30–09:00, three of them stalled re-sends), `notes/gtfs-rt-fields.txt` | hand-encoded protobuf, CC0 | 1.3 MB | s6 |
| `gtfs/rutedata-2026-04.zip` (+ pathways.txt, generic nodes, an exit gate, a one-way pathway) + `notes/vossgata-heis-ute.txt` (lift outage 20 April–15 May) | generated | 13 KB | s7 |
| `scenarios/hold-412.yaml` (bootstrap, seed 4421, 2000 draws), `scenarios/replay-415.yaml` | own | 1 KB | s8 |
| `gtfs/rutedata-2025-2026-hele-nettet.zip` (60 routes, 2,574 trips, 9 holidays), `avl/avl-YYYY-MM-DD.csv.gz` × 252 (not committed), `rail/togdata-2025-04_2026-03.csv` | generated | 42 MB | s9 |
| `check_inputs/feed_calendar_dates_only.zip`, `check_inputs/avl_bad_rows.csv` | generated, never staged | 50 KB | s1, s3 checks |
| truth `s1…s10.json` | reference in the generator | 50 KB | hidden checks only |

**Gaps / synthesised stand-ins:** the network, the operator, the rail operator and the place names are invented
(generic Norwegian toponyms); delays are drawn from simple seeded distributions with planted incidents, not from a
real AVL archive. GTFS and GTFS-Realtime are the real public specifications.

## Product thinking

**Vision.** Ask the archive how the timetable's promised connections really behave, try buffer changes on the
recorded delays, see the passengers they cost, and hand the manager a note he can rerun.

**Who uses it and why.** Henrik for timetable changes; the duty manager for "did they make it this morning"; the
planning manager reads the decision note.

**Core domain model.**
- `Feed`: stops (stations, platforms, bays, nodes), routes, trips, stop times as service-day seconds, service dates.
- `Connection`: arriving trip + stop, departing trip + stop, gap, minimum transfer and its source, slack.
- `Observation`: date, actual arrival/departure for a trip at a stop (bus AVL or rail actuals).
- `Option` / `Scenario`: trip shifts, delay method (replay / bootstrap days), seed, draws.
- `Prediction`: snapshot time, predicted time, uncertainty.

**Hard technical cores.**
- GTFS service days: 24:40 is the same service day; the rail file says 00:52 for a train due 24:30.
- Joining two actuals sources with different keys (trip_id vs train number + station name).
- Not counting cancelled days or missing logger rows as breaks; duplicates once.
- Protobuf wire-format decoding with delay-only events and UTC epoch seconds.
- Shortest paths over pathways with one-way gates, mode exclusions and dated outages.
- Paired bootstrap: same day draws for before and after; byte-identical reruns.
- A year of 60 routes (≈ 2.5 M AVL rows in 252 gzip files) in under a minute.

**Done at month 10.** `connbuf` reads GTFS and actuals, lists and checks planned connections, counts breaks,
compares buffer options in lost passengers, rebooks missed passengers, follows realtime predictions with their
uncertainty, uses walking paths and outages, runs paired seeded scenarios, handles the whole network for a year and
exports a pinned decision note.

**Session-killer guards.**
- Turn 1 of every session: "the data is in the project folder; nothing else can be copied onto that machine" and
  "keep build output and test files inside the project folder".
- Turn 1 of s1 names the vendored modules (cobra in vendor/, `-mod=vendor`, `GOTOOLCHAIN=local`; no internet).
- The s9 archive is read straight from .csv.gz; nothing is unpacked into the project.

**Product over months:** trips → planned connections → real delays → buffer options → rebooking → realtime →
walking paths → paired scenarios → whole network → decision note.

**Planted clashes (X):**
- **X1 (s2 → s7): a transfer time is one number vs a transfer time is a walk.** s2 uses transfers.txt and station
  defaults; in s7 pathways replace them at Vossgata, differ by direction (a one-way exit gate) and by passenger
  (step-free), and change by date (the lift outage).
- **X2 (s3 → s6): an outcome is a recorded time vs an outcome is a prediction with uncertainty.** s3 counts what
  happened; s6 must decide from snapshots, before it happens, with an uncertainty that turns "fine" into "at risk".
- **X3 (s4 → s8): a what-if is a replay vs a what-if is a paired experiment.** s4 replays March; s8 draws whole days
  with a seed, and only paired draws make "before vs after" differ only where the change is.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `connbuf trip|days|connections|reliability|compare|rebook|realtime|pathways|scenario|network|export`
with `--feed`, `--transfers`, `--avl`/`--avl-dir`, `--rail`, `--survey`, `--rt`, `--date`, `--connection FROM>TO`,
`--summary`, `--json`; connections are named `from_trip>to_trip`; `go test ./...` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Trips from GTFS** (add) | passengers watch the train leave and nobody knows which connections are too tight; first print one trip from the GTFS export: the 410 from Bjørkhaug to the 07:42 train at Vossgata (running days turn 3, train numbers turn 4) | 07:31 → 07:42 (1807) → 08:27, 11 min; 24:30/24:40 after midnight; 412 runs 21 March days; calendar_dates-only feed | gtfs/rutedata-2026-vaar.zip | start, B?, add+Q, M, T, wrap | cobra |
| 2 | **Planned connections** (add) | every planned connection at the interchanges with its slack, impossible ones marked (tightest line pairs turn 4) | 155 per weekday; 17 impossible (412 :45 → train :52); the 0 s row flagged → 4 min default; 1 min slack 07:50 → 07:55; night connection | gtfs/transfers.txt, notes/CONNECTIONS.txt | start, B?, Q, add (tightest line pairs), T, wrap | none new |
| 3 | **Real delays** (add, **X2**) | how often each connection broke in March from the bus AVL and the rail actuals (chart turn 3, by hour and weekday turn 4) | 94 breaks / 2,998 observed; 07:50 → 07:55: 2 of 18; 19 March night train (00:52 by the clock); cancelled 13 March not a break; SVG chart | avl/avl-2026-03.csv, rail/togdata-2026-03.csv | start, B?, add+Q, add (hour and weekday), T, C?, wrap | none new |
| 4 | **Buffer options** (add, **X3**) | hold the 415 two minutes vs hold the 412 two minutes: connections broken with each on March's delays (passengers lost turn 4) | lost 652.9 today, 315.5 (415 hold), 355.2 (412 hold); breaks 94/46/51; unsurveyed = 0 riders | survey/…, options/a-415-hold.yaml, b-412-hold.yaml, notes/MODEL.txt | start, B?, X, add (passengers lost), T, wrap | yaml.v3 |
| 5 | **Rebooking** (add) | when a connection breaks, the next way on and how late (how late people end up in general turn 3) | 94 broken, 3 with no alternative (19 March 24:40 night bus; 22:38 415 twice); 412 → 30 min later; p90 60 min | (none new) | start, B?, add+Q, M, T, wrap | gonum |
| 6 | **Realtime snapshots** (support, **X2**) | read the TripUpdates archive for 14 April: when a connection was first predicted to break (at risk with the uncertainty turn 3) | first "breaking" for the 07:33 → 07:38 at Eikeland at 07:08 local; 16 of 21 at risk; delay-only trips; UTC → CEST; stalled copies | rt/2026-04-14/*.pb, notes/gtfs-rt-fields.txt | start, B?, add (at risk), M, T, wrap | protobuf |
| 7 | **Station walking** (add, **X1**) | transfer times at Vossgata from the shortest walk in pathways (step-free turn 4, the lift outage turn 5) | step-free 412 → southbound impossible (470 s needed, 420 s gap) ×17; stairs 165 s; exit gate one-way; before 20 April possible | gtfs/rutedata-2026-04.zip, notes/vossgata-heis-ute.txt | start, X, B?, add (step-free), add (lift outage), T, wrap | none new |
| 8 | **Paired scenarios** (reliability, **X3**) | before/after with the same seeded delay draws; reruns identical (how sure turn 4, replay scenarios turn 5) | 104 untouched connections identical; same bytes twice; rate ≈ 0.21 → 0; replay = s4 numbers | scenarios/hold-412.yaml, replay-415.yaml | start, B?, W?, add (how sure), add (replay), T, wrap | none new |
| 9 | **Whole network** (optimise) | all 60 routes and a year of AVL: observed and broken per connection and in total (under a minute turn 2, per interchange turn 5) | totals = reference; holidays not observed; per station; < 60 s; < 1 GB | gtfs/rutedata-2025-2026-hele-nettet.zip, avl/*.csv.gz, rail/togdata-2025-04_2026-03.csv | start, L, B?, W?, add (per interchange), O?, wrap | none new |
| 10 | **Decision note** (support / remove) | a decision note with before/after numbers and every input pinned (the old `--avl` path goes turn 3, changed connections turn 4) | 652.9 → 315.5; sha256 of feed and AVL; byte-identical; the old single-file `--avl` reliability path goes | (none new) | start, B?, remove, add, outside, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its table/JSON output, the edge cases and its Go
tests. Merge two neighbouring small turns rather than sending a five-minute one.

### S1 — Trips from GTFS (add)
**Turn-1 intent:** customers complain about watching the train leave, and the scheduling package knows nothing about
how its connections hold up, so Henrik wants a Go command-line tool, connbuf, to find the bus-train connections that
need more time. First step: read the GTFS export from the scheduling system (gtfs/rutedata-2026-vaar.zip) and print
one passenger's trip through an interchange, with each leg, the dwell and the minutes to change; he starts with the
route 410 bus from Bjørkhaug to the 07:42 train at Vossgata. cobra is vendored; build with -mod=vendor and
GOTOOLCHAIN=local; no internet.

**Deps before this session:** github.com/spf13/cobra v1.8.1, github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0 in `vendor/` with go.mod / go.sum / vendor/modules.txt.

**Hidden checks:**
- 410-I-0705: dep Bjørkhaug 07:05, arr Vossgata 07:31; train 1807 (its number: R_train_number, turn 4; L4-N-0724) dep 07:42, arr Hovland 08:27; 11 min.
- Last southbound train L4-S-2345 arrives Vossgata 24:30, night bus 410-U-2440 leaves 24:40 (service day kept).
- (R_days, turn 3) Route 412 runs 21 weekdays in March 2026 (calendar_dates removes 13 March); others 22.
- (R_calendar_dates, turn 3) A feed with calendar_dates.txt only (no calendar.txt) gives the same trip.
- stops.txt starts with a UTF-8 BOM; the first column still reads as stop_id.
- `go test ./...` passes offline.

**Stretch (driver pulls if the model finishes early):** `--json` trip output; the whole day's trains at a station
as a departure board [= feed]; service days per route as a calendar strip.

**Fixtures:** `gtfs/rutedata-2026-vaar.zip`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | GTFS reading + trip |
| 2 | B? (fallback Q) | the night bus is missing / shows as 00:40 before the train | times past 24:00 |
| 3 | add+Q | a driver asks whether the 412 ran on 13 March: which days a route runs in a month, and how many; what calendar_dates means for 13 March | service dates |
| 4 | M | nobody at the station knows a trip_id: trains go by their train number in the trip | trip_short_name |
| 5 | T | trip + days together for a date | combined |
| 6 | wrap | README and tests | — |

### S2 — Planned connections (add)
**Turn-1 intent:** wants every planned connection at the interchanges on a weekday, with the gap, the minimum
transfer time and the slack, impossible ones marked. The rule the planning group uses is in notes/CONNECTIONS.txt;
the transfer times come from gtfs/transfers.txt, which the scheduling system exports separately.

**Deps before this session:** none new.

**Hidden checks:**
- 155 planned connections on 2 March (both interchanges).
- 17 impossible: every 412 arriving at :45 to the southbound train at :52 (transfers.txt says 8 min over the
  footbridge, 7 min gap).
- transfers.txt VSG:2 → VSG:B1 = 0 s flagged as an export error; the Vossgata default (4 min) used.
- L4-S-0705 → 412-U-0755: 5 min gap, 4 min default, 1 min slack.
- L4-S-2345 → 410-U-2440 is a connection (10 min, service day).
- Same route never connects (the train with itself).

**Stretch (driver pulls if the model finishes early):** connections per hour as a table; `--json`; the
transfers.txt rows that never matter.

**Fixtures:** `gtfs/transfers.txt`, `notes/CONNECTIONS.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | connection rule |
| 2 | B? (fallback Q) | a 0-minute transfer at Vossgata looks too good | the 0 s row |
| 3 | Q | first departure per route and direction only? explanation | window rule |
| 4 | add | one weekday is a long list: he wants to see it per pair of lines and interchange over all weekdays of the month, with how many connections, the smallest slack, and at what hours the tight ones (under 2 minutes) are | line-pair table (no spec) |
| 5 | T | connections + trip view for one bus | combined |
| 6 | wrap | README | — |

### S3 — Real delays (add, X2)
**Turn-1 intent:** wants a month of reality: the AVL vendor's March export (avl/avl-2026-03.csv) for the buses and the
rail operator's actuals (rail/togdata-2026-03.csv, by train number and station name, clock times only). How often did
each connection break, out of the days it was observed, by the planning group's rule in notes/CONNECTIONS.txt?

**Deps before this session:** none new.

**Hidden checks:**
- 2,998 observed connections, 94 breaks (impossible-by-plan connections reported separately).
- L4-S-0705 → 412-U-0755: observed 18, broke 2.
- 19 March: the late train's "00:52" is service-day 24:52 → the 24:40 night bus broke (1 of 20).
- 13 March: 412 cancelled → 412-I-0702 → L4-N-0724 observed 19 (one logger gap), never a break.
- 25 duplicated AVL rows counted once; 58 blank rows unobserved.
- The bar chart is written as an SVG file (R_chart, turn 3).

**Stretch (driver pulls if the model finishes early):** worst 5 [the 19:33 → 19:38 415 at Eikeland first]; breaks by
hour; an AVL file with broken lines [check input] reports how many lines it skipped.

**Fixtures:** `avl/avl-2026-03.csv`, `rail/togdata-2026-03.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | actuals join |
| 2 | B? (fallback Q) | the night bus never breaks, but 19 March was a mess | clock times past midnight |
| 3 | add+Q | an SVG chart of the break rates; what to do with blank rows | chart + gaps |
| 4 | add | the drivers say it is the Friday afternoons: the same breaks by weekday and hour of the planned arrival, per interchange | breaks by time (no spec) |
| 5 | T | reliability + connections in one table; the cancelled Friday does not count | combined, calendar_dates |
| 6 | C? (fallback L) | its claim "no duplicates in the export" → 25 duplicates | duplicates |
| 7 | wrap | README | — |

### S4 — Buffer options (add, X3)
**Turn-1 intent:** two proposals for the autumn timetable: hold the 415 at Eikeland two minutes for the southbound
train (options/a-415-hold.yaml), or hold the 412 at Vossgata two minutes (options/b-412-hold.yaml). With March's
delays replayed on the shifted trips, as in the first two points of notes/MODEL.txt, how many connections would have
broken today, with the one and with the other?

**Deps before this session:** gopkg.in/yaml.v3 v3.0.1 added to vendor/.

**Hidden checks:**
- (R_riders, turn 4) Passengers lost in March: today 652.9; 415 hold 315.5; 412 hold 355.2 → the 415 hold wins.
- Breaks: 94 / 46 / 51.
- (R_riders, turn 4) A connection the survey did not count (412-I-0719 → 410-U-0758) has 0 riders.
- The 412-only rows are unchanged by the 415 option.

**Stretch (driver pulls if the model finishes early):** both holds together; lost passengers per hour; an SVG bar
chart of the three totals.

**Fixtures:** `survey/overgang-telling-2026-02.csv`, `options/a-415-hold.yaml`, `options/b-412-hold.yaml`,
`notes/MODEL.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | option replay |
| 2 | B? (fallback Q) | the held bus now "loses" its connection because it left the 15-minute window | promised connections kept |
| 3 | X | replaying one month can't say anything about luck | replay limits |
| 4 | add | breaks are not what the manager asks about, riders are: passengers lost per option, with the transfer counts in survey/overgang-telling-2026-02.csv and the rest of notes/MODEL.txt, and which connections make the difference | R_riders: passengers lost |
| 5 | T | compare + reliability for the winner | combined |
| 6 | wrap | README | — |

### S5 — Rebooking (add)
**Turn-1 intent:** when a connection breaks, what happens to the passenger? For every broken one in March: the next
departure of the same route and direction they can still make, and how much later than planned that is; when nothing
leaves any more that night, say so.

**Deps before this session:** gonum.org/v1/gonum v0.15.1 added to vendor/.

**Hidden checks:**
- 94 broken instances; 3 with no alternative: 19 March 24:40 night bus; 19 and 20 March 22:38 415.
- A missed 07:55 412 → the 08:25, 30 minutes later.
- (R_quantiles, turn 3) p50 and p90 of extra waiting: 60 minutes (empirical quantile).
- The next departure must itself be reachable (its actual time against the actual arrival).

**Stretch (driver pulls if the model finishes early):** rebooking per connection; passengers × minutes lost;
`--json`.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rebooking |
| 2 | B? (fallback Q) | the night bus "rebooks" onto tomorrow morning | no alternative |
| 3 | add+Q | how late do people end up in general: the median and the 90th percentile of the extra wait, over all and per interchange (gonum is vendored for it); which quantile definition is that | R_quantiles: gonum |
| 4 | M | the next bus might be late too: use its actual time | actual-based |
| 5 | T | rebook + options: lost minutes per option | combined |
| 6 | wrap | README | — |

### S6 — Realtime snapshots (support, X2)
**Turn-1 intent:** the vendor's new GTFS-Realtime TripUpdates feed: an archive of snapshots every 30 s for the morning
of 14 April (rt/2026-04-14/). When did the predictions first say that a connection would break, and did it? That is
how early somebody could have held the bus. notes/gtfs-rt-fields.txt has the field numbers; protobuf is vendored
(wire-format level, no generated code).

**Deps before this session:** google.golang.org/protobuf v1.35.2 added to vendor/ (encoding/protowire).

**Hidden checks:**
- L4-S-0705 → 415-U-0738 (Eikeland): first predicted breaking at the 07:08:00 snapshot (local); it did break.
- (R_at_risk, turn 3) 16 of the 21 connections arriving 06:40–09:00 were at risk at some point; 5 predicted breaking.
- Times are local (CEST), not UTC (05:08 would be wrong).
- Delay-only trips (e.g. 410-U-0758) get predicted times from the schedule + delay.
- The stalled re-sent snapshots (same header timestamp) are noticed (R_stalled, turn 4).

**Stretch (driver pulls if the model finishes early):** predicted vs actual minutes for each flagged connection;
lead time of the warning; `--json`.

**Fixtures:** `rt/2026-04-14/tripupdates-*.pb`, `notes/gtfs-rt-fields.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | wire decoding + risk |
| 2 | B? (fallback Q) | all times two hours early | UTC → local |
| 3 | add | by the time a break is predicted it is often too late: also when each connection was first at risk, once the uncertainty is counted, worst case both ways, and how many of the morning were at risk at all | R_at_risk: uncertainty |
| 4 | M | can he trust the archive: some buses only send delay, and the feed stalled a few times; say per run how many trips came as delay only and which snapshots were the same one re-sent, so nobody counts them as news | R_stalled: delay-only events, re-sent copies |
| 5 | T | realtime + the planned connection list | combined |
| 6 | wrap | README | — |

### S7 — Station walking (add, X1)
**Turn-1 intent:** the new export (gtfs/rutedata-2026-04.zip) has pathways.txt for Vossgata, so the guess of four
minutes can go: the transfer time there becomes the shortest walk between the two stops plus 60 s, and the planned
connections use it. The other interchanges stay as they are.

**Deps before this session:** none new.

**Hidden checks:**
- Bus bay → platform 2: 105 s by stairs; (turns 4–5) 145 s step-free, 410 s step-free during the outage (the exit gate is
  one-way out of the platform); platform 2 → bay: 200 s step-free during the outage.
- (R_dates, turn 5) On 21 April a step-free passenger from 412-I-0719 cannot make L4-S-0705 (470 s needed, 420 s gap); 17 such.
- By the stairs the same change is possible (165 s, slack 255 s).
- (R_dates, turn 5) On 14 April (before the outage) step-free is possible.
- Eikeland still uses transfers.txt.

**Stretch (driver pulls if the model finishes early):** the path itself (pathway ids); outages from a file of
several dates; pathways for Eikeland when they arrive.

**Fixtures:** `gtfs/rutedata-2026-04.zip`, `notes/vossgata-heis-ute.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | shortest paths |
| 2 | X | transfers.txt said 8 minutes; the walk says less: which wins | one number vs walk |
| 3 | B? (fallback Q) | from the bus to platform 2 it uses the exit gate backwards | one-way pathways |
| 4 | add | a wheelchair user wrote in: the same answer for step-free passengers, without stairs or escalators, next to the one for everybody, and which changes only work for the one and not the other | step-free mode (checked with turn 5) |
| 5 | add | the station manager wrote that the lift to platform 2 is out for a month (notes/vossgata-heis-ute.txt): which changes are impossible step-free on a date in that time, and the normal answer before and after it | R_dates: dated outages |
| 6 | T | pathways + reliability at Vossgata | combined |
| 7 | wrap | README | — |

### S8 — Paired scenarios (reliability, X3)
**Turn-1 intent:** the planning manager does not trust one month: March may just have been lucky.
scenarios/hold-412.yaml draws whole recorded days with replacement (2000 draws, seed 4421), for the timetable as it is
and with the 412 held. He wants each connection's break rate before and after, on the same draws for both so that only
the hold differs, and the same file again when somebody reruns it.

**Deps before this session:** none new.

**Hidden checks:**
- The 104 connections the 412 hold does not touch have identical results before and after.
- Running the same scenario twice gives the same bytes.
- L4-S-1605 → 412-U-1655 break rate ≈ 0.21 before (March), 0 after.
- (R_replay, turn 5) replay-415 gives the s4 numbers (652.9 → 315.5).

**Stretch (driver pulls if the model finishes early):** confidence interval of the difference; draws as a
parameter sweep; the scenario's inputs listed with hashes.

**Fixtures:** `scenarios/hold-412.yaml`, `scenarios/replay-415.yaml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | paired bootstrap |
| 2 | B? (fallback Q) | before and after differ on connections the hold doesn't touch | pairing |
| 3 | W? (fallback M) | faster with goroutines, but reruns differ | determinism |
| 4 | add | how sure is it: the spread of the passengers lost over the draws, before, after and the difference, as a range he can quote, and in how many of the draws the hold is worse | interval of the difference (no spec) |
| 5 | add | the s4 comparison belongs in the same place: scenario files that just replay the month, like scenarios/replay-415.yaml, with the passengers lost before and after | R_replay |
| 6 | T | scenario + compare agree | consistency |
| 7 | wrap | README | — |

### S9 — Whole network (optimise)
**Turn-1 intent:** the manager asks whether this is only a Vossgata problem, so now the whole network: 60 routes
(gtfs/rutedata-2025-2026-hele-nettet.zip), a year of the AVL vendor's daily files (avl/avl-YYYY-MM-DD.csv.gz, 252 of
them) and the rail actuals for the year (rail/togdata-2025-04_2026-03.csv). How often was each connection observed and
how often did it break, and the totals for the year?

**Deps before this session:** none new.

**Hidden checks:**
- Observed and broken totals = reference (1,033,176 observed, 106,330 broken).
- (R_per_station, turn 5) Per interchange (VSG 1,821 broken; EIK 4,715).
- 410-I-0705 → L4-N-0724 observed on 250 days (9 holidays removed, logger gaps).
- Under 60 s (R_minute, turn 2); peak memory under 1 GB (R_memory, turn 2).

**Stretch (driver pulls if the model finishes early):** worst 10 network-wide [= reference]; per-month trend;
`--json`.

**Fixtures:** `gtfs/rutedata-2025-2026-hele-nettet.zip`, `avl/` (252 `.csv.gz`), `rail/togdata-2025-04_2026-03.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | L | he reruns this after every timetable draft: under a minute on the planning PC, and it only has 1 GB to spare; what does it take now | R_minute, R_memory: limits |
| 3 | B? (fallback Q) | Easter shows as a month of broken connections | holidays |
| 4 | W? (fallback M) | parallel reading, but the totals changed | correctness under concurrency |
| 5 | add | where to look first: per interchange, observed and broken, and at each the ten connections that broke most, month by month | R_per_station: grouping, trend |
| 6 | O? (fallback L) | the March month gives different numbers than in s3 | regression |
| 7 | wrap | README | — |

### S10 — Decision note (support / remove)
**Turn-1 intent:** the planning manager wants the decision on paper: a short note with the chosen option, the 415
hold, and the passengers lost before and after it, with every input pinned by its sha256 so that he can rerun it.

**Deps before this session:** none new.

**Hidden checks:**
- Note says 652.9 → 315.5 passengers lost (the 415 hold).
- sha256 of the feed zip and the March AVL file in the note.
- Exported twice → identical files.
- (R_old_avl, turn 3) `--avl FILE` → non-zero exit naming its replacement.
- No HTML (R_plain, turn 5).

**Stretch (driver pulls if the model finishes early):** a rerun command line in the note that reproduces it;
the note in Norwegian; the chart embedded as a file link.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? (fallback Q) | the pinned hash differs from sha256sum | hashing |
| 3 | remove | the old single-file --avl reliability path from s3 goes, the daily folder replaced it; whoever still types it must be told what to use | R_old_avl: removal |
| 4 | add | which passengers notice: the connections the option changes as a CSV next to the note, with break rate, slack and passengers lost before and after, and the SVG chart of both for them | detail (no spec) |
| 5 | outside | the manager wants the note in the format their wiki imports (Markdown only) | R_plain: format |
| 6 | wrap | README for the next planner | — |

## Concerns

- The 0..15-minute "first departure" rule creates coincidental bus-bus connections in the s9 network (most s9
  breaks are at Strandvik's bus-bus pairs); that is what the house rule says, and the checks use it.
- s6 predictions are synthetic (noise shrinking towards the event); the checks only use the stated rule.
- s8 bootstrap numbers depend on the model's RNG; checks use the paired property, byte-identical reruns and a
  0.05 tolerance on the rate, not exact draws.
- The s9 archive takes ~5 min to regenerate (`python3 -I gen/make_connbuf.py`); it is not committed.
