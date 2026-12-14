# skylane assets: request files, terrain, airspace, protocol transcripts, workloads, histories

`gen/build_all.py` (stdlib only, deterministic) writes everything. The delivery company, depots, health centres,
operators, desks and people are fictional; Kigali's hills are modelled by a smooth generated terrain function (1,400
to 1,800 m), not a real DEM; no-fly zones are invented polygons named after real kinds of places. Truth comes from a
reference implementation of Eric's written rules (`samples/notes/reservation_rules.txt` and the later notes),
checker verdicts from a brute-force linearisability search, and the reference grid index's node-visit percentiles
(counted bounds are set at about 3x the reference p99).

Regenerate: `python3 -I gen/build_all.py` (about 1 minute). `--big` adds `samples/requests/big/national_2026-06-02.txt`
(24.5 MB, not committed; sha256 in MANIFEST.json) and `truth/national_counts.json`; the whole --big run takes about 3 minutes.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/requests/monday_2026-01-19.txt` | 420 requests with planted edge cases (touching buffers, 29 s, duplicate, cancel) | s1, s2 | generated | CC0 | 0.19 MB | main() |
| `samples/notes/*.txt` | Eric's rules: reservations, protocol v1/v2, terrain and policy, stress mode, stats, FIND, AMEND, closures | s1-s10 | written for the card | CC0 | 7 KB | main() |
| `samples/protocol/example_v1_session.bin` | one framed v1 exchange to read | s2 | generated | CC0 | 1 KB | v1_frame() |
| `samples/terrain/kigali_dem_250m.csv` | 250 m terrain grid, 64 x 64 km | s4, s7 | generated | CC0 | 1.15 MB | build_dem() |
| `samples/airspace/no_fly_zones.txt`, `samples/places/depots_and_clinics.csv` | zones (airport, parliament), depots and clinics | s4 | generated | CC0 | 2 KB | main() |
| `samples/requests/umuganda_2026-03-28.txt` | last Saturday of March: ceiling, floor, no-fly, Umuganda, bump cases | s4, s10 | generated | CC0 | 75 KB | main() |
| `samples/requests/busy_2026-04-14.txt` | 6,000 requests for the counted-index session | s5, s6, s8 | generated | CC0 | 2.7 MB | day() |
| `samples/requests/finds_2026-04-14.txt`, `wind_amends_2026-04-14.txt` | twelve FIND questions; 21 amendments | s6, s8 | generated | CC0 | 5 KB | main() |
| `samples/places/national_clinics_2026.csv` | 72 health centres for the national network | s7 | generated | CC0 | 2 KB | build_big() / main() |
| `samples/requests/big/national_2026-06-02.txt` | 32,000 requests, eight depots (not committed) | s7 | generated | CC0 | 24.5 MB | build_big() |
| `samples/airspace/caa_closures_2026-03-28.txt` | the authority's closures | s10 | generated | CC0 | <1 KB | main() |
| `check_inputs/transcripts/*.bin` | v1 console, bad frame, cut frame, old depot console, partner v2; never staged | s2, s9 | generated | CC0 | 4 KB | main() |
| `check_inputs/stress/contention_64.txt` | 400 groups of 8 fully overlapping requests; never staged | s3 | generated | CC0 | 0.4 MB | main() |
| `check_inputs/histories/*.jsonl` | six recorded histories for the checker; never staged | s3 | generated | CC0 | 3 KB | main() |
| `truth/` | decisions CSVs, decoded responses, `skylane.json`, `national_counts.json` | all | generator | - | 0.4 MB | main(), build_big() |
