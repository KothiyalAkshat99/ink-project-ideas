# unmix assets: a potato cooperative's 2025 late-blight survey from hyperspectral flights

`gen/build_all.py` (Python 3 + numpy; integer arithmetic and an integer hash only, so the bytes are the same on any
numpy version and CPU) builds everything from the committed splib07 spectra.

Regenerate: `python3 -I gen/build_all.py` (about 20 s: notes, field files, library manifests, the six season
flights, check inputs, truth); `python3 -I gen/build_all.py --full` adds the 2.06 GB flight line (about 75 s,
180 MB peak RSS). `samples/flights/` is gitignored; MANIFEST.json holds every file's sha256 and command.

**Real material.** USGS Spectral Library Version 7 (Kokaly, R.F. et al., 2017, USGS Data Series 1035,
https://doi.org/10.3133/ds1035), the ASCII spectra convolved to the HyMap2 2014 band set
(`ASCIIdata_splib07b_cvHYMAP2014.zip`, ScienceBase item 586e8c88e4b0f5ce109fccae, downloaded 2026-12-14, zip sha256
7ecb9c61a4964e996e7d2b2c8089326e0af6776a73726f905b25812b7b26d232). US Government work, public domain. Files are
copied unchanged (CRLF, `-1.23e34` deleted channels kept).

**Generated.** Flights are integer linear mixtures (per mille) of the splib07 spectra: canopy = Lawn_Grass GDS91
green (record 6878), necrotic leaf = Grass_Golden_Dry GDS480 (6795), soil = Marsh sediment DWV3-0511 dry (7600),
wet soil = Sand DWO-3-DEL2b wet (4152), farmyard = Asphalt GDS376 (5457, generator only), ditch water synthetic;
noise ±0.003 reflectance on good bands, junk on `bbl = 0` bands. Fields, growers, phone numbers, the cooperative,
the contractor and its flights are fictional; coordinates are RD New (EPSG:28992) in the Noordoostpolder.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/library/s07_HY14_HyMap2_Alaska2014_wavelengths_126ch.txt`, `..._bandpass_(FWHM)_126ch.txt` | band centres and widths | s1 | splib07 | public domain | 4 KB | copied |
| `samples/library/v1/` (3 spectra + `library.txt`) | library v1 | s1 | splib07 + own manifest | public domain / CC0 | 7 KB | copied; LIBRARY_V1 |
| `samples/library/v2/` (4 spectra + `library.txt`) | library v2 with wet soil | s3 | splib07 + own manifest | public domain / CC0 | 9 KB | copied; LIBRARY_V2 |
| `gen/spectra/s07_HY14_Asphalt_GDS376_Blck_Road_old_ASDFRa_AREF.txt` | farmyard surface (generator input only) | — | splib07 | public domain | 2 KB | copied |
| `samples/fields/percelen_2025.geojson` | 16 Emmeloord-block fields (L-shape EM-036, farmyard hole EM-041, EM-034/EM-046 off the clip edge) + EM-047 never flown; grower contacts | s1, s2, s8 | generated | CC0 | 9 KB | geojson_fields() |
| `samples/fields/percelen_regio_vlieglijn07.geojson` | 1,600 fields under flight line 07 | s4 | generated | CC0 | 0.4 MB | geojson_fields(True) |
| `samples/flights/2025-06-24_F01.*` … `2025-07-29_F06.*` (not committed) | six weekly flights, 240 × 320 px × 126 bands int16 BIL: F03 wet eastern fields, F05 east half only (no-data west), F06 cumulus shadow | s1–s3, s5, s6 | generated | CC0 | 6 × 19.4 MB | season_flight() |
| `samples/flights/full/2025-07-15_vlieglijn07.*` (not committed) | the full line, 1,280 × 6,400 px; the F04 clip is its exact window | s4 | generated | CC0 | 2.06 GB | build_region() |
| `samples/notes/verwerkingsregels.txt` | Femke's processing rules | s1 | written | CC0 | 2 KB | PROCESSING_RULES |
| `samples/notes/weekrapport_formaat.txt` | growers' report agreement (contacts planted) | s2 | written | CC0 | 1 KB | REPORT_FORMAT |
| `samples/notes/scouting_2025-07-30.csv`, `samples/notes/screening_regels.txt` | advisor's scouting round; her screening rule | s6 | written | CC0 | 1 KB | scouting_csv(), SCREENING_RULES |
| `samples/notes/avg_verzoek_2025-08-06.txt` | the privacy officer's AVG request | s8 | written | CC0 | 1 KB | AVG_LETTER |
| `samples/notes/fms_import_spec.txt` | FMS import format | s10 | written | CC0 | 1 KB | FMS_SPEC |
| `check_inputs/broken/` | an interrupted cube copy, a header without wavelengths; never staged | s1 hunts | generated | CC0 | 1.6 MB | main() |
| `truth/unmix.json` + `truth/*.csv` | per-field scores, pixel counts, changes, region table, pixel lists, FMS values | all | generator | — | 0.15 MB | main() |

Truth is the mean of the generating abundances over each field's member pixels; a reference FCLS (exact active-set
solve over the allowed bands) recovers every field within 0.22 points with v2, 0.04 on the region, and every
affected-pixel count exactly. Library v1 on F03 overstates the eight wet fields by 4.2–5.4 points (the s3 story).

Totals: 2.2 MB committed; 116 MB season flights + 2.06 GB flight line generated on demand.
