# portcalls — AIS port-call register for a river port and its Gulf anchorage (Rust stable, csv + chrono + geo + geojson + clap, zip from s6, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#13`, audit verdict PASS) · **Domain:**
maritime / port operations / AIS · **Depth:** 4/5 · **Card id:** `portcalls`

**Persona:** Rafael Medeiros, 36, port operations analyst in the planning office of a Gulf coast port authority
(fictional employer; his study area is the Mobile River harbour and the anchorage off the bay entrance). Terminal
operators dispute the authority's congestion figures, and the authority's own numbers come from pilot logs that miss
anchorage time. He did GIS work in Python for years and now writes Rust for anything that has to run over a lot of
data. He drew the berth and anchorage polygons himself over the chart (his own ids, not the terminals' names). Exact
about time zones (everything in UTC, like the AIS files), sceptical of single data points.

**Why not an existing tool:** pyais decodes AIVDM and MovingPandas handles trajectories, but there is no open tool
that turns AIS into a defensible port-call register with wait, dwell and berth occupancy, re-runnable over a year.

## Stack

**Language / toolchain:** Rust stable (1.82), one crate `portcalls` (lib + bin), `cargo --offline` against a vendored
registry.

| Crate | Why (one line) | From |
|---|---|---|
| csv 1.3.1, serde 1.0.215 (derive) | the daily AIS CSVs, register output | s1 |
| chrono 0.4.38 | timestamps, UTC days | s1 |
| clap 4.5.21 (derive) | command line | s1 |
| geo 0.29.3, geojson 0.24.1 | his polygons, point-in-polygon | s2 |
| zip 2.2.0 (default-features = false, features = ["deflate"]) | the year's daily zips | s6 |

**Kept hand-written (the measurable core):** cleaning rules, per-vessel tracks, the visit/stay logic, the state
machine, call assembly (anchorage → berth(s) → departure, berth shifts), wait/dwell/occupancy, the jump filter and
minimum dwell, the AIVDM decoder (6-bit armour, types 1–3 and multi-sentence 5, tag-block timestamps), the
per-vessel segment index, dated polygon versions.

**System libraries:** none. **Size:** vendored crates ≈ 60 MB, target ≈ 400 MB; his files 12 MB plus a 54 MB year.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cargo vendor |
| Run offline | PASS | files in, text out |
| Assets obtainable | PASS | **real** NOAA/BOEM Marine Cadastre AIS 2023-01-01..08 (public domain), cut to the harbour box and AIS types 70–89 (85 000 positions, 48 vessels); polygons drawn over real moored clusters; the year and the receiver log are derived from the real days |
| Testable objectively | PASS | arrival/departure times, wait/dwell hours, occupancy hours, call counts |
| Size | PASS | committed ≈ 12 MB; the year (54 MB) is regenerated |
| Growth | PASS | tracks → states → register → robustness → stage split → a year → explicit transitions → a second source → an index → dated layouts |

## Assets

**Where the persona keeps it:** `ais/` (daily files as downloaded and cut), `zones/` (his GeoJSON), `receiver/` (the
port's AIVDM logs), `ais_year/` (the year's daily zips), `notes/`. **Local set:** `assets/portcalls/`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `ais/AIS_2023_01_01_mobile.csv` … `_03` | **real** Marine Cadastre AIS (public domain); one SOG 102.3 row, one duplicate timestamp | 3.8 MB | s1 |
| `zones/berths_anchorages.geojson` (19 berths, 2 anchorages) | his polygons (synthetic over real clusters) | 6 KB | s2 |
| `ais/AIS_2023_01_04_mobile.csv`, `_05` | real | 2.4 MB | s3 |
| `ais/AIS_2023_01_06_mobile.csv` … `_08` (two ships slow briefly inside a neighbour's polygon) | real | 3.7 MB | s4 |
| `ais_year/AIS_2023_MM_DD_mobile.zip` × 365 | the real eight days replayed in 8-day blocks with shifted MMSIs; regenerated, not committed | 54 MB | s6, s9 |
| `receiver/aivdm_2023-01-06.log` … `_08` | real positions of days 6–8 encoded as AIVDM (types 1 and 5, tag-block time), six planted position jumps | 2.3 MB | s8 |
| `zones/berths_anchorages_2023-02-edit.geojson`, `notes/nw12_merge_2023-02.txt` | NW-1 + NW-2 merged | 6 KB | s9 |
| `zones/berths_anchorages_versions.geojson`, `notes/p2w_split_2023-01-05.txt` | P2-W split into P2-W1/P2-W2 from 5 January | 7 KB | s10 |
| `check_inputs/ais_jump_GHAT_2023-01-06.csv` | one real track with one position thrown into CT-1; never staged | 0.1 MB | s4 |
| `truth/portcalls.json` | `gen/ref.py` | 64 KB | all |

## Product thinking

**Vision.** A register the terminals cannot argue with: every call's wait, dwell and berth, traceable to AIS points,
re-runnable over a year when a polygon changes.

**Who uses it and why.** Rafael for the monthly congestion report; terminal operators for disputes; the harbour master
for berth occupancy.

**Core domain model.** `Position` (MMSI, UTC time, lat/lon, SOG, status), `Track` (cleaned, per vessel), `Zone`
(berth/anchorage polygon, validity dates), `Visit`/`Stay`, `Transition` (with reason), `PortCall` (anchorage, berths,
arrival, departure, wait, dwell, open flags), `Occupancy` (berth × day).

**Hard technical cores.** Cleaning without losing real data; stays from noisy points; open calls at data edges; berth
shifts; per-day occupancy as a union of intervals; streaming a year per vessel; AIVDM bit-level decoding; an index
that lets a polygon edit re-run only what it touches; layouts that change mid-stay.

**Done at month 10.** A year's register in under two minutes, from either source, with reasons per event and dated
berth layouts.

**Prompt guards.** UTC everywhere; files only; no maps or web output. Prompts quote what Rafael sees (a CSV row, a
terminal's complaint, a pilot log time), never truth.

**Planted clashes (X):**
- **X1 (s2 → s4): any slow point inside a polygon is a stay.** Real ships slow briefly in a neighbour's polygon;
  s4 adds a 30-minute minimum and a jump filter.
- **X2 (s1 → s5): cleaning inside the reader.** s4 adds a second cleaning step; s5 makes cleaning a stage.
- **X3 (s3 → s9): whole re-runs.** A year re-run per polygon edit is too slow; s9 needs a per-vessel segment index.

**Test surface (GUESSES until built):** `portcalls tracks|events|register|occupancy --ais DIR --zones FILE --from D
--to D`, `register --nmea DIR`, `register --summary`; `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read and clean AIS tracks** (add) | a port-call register the terminals cannot argue with; first read and clean the daily AIS files and print the totals | 32 790 positions, 32 vessels; 311001226 duplicate dropped | `ais/…01–03` | B duplicate, add vessel list, add silences, Q status field | csv, serde, chrono, clap |
| 2 | **Berths, anchorages and vessel states** (add, X1) | his polygons; one vessel's timeline of anchored → at berth → departed | SAMSON anchor 18:09 / CT-2 15:17; GHAT TK-1 | `zones/berths_anchorages.geojson` | B point in polygon lon/lat order, add who lies where at a moment, add visits across silences | geo, geojson |
| 3 | **The port-call register and occupancy** (add, X3) | the register: one line per call with wait and dwell | GHAT 21.17/33.08 h; BRITTIN open; TK-1 9.15 h on 3 Jan | `ais/…04–05` | B open calls, add occupancy per day, B shifts, add congestion figures, Q day boundary | none new |
| 4 | **Brief entries and jumps** (fix) | calls that start in the wrong berth: a stay lasts at least 30 minutes | UNI SUNSHINE 10:07 at P2-E; POTINA 13:04 at P2-W; jump file no CT-1 | `ais/…06–08` | add jump filter, B min dwell kills real short stays?, add evidence for a disputed call | none new |
| 5 | **Track cleaning as its own stage** (refactor, X2) | cleaning split from event detection as one stage, outputs unchanged | outputs unchanged | none new | add cleaned-track export, O summary changed, add comparison of two cleanings | none new |
| 6 | **A year of AIS for the port** (optimise) | a year of daily zips in one run of at most two minutes: totals and calls per berth | ≤ 120 s; 1 783 calls; 228 at TK-1 | `ais_year/` | L memory, add months and trends, B day boundaries, add damaged or missing days | zip |
| 7 | **Explicit transitions with reasons** (refactor) | the state machine restructured as explicit transitions, register unchanged | UNI SUNSHINE's P2-W visit explained; register unchanged | none new | add reason per event, O behaviour drift, add rule changes compared, Q codes or text | none new |
| 8 | **The port's own receiver: AIVDM** (support) | the receiver's AIVDM logs decoded into the same model, the same calls | same calls as Marine Cadastre; jumps not calls | `receiver/` | B multi-sentence type 5, add comparison of the two sources, B signed lat/lon, add state of the receiver | none new |
| 9 | **Re-running a year after a berth edit** (optimise, X3) | the year back in seconds after an edit to one polygon | NW-12 137 calls; < 10 s | `zones/…2023-02-edit.geojson`, note | L index invalidation, add what an edit changed, O totals, add new days into the index | none new |
| 10 | **Berth layout by date** (support) | polygon versions by date; P2-W split on 5 January | CITY OF HAMBURG, POTINA at P2-W2; METEORA stays P2-W | `zones/…versions.geojson`, note | B stay across the change, add check of the versions file, add figures across a split | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Read and clean AIS tracks (add)
**Turn-1 intent:** Rafael is building `portcalls`, a Rust command-line tool (cargo, offline vendored crates) that
turns AIS data into a register of port calls the terminals cannot argue with: they dispute the authority's congestion
figures, and its own numbers come from pilot logs that miss the time ships wait at anchor. Every wait and dwell will
rest on the positions, so the first step is to read his daily Marine Cadastre files in `ais/` for a date range (UTC),
keep cargo and tanker types (70–89), drop the rows whose speed is SOG 102.3 ("not available"), and print how many
vessels and positions are left and how many rows went, by reason.

**Deps before this session:** csv 1.3.1, serde 1.0.215, chrono 0.4.38, clap 4.5.21.

**Hidden checks:** one row dropped for SOG 102.3; (R_dup; rule, turn 2) days 1–3 leave 32 790 positions of 32 vessels, and vessel 311001226 has one duplicate timestamp dropped; (R_vessels; rule, turn 3) positions per vessel.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reading |
| 2 | B? (fallback M) | a vessel shows the same timestamp twice; one position per vessel and timestamp, the first kept (R_dup) | duplicates |
| 3 | add | a list of the vessels behind the totals: MMSI, name, type, positions kept, first and last time seen (R_vessels) | per-vessel counts |
| 4 | add | where a vessel goes silent: for each one the gaps longer than an hour between two positions, with start and length, because he will not defend a wait measured across a hole | gaps (no spec) |
| 5 | Q | trust the navigational status field? (explain only) | cleaning |

### S2 — Berths, anchorages and vessel states (add, X1 planted)
**Turn-1 intent:** positions alone do not say who waited and who worked. Rafael drew his berths and anchorages over
the chart himself (`zones/berths_anchorages.geojson`). A run of positions inside one polygon is a visit, and the ship
lay there, anchored or at berth, when any position of the visit is under 0.5 kn. He wants to ask for one vessel and
read its timeline: where it came in, where it lay, and when it left.

**Deps before this session:** geo 0.29.3, geojson 0.24.1.

**Hidden checks:** CMA CGM SAMSON at GULF-ANCH from 2 Jan 18:09, CT-2 from 3 Jan 15:17; GHAT at TK-1 3 Jan 15:59.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | states |
| 2 | B? | nobody is ever at berth (lon/lat swapped) | geometry |
| 3 | add | the question he gets on the phone is the other way round: for a given moment, who lay in which anchorage and at which berth, since when, and how many were waiting; and the same as a small table through a day, hour by hour (no spec) | situation at a moment |
| 4 | add | a ship that falls silent inside a polygon: the timeline marks a visit with a hole longer than an hour in it, says how long the hole is, and whether the ship was still in the same place afterwards (no spec) | visits with silences |
| 5 | wrap | README: zones and timelines | — |

### S3 — The port-call register and occupancy (add, X3 planted)
**Turn-1 intent:** now the register itself, with two more days of data: one line per port call with the anchorage and
when the ship got there, the berth, arrival and departure there, and the wait and the dwell in hours. A ship that
shifts to another berth within 2 hours is still on the same call.

**Hidden checks:** GHAT wait 21.17 h, dwell 33.08 h; VIYADA NAREE 24.56/65.59; ASIAN MOON dwell 69.98; (R_open; rule, turn 2) BRITTIN open; (R_occupancy; rule, turn 3) TK-1 9.15 h on 3 Jan, CT-1 15.14 h on 4 Jan.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | register |
| 2 | B? | BRITTIN gets an arrival at 00:01 on 1 Jan | open calls |
| 3 | add | the terminals argue about berths as well: the hours each berth was taken per UTC day, with a call over midnight split between its days (R_occupancy) | intervals |
| 4 | add | the figure the planning office publishes is the wait: per terminal and for the port the median and the longest wait, the share of ships that waited over a day, and the calls behind each figure, with open calls left out and counted (no spec) | congestion figures |
| 5 | Q | which day a call over midnight belongs to in a monthly report (explain only) | — |
| 6 | wrap | README: the register | — |

### S4 — Brief entries and jumps (fix, X1)
**Turn-1 intent:** three more days are in, and a terminal says two of its calls start at the wrong berth. It is right:
UNI SUNSHINE and POTINA slow down for a few minutes inside a neighbouring berth before they go to their own. A stay
has to last 30 minutes to count, in the register and in the berth hours per day; the first five days should keep their
calls.

**Hidden checks:** UNI SUNSHINE's call at P2-E from 6 Jan 10:07; POTINA's at P2-W from 8 Jan 13:04; (R_jump; rule, turn 2) the check-only jump file makes no CT-1 call; days 1–5 keep their calls.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | min dwell |
| 2 | add | one position thrown 65 km away puts a ship in a berth it never saw: a position that implies more than 40 kn from the previous one is a jump, it is dropped and counted (R_jump) | robustness |
| 3 | O? | days 1–5 changed | regression |
| 4 | add | the next dispute will come: for one call a page of evidence with the visits before and after, the positions at arrival and departure with speed and distance to the berth, what was dropped or ignored there, and the silences (no spec) | evidence for a call |
| 5 | wrap | the answer to the terminal, in a few lines | — |

### S5 — Track cleaning as its own stage (refactor, X2)
**Turn-1 intent:** cleaning now lives in two places, the reader and the jump filter, and nobody can say in one
sentence what happens to a position before it counts. Rafael wants it as one stage between reading and the visits,
with its own tests, and not a single number in the summary or the register may move.

**Hidden checks:** summary and register unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | stage |
| 2 | add | the terminal operators want to see what the register rests on: an export of the cleaned tracks, per vessel, with the dropped rows in a second file and the reason for each (no spec) | export |
| 3 | O? | a count moved | regression |
| 4 | add | "and if you cleaned less strictly?" Run the register with other limits for the jump speed and the gaps beside the normal ones and list only the calls that come out differently (no spec) | sensitivity |
| 5 | wrap | README: what cleaning does | — |

### S6 — A year of AIS for the port (optimise)
**Turn-1 intent:** Rafael now has the whole of 2023, 365 daily zips in `ais_year/`, and wants the year in one run
while he fetches a coffee: two minutes at most. At the end the totals of the year, with how many calls are complete
and how long they stayed, and the calls per berth.

**Deps before this session:** zip 2.2.0 (deflate only).

**Hidden checks:** ≤ 120 s; 1 783 calls; 228 at TK-1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | throughput |
| 2 | L? | memory grows with the year | streaming |
| 3 | add | the year as a report: per month the calls, the median wait and dwell and the hours each berth was taken, the ten worst weeks for waiting, as tables he can paste into his annual paper (no spec) | yearly report |
| 4 | B? | a call spanning midnight between two files is split | day boundaries |
| 5 | add | a year never arrives complete: missing days, a damaged zip and a day delivered twice are named at the end, calls next to such a hole are marked, and the rest of the run still counts (no spec) | incomplete input |
| 6 | wrap | README: yearly runs | — |

### S7 — Explicit transitions with reasons (refactor)
**Turn-1 intent:** the code that decides when a ship arrives and leaves has grown special cases: open edges, shifts,
the minimum stay, jumps. Every fix breaks another one. Rafael wants it restructured as states with explicit
transitions that one can read off a table, and the register has to stay exactly as it is.

**Hidden checks:** (R_reason; rule, turn 2) UNI SUNSHINE's P2-W visit shown as ignored with its reason; register unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | transitions |
| 2 | add | now every transition can say why: the timeline of a vessel shows the reason for each event, also for what did not count, such as a visit ignored as too short (R_reason) | reasons |
| 3 | O? | an open call lost its flag | regression |
| 4 | add | the port's lawyers ask which rule decides how much: over a period, how many calls each rule created, joined, cut or ignored, with the ships, and the calls that a 20 or a 45 minute minimum would change (no spec) | effect of the rules |
| 5 | Q | reasons as codes or text (explain only) | design |
| 6 | wrap | the table of transitions in the README | — |

### S8 — The port's own receiver: AIVDM (support)
**Turn-1 intent:** the authority has its own receiver, and its logs are raw AIVDM with tag-block timestamps
(`receiver/`, 6 to 8 January). Rafael wants the register from those as well, ships' names included, so that he no
longer waits for the Marine Cadastre files. For the same three days it should show the same calls, and a position
thrown far away is no call here either.

**Hidden checks:** the same calls as from the Marine Cadastre files for days 6–8 (UNI SUNSHINE, COSCO BOSTON, MAERSK
TAURUS, the TK-1 calls); the planted jumps make no CT-1 calls.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | decoder |
| 2 | B? | names garbled or missing (second sentence of type 5) | multi-sentence |
| 3 | add | which source can he trust more? For the same days compare them ship by ship: who is only in one, how many positions each has, where one is silent and the other not, and how far apart arrivals and departures are (no spec) | sources compared |
| 4 | B? | positions in the wrong hemisphere | signed fields |
| 5 | add | one register from both: positions of the two sources merged per vessel without double counting, each call saying which source it rests on (no spec) | merged sources |
| 6 | wrap | README: the receiver | — |

### S9 — Re-running a year after a berth edit (optimise, X3)
**Turn-1 intent:** NW-1 and NW-2 are one berth now (`notes/nw12_merge_2023-02.txt`,
`zones/berths_anchorages_2023-02-edit.geojson`), and for that one polygon the whole year is computed again. Rafael
edits his polygons often. After an edit the year should be back in seconds, with only what the edit touches
recomputed.

**Hidden checks:** NW-12 137 calls; second run < 10 s.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | index |
| 2 | L? | the index is stale after a new day is added | invalidation |
| 3 | add | before he publishes an edit he wants to see what it does: between two zones files the calls that appear, disappear, change berth or change their times, and the berth hours before and after (no spec) | effect of an edit |
| 4 | O? | totals differ from a full run | correctness |
| 5 | add | he draws a berth and hopes it fits: for a polygon say where ships lie just outside it, how many stays it cuts in two and which neighbour it overlaps, so he can redraw it (no spec) | polygon check |
| 6 | wrap | README: editing the zones | — |

### S10 — Berth layout by date (support)
**Turn-1 intent:** berths change while the register goes on: on 5 January P2-W became two berths
(`notes/p2w_split_2023-01-05.txt`, `zones/berths_anchorages_versions.geojson`, where polygons carry valid-from and
valid-to). Each call should be held against the layout of its time, and the old zones file must go on working.

**Hidden checks:** CITY OF HAMBURG and POTINA at P2-W2; METEORA (arrived 4 January) at P2-W; old zones file unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | versions |
| 2 | B? | METEORA's stay split at midnight on 5 January | stay across change |
| 3 | add | a typo in a date would lose calls silently: check a versions file for days on which a berth does not exist, two versions valid at once and polygons nobody replaced, and draw up the list of layout changes by date (no spec) | versions checked |
| 4 | add | the terminal compares this year with last: berth hours and waits across the split, with the two halves also added up as the old P2-W, so the series does not break on 5 January (no spec) | series across a split |
| 5 | wrap | README | — |

## Concerns

- **The year is a replay.** Marine Cadastre has the real year (≈ 110 GB for all US waters); a 300 MB staging cap
  forces replaying the eight real days in 8-day blocks with shifted MMSIs. Totals are exact for that replay.
- **The receiver log is derived** from the real positions (no raw port receiver data is public); six jumps are
  planted. Quantisation to 1/10 000 minute does not change any call.
- **Real jumps are absent** from Marine Cadastre (it is cleaned); the s4 jump check uses a check-only file with one
  planted position; the brief entries are real.
- **Polygons are his drawing,** not official berth limits; ids are his own.
