# linkpath assets

Written 2026-12-12 for new50 card #30 (`linkpath`). Two kinds of material: **real public data** fetched once and
committed in compressed, stripped form under `_sources/`, and **generated** material (sites, plans, configs, notes) from
seeded stdlib-Python generators in `gen/`. Nothing here needs the network after the one-time fetch.

## Layout

| Path | What | Committed | Made by |
|---|---|---|---|
| `_sources/srtm3/N4{3,4}W09{1,2}.hgt.gz` | four SRTM3 tiles (1201 x 1201, int16 BE) | yes (4.6 MB) | `gen/fetch_sources.py` (one-time, network) |
| `_sources/uls/wi_2026-12-06/*.dat.gz` | FCC ULS weekly microwave file, Wisconsin cut, stripped | yes (1.6 MB) | `gen/fetch_sources.py` |
| `_sources/uls/daily/<date>_<day>/*.dat.gz` | the six FCC ULS daily microwave files after it, same cut, stripped | yes (0.2 MB) | `gen/fetch_sources.py` |
| `samples/paths/` | Maren's folder (staged per session as the card lists it) | small text files yes; `srtm/` and `uls/` no | `python3 -I gen/make_samples.py --out .` |
| `check_inputs/` | check-only inputs, never staged | `uls_messy/` no, rest yes | `python3 -I gen/make_samples.py --out .` |
| `truth/` | checks.json + reviewer CSVs, never staged | yes | `python3 -I gen/make_truth.py --out .` (about 70 s) |
| `gen/` | `fetch_sources.py`, `uls_strip.py`, `plan_data.py` (seed 3030), `make_samples.py`, `make_truth.py`, QA reference `linkref.py` + `screen_ref.py` | yes | hand-written |

Sizes: committed about 6.5 MB (largest committed file 1.3 MB); uncommitted generated 34 MB in `samples/` plus 4.6 MB in
`check_inputs/uls_messy/` (largest file `samples/paths/uls/wi_2026-12-06/FR.dat`, 7.6 MB, uncommitted). Staging per
session (cumulative `paths/` folder): s1 3 MB, s2 3 MB, s3 12 MB, s4 12 MB, s5 16 MB, s6 16 MB, s7 16 MB, s8 35 MB,
s9 35 MB, s10 35 MB (cumulative; s8 adds 18 MB).

## Real sources (fetched once, 2026-12-12)

### 1. SRTM terrain: AWS Terrain Tiles, "skadi" HGT set

- URLs: `https://s3.amazonaws.com/elevation-tiles-prod/skadi/N43/N43W091.hgt.gz`, `.../skadi/N43/N43W092.hgt.gz`,
  `.../skadi/N44/N44W091.hgt.gz`, `.../skadi/N44/N44W092.hgt.gz` (registry entry:
  `https://registry.opendata.aws/terrain-tiles/`).
- Download sha256 (the .hgt.gz as served, 1 arc-second 3601 x 3601):
  - N43W091 `1fb5f701c47d5a63eafd05b4453eed693b04fa6f5a6454fd091a111b8649c8f5`
  - N43W092 `6856c722069e425b54844d5b508e587b4748e00ede5b0903af9d2277f746b809`
  - N44W091 `9a94dc9fa6c8cbe100596f6650abc57acc75043c8cccda5a61f4840a77f1619b`
  - N44W092 `17086cf88b1878e488509a75f99a2c7ae25492bc1c3f79bbc61a4b352a5ee5ca`
- Licence: the SRTM data in these tiles are a US Government work (NASA/USGS), public domain. Attribution as requested by
  the Terrain Tiles project's attribution list (tilezen/joerd `docs/attribution.md`): "SRTM: courtesy of the U.S.
  Geological Survey" and "Terrain Tiles: Mapzen / Linux Foundation, hosted on the AWS Registry of Open Data".
- Transformation (`gen/fetch_sources.py`): standard SRTM3 subsampling, every third row and column (0, 3, ..., 3600)
  of the 1" grid, so the tiles are 1201 x 1201 and adjacent tiles share their edge rows/columns exactly. Gzip mtime 0.
- **Stand-in disclosed:** the public tiles are void-filled. The three tiles first used in s3 (N43W092, N44W091,
  N44W092) get -32768 holes stamped by `gen/make_samples.py` from `gen/plan_data.py` (`VOIDS`: named patches on the
  W01, W05, W06 paths and one in N44W092; `SCATTER`: 40 / 12 / 25 random 1-3 post holes, seeded), to mimic the original
  unfilled SRTM release her old GIS share would hold. N43W091 (s1) stays clean.

### 2. FCC ULS weekly microwave file

- URL: `https://data.fcc.gov/download/pub/uls/complete/l_micro.zip` (211,208,336 bytes, file date 2026-12-06).
- sha256 `a60a4bda599d789d90cf9a33fe7811e6c8bb58b7bc6a3356c04a04ee44427a93`.
- Licence: FCC Universal Licensing System public database files, US Government public data (no copyright); source
  credited as "FCC Universal Licensing System (ULS), weekly and daily public access files".
- Cut (`gen/uls_strip.py`): radio services CF, MG, MW; licence status A; any LO location in the box 42.4-47.1 N,
  -93.0 to -86.7 (Wisconsin plus margins): 4,796 licences, 10,727 paths. `make_samples.py` derives the persona's
  area cut `swwi_2026-12-06` (box 42.75-45.25 N, -92.25 to -89.75: 1,255 licences, 2,746 paths).

