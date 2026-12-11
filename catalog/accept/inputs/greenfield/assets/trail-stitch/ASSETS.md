# trail-stitch — asset set

Persona: Talia Brunner, GIS technician who walks with a watch and a phone that both record. Folder: `samples/walks/`
(placed into the project's `walks/`, gitignored), one subfolder per outing `<date>_<place>` plus `practice/` with the
shared card's tiny equator fixture and its variants.

Model: `gen/make_trailstitch.py` (stdlib, seeded). A route is a polyline of legs (north/east metres, height change)
from a real-ish Alpine anchor; it is walked at a constant speed and sampled per device (watch 5 s / phone 2 s or 1 s)
with gaussian position noise (watch 1.5–2 m, phone 3–4 m) and height noise. Gaps, clock errors, duplicates, offsets,
jitter and outliers are planted on top. GPX 1.1 is written with fixed formatting (6 decimals, 1-decimal heights), so
every byte is reproducible. Truth distances are haversine on the written coordinates, R = 6371008.8 m.

| File / folder | Purpose (session / check) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/walks/practice/A_watch.gpx`, `B_phone.gpx` | s1 practice join: 5 fixes, one shared 10:02, sources A / both / B | generated | own work | 0.9 KB | `make_trailstitch.py` s1 |
| `samples/walks/practice/B_phone_disagree.gpx` | s1 disagreement (B's 10:02 33 m north), choice, order independence | generated | own work | 0.4 KB | s1 |
| `samples/walks/2026-09-13_hohgant/watch_2026-09-13.gpx`, `phone_2026-09-13.gpx` | s1 real join: watch dies at 62 %, phone starts 2:20 earlier, 15 shared instants | generated | own work | 0.23 MB | s1, seeds 1001–1003 |
| `samples/walks/practice/B_phone_late.gpx`, `B_phone_late_far.gpx` | s2 18-min gap, threshold, jump vs recorded distance; s3 export segments | generated | own work | 0.9 KB | s2 |
| `samples/walks/2026-09-20_lauterbrunnen/phone_2026-09-20.gpx` | s2 26 min + 7 min gaps, 90 s dropout, per-segment distance, jumps | generated | own work | 49 KB | s2, seed 2001 |
| `samples/walks/practice/B_phone_local.gpx`, `A_watch_ele.gpx` | s3 local offsets (+01:00), zero vs missing elevation | generated | own work | 0.9 KB | s3 |
| `samples/walks/2026-07-04_lakeshore/watch_2026-07-04.gpx`, `phone_2026-07-04.gpx` | s3 export: +02:00 phone, 44 zero heights, 26 missing heights, 6 shared fixes | generated | own work | 39 KB | s3, seed 3001 |
| `samples/walks/2026-08-22_bachsee/watch_2026-08-22.gpx`, `phone_2026-08-22.gpx`, `junction.gpx` | s4 out-and-back: two visits of the junction, join at the second, SVG/JSON view | generated | own work | 95 KB | s4, seeds 4001–4003 |
| `samples/walks/2026-10-03_findeln/phone_2026-10-03.gpx`, `phone_2026-10-03_export.csv`, `phone_export_mailed.txt`, `phone_2026-10-03.geojson`, `watch_2026-10-03.gpx` | s5 same 485 fixes in GPX/CSV/GeoJSON, unknown fields, content detection, HR extension | generated | own work | 0.21 MB | s5, seeds 5001–5002 |
| `samples/walks/2026-06-14_rotstock/watch_2026-06-14.gpx` | s6 switchbacks, shelter waypoint nearer the wrong pass, duplicated 40-fix segment | generated | own work | 46 KB | s6, seed 6001 |
| `samples/walks/2026-08-02_faulhorn/phone_2026-08-02.gpx` | s7 12-min stationary jitter, two moved fixes, undo/redo | generated | own work | 39 KB | s7, seed 7001 |
| `samples/walks/2026-09-27_isenfluh/watch_2026-09-27.gpx`, `phone_2026-09-27.gpx` | s8 phone clock 47 min behind: overlapping instants 3.4 km apart | generated | own work | 0.1 MB | s8, seeds 8001–8003 |
| `samples/walks/trek_2026-07/watch_2026-07-18.gpx` … `watch_2026-07-23.gpx` | s9 six-day trek at 10 s, files per UTC day, 10 gaps + a 4-min decoy, night walk across local midnight | generated | own work | 0.67 MB | s9, seeds 9001, 9100–9105 |
| `samples/walks/season_2026/trek_weekNN/{watch,phone}_*.gpx` (144 files) | s9 optimise: the trek every week for 12 weeks at 1 s from both devices | generated on the machine, NOT committed | own work | 136 MB | `--big` (see MANIFEST) |
| `samples/walks/2026-10-18_tunnel_trail/watch_2026-10-18.gpx`, `phone_2026-10-18.gpx` | s10 archive: tunnel gap, 4 stops, morning phone overlap, source hashes | generated | own work | 0.12 MB | s10, seeds 10001–10002 |
| `truth/s1.json` … `truth/s10.json` | expected counts, instants, distances, anchors, bboxes, hashes per session | generated | own work | 12 KB | with the samples |
| `truth/s9_season.json` | per-week day summaries of the season | generated | own work | 30 KB | `--big` |
| `gen/make_trailstitch.py` | the generator | own script | own work | 30 KB | — |

Regenerate: from this folder, `python3 -I gen/make_trailstitch.py .` (≈ 2 s) for samples + truth;
`python3 -I gen/make_trailstitch.py . --big samples/walks/season_2026 truth/s9_season.json --weeks 12` (≈ 25 s) for
the season. `MANIFEST.json` lists every file with sha256, size, committed flag and its make command.
Totals: committed 1.6 MB (samples + truth + gen), uncommitted 136 MB (season).
Gaps: no real recordings (personal location data); coordinates are real-ish Alpine areas but the paths are a
polyline model; elevation is the model's, not a DEM.

**Realism pass 2026-12-11:** GPX `creator` strings are the real exporters Talia uses (watch: `Garmin Connect`; phone: `OsmAnd~ 4.8.6`; junction waypoints: `QGIS 3.40.4-Bratislava`) instead of invented app names and "fixture" labels; the phone CSV export's `baro_hpa` now follows the barometric formula from the logged altitude (with slow drift) and `accuracy_m` no longer repeats a 3-5-7-4-6 cycle; the GeoJSON `stepCounts` are cumulative steps with natural variation. Fixes, times and all truth values are unchanged (only s10's file hashes moved).
