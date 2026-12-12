# accumulate assets — Yesenia's Pine Island folder

Real flood zones, boundaries and a real hurricane track; a synthetic policy book placed inside them.
`gen/build_all.py` (stdlib only, deterministic seeds) writes `samples/`, `check_inputs/` and `truth/accumulate.json`
from the downloads in `gen/src/` (about 70 s). `gen/reference.py` re-assigns every located policy with a
winding-number test over the shipped GeoJSON (different code from the generator's indexed even-odd test) and checks
the zone counts and probes.

## Downloads (once, 2026-12-12)

| File in gen/src/ | URL | sha256 | Licence | Committed |
|---|---|---|---|---|
| `lee_FIRM_pine_island_south.geojson` (2.8 MB) | Lee County GIS "FIRM Flood Zones", https://services2.arcgis.com/LvWGAAhHwbCJ2GMP/arcgis/rest/services/FIRM/FeatureServer/0/query (envelope −82.12,26.50,−82.04,26.56, outSR 4326, 6 decimals, geojson) | `13310ff1c2b92c8297d24520d238f0c576d2a046c531162f4aaf0223635ec85e` | FEMA FIRM data (US federal, public domain) republished by Lee County GIS as a public-information resource "as is" with an accuracy disclaimer; the official determination remains the FEMA FIRM | yes |
| `lee_FIRM_PreCoastalStudy_20221116_pine_island_south.geojson` (1.5 MB) | Lee County GIS "FIRM Flood Zones (Pre-Coastal Study - 11/16/2022)", .../FIRM_PreCoastalStudy_20221116/FeatureServer/0/query (same query) | `6a188462f82a8c58e3d7eea6645f8ff58edb79875e4022e25ff91891ca2366df` | as above | yes |
| `tl_2024_12_place.zip` (7.0 MB) | https://www2.census.gov/geo/tiger/TIGER2024/PLACE/tl_2024_12_place.zip | `30d57de7fd40faaf3208bef7bc00f706f70a038aacd2feb1ff1681f68216869e` | US Census Bureau, public domain | no (> 5 MB) |
| `cb_2024_us_county_500k.zip` (11.6 MB) | https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip | `da4051717caec55c75e3748c3608c2a3dbde8d1ff401bbaf4f952e3c3fb63ef1` | US Census Bureau, public domain | no (> 5 MB) |
| `hurdat2-1851-2025-092326.txt` (7.1 MB) | https://www.nhc.noaa.gov/data/hurdat/hurdat2-1851-2025-092326.txt | `75202780ce56c8458f16fbef5fb8a026b99b00878dbb95c458211b3e6ef125b4` | NOAA NHC, public domain | no (> 5 MB) |

FEMA's own NFHL services (hazards.fema.gov, msc.fema.gov) were not reachable from the build machine; Esri's Living
Atlas copy is under the Esri Master License Agreement and was not used. OED field names and codes in
`samples/notes/oed_location_fields.csv` were written from the Oasis LMF Open Exposure Data documentation (field names
and code values only; nothing copied verbatim).

## Files

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/hazard/lee_firm_flood_zones_2025.geojson` | 59 zone polygons clipped to the window; community outlines with empty FLD_ZONE kept | s1–s10 | Lee County GIS / FEMA | public domain data | 1.4 MB | clipped (Sutherland-Hodgman), 6 decimals |
| `samples/hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson` | older vintage, older field layout | s6 | Lee County GIS / FEMA | public domain data | 0.3 MB | clipped |
| `samples/boundaries/*.geojson` | 7 Census places; Lee, Collier, Charlotte counties | s2 | Census | public domain | 0.1 MB | from the zips |
| `samples/events/ian_2022_best_track.csv`, `footprint_rules.txt` | 8 Ian fixes (28 Sep 06Z – 29 Sep 00Z); bands and damage ratios | s3 | NHC + generator | public domain / CC0 | 1 KB | build_all.py |
| `samples/book/pine_island_book_2025-12-31.csv` | 6 000 policies (400 address only), each ≥ 0.3 m from every zone edge and ≥ 300 m from every band edge | s1–s7 | synthetic | CC0 | 0.6 MB | build_all.py |
| `samples/geocoding/street_ranges.csv` | 24 invented street segments | s2, s9 | synthetic | CC0 | 2 KB | build_all.py |
| `samples/book/boundary_locations_2026-01.csv` | 12 locations on vertices shared by two different zones | s4 | synthetic on real vertices | CC0 | 1 KB | build_all.py |
| `samples/notes/reinsurer_submission_guidelines_2026.txt`, `oed_location_fields.csv`, `README_pine_island.txt` | s4 rules, s10 field list, folder notes | s1, s4, s10 | generator | CC0 | 2 KB | build_all.py |
| `samples/book/broker_stress_1m.csv` | 1 000 000 rows (located policies repeated with value multipliers 1.0–1.6) | s5 | synthetic | CC0 | 110 MB, **not committed** | build_all.py |
| `samples/book/pine_island_book_2026-02-28.csv`, `..._2026-03-31.csv`, `samples/notes/inspection_coordinates_2026-02.csv` | refresh; inspected coordinates for 120 address-only policies | s8–s10 | synthetic | CC0 | 1.3 MB | build_all.py |
| `check_inputs/oed_location_with_errors.csv` | broken OED file; never staged | s10 | synthetic | CC0 | 0.4 KB | build_all.py |
| `truth/accumulate.json` | zones, totals, event losses, boundary zones, transitions, refresh, ungeocoded list, OED probes | all | generator | — | 20 KB | build_all.py |

Totals: committed ≈ 8 MB (samples without the stress file 3.3 MB + the two zone downloads 4.3 MB); uncommitted 136 MB.
