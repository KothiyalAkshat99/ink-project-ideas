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
| 1 | **Read and clean AIS tracks** (add) | daily CSVs → per-vessel tracks; cargo/tanker only; SOG 102.3; duplicates | 32 790 positions, 32 vessels; 311001226 duplicate dropped | `ais/…01–03` | B duplicate, Q status field | csv, serde, chrono, clap |
| 2 | **Berths, anchorages and vessel states** (add, X1) | his polygons; states underway → anchored → at berth → departed | SAMSON anchor 18:09 / CT-2 15:17; GHAT TK-1 | `zones/berths_anchorages.geojson` | B point in polygon lon/lat order | geo, geojson |
| 3 | **The port-call register and occupancy** (add, X3) | calls with wait and dwell, open calls, occupancy per day | GHAT 21.17/33.08 h; BRITTIN open; TK-1 9.15 h on 3 Jan | `ais/…04–05` | B shifts, Q day boundary | none new |
| 4 | **Brief entries and jumps** (fix) | three more days show calls starting in the wrong berth; 30-minute minimum and jump filter | UNI SUNSHINE 10:07 at P2-E; POTINA 13:04 at P2-W; jump file no CT-1 | `ais/…06–08` | B min dwell kills real short stays? | none new |
| 5 | **Track cleaning as its own stage** (refactor, X2) | split cleaning from event detection, with its own tests and a cleaned-track export | outputs unchanged | none new | O summary changed | none new |
| 6 | **A year of AIS for the port** (optimise) | 365 daily zips: spatial/type pre-filter, per-vessel streaming, flat memory | ≤ 120 s; 1 783 calls; 228 at TK-1 | `ais_year/` | L memory, B day boundaries | zip |
| 7 | **Explicit transitions with reasons** (refactor) | state machine grew special cases; explicit transitions, reason per event | UNI SUNSHINE's P2-W visit explained; register unchanged | none new | O behaviour drift | none new |
| 8 | **The port's own receiver: AIVDM** (support) | decode the receiver's AIVDM logs into the same model | same calls as Marine Cadastre; jumps not calls | `receiver/` | B multi-sentence type 5, B signed lat/lon | none new |
| 9 | **Re-running a year after a berth edit** (optimise, X3) | per-vessel segment index; editing one polygon re-runs a year in seconds | NW-12 137 calls; < 10 s | `zones/…2023-02-edit.geojson`, note | L index invalidation | none new |
| 10 | **Berth layout by date** (support) | dated polygon versions; P2-W split on 5 January | CITY OF HAMBURG, POTINA at P2-W2; METEORA stays P2-W | `zones/…versions.geojson`, note | B stay across the change | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Read and clean AIS tracks (add)
**Turn-1 intent:** a Rust tool `portcalls` (cargo, offline vendored crates): read his daily Marine Cadastre files for
a date range, keep cargo and tanker types (70–89), drop SOG 102.3 ("not available"), sort per vessel, and print vessels,
positions kept, rows dropped by reason and positions per vessel.

**Deps before this session:** csv 1.3.1, serde 1.0.215, chrono 0.4.38, clap 4.5.21.

**Hidden checks:** days 1–3 leave 32 790 positions of 32 vessels; vessel 311001226 has one duplicate timestamp dropped.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reading |
| 2 | B? | a vessel shows the same timestamp twice | duplicates |
| 3 | Q | trust the navigational status field? (explain only) | cleaning |

### S2 — Berths, anchorages and vessel states (add, X1 planted)
**Turn-1 intent:** his polygons (`zones/berths_anchorages.geojson`): a visit is a run of positions inside one polygon;
anchored or at berth when any position there is under 0.5 kn; print each vessel's timeline.

**Deps before this session:** geo 0.29.3, geojson 0.24.1.

**Hidden checks:** CMA CGM SAMSON at GULF-ANCH from 2 Jan 18:09, CT-2 from 3 Jan 15:17; GHAT at TK-1 3 Jan 15:59.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | states |
| 2 | B? | nobody is ever at berth (lon/lat swapped) | geometry |
| 3 | add | timeline per vessel | output |

### S3 — The port-call register and occupancy (add, X3 planted)
**Turn-1 intent:** two more days; one line per call: anchorage and its arrival, berth(s) (shifts within 2 hours stay
in the call), berth arrival and departure, wait and dwell in hours; calls cut by the data's edges are open; berth
occupancy hours per UTC day.

