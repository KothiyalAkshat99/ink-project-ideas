# linkpath — licensed microwave path checker and licence screen for a fixed-wireless ISP (Rust stable, clap + csv + serde + anyhow; toml from s2; rayon from s8; offline, terminal only)

**Status:** new (new50 card #30, written 2026-12-12 from NEW50_PROPOSAL.md #30 and its audit entry; real SRTM terrain and real FCC ULS records, personal fields stripped) · **Domain:** telecom / RF planning · **Depth:** 4/5 · **Shape:** add, add, reliability, add, support, add, refactor, optimise, support, remove

**Persona:** Maren Tollefsrud, 36, RF engineer at a 26-person fixed-wireless ISP in Westby, Wisconsin (fictional
company, unnamed in every file). She spent six years doing drive tests and path surveys for a cellular contractor,
then came home to the Driftless hills, where every farm is behind a ridge. The ISP won a state broadband grant whose
build-out replaces its noisy unlicensed 5 GHz hops with licensed 11 and 18 GHz backhaul: fourteen paths in 2027 and
about three hundred candidate hops over three years. Today each path is drawn in a free desktop tool running under
Wine, and the licence check is done by hand, one call sign at a time in the FCC's licence search. The frequency
coordinator charges per prior coordination notice (PCN), so every path that comes back blocked or conflicted costs a
week and a fee. She writes Python for SNMP and billing glue and has shipped one small Rust tool (a config-backup
puller); she wants this one in Rust too, as a single binary for her laptop and the NOC box. Mid-career, precise,
blunt in writing; she checks every number against the topo map or the desktop tool before she believes it.

**Why not an existing tool:** SPLAT! and Radio Mobile do terrain and Fresnel work, but they know nothing about FCC
ULS licences, and SPLAT!'s licence keeps its code out of a closed tool. The commercial planning suites do both, at a
per-seat price the ISP cannot justify for two engineers. Nothing she found combines a path profile with a screen of
the licence database, a weekly refresh from the ULS daily files and a coordination data sheet. **linkpath is a
screening aid:** it tells her which paths and channels are worth paying a coordinator for. It is not a frequency
coordination study and never claims to be one (s10 makes that explicit after an incident with a neighbour).

## Stack

**Language / toolchain:** Rust stable (1.100 on the target machine, edition 2021), Cargo, `cargo test --offline`.
Crates are vendored with `cargo vendor` before the session that allows them; `.cargo/config.toml` points at
`vendor/`, and `CARGO_NET_OFFLINE=true` is set in the environment.

| Crate (pinned) | Why (one line) | From |
|---|---|---|
| clap 4.5.23 (derive) | subcommands (`elev`, `summary`, `profile`, `clear`, `heights`, `uls`, `screen`, `plan`, `refresh`, `pcn`) with shared `--tiles/--sites` flags | s1 |
| csv 1.3.1 | her sites, links, towers, channels and equipment files; the tower company's export (quoted DMS with `°` and `"`) | s1 |
| serde 1.0.215 (derive) | rows and config structs | s1 |
| anyhow 1.0.94 | error context that names the file, line and site | s1 |
| toml 0.8.19 | `criteria.toml`, `criteria_2027.toml`, `screening.toml` (she edits them by hand) | s2 |
| rayon 1.10.0 | the three-year plan runs links in parallel on the NOC box (s8) | s8 |

**Kept hand-written (the measurable core):** the HGT reader and bilinear sampling, tile-set and void handling, every
geodesic formula (spherical first, then Vincenty/Karney-grade ellipsoidal in s7), DMS parsing, earth bulge and
Fresnel geometry, the two-variable minimum-height solver, the ULS pipe-file parser and joiner (HD/EN/LO/AN/FR/PA/EM),
emission-designator parsing, the screen, the spatial index, the daily-file merge and the SVG profile writer. No GIS,
geodesy, raster or plotting crate (no `geo`, `proj`, `gdal`, `geographiclib-rs`, `rstar`, `plotters`): Maren's s1
intent says why. Two earlier scripts disagreed with the desktop tool by tens of metres and nobody could say which
was right, so every formula lives in the project where she can read it and test it against known values.

**System libraries:** none (pure Rust; no C dependencies).

**Growth set:** s1 clap, csv, serde, anyhow (vendored). s2 adds toml (the s2 message says it was vendored for the
criteria file). s8 adds rayon (vendored for the plan runs). Nothing else is ever added; no prompt asks to install or
download anything.

**Size:** `vendor/` about 25 MB from s1, about 30 MB from s8; `target/` about 400 MB (both gitignored). Maren's
`paths/` folder sits next to the project and is gitignored: 3 MB in s1-s2, 12 MB from s3, 16 MB from s5, 35 MB from s8.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | six small pure-Rust crates, vendored; Rust 1.100 and cargo are on the target machine |
| Run offline | PASS | local files only; ULS data are files she downloaded, the product never fetches anything |
| Assets obtainable | PASS | real: SRTM terrain (public domain) and FCC ULS microwave records (public), fetched once and stripped of every personal field; the rest is generated (sites, plans, configs, notes) |
| Testable objectively | PASS | QA reference in stdlib Python (gen/linkref.py, gen/screen_ref.py): bilinear sampling, profiles, bulge, F1, clearance, minimum heights, Vincenty, ULS joins, screen, daily merge; tolerances from runs at 10, 30 and 90 m steps |
| Size | PASS | 6.2 MB committed (compressed real sources) + small generated files; 34 MB of samples regenerated offline from them |
| Growth | PASS | the arc grows from one tile to four, from sphere to ellipsoid, from one link to 300, from one weekly file to the daily stream |
| Honesty | PASS | the screen is a screening aid; s10 removes the one feature that looked like a coordination result |

## Assets

**Where the persona keeps it:** `paths/` next to the project (gitignored): `srtm/` tiles, `sites.csv`,
`sites_west.csv`, `sites_all.csv`, `towers.csv`, three TOML configs, `plan/` (grant links, west batch, channels,
equipment, the three-year plan), `uls/` (her cut of the weekly ULS microwave file for the area and for the state, and
the week's daily files) and `coordinator/` (the coordinator's PCN reply, the tower company's site export, a
neighbour's reply, the coordinator's field list).
**Local set:** `assets/linkpath/` (this repo). Real sources in `_sources/` (committed, compressed, never staged);
`gen/make_samples.py` rebuilds Maren's folder offline from them; truth from `gen/make_truth.py`; check-only inputs in
`check_inputs/` (never staged).

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| SRTM3 tiles N43W091, N43W092, N44W091, N44W092 (1201 x 1201) | SRTM-derived terrain from the AWS Terrain Tiles "skadi" set, public domain, subsampled to 3 arc-seconds | 4 x 2.9 MB | s1 (one tile), s3 (three more) |
| Voids in the three s3 tiles (-32768) | stamped by gen (the public tiles are void-filled; this mimics the original unfilled release) | in the tiles | s3 |
| ULS area cut `swwi_2026-12-06` (1,255 licences, 2,746 paths) | FCC ULS weekly microwave file, public; names, addresses, phones, emails, FRNs blanked | 4.6 MB | s5, s6, s10 |
| ULS state cut `wi_2026-12-06` (4,796 licences, 10,727 paths) | same | 18 MB | s8, s9 |
| ULS daily files 2026-12-06..11 (93 licence updates) | FCC ULS daily microwave files, public, same stripping | 0.6 MB | s9 |
| sites, links, towers, criteria, channels, equipment, coordinator notes, the 300-link plan | generated (gen/plan_data.py, seed 3030) | 0.1 MB | s1-s10 |

**Truth:** per-link lengths, azimuths, end elevations, worst points, % F1, bulge, F1, minimum heights, ULS counts,
hit lists, C/I estimates, ellipsoidal geodesics, the daily-merge classification and affected links (truth/checks.json
plus reviewer CSVs).
**Gaps / synthesised stand-ins:** the voids are stamped, not original; the s9 hidden "next Monday" daily file is
QA-made from a real licence's records plus one added path (the real week changes nothing near her links).

## Product thinking

**Vision.** Before paying for a PCN, Maren knows whether a planned hop clears the terrain and trees with the heights
the towers allow, which licensed paths it will meet on its channels, and what to send the coordinator, for one path
or three hundred, and again every Monday when the FCC publishes its changes.

**Who uses it and why.**
- Maren plans the paths and picks channels.
- Her colleague on the network team re-runs the Monday refresh when she is out.
- The tower lead uses the minimum-height results to order mounts and climbs.
- The frequency coordinator receives the data sheets (never the screen's guesses).

**Core domain model.**
- `TileSet`: HGT tiles by name, loaded on demand, posts shared on edges, voids known.
- `Site` (name, position, ground, structure, mount limits; from her CSVs or the tower company's export).
- `Link` (A, B, band, antenna heights, channels, equipment).
- `Profile` (samples along the geodesic, every 30 m by default).
- `Criterion` (k, F1 fraction, clutter) and a criteria set.
- `Clearance` (per-sample result, worst point, verdict).
- `HeightSolution` (equal, one end fixed, lowest total within limits, or "cannot").
- `UlsStore` (licences keyed by unique system identifier; locations, antennas, frequencies, emissions, paths).
- `Hit` (planned direction, role victim/source, call sign, path, co/adjacent, distance, off-axis angles).
- `Refresh` (daily files applied in order, a change log, the links re-screened, the hits that changed).

**What makes it grow over months.** New tiles as the network reaches the river; the coordinator's demands
(ellipsoid, DMS, sheets); the size of the plan; the weekly churn of the licence database; a neighbour's reaction.

**Hard technical cores.**
- HGT addressing (row 0 = north edge, shared edge posts, tile names from the SW corner, negative longitudes) and
  bilinear interpolation; tile seams and exact-edge points; void detection and bounded filling.
- Profiles along a great circle, then along the WGS84 geodesic (Vincenty inverse and direct with convergence
  handling), and DMS in several written forms.
- Earth bulge with an effective k, first Fresnel radius at frequency, clearance in metres and in % F1.
- Minimum heights as a small linear programme in two variables over hundreds of sample constraints and two criteria,
  with mount bounds and a clear "cannot" answer.
- The ULS pipe format: seven record types joined on the unique system identifier, location and antenna numbers,
  frequency rows per antenna, emission designators (`80M0D7W` = 80 MHz), records broken over two lines, blank
  coordinates.
- The screen: channel overlap and adjacency, both directions, both roles, main-beam tests on both antennas, radius by
  band, same-tower cases.
- A spatial index so a 300-link plan against 10,000 paths runs in seconds; byte-stable reports.
- Daily transaction files: a licence in a daily file replaces all of its records; cancellations; telling a renewal from
  a technical change; re-screening only what is near a change.

**Done at month 10.** `linkpath` reads any set of SRTM tiles with seams and voids handled, builds profiles and
clearance reports and SVG pictures, finds minimum antenna heights within the towers' limits, imports ULS weekly and
daily files, screens one link or the whole three-year plan in seconds, keeps a Monday refresh that re-screens only
what changed, and writes the coordinator's data sheet per path. Every report says it is a screening aid.

**Prompt guards.**
- Turn 1 says the files are in `paths/` next to the project.
- Turn 1 of s1 names the vendored crates (clap, csv, serde, anyhow in `vendor/`, no internet, nothing else); s2 and
  s8 say what was added.
- No turn asks her to look at a window or a page in a viewer: SVGs are opened by her, the checks read their text.
- Q turns ask for an explanation only, with no changes yet.
- No prompt ever asks to install or download anything; the ULS files are already on disk.

**Product over months:** one tile and a path table → clearance with trees → the west batch (seams, edges, voids, a
missing tile) → minimum heights under two criteria and the towers' limits → the ULS weekly file → the licence screen
with a rough C/I → one geodesy module on the ellipsoid and the tower company's DMS → the three-year plan at speed →
the Monday refresh from the daily files → coordination sheets, and the C/I estimate removed.

**Planted clashes (X):**
- **X1 (s1-s2 → s3): one tile is the world.** In s1 every site sits in N43W091, so the natural code maps a point to
  "the tile" and indexes it directly. In s3 the west batch crosses longitude -91 and latitude 44, one link runs through
  three tiles, two sites sit exactly on tile edges, the older tiles have voids (-32768), and one link runs into a tile
  she does not have. Sampling needs a tile set that resolves each point to the right tile (or a shared edge post),
  loads lazily, refuses with the missing tile's name, and treats voids as unknown, filling only small holes.
- **X2 (s1, s5, s6 → s7): the earth is a sphere and coordinates are decimals.** Lengths, azimuths, profile points and
  the screen's bearings all start spherical, and the ULS DMS is parsed inside the ULS reader. In s7 the coordinator
  returns ellipsoidal numbers that differ by 0.1-0.3 % and up to 0.1 degree, and the tower company's export brings DMS
  in four written styles and feet. Every caller has to move to one geodesy and coordinate module, tested against known
  values, or the sheet, the screen and the summary disagree with each other.
- **X3 (s5-s6 → s8-s9): load everything and loop.** The area cut is small, so the first screen scans every path for
  every link and joins frequency rows by scanning. The state cut has 10,727 paths and the plan 300 links, and the
  Monday refresh must replace a licence's records by identifier and re-screen only links near a change. The store
  needs keys by unique system identifier, a spatial index on path ends, and stable ordering.

**Fixtures:**
- `gen/fetch_sources.py` (run once, with network, 2026-12-12) turned the public downloads into `_sources/`;
  `gen/make_samples.py` builds Maren's folder offline; `gen/make_truth.py` computes the truth with the QA reference.
- QA reads the product's text: numbers with tolerances, call signs present or absent, regexes for verdicts.
- Traps per session (see the session plans).

**Test surface:**
- `linkpath elev`, `summary`, `profile`, `clear`, `at`, `chart`, `heights`: terrain and clearance.
- `linkpath uls near|show|colo`, `screen`, `plan`, `refresh`: the licence side.
- `linkpath geo`, `sites import`, `pcn`: geodesy, the tower company's export, the data sheet.
- `cargo test --offline` passes; s7 adds the geodesy tests against known values.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Terrain and path summary** (add) | read her SRTM tile, elevation at a point (bilinear), a 30 m profile per planned link, a summary table of the 14 grant paths | NOC ground 412 m; a point on the tile's west edge; a point outside named N42W091; L04 length 27.3 km and azimuths 116.5/296.7; all 14 links listed; the valley grain leg at 243 m | paths/srtm/N43W091.hgt, paths/sites.csv, paths/plan/grant_links.csv | start, B?, Q, support, add, L, wrap | clap, csv, serde, anyhow in `vendor/` |
| 2 | **Fresnel clearance** (add) | clearance per link with k, F1 fraction and tree clutter from criteria.toml; the worst point with its numbers; pass or fail | `k = "4/3"` as a string; L04 fails 11 km out by about 12 m; L11 passes at about 98 % F1; L13 fails only because of the trees; bulge 11.0 m and F1 13.5 m at L04's middle; SVG profile picture | paths/criteria.toml | start, B?, Q, T, add, C?, wrap | tester adds toml (re-vendor) |
| 3 | **West batch across tiles** (reliability (fix)) | the west and north batch: three more tiles from the old GIS share, links across seams, sites on edges, holes in the data, a tile she does not have | W01 across -91 with small holes; W02 through three tiles; W05 crosses 2.7 km of holes and is flagged; W07 names N42W091 and the rest still run; a hole point plausible; Sparta on lat 44, Bangor on lon -91 | paths/srtm/N43W092.hgt, paths/srtm/N44W091.hgt, paths/srtm/N44W092.hgt, paths/sites_west.csv, paths/plan/west_links.csv | start(field), B?, Q, B?, T, hunt, wrap | none new |
| 4 | **Minimum antenna heights** (add) | lowest heights that meet both 2027 criteria: equal, one end fixed, lowest total within the towers' mount limits | L11 51 m with k=2/3 governing; L01 18 m; L05 Hillsboro 85.5 m with Ontario at 30; L10 cannot (tank max 29 m) and names it; L01 within limits | paths/criteria_2027.toml, paths/towers.csv | start, B?, Q, add+M, T, L, wrap | none new |
| 5 | **ULS microwave import** (support) | read her cut of the FCC weekly microwave file (seven record types) and list licensed paths near a site; show one licence | 24 paths within 10 km of Richland, the right call signs, the near misses outside; Viroqua's cluster; WXQW168 at 43.745944 -90.560361, 11075/11245, 80 MHz; licensed gear 335 m from Ontario; a messy older cut | paths/uls/swwi_2026-12-06/ | start, B?, Q, add, M, outside, wrap | none new |
| 6 | **Licence screen** (add) | screen each planned link on its channels: co- and adjacent-channel licensed paths whose antennas point at ours or that ours point at, both directions, radius by band; a rough C/I per co-channel hit | L13's three receivers 41 km out; decoys aimed elsewhere or beyond 50 km; Viroqua cluster on L09; L05 adjacent only; nothing at 18 GHz on L03; both roles on L01; C/I about 38 dB for WWTI797 | paths/plan/channels.csv, paths/plan/equipment.csv, paths/screening.toml | start, B?, Q, add, T, C?, wrap | none new |
| 7 | **One geodesy module** (refactor) | the coordinator's numbers are ellipsoidal and the tower company sends DMS and feet: one geodesy and coordinate module used everywhere, tested against known values | L11 31.042 km (not 31.068); L05 125.20 degrees; Westby-Galesville 65.221 km / 320.67; DMS in four styles and feet; Grandad Bluff moved 50 m warned; direct problem; s2 verdicts unchanged | paths/coordinator/pcn_reply_2027-02-11.txt, paths/coordinator/towerco_sites_2027-02.csv | start, Q, refactor, B?, add, T, wrap | none new |
| 8 | **Three-year plan at speed** (optimise) | the 300-link plan (profiles, clearance, screen) against the state cut in seconds; a re-run after one edit faster still | under the time budget; about 2,024 hits in total; P287's co-channel neighbours kept; byte-identical re-runs; memory under 1 GB; one-link screen unchanged on the bigger cut | paths/uls/wi_2026-12-06/, paths/sites_all.csv, paths/plan/build_2027_2029.csv | start, L, B?, O?, C?, L, wrap | tester adds rayon (re-vendor) |
| 9 | **Weekly ULS refresh** (support) | apply the FCC daily files to her weekly cut; what changed, what was cancelled, what is new; re-screen only links near a change | WWDY609 and WXXZ242 changed, KZS25/WXTV479 cancelled, WYFA017 new; about 51 of 314 links re-screened; 86 renewals listed separately; the next Monday file names L05 and P244 | paths/uls/daily/ | start, B?, Q, T, M, outside, wrap | none new |
| 10 | **Coordination sheets, C/I removed** (remove) | after a neighbour quoted the C/I back as if it were a study, remove it; write the coordinator's data sheet per path; reports say "screening aid" | no C/I in screens (hits unchanged); the old flag explains it was removed; the banner; L05 sheet with DMS to 0.1", 125.20 deg, 23.235 km, 10835/11325, 80M0D7W, EIRP 58.8 dBm, ground 397/393 m | paths/coordinator/neighbour_reply_2027-05.txt, paths/coordinator/pcn_fields.txt | start(remove), B?, Q, M, add, T, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Terrain and path summary (add)
**Turn-1 intent:** wants her own Rust tool `linkpath` for the grant's licensed hops, so she stops redrawing every path
in the desktop tool. First scope: read the SRTM tile in `paths/srtm/` (3 arc-second HGT, big-endian 16-bit, 1201 x
1201, the file name is the south-west corner), give the ground elevation at any point with bilinear interpolation
between the four surrounding posts, and build the terrain profile between two sites from `paths/sites.csv` with a
sample about every 30 m including both ends, written as a table (distance, position, elevation). For every link in
`paths/plan/grant_links.csv` a summary: length, azimuth each way, ground at each end, highest ground on the path and
where. clap, csv, serde and anyhow are in `vendor/`, no internet, nothing else. No geodesy or GIS crate: two earlier
scripts disagreed with the desktop tool by tens of metres and nobody could tell which was right, so the maths lives
in the project.

**Deps before this session:** clap 4.5.23, csv 1.3.1, serde 1.0.215, anyhow 1.0.94 in `vendor/`.

**Hidden checks:**
- The NOC tower's ground (WESTBY-RIDGE) is 412.0 m within 1 m.
- A point exactly on the tile's west edge (43.7, -91.0) gives 228 m within 1 m, without a crash (hunt).
- A point south of the tile (42.9, -90.5) is refused naming N42W091 (rule, turn 4).
- L04 Wilton-Elroy is 27.315 km within 0.4 % (spherical or ellipsoidal both accepted here); azimuths 116.49 and
  296.70 within 0.2 degrees.
- The summary lists all fourteen grant links.
- L10's far end (the Soldiers Grove tank) is at 219.8 m and its highest point about 361 m.
- L08's ends: the ridge tower at 382.3 m and the co-op grain leg on the valley floor at 243.0 m.

**Stretch (driver pulls if the model finishes early):** elevation for a list of points from a CSV [one line per
point, same numbers as single queries]; the profile in metres or feet [feet = metres / 0.3048 exactly]; the summary as
CSV for her notes [one row per link, header stable].

**Fixtures:** paths/srtm/N43W091.hgt, paths/sites.csv (18 sites: towers, water tanks, a grain leg, a silo; owner and
structure height), paths/plan/grant_links.csv (14 links, band, proposed antenna heights, notes).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | HGT reading, bilinear, profile, summary |
| 2 | B? (fallback Q) | the NOC's ground comes out about 15 m off the tower drawing | row/column orientation, the north-edge row |
| 3 | Q | why bilinear and not the nearest post on the ridges (explain only) | interpolation understanding |
| 4 | support | a point she typed by mistake south of the tile; she wants the missing file named | tile name from the SW corner, refusal |
| 5 | add | the azimuths for the dish alignment sheet, each way | initial bearing, back azimuth |
| 6 | L | all fourteen profiles at once: how long | speed of the profile loop |
| 7 | wrap | README with the commands she will use | — |

### S2 — Fresnel clearance (add)
**Turn-1 intent:** now the real question: does each grant path clear? For every link, the clearance against the rule in
`paths/criteria.toml` (k as the planning guide writes it, "4/3"; 60 % of the first Fresnel zone; 15 m of trees on the
ridges; the band's frequency from the table until channels are picked; 30 m steps). Earth bulge with the effective k,
F1 at the frequency, antenna heights from the links file on top of the ground at each end, trees on every sample
between the ends. A pass or fail per link and the worst point: distance from A, ground, bulge, F1, clearance in metres
and in % of F1. toml was vendored for the criteria file.

**Deps before this session:** tester adds toml 0.8.19 (Cargo.toml + re-vendor).

**Hidden checks:**
- `k = "4/3"` (a string) is read as 1.333...; a run over all links finishes.
- L04 Wilton-Elroy at 40/35 m fails: worst point 11.06 km from Wilton, clearance -12.4 m (within 3 m, 0.4 km).
- L11 Hillsboro-Richland at 50/50 m passes at about 98 % of F1 (within 8 points) at 5.9 km.
- L13 Yuba-Elroy fails at about 11 % of F1 because of the trees (it would be 164 % without them).
- At L04's middle (13.66 km): bulge 10.98 m at k=4/3 (14.6 m if k were read as 1) and F1 13.52 m at 11.2 GHz (rule R_point).
- An SVG profile picture for L10 with terrain, curve, line of sight and the Fresnel zone (rule R_chart).

**Stretch (driver pulls if the model finishes early):** a k sweep (4/3, 1, 2/3) for one link [three verdicts; bulge
scales with 1/k]; clutter per land type along the path from a simple CSV of distance ranges [trees only where listed];
the antenna heights to try given on the command line [overrides the links file, report says so].

**Fixtures:** paths/criteria.toml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | bulge, F1, clearance, worst point |
| 2 | B? (fallback Q) | Yuba-Elroy passes in the tool but the desktop tool shows it in the trees | clutter applied to every interior sample |
| 3 | Q | why the worst point is not the highest ground (explain only) | bulge and line of sight vs terrain |
| 4 | T | the numbers at 13.66 km on Wilton-Elroy, to compare with her hand calculation | point detail |
| 5 | add | a profile picture per link for the PCN folder | SVG writer |
| 6 | C? (fallback L) | it says "k from the file"; she tries k = 1.333 and "4/3" | config parsing claim |
| 7 | wrap | README part on the criteria file | — |

### S3 — West batch across tiles (reliability (fix))
**Turn-1 intent:** field report and new data, not a bug: the network is heading west to the river bluffs and north
past Tomah. Three more tiles came off the old GIS share (`paths/srtm/N43W092.hgt`, `N44W091.hgt`, `N44W092.hgt`); they
are from the original unfilled release and have holes (-32768) on the steep bluffs. The west batch is in
`paths/plan/west_links.csv` with sites in `paths/sites_west.csv`: one hop crosses longitude -91, the long 6 GHz shot
runs through three tiles, the Sparta survey pin is exactly on latitude 44 and the Bangor tank exactly on longitude
-91, and the school-district hop goes south off every tile she has. She wants every link checked as before; small
holes filled from the surrounding heights; across a stretch of more than about 1 km of missing data no guessing: flag
the link. A link that needs a tile she does not have is named with that tile and the rest still run.

**Deps before this session:** none new.

**Hidden checks:**
- W01 Westby-Coon Valley across the seam clears at about 386 % of F1 (within 15 points); no -32768 anywhere.
- W02 is 64.0 km within 0.4 %, its far end at 388 m: three tiles read in order.
- W05 Coon Valley-Grandad Bluff runs over about 2.7 km of holes: flagged, not given a clean verdict.
- W07 to the Fennimore tank names N42W091; W01, W08, W09 are still reported in the same run.
- A point inside a small hole (43.7275, -91.010417) comes out between the surrounding posts (294-378 m).
- W06 Genoa-DeSoto says how much of the path ran over filled holes (rule R_void_report).
- The Sparta pin on latitude 44.0 reads 393.9 m; the Bangor tank on longitude -91.0 reads 227.8 m (rule R_edge, hunt).
- The s1 and s2 numbers for the grant links are unchanged (regression).

**Stretch (driver pulls if the model finishes early):** a `tiles` command listing which tiles a plan needs and which are
missing [names exact, missing first]; a hole map per tile as a small PGM image [void posts white]; tiles loaded only
when a path touches them [a run over N43W091-only links does not open the others].

**Fixtures:** paths/srtm/N43W092.hgt, paths/srtm/N44W091.hgt, paths/srtm/N44W092.hgt, paths/sites_west.csv,
paths/plan/west_links.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (field report) | turn-1 ask | tile set, seams, voids, missing tile |
| 2 | B? (fallback Q) | the Coon Valley profile has a cliff to -32 km in the middle | void detection and fill |
| 3 | Q | how she should read a verdict on a path with filled holes (explain only) | fill limits |
| 4 | B? (fallback T: void share in the report) | Genoa-DeSoto passes but she cannot tell it crossed a hole | void reporting |
| 5 | T | the long Galesville shot: which tiles, in which order | three-tile path |
| 6 | hunt | the Sparta pin and the Bangor tank, exactly on tile edges | edge posts, no off-by-one |
| 7 | wrap | README part on tiles and holes | — |

### S4 — Minimum antenna heights (add)
**Turn-1 intent:** for the links that fail, how high do the dishes have to go? The 2027 rule is in
`paths/criteria_2027.toml`: 60 % F1 at k = 4/3 and 30 % F1 at k = 2/3 (fog and winter inversions), whichever needs
more, with the same trees. Three ways to ask: the same height at both ends; one end fixed (the monopole is full) and
the lowest height at the other; the lowest total within the mount limits in `paths/towers.csv` (lowest free mount,
highest mount the lease allows). When a link cannot be done within the limits, say which end and how high it would
need to be.

**Deps before this session:** none new.

**Hidden checks:**
- L11 needs 51.0 m at both ends within 1.5 m; with only the first criterion it would be 45.7 m.
- The report says the k = 2/3 criterion set L11's height (rule R_governs).
- L01 needs 18.0 m at both ends.
- With Ontario fixed at 30 m, Hillsboro needs about 85.5 m (L05).
- L10 to the Soldiers Grove tank cannot be done within the limits: the tank tops out at 29 m; the report names it
  (rule R_towers).
- L01 within limits: heights near 18 m, no "cannot" (rule R_towers).
- W04 from the Sparta pin needs about 28.4 m each end (k = 2/3 governs on the 36 km hop).

**Stretch (driver pulls if the model finishes early):** heights rounded up to the tower's mount spacing (every 1.5 m on
the guyed towers) [results on the grid, still meeting the criteria]; the heights fed back into the clearance report [the
link then passes]; the table for all links as CSV [one row per link with mode and status].

**Fixtures:** paths/criteria_2027.toml, paths/towers.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | dual criterion, three modes |
| 2 | B? (fallback Q) | Hillsboro-Richland's height is lower than the desktop tool's at k = 2/3 | second criterion applied |
| 3 | Q then T | which rule set each height; then show it in the report | governing criterion |
| 4 | add+M | the lease limits from towers.csv; say what cannot be done | bounded solve, infeasible message |
| 5 | T | Ontario stuck at 30 m on the monopole | fixed-end mode |
| 6 | L | heights for every link in one go | solver speed |
| 7 | wrap | README part for the tower lead | — |

### S5 — ULS microwave import (support)
**Turn-1 intent:** now the licence side. She downloaded the FCC's weekly microwave file and cut it to the area: seven
pipe-delimited record files in `paths/uls/swwi_2026-12-06/` (HD header, EN entity, LO locations in DMS, AN antennas,
FR frequencies, PA paths, EM emissions). Personal fields are blank in her cut. She wants to read it and ask: which
licensed paths have an end within N km of one of our sites (call sign, path number, both ends in decimal degrees,
distance, frequencies, bandwidth from the emission designator), and everything about one call sign.

**Deps before this session:** none new.

**Hidden checks:**
- 24 licensed paths have an end within 10 km of RICHLAND-RIDGE; WYRQ542 / WYZS000 / WYHT458, WXTQ000, WYSW396 and WWQD121 are
  listed; WWLH864, WXVU360 and WXXQ729 (just outside) are not.
- Within 5 km of VIROQUA-WT: WYPI327 / WYTJ056 / WYBK514, WWDI086, WXVC469; WXLT308 and WXEF223 are just outside.
- WXQW168: transmitter at 43.745944, -90.560361 (from 43-44-45.4 N 90-33-37.3 W), 11075 and 11245 MHz, 80 MHz.
- Licensed gear within 500 m of our sites: WXVW840, WXQW168, WXUW897 next to ONTARIO-RIDGE, WVML194 at the La Farge
  elevator (rule R_colocated).
- A colleague's older cut with a county name broken over two lines and a location with blank coordinates (WXWL274)
  still imports and says what it skipped (rule R_messy, hunt; check-time input only).

**Stretch (driver pulls if the model finishes early):** the licensee's own other licences by FRN-free grouping on the
licensee id field when present [grouping stated]; a per-band count for the area [11 GHz dominates]; the radius search
from a "lat,lon" instead of a site name [same list for the site's own coordinates].

**Fixtures:** paths/uls/swwi_2026-12-06/ (HD, EN, LO, AN, FR, PA, EM .dat).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | ULS parsing and joins |
| 2 | B? (fallback Q) | WXQW168 shows up near Ontario but with the receive site's coordinates as its transmitter | location/antenna/path joins |
| 3 | Q | what the 80M0 in 80M0D7W means (explain only) | emission designator |
| 4 | add | licensed gear already on or next to our towers | short-radius search per site |
| 5 | M | the distance column in km with one decimal, nearest first | output shape |
| 6 | outside | a colleague's older cut has a broken record and blank coordinates | resilient parsing |
| 7 | wrap | README part on preparing a ULS cut | — |

### S6 — Licence screen (add)
**Turn-1 intent:** the screen the coordinator will do anyway, done first. Planned channels in `paths/plan/channels.csv`
(A to B on the first frequency, B to A on the second, emission designator), radios and antennas in
`paths/plan/equipment.csv`, radii in `paths/screening.toml` (11 GHz 50 km, 18 GHz 25 km, 6 GHz 80 km; 3 degrees when
ULS has no beamwidth). For each planned link and each direction: licensed paths whose receiver is within the radius of
our transmitter (victim) or whose transmitter is within the radius of our receiver (source), on the same channel
(occupied bands overlap) or the adjacent one (edges within one channel width), and where their antenna points at our
site within its ULS beamwidth or ours points at theirs within our beamwidth; same tower always counts. A list per link
with call sign, path, role, co/adjacent, distance and both off-axis angles.

**Deps before this session:** none new.

**Hidden checks:**
- L13 Yuba-Elroy on 11155/11645: WWTI797, WWHS398 and WWDB203 (41 km out, straight down our beam) are co-channel
  hits; WWMC073 (co-channel, 6 km, aimed elsewhere) and WXIU642 (aimed at us, 60 km) are not.
- L09 Viroqua-Readstown: WYTJ056 and WYBK514 (their receivers look up our path), WZR492 and WWBL883; not WWIR568.
- L05 Ontario-Hillsboro: only adjacent-channel hits (WXMM262, WXVQ022, WXWL274, WXVU360); decoys WWHC716/WVPD189 absent.
- L03 at 18 GHz: no hits; the 11 GHz neighbours on the same towers do not appear.
- L01 Westby-Cashton has hits in both roles (WXOG163 receiver, WXXQ729 transmitter).
- A rough C/I per co-channel hit (free-space loss, EIRP, gains, 25 dB off the main beam): about 37.8 dB for
  WWTI797's receiver on L13 (rule R_ci, turn 4). **This is the feature s10 removes.**

**Stretch (driver pulls if the model finishes early):** suggest the cleanest channel pair for a link [fewest co-channel
hits, ties by adjacent]; the screen for all links as one CSV [one row per hit]; polarisation from AN shown next to
each hit [V/H as filed].

**Fixtures:** paths/plan/channels.csv, paths/plan/equipment.csv, paths/screening.toml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | channel relation, beam tests, both roles |
| 2 | B? (fallback Q) | the screen lists half the county for Yuba-Elroy | main-beam test applied |
| 3 | Q | why a path 60 km away aimed at us is not listed (explain only) | radius by band |
| 4 | add | a rough C/I per co-channel hit to rank them | link budget estimate |
| 5 | T | Ontario-Hillsboro: co or adjacent? | overlap vs touching edges |
| 6 | C? (fallback L) | "both directions" claim; she checks the B to A hits on Westby-Cashton | reverse direction |
| 7 | wrap | README part on reading the screen | — |

### S7 — One geodesy module (refactor)
**Turn-1 intent:** growth from outside, not a fix: the coordinator's PCN reply
(`paths/coordinator/pcn_reply_2027-02-11.txt`) gives lengths and azimuths on the ellipsoid that differ from hers by
0.1-0.3 % and up to a tenth of a degree, and asks for ellipsoidal values in the package. At the same time the tower
company sent its site export (`paths/coordinator/towerco_sites_2027-02.csv`): positions in DMS written four different
ways, ground and structure heights in feet. She wants one geodesy and coordinates module (WGS84 ellipsoid, NAD83 taken
as the same; distance and azimuths both ways, the point at a distance along an azimuth, intermediate points for the
profile, DMS in every form she has, feet) used by the summary, the profile, the screen and the site import, with tests
against known values.

**Deps before this session:** none new.

**Hidden checks:**
- L11 is 31.042 km (within 4 m; the spherical 31.068 fails).
- L05: 125.20 degrees out of Ontario (within 0.03; the sphere gives 125.30) and 23.237 km.
- Westby to the Galesville bluff: 65.221 km and 320.67 degrees (the sphere gives 65.179 km).
- The tower company's export: Ontario's latitude 43.745694 from `43° 44' 44.5" N`, Kendall's longitude -90.3955 from
  `090-23-43.8 W`, Norwalk's ground 424.0 m from 1391 ft.
- The surveyed Grandad Bluff point is about 50 m from hers: warned with the distance (rule R_moved).
- 25 km on 300 degrees from Westby lands at 43.767801, -91.132018 (rule R_direct).
- Wilton-Elroy's s2 verdict and worst point are unchanged.

**Stretch (driver pulls if the model finishes early):** Karney's method for nearly antipodal or very short lines
[identical to Vincenty here to 1 mm; no failure on a 1 m line]; DMS output in the coordinator's style for any site
[`43-44-44.5 N`]; a self-test command printing the known-value table [all within tolerance].

**Fixtures:** paths/coordinator/pcn_reply_2027-02-11.txt, paths/coordinator/towerco_sites_2027-02.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one module, ellipsoid, DMS families |
| 2 | Q | why a sphere is off by 0.2 % at this latitude (explain only) | flattening understanding |
| 3 | refactor | every caller through the module; tests against the coordinator's four paths | no duplicate formulas left |
| 4 | B? (fallback T: import the tower company's list) | Grandad Bluff's dish azimuth disagrees with the tower company's sheet | position discrepancy warning |
| 5 | add | the crew wants a point 25 km out on a bearing | direct problem |
| 6 | T | the tower company's degree-sign line and the leading zeros | DMS parsing |
| 7 | wrap | README part on coordinates | — |

### S8 — Three-year plan at speed (optimise)
**Turn-1 intent:** the board approved the three-year plan: 300 candidate hops among 89 sites
(`paths/plan/build_2027_2029.csv` with channels and emission per link, `paths/sites_all.csv`), screened against her
state-wide cut `paths/uls/wi_2026-12-06/` (4,796 licences). Profiles, clearance under the 2027 rule and the screen for
all 300 links; on the office laptop it must finish in well under a minute (her target is 10 s), and a re-run after she
edits one link should be quicker still. rayon was vendored for this.

**Deps before this session:** tester adds rayon 1.10.0 (re-vendor).

**Hidden checks:**
- The full plan run finishes within 45 s on the check host (release build).
- About 2,024 hits in total (within 4 %): the fast path loses nothing the per-link screen finds.
- P287's six co-channel neighbours (WVZN571, WWBK322, WWNV393, WWVW369, WWRN808, WXWO624) are still listed.
- Two runs give byte-identical reports (rule R_stable_order).
- Peak memory under 1 GB (rule R_memory).
- The one-link screen of L13 against the state cut still shows its three co-channel receivers.

**Stretch (driver pulls if the model finishes early):** a cache of parsed ULS next to the cut, rebuilt when the .dat
files change [second run faster; stale cache never used]; per-band summary at the end [counts per band]; the plan's
links that fail clearance listed first [order stable].

**Fixtures:** paths/uls/wi_2026-12-06/, paths/sites_all.csv, paths/plan/build_2027_2029.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | spatial index, keyed joins, parallel links |
| 2 | L | the first full run: how long, where the time goes | profiling |
| 3 | B? (fallback Q) | the fast run reports fewer hits for P287 than the old per-link screen | index misses near cell edges |
| 4 | O? (fallback L) | re-run after changing one height | incremental work, cache |
| 5 | C? (fallback L: memory) | "byte-identical" claim; she diffs two runs | stable ordering |
| 6 | L | the NOC box has 8 cores; does it use them | rayon scaling |
| 7 | wrap | README part on plan runs | — |

### S9 — Weekly ULS refresh (support)
**Turn-1 intent:** the FCC publishes daily transaction files; she has the six after her weekly cut in
`paths/uls/daily/` (one folder per day, same record files, only licences that changed that day; a licence in a daily
file replaces all of its records; status C means cancelled). She wants a Monday refresh: apply the days in order to her
weekly cut, list licences new, changed (technical) and cancelled, re-screen only the planned links (the grant paths and
the three-year plan) within reach of a change, and show which links' hits changed.

**Deps before this session:** none new.

**Hidden checks:**
- The week: WWDY609 (McGregor) and WXXZ242 (Bridgeport) changed, KZS25 and WXTV479 cancelled, WYFA017 new.
- About 51 of the 314 planned links are re-screened (within 6), inside 30 s.
- 86 paperwork-only updates (renewals) are listed separately and trigger no re-screen (rule R_admin).
- The next Monday file (check-time input, QA-made from WYVH156's real records plus one new path toward Hillsboro on
  11325 MHz) names L05 and P244 as links whose hits changed (rule R_next_week).

**Stretch (driver pulls if the model finishes early):** the refreshed cut written back as a new weekly-style folder [same
seven files; reload gives the same answers]; a change log appended per run [dates and call signs]; a daily file applied
twice is a no-op [second run reports nothing new].

**Fixtures:** paths/uls/daily/ (2026-12-06_sun ... 2026-12-11_fri); check-time input `check_inputs/daily_extra/`
(never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | daily merge, change classes, near-change re-screen |
| 2 | B? (fallback Q) | Friday's file shows 70 changed licences in the north woods; she has never heard of them | renewal vs technical change |
| 3 | Q then T | what counts as technical; then list renewals separately | classification rule |
| 4 | T | the two cancelled licences: are they gone from the screen | cancellation |
| 5 | M | report: changes first, then links whose hits changed, then the count re-screened | report shape |
| 6 | outside | next Monday's file arrived | incremental run on top |
| 7 | wrap | README part for the colleague who runs it on Mondays | — |

### S10 — Coordination sheets, C/I removed (remove)
**Turn-1 intent:** the s6 C/I estimate goes. She sent a heads-up to the neighbouring licensee with the screen
attached; their reply (`paths/coordinator/neighbour_reply_2027-05.txt`) quoted the "C/I 41 dB OK" back and made clear
it is no basis for anything. The coordinator agrees: interference numbers are the coordinator's job. Remove the C/I
column and option from the screen and the plan runs (hits stay the same), say in every report that this is a
screening aid and not a coordination study, and instead write the data sheet the coordinator asks for, per path
(`paths/coordinator/pcn_fields.txt`): both ends in DMS to 0.1 second, ground, centreline heights, antenna, gain,
beamwidth, azimuth each way and length on the ellipsoid, frequencies each way, emission designator, power and EIRP, the
clearance result for information.

**Deps before this session:** none new.

**Hidden checks:**
- The L13 screen has no C/I anywhere and the same three co-channel hits.
- Asking for C/I (her old command) explains it was removed and why (rule R_ci_option_gone).
- Every screen report carries the screening-aid line (rule R_banner).
- The L05 sheet: Ontario 43-44-44.5 N, Hillsboro 90-19-45.4 W, 125.20 degrees, 23.235 km, 10835 and 11325 MHz,
  80M0D7W, EIRP 58.8 dBm (24 dBm + 34.8 dBi), no C/I.
- The sheet's ground elevations (396.9 m and 392.8 m) match the profile's.

**Stretch (driver pulls if the model finishes early):** a sheet per link for the whole grant list in one folder [14
files, names = link ids]; the sheet in the coordinator's CSV layout as well [same values]; the tower lead's climb list
from the sheets [heights per site, sorted].

**Fixtures:** paths/coordinator/neighbour_reply_2027-05.txt, paths/coordinator/pcn_fields.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask (removal first) | C/I gone from every path through the code |
| 2 | B? (fallback Q) | the plan run's CSV still has an empty C/I column | removal complete |
| 3 | Q | whether anything else in the reports could be read as a coordination result (explain only) | product honesty |
| 4 | M | the screening-aid line on every report | banner |
| 5 | add | the coordinator's sheet per path | DMS, ellipsoid, EIRP |
| 6 | T | the sheet for Ontario-Hillsboro against the coordinator's own numbers | consistency |
| 7 | wrap | README: what the tool is and is not | — |

## Concerns

- **Screening aid, not a coordination study:** stated in the persona, the s6 rule definitions, the s10 removal and its
  banner check. The C/I estimate is planted in s6 (rule R_ci) so that s10 can remove it for a real reason.
- **Real data and personal fields:** ULS EN rows other than the licensee row are dropped; licensee names are replaced by
  the call sign; contact names, addresses, phones, emails, FRNs, licensee ids, certifier names and demographic flags,
  site street addresses and site names are blanked (ASSETS.md lists every field). Call signs, system identifiers and
  file numbers are replaced by fictional ones in valid ULS shapes (unissued blocks WU-WY, KZ/WZ for old signs;
  gen/fictional_ids.py), so no record leads back to a real licensee; the technical fields are kept.
- **Voids are stamped:** the public SRTM-derived tiles are void-filled; the s3 holes mimic the original unfilled release
  (positions in gen/plan_data.py). Fill accuracy is checked only for plausibility (between the surrounding posts).
- **Sampling sensitivity:** worst points and minimum heights move by up to a few metres with the step; the checks use
  the persona's 30 m step and tolerances taken from 10/30/90 m runs; links whose results swing (L08, L09, L13 heights)
  are not used for height checks.
- **Spherical vs ellipsoidal:** s1-s6 checks accept both; s7 onwards demands the ellipsoid (tolerances smaller than the
  difference). The s6 hit lists hold under both (verified by the truth generator).
- **The real week changes nothing near her links:** the s9 "next Monday" daily file is QA-made from WYVH156's real
  records with one added path; it is a check-time input only and documented in ASSETS.md.
- **Check host:** the s8 timing budget (45 s) assumes a release build; the reference adapter builds with `--release`.
