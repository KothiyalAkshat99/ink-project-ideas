# traverse assets (internal, local only)

Declan's job folders: instrument downloads from the Leica (GSI-16 and an old GSI-8 file), his partner's Topcon raw
files, level books, control lists, a farm parcel, a dispute network, a building site and a setting-out job. All
generated from fictional true coordinates around Ennis (no real survey, client or OSi data) with seeded instrument
noise (1″ angles with collimation, 1 mm + 1.5 ppm distances). Licence: own work (CC0-able).
Total `samples/` 2.8 MB, 214 files; `truth/` 42 files (0.16 MB). All committed (see `MANIFEST.json`).

Green-field fork, 2026-12-11: ported from Omni/runs/assets/traverse (every earlier file byte-identical) and the
session-time sets are now committed fixtures, built by one wrapper, `gen/build_all.py` (regenerate everything:
`python3 -I gen/build_all.py` from this folder, needs numpy):
- `samples/jobs/archive2025/` (140 jobs, `gen_gsi_bulk.py`; its `_counts.csv`/`_summary.csv` moved to
  `truth/s1_archive2025_counts.csv`/`_summary.csv`, they are answers);
- `samples/jobs/s2/estate/` (20 traverses + control; per-traverse truth `truth/s2_estate.csv`);
- `samples/jobs/s6/practice60/` and `samples/jobs/s10/county200/` (`gen_network200.py --n 60/200`; true coordinates
  and the reference adjustments in `truth/s6_practice60_*` and `truth/s10_county200_*`);
- `samples/jobs/s8/quarry_face.csv` (`gen_quarry.py`);
- the three QA copies from `truth/qa_inputs/` also placed under neutral names: `samples/jobs/s1/farm-gsi16-tuesday.gsi`,
  `samples/jobs/s2/loop9-reobs.gsi`, `samples/jobs/s2/loop9-exterior.gsi` (the old names said what was wrong).
Placement: `samples/jobs/sN/` → `jobs/sN/` before session N, `samples/jobs/archive2025/` before s1.

