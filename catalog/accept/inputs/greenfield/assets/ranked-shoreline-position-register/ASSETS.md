# shoreshift assets (card ranked-shoreline-position-register) — Rangi's shorelines/, baselines/, notes/ and incoming/

Everything is generated (own work, CC0) by `gen/build_all.py` (Python stdlib + numpy). A seeded coastline model
places each survey's shoreline landward of a smooth reference frame at a planted distance (base form + retreat rate x
years + per-survey offset + smooth along-shore noise), then writes it as an ESRI shapefile with the generator's own
writer (`gen/shpio.py`: .shp, .shx, .dbf, .prj, .cpg; read back and compared) or as GeoJSON, in NZTM2000 metres
rounded to 1 mm. Areas, council and surveys are fictional (names invented; coordinates in a plausible NZTM range).
Truth is computed by `gen/coast.py` (its docstring states every rule) from the coordinates exactly as written.

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 6 s).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/shorelines/waiorongo/sl_*.{shp,shx,dbf,prj,cpg}` (1943, 1952, 1961, 1975, 1996, 2007) | photo and RTK shorelines; digitised from the river end, recurved spit tip first; 1975 `.prj` = NZMG (mislabelled), 2007 VDATUM = Moturiki 1953 | s1+ | generated (seed 2193) | CC0 | 190 KB | build_all |
| `samples/shorelines/waiorongo/rtk_2023-10-05.geojson` | RTK walk, MultiLineString with a gap (no points s 700–1000 m) | s1+ | generated | CC0 | 21 KB | build_all |
| `samples/baselines/waiorongo_baseline.geojson` | 2062.5 m: straight, zigzag (±6 m) at the river mouth, 20° left bend; land on the right | s2+ | generated | CC0 | 1 KB | build_all |
| `samples/notes/survey_errors.csv`, `samples/notes/t_table_975.csv` | error components per survey (both areas); Student t(0.975, df 1–30) | s4+ | generated | CC0 | 2 KB | build_all |
| `samples/notes/datum_rules.txt` | the council's horizontal / vertical rules | s6 | hand-written | CC0 | 1 KB | build_all |
| `samples/shorelines/kauri_bay/sl_*` (7 surveys), `samples/baselines/kauri_bay_baseline.geojson` | bay retreating 0.55 m/yr for s ≤ 737.5 m, stable headland beyond; seed chosen so every transect is clearly significant or clearly not (|LRR| / LCI95 outside 0.6–1.6) | s7 | generated (seed 100+) | CC0 | 170 KB | build_all |
| `samples/incoming/sl_1985-01-30.*` | partial survey (s ≤ 1060 m) | s8 | generated | CC0 | 4 KB | build_all |
| `samples/incoming/sl_1961-01-22_v2.*` | re-digitised 1961 (seed 1961) | s9 | generated | CC0 | 7 KB | build_all |
| `truth/shoreshift.json` | crossings and rates per transect for each session's state, exclusions, significant set, coverage, input hashes | s1–s10 | gen/coast.py | — | 200 KB | build_all |
| `check_inputs/csvpick.py`, `check_inputs/exportcheck.py` | QA measurers (never staged) | s2–s10 | hand-written | CC0 | 6 KB | hand-written |

Totals: committed ≈ 0.4 MB; nothing uncommitted.

Truth notes: transect directions follow the segment normal until s5 and the 200 m chord from s5 on; the two differ only
for T061–T068 (zigzag) and the bend, which the s2–s4 checks avoid, as they avoid the double-crossing transects
T078–T084 before the s5 rule exists. LCI95 uses the t table's 4-decimal values. LRR / EPR / NSM do not depend on the
error table.