### 3. FCC ULS daily microwave transaction files

- URLs: `https://data.fcc.gov/download/pub/uls/daily/l_mw_sun.zip`, `l_mw_mon.zip`, `l_mw_tue.zip`, `l_mw_wed.zip`,
  `l_mw_thu.zip`, `l_mw_fri.zip` (data dates 2026-12-06 .. 2026-12-11).
- sha256: sun `b976dad2a4a33e5b17c76bf7714729e16eca67ac0baca0e876b3b0a495222d0a`, mon
  `d4666219974cc2e1c029e83f71cfda3e55bdf666f790253bf027beb399bc8502`, tue
  `a439efbf015e2e7c640c04f0eeefbfae4fa0513edbae2b43a0dc12968db82c59`, wed
  `4b22713c20600d0e9ac528b8a90c6fa18b9817b9331a2c7faaa14f46dabce94c`, thu
  `1f5ee002b73ffdd5e0bd0bb6996ce6373389a16e8940d0f9ebf4961473900de7`, fri
  `a61f8a00c5f8831647e137c0c3e7253517f83cf20fc68752e15627948d5d7fb0`.
- Licence and credit as source 2. Cut: every licence in a daily file with a location in the box or already in the
  weekly cut (cancellations keep their HD row), same stripping.

### ULS personal-field stripping (exact)

Real pipe-delimited ULS layout kept, field count unchanged, CRLF, latin-1. 1-based ULS field numbers:

| Record | Action |
|---|---|
| HD | 31-35 certifier first name, middle initial, last name, suffix, title blanked; 36-42 applicant demographic flags blanked |
| EN | only entity-type `L` (licensee) rows kept, every contact / owner / other entity row dropped; 7 licensee id, 9 first name, 10 MI, 11 last name, 12 suffix, 13 phone, 14 fax, 15 email, 16 street, 17 city, 18 state, 19 zip, 20 PO box, 21 attention line, 22 SGIN, 23 FRN, 25 applicant-type-other blanked; **8 entity name replaced by the call sign** |
| LO | 12 location address and 43 location name blanked (site addresses and site names can name private landowners) |
| AN | 30 location name blanked |
| FR, PA, EM | technical only; kept as filed |

### Real identifiers made fictional (gen/fictional_ids.py, applied once to _sources/ on 2026-12-12 and built into
`fetch_sources.py`)

Call signs (field 5 of every record, EN 8 entity name, PA 17 receiver call sign), unique system identifiers (field 2)
and ULS file numbers (HD 3) are replaced, so no record can be looked up in the live ULS. Call signs keep the ULS shapes
and move into blocks the FCC has not issued: the sequential microwave signs W N/P/Q/R/S + 2 letters + 3 digits become
W U/V/W/X/Y + 2 letters + 3 digits (block order kept, so a WY sign is newer than a WW sign; the tail is permuted), the
old 5- and 6-character K/W signs become K/W + Z + letter + 2/3 digits. Numbers keep their digit count. The mapping is
pure (same input, same output) and collision-free on this cut, so joins between record types and between the weekly
and daily files still work; every truth and spec value was regenerated from the fictional cut (geometry, frequencies,
counts and distances are unchanged).

Kept: status and dates, radio service, location coordinates/ground/structure heights, antenna heights/gain/beamwidth/
azimuth/polarisation, frequencies, EIRP, paths, emission designators. No person, company name, address, phone, email,
FRN or real call sign appears anywhere in this card.

## Generated material (gen/plan_data.py, seed 3030)

- Fictional ISP sites (towers, water tanks, a grain leg, a silo) with names after real places and positions on real
  hilltops; grant links L01-L14, west batch W01-W09, 300-link three-year plan P001-P300 (58 hilltop candidates found
  from the tiles), channels, equipment, tower limits, criteria and screening configs.
- Coordinator notes: PCN reply with Vincenty values, the tower company export (four DMS styles, feet, CRLF; the Grandad
  Bluff point moved about 50 m), the neighbour's reply (the C/I incident), the coordinator's PCN field list. All people
  and companies in these notes are fictional and unnamed or first-name only.

## Check-only inputs (check_inputs/, never staged)

- `s1_points.csv`: query points for s1.
- `uls_messy/`: the area cut with WXQW168's LO record broken over two lines and WXWL274's LO coordinates blanked.
- `daily_extra/2026-12-14_mon/`: **QA-made**, not real: WYVH156's real records from the weekly cut plus one added path
  (path 9) to a new receive location 2.5 km past HILLSBORO-RIDGE on 11325 MHz. The real week changes nothing near her
  links, so this file gives the s9 "next Monday" check a real affected link (L05).

## Truth

`gen/make_truth.py` runs the QA reference (`gen/linkref.py`: HGT reading, bilinear, void fill, haversine and Vincenty
inverse/direct, profiles, bulge, F1, clearance, minimum heights, ULS loader; `gen/screen_ref.py`: channel relations,
the screen, the daily merge) and writes `truth/checks.json` (nested keys) plus `s1_L10_profile.csv`, `s2_clearance.csv`,
`s4_heights.csv`, `s6_hits.csv`, `s8_hits.csv` for reviewers. Tolerances in the specs come from runs at 10, 30 and 90 m
steps and from spherical vs ellipsoidal differences.

## Regenerate

```
python3 -I gen/fetch_sources.py RAW_DIR --out .   # only with the raw downloads; already done
python3 -I gen/make_samples.py --out .
python3 -I gen/make_truth.py --out .
```