| Files | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/jobs/s1/` farm-gsi16.gsi (gon/mm, 3 two-face targets, a WI 32 line, ids like `0A05`), house-gsi16.gsi (1/10 mm), quarry-dms.gsi (360° DMS), old-gsi8.gsi, gsi-notes.txt, setup.txt | s1 parsing, unit digits, face reduction, HD rule, coordinates | `gen/make_traverse.py` (seed 1903) | own work | 9 KB | GSI word writer following the public GSI word layout; CRLF |
| `samples/jobs/s2/` loop9.gsi, bad-loop.gsi (+36″ on one angle), link6.gsi, control.csv | s2 misclosures (−2.5″, 6.1 mm, 1:176 077; bad 32.1″ > 30″), Bowditch/Transit, link traverse, quadrant legs (ΔN = 0, ΔE = 0) | make_traverse.py | own work | 13 KB | two faces per pointing, DMS |
| `samples/jobs/s3/` house-book.csv (digital level export, soffit IS negative, +7 mm), road-book.txt (hand-typed, decimal commas, +18 mm), bench marks.csv | s3 rise-and-fall = HPC, arithmetic check, tolerance | make_traverse.py | own work | 1 KB | integer-mm closure spread over setups |
| `samples/jobs/s4/` considine.csv (25 points, arc frontage R 140 m), gate.csv (P9) | s4 area 50 567.951 m², splits (parallel to chord / through gate) | make_traverse.py | own work | 1 KB | bisection on half-plane clip |
| `samples/jobs/s5/` control_itm.csv, geographic_test.csv, itm-test.csv | s5 ITM forward/inverse, point scale factor, combined factor | make_traverse.py (own TM series, Krüger n-series to n³) | own work | 1 KB | cross-checked with an independent projection library: all points < 0.1 mm |
| `samples/jobs/s6/` dispute_network.csv (52 directions ddd.mmsss, 13 distances, one +25 mm blunder), fixed.csv, fixed_only_one.csv | s6 LSA, χ², data snooping, ellipses, datum defect | make_traverse.py (numpy LSA reference) | own work | 3 KB | |
| `samples/jobs/s7/` crusoe1–4.raw (GTS-7-style: feet file, UNITS twice, duplicate shot, re-setup, month-day-year DATE), topcon-notes.txt, farm-card-damaged.gsi, farm-card-short.gsi, house-card-nul.gsi | s7 second parser, damaged cards | make_traverse.py | own work | 11 KB | Topcon layout synthesised from its described record types |
| `samples/jobs/s8/` site_points.csv (412 + 9 corner points), breaklines.txt, slab.txt (design 13.000), trig-shots.gsi (BM 4 at 412 m) | s8 TIN with breaklines, cut 131.51 / fill 95.67 m³, trig heights + level precedence | make_traverse.py | own work | 14 KB | piecewise-planar ground split by kerb/ditch |
| `samples/jobs/s9/` design_points.csv, station.txt, check_shots.csv (HC3 24 mm out) | s9 stakeout figures, check residuals | make_traverse.py | own work | 0.5 KB | |
| `truth/` s1_reduced_and_coords.csv, s1_setup.json, s2_traverses.json, s3_levels.json, s4_areas.json, s5_itm_points.csv, s5_rules.json, s6_lsa.json, s7_expect.json, s7_topcon_true_points.csv, s8_volumes.json, s8_trig_heights.csv, s9_stakeout.csv, s9_check_residuals.csv | hidden-check answers, computed from the written (rounded) observations | make_traverse.py | — | 64 KB | never copied into a project |
| `samples/jobs/s3/` two-peg.txt (new), sight-lengths.csv (new: per-reading lengths for both books; house run 420.0 m, road 900.0 m, R4 river IS 120.0 m) | s3 two-peg pass/fail, c&r option, spread by distance, sight-balance stretch | make_traverse.py enrichment (seed 20261207) | own work | 1.6 KB | sidecar file, the books themselves are unchanged |
| `samples/jobs/s5/loop9_itm_control.csv` (new: T1, T9 on ITM) | s5 T4 line scale factors on the s2 loop, T7 adjust onto ITM control | make_traverse.py | own work | 0.2 KB | local loop placed on ITM at T1 538400/680600 with the combined factor |
| `samples/jobs/s8/outlines.txt` (new: slab E 2010–2028, driveway E 2028–2050; option B driveway 1:40) | s8 T4 split volumes, 1:40 stretch | make_traverse.py | own work | 0.4 KB | partitions the slab.txt rectangle |
| `samples/jobs/s9/` free_station.csv (new: Hz gon + HD to ST1, BS1, PG3), ffl.txt (new: FFL 13.150) | s9 T4 free station; FFL-peg stretch | make_traverse.py | own work | 0.3 KB | 1″ / 1 mm + 1.5 ppm noise |
| `samples/jobs/s10/osi_revised_control.csv` (new: full re-issued list, 3 of 7 values changed, dated 2026-11-02) | s10 history, re-run as a revision | make_traverse.py | own work | 0.6 KB | |
| `truth/` s1_enrich.json, s1_lines.csv, s2_enrich.json, s3_enrich.json, s4_enrich.json, s5_enrich.json, s6_enrich.json, s6_redundancy.csv, s7_enrich.json, s7_topcon_reduced.csv, s8_enrich.json, s9_enrich.json, s10_enrich.json (all new) | the `(new)` and stretch checks of s1–s10 | make_traverse.py enrichment | — | 85 KB | re-parsed from the WRITTEN files; never copied into a project |
| `truth/qa_inputs/` s1_farm_facecheck_bad.gsi, s2_loop9_leg_0p5m_long.gsi, s2_loop9_exterior.gsi (new) | QA copies for the face-check flag, min-ratio and exterior-angle stretch checks | make_traverse.py | own work | 12 KB | QA side only |

**Python:** the shared asset venv (3.12 + numpy) for `make_traverse.py`; the session-time generators are stdlib only.
The projection cross-check used a separate venv with an independent projection library (validation only).
**Regenerate:** `<python> -I gen/make_traverse.py --out samples --truth truth` (seed 1903, new outputs seed 20261207; deterministic; ~20 s).
**Formerly generated at session time, now committed (2026-12-11, see above):** the s1 archive (140 jobs), the s6/s10
networks, the s8 quarry face and the s2 estate batch. The generators' options are unchanged (`--qa-reference`,
`--estate-out/--estate-truth`); `gen/build_all.py` calls them with fixed seeds.

**Enrichment 2026-12-07.** Added (additively, after every earlier output; earlier files byte-identical, checked by
sha256; two runs identical): s1 file:line table, inverse A→B, face check (+ flagged QA copy), per-job counts, gon↔DMS
round trip; s2 per-leg corrections tables (Bowditch/Transit/link), adjusted angles, estate batch (session time),
min-ratio and exterior-angle QA copies; s3 two-peg, field-book rise/fall tables (Decimal), c&r, distribution by setups
and by distance, sight balance; s4 ha/acres, boundary schedule, thirds, perpendicular split, ties; s5 loop9 on ITM,
Simpson line factors, near queries, DMS output; s6 redundancy numbers, relative ellipse N05–N06, a-posteriori scaling,
MDB; s7 check-command rows, Topcon reduce table, setups; s8 outlines, constrained-TIN reference, spot heights; s9 offset
pegs, free station, FFL; s10 OSi revision, history, loop re-run. Hand-checked: inverse (1000,5000)→(1100,4900) =
135°00′00″ / 141.42136 m; two-peg e = 0.004/50 = 0.08 mm/m, corrected far reading 1.301 − 53·0.00008 = 1.29676;
c&r 0.0675·0.12² = 0.000972 m; 50 568.030 m² / 4046.8564224 = 12.4956 ac, 20 000 m² = 4.9421 ac; offset peg HC1-W
(2013, 3010) from ST1: bearing 45°, turn from BS1 (90°) 315°, HD 11.3137.
**Existing truth found inconsistent with the written files (left untouched, corrected values in the *_enrich files):**
s4 whole area from considine.csv is 50 568.03 m² (stored 50 567.951 from unrounded points; remainder thirds 10 189.34
not 10 189.32); s2 loop9 truth starts at unrounded T1 (≤ 0.4 mm off from control.csv); s6 σ0² from the written
observations is 7.311 / 1.094 (stored 7.263 / 1.079); s8 kerb is a 0.43–0.59 m step but its points carry only the low
side, so a TIN gives ≈ 120.9 / 98.6 m³, not 131.51 / 95.67 (the fine integration itself is 131.82 / 95.55 at 0.01 m).
s10 county network on fixed_revised.csv gives σ0² 1.22 (the revision strains the network), not "near 1".
**Gaps / stand-ins:** no real instrument downloads (formats written from public word/record descriptions); the
Topcon format is a GTS-7-style synthesis; OSi control names/coordinates are fictional and the ITM test table is our own
computation (verified independently); the old Transit job file and shuffled/one-fix variants are written by QA in
the project's own format.

**Realism pass 2026-12-11:** the control-list note columns no longer say "(fictional)" (now "county control list (2019 issue)", "loop9 control tied to ITM (GNSS, Oct 2026)", "re-issued after Ennis resurvey 2026"), and the `considine.csv` header comment now names the arc end point (`P25`) instead of an unexpanded `P{len(pts4)}`. Coordinates, observations and truth are unchanged.
