# datumshift assets — Callum's gis/ folder (ranked-map-datum-change-preview)

The water network, town, utility, marks and people are fictional; the geodesy is real. One real third-party file:
a cut of ICSM's national GDA94 → GDA2020 conformal + distortion NTv2 grid around the NSW Mid North Coast.

**Real source (fetched once on 2026-12-11, not needed at run time):**
- URL: https://s3-ap-southeast-2.amazonaws.com/transformation-grids/GDA94_GDA2020_conformal_and_distortion.gsb
  (the grid distributed by the Intergovernmental Committee on Surveying and Mapping; the same grid PROJ ships as
  `au_icsm_GDA94_GDA2020_conformal_and_distortion.tif`)
- Size 83,028,032 bytes, sha256 `4faecf467eaf646bc97983865ac1a4380001781ac504a13aae8a7f9da102496a`
- Licence: Creative Commons Attribution 4.0 International. Attribution: "GDA94 to GDA2020 conformal and distortion
  grid © Commonwealth of Australia (Intergovernmental Committee on Surveying and Mapping), CC BY 4.0." Change made:
  cut to the window 31.20°–31.95° S, 152.40°–153.15° E (51 × 51 nodes at 54″) from sub-grid EAST_DC5, written as a
  single-subgrid NTv2 file (`SUB_NAME MNC_CUT`, `NUM_FILE 1`); node values copied byte for byte.
- Transformation parameters (EPSG:8048 "GDA94 to GDA2020 (1)", ICSM GDA2020 Technical Manual, CC BY 4.0): tX 0.06155,
  tY −0.01087, tZ −0.04019 m; rX −0.0394924″, rY −0.0327221″, rZ −0.0328979″ (coordinate frame); dS −0.009994 ppm.

**Why the Mid North Coast, not Queensland (Phase 1):** in Queensland the national grid's distortion component is zero
(grid = conformal within 0.1 mm), so the grid-vs-Helmert work of s6/s7 would compare identical numbers. Here it is
11–20 cm and varies across town.

**Reference cross-check (2026-12-11, scratch only, not part of regeneration):** `gen/geodesy.py` against PROJ 9.8.1
(pyproj 3.8.0): Helmert 200 random points max 3e-9 m; Transverse Mercator 500 points over 30° of latitude and the full
zone width max 4e-9 m (forward and round trip); NTv2 bilinear on the cut vs PROJ `hgridshift` on the full national grid
max 0.06 mm; the cut and the full grid agree to 6e-10°. PROJ's EPSG:4939 → EPSG:7843 group returns exactly
"GDA94 to GDA2020 (1)".

Regenerate (from this folder, offline, stdlib only):
```
python3 -I gen/cut_grid.py SOURCE.gsb samples/gis/grids/GDA94_GDA2020_conformal_and_distortion_MNC.gsb   # needs the source above; the cut is committed
python3 -I gen/dsgen.py --out samples --truth truth --check-inputs check_inputs
python3 -I gen/bigconn.py samples/gis/bulk/property_connections.geojson   # 265 MB, not committed (.gitignore)
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/gis/water_mains.geojson` | 900 mains (LineString, 2–6 vertices), GDAL-style legacy `crs` urn EPSG::28356, 3 decimals; asset_id, material, diameter, install year | s1, s4, s6, s8–s10 | generated (seed 9446) | own work (CC0) | 255 KB | dsgen.py |
| `samples/gis/valves.geojson` | 596 valves on main vertices, CRS written as short `EPSG:28356`; V-000596 is the raw-water intake 40 km west, outside the grid cut | s1, s4, s6, s7 | generated | CC0 | 114 KB | dsgen.py |
| `samples/gis/hydrants.geojson` | 353 hydrants stored to the centimetre (2 decimals) | s1, s4 | generated | CC0 | 62 KB | dsgen.py |
| `samples/gis/reservoir_sites.geojson` | 6 site polygons; RS-002 has a hole (tank), RS-003 is clockwise | s4 | generated | CC0 | 2 KB | dsgen.py |
| `samples/gis/control/control_marks.csv` | 6 survey marks (fictional SS/PM numbers), GDA94 latitude/longitude as signed DMS strings, ellipsoidal heights; no GDA2020 values | s2, s3 | generated | CC0 | <1 KB | dsgen.py |
| `samples/gis/incoming/*.geojson` | batch folder: `meters_import` (no crs), `pump_stations` (says MGA94, sits at the AGD66 offset ≈ 217 m), `hydrants_new_subdivision` (says MGA94, holds lon/lat), `flow_meters` (EPSG:4283 lon/lat, fine), `bores` (EPSG:7856, already GDA2020) | s1 (rule), s5, s10 | generated | CC0 | 38 KB | dsgen.py |
| `samples/gis/grids/GDA94_GDA2020_conformal_and_distortion_MNC.gsb` | NTv2 cut (see above), sha256 `2f65155e…84ec` | s6–s10 | ICSM national grid, cut | CC BY 4.0 (attribution above) | 42 KB | cut_grid.py |
| `samples/gis/trial/valves_gda2020_desktop_trial.geojson` | the GIS team's desktop trial export (EPSG:7856, 2 decimals): 550 rounding-only, 42 from a conformal-only batch, 3 valves moved by the field crew afterwards; no intake valve | s7 | generated | CC0 | 93 KB | dsgen.py |
| `samples/gis/review/asset_team_dispute_2026-11.txt` | asset team's note disputing WM-000417 | s8 | generated | CC0 | <1 KB | dsgen.py |
| `samples/gis/reexport/water_mains_2026-11-28.geojson` | corrected re-export: WM-000088/512/777 fixed (+0.80 m E, +0.35 m N), WM-000233 removed, WM-000901 added, feature order shuffled | s9 | generated | CC0 | 255 KB | dsgen.py |
| `samples/gis/bulk/property_connections.geojson` | 2,100,000 property connections, one feature per line, MGA94 3 decimals (NOT committed; MANIFEST committed:false) | s9 (bulk run) | generated (LCG) | CC0 | 265 MB | bigconn.py |
| `check_inputs/etl_probe.c` | the ETL team's probe calling `ds_open` / `ds_mga94_to_mga2020` / `ds_close` on three points (two marks, the intake); check time only, never staged | s10 | generated | CC0 | 1 KB | dsgen.py |
| `truth/marks.csv` | GDA2020 lat/lon/h and MGA94/MGA2020 E/N of every mark | s2, s3 | reference (gen/geodesy.py) | — | 1 KB | dsgen.py |
| `truth/s4_shift_helmert_*.csv`, `truth/s4_reservoir_areas.csv` | per-feature first-vertex shifts (conformal) for mains, valves, hydrants; site areas before/after | s4, s6 | reference | — | 86 KB | dsgen.py |
| `truth/s6_grid_minus_helmert_*.csv` | grid minus conformal per feature (mains, valves; intake excluded) | s6 | reference | — | 49 KB | dsgen.py |
| `truth/datumshift_truth.json` | layer info, inverse/zone-edge projections, s5 layer verdicts, s6 points, s7 class counts and ids, s8 note, s9 diff, s10 probe output and exception coordinates | all | reference | — | 4 KB | dsgen.py |

Committed ≈ 1.0 MB. Staged per session ≈ 0.9 MB (s1–s8), ≈ 266 MB in s9–s10 with the bulk file (under the 300 MB cap).