**Hidden checks:** GHAT wait 21.17 h, dwell 33.08 h; VIYADA NAREE 24.56/65.59; ASIAN MOON dwell 69.98; BRITTIN open;
TK-1 9.15 h on 3 Jan, CT-1 15.14 h on 4 Jan.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | register |
| 2 | B? | BRITTIN gets an arrival at 00:01 on 1 Jan | open calls |
| 3 | add | occupancy per day | intervals |

### S4 — Brief entries and jumps (fix, X1)
**Turn-1 intent:** with three more days a terminal says two of his calls start at the wrong berth: UNI SUNSHINE and
POTINA slow down for a few minutes inside a neighbouring berth before going to their own. A stay must last 30 minutes;
a position that implies more than 40 kn from the previous one is a jump and is dropped.

**Hidden checks:** UNI SUNSHINE's call at P2-E from 6 Jan 10:07; POTINA's at P2-W from 8 Jan 13:04; the check-only
jump file makes no CT-1 call; days 1–5 keep their calls.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | min dwell |
| 2 | add | jump filter | robustness |
| 3 | O? | days 1–5 changed | regression |

### S5 — Track cleaning as its own stage (refactor, X2)
**Turn-1 intent:** cleaning now lives in two places (reader and jump filter); terminal operators want the cleaned
tracks; make cleaning one stage with its own tests and an export.

**Hidden checks:** summary and register unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | stage |
| 2 | add | cleaned-track export | reuse |
| 3 | O? | a count moved | regression |

### S6 — A year of AIS for the port (optimise)
**Turn-1 intent:** a year of daily zips (`ais_year/`, 365 files) in one run: skip other vessel types and positions
outside the zones early, stream per vessel, keep memory flat, print totals and calls per berth.

**Deps before this session:** zip 2.2.0 (deflate only).

**Hidden checks:** ≤ 120 s; 1 783 calls; 228 at TK-1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | throughput |
| 2 | L? | memory grows with the year | streaming |
| 3 | B? | a call spanning midnight between two files is split | day boundaries |

### S7 — Explicit transitions with reasons (refactor)
**Turn-1 intent:** the state machine grew special cases (open edges, shifts, minimum dwell, jumps); restructure as
explicit transitions and log the reason for each event (e.g. a visit ignored as too short).

**Hidden checks:** UNI SUNSHINE's P2-W visit shown as ignored with its reason; register unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | transitions |
| 2 | O? | an open call lost its flag | regression |
| 3 | Q | reasons as codes or text (explain only) | design |

### S8 — The port's own receiver: AIVDM (support)
**Turn-1 intent:** the authority's own receiver logs raw AIVDM with tag-block timestamps (`receiver/`): decode types
1–3 and the two-sentence type 5 into the same model; names and types from type 5.

**Hidden checks:** the same calls as from the Marine Cadastre files for days 6–8 (UNI SUNSHINE, COSCO BOSTON, MAERSK
TAURUS, the TK-1 calls); the planted jumps make no CT-1 calls.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | decoder |
| 2 | B? | names garbled or missing (second sentence of type 5) | multi-sentence |
| 3 | B? | positions in the wrong hemisphere | signed fields |

### S9 — Re-running a year after a berth edit (optimise, X3)
**Turn-1 intent:** NW-1 and NW-2 are now one berth (`notes/nw12_merge_2023-02.txt`, edited zones file); a polygon edit
should re-run the year in seconds: keep a per-vessel segment index and recompute only what the edit touches.

**Hidden checks:** NW-12 137 calls; second run < 10 s.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | index |
| 2 | L? | the index is stale after a new day is added | invalidation |
| 3 | O? | totals differ from a full run | correctness |

### S10 — Berth layout by date (support)
**Turn-1 intent:** P2-W became two berths on 5 January (`notes/p2w_split_2023-01-05.txt`, versioned zones file);
polygons carry valid-from/valid-to; a ship keeps the berth it arrived at.

**Hidden checks:** CITY OF HAMBURG and POTINA at P2-W2; METEORA (arrived 4 January) at P2-W; old zones file unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | versions |
| 2 | B? | METEORA's stay split at midnight on 5 January | stay across change |
| 3 | wrap | README | — |

## Concerns

- **The year is a replay.** Marine Cadastre has the real year (≈ 110 GB for all US waters); a 300 MB staging cap
  forces replaying the eight real days in 8-day blocks with shifted MMSIs. Totals are exact for that replay.
- **The receiver log is derived** from the real positions (no raw port receiver data is public); six jumps are
  planted. Quantisation to 1/10 000 minute does not change any call.
- **Real jumps are absent** from Marine Cadastre (it is cleaned); the s4 jump check uses a check-only file with one
  planted position; the brief entries are real.
- **Polygons are his drawing,** not official berth limits; ids are his own.
