# stackr assets (local only)

Jonas's `sky/` folder: one dated folder per night, named the way capture software (N.I.N.A./ASIAIR style) names
files: `2026-10-03_21-03-10_LIGHT_-10.00_180.00s_0002.fits`. All frames are **synthetic** FITS written by a
hand-written FITS writer, so every shift, rotation, defect and star position is known exactly. No real sky data is
used: real amateur subs are not public domain, and NASA PD imagery is processed JPEG/PNG, not calibration-grade FITS.

Total stored ≈ 191 MB, 134 files (three nights; +9.1 MB, 9 files in samples/truth from the 2026-12-07 enrichment). Python: assetvenv (numpy) — `python -I gen/gen_sky.py --night sN --out samples/sky --truth truth`, seed 11 (+ night number).

| Folder / files | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| samples/sky/2026-10-03_M31/ (30 lights, 1024×768) | s1: BITPIX 16 + BZERO 32768, frame 8 re-saved as BITPIX −32 with a CONTINUE long-string card, drift to 38.6 px, close double star 4 px apart, saturated flat tops, galaxy core | generated (gen_sky.py night s1) | own work | 47 MB | seed 12 |
| samples/sky/2026-10-11_M31_calibrated/{Bias,Darks_300s,Flats,DarkFlats,Lights} (10 each + 15 lights at 180 s, −5 °C) | s2: master bias/dark/flat maths, dark scaling 0.6, vignetting + two dust donuts, 250 hot pixels, cosmic ray in dark 4, temperature mismatch (darks −10 °C), a 2×-binned flat left in Flats/ | generated (night s2) | own work | 84 MB | seed 13 |
| samples/sky/2026-12-01_Petra_OSC/ (20 OSC lights RGGB stored ROWORDER=BOTTOM-UP, 6 OSC flats with red cast, 8-frame BGGR set without ROWORDER) | s7 (X3): effective pattern GBRG when read top-down, per-channel flats, star colour ratios | generated (night s7) | own work | 52 MB | seed 18 |
| samples/sky/2026-12-01_Petra_OSC/Petra_OSC_M33_nobayer/ (6 OSC lights, true pattern GRBG top-down, no BAYERPAT/ROWORDER) | s7 stretch: `--bayer GRBG` override, star colour ratios within 3 % | generated (night s7, enrichment) | own work | 9.1 MB | own stream seed 7107 |
| truth/s1_enrich.json | s1 (new): `stackr info` frame 8 values (NAXIS 1024×768, BITPIX −32, EXPTIME 180, DATE-OBS, joined HISTORY2 long string), NCOMBINE 30 / EXPTIME sum 5400 s; preview core pixel + noise-free values; stretch: `--exclude 8,12` (28 / 5040 s), crop size, DS9 convention, median/mean noise ratio | generator, by construction | own work | 3 KB | |
| truth/s2_enrich.json | s2 (new): bias level 500, dark current 0.02 ADU/s (6.0 ADU at 300 s), expected master headers, 4-row masters library, dark factor 0.6 (fit accept 0.57–0.63) | generator constants | own work | 2 KB | |
| truth/s7_enrich.json | s7 (new): **corrected** per-star colours, 7 colour-reference stars, white star(s), nobayer set transforms | generator (Field replay) | own work | 20 KB | |
| truth/s1.json, s2.json, s7.json | per-frame dx/dy, reference star list (sub-pixel), double-star positions, planted defects, star R/G and B/G ratios | written by the generator | own work | ≈ 1 MB | |

**Generated at session time (not stored, same generator):**
- s3 `--night s3`: 40 frames, 3 plane trails + 1 satellite, sky +30 % towards morning (≈ 61 MB, 5 s).
- s4 `--night s4`: 60 frames with 4 cloud, 3 wind (FWHM 5.5), 1 trailed, 1 half-clouded (≈ 91 MB, 8 s).
- s5 `--night s5`: 50 frames with meridian flip (180°) + Petra's 30 alt-az frames rotating 0–3.1°, the last mirrored (≈ 121 MB, 9 s).
- s6 `--night s6 --out <project>/sky/s6`: **120 frames × 3096×2080 16-bit ≈ 1.55 GB** (scaled down from the old 200 × 24 MP ≈ 9.6 GB plan), ≈ 6 min on one core. Truth: per-frame shifts.
- s8 `--night s8`: 24 dithered undersampled frames (FWHM 1.6 px) with 400 hot and 60 cold pixels, no darks (≈ 37 MB).

- s10 `--night s10 --out <project>/sky [--s1-dir <project>/sky/2026-10-03_M31]` (new, enrichment): `2027-03-06_club_night/` with
  the club members' folders: `Sternhaufen M13 – Mai/` (NFD file names `M13_Hütte_NNN.fits`, 8 frames), `Sabine_int32/`
  (6 × BITPIX 32, BZERO 2147483648), `Sabine_8bit/` (1 × BITPIX 8, to be refused), `Uwe_one_frame/`, `Petra_gain/`
  (lights GAIN 120/OFFSET 30, darks GAIN 200/OFFSET 50), `Mixed_sizes/` (frame 004 is 512×384, XBINNING 2),
  `Klaus_float64/` + `Klaus_float32_copies/` (s1 frames 1–5 as BITPIX −64 and −32; values identical), `Cube_M31/`
  (s1 frames 1–5 as one NAXIS3=5 cube) + truth/s10.json (issues per folder, file names). ≈ 110 MB, 45 files, ~5 s.
  Needs the s1 folder (reads its first five frames). Stream default_rng(seed + 10).

## Enrichment 2026-12-07

Generator change is additive: each night's original files are written first and unchanged; enrichment runs afterwards,
never draws from a night's original RNG stream, and writes new files only. `--no-enrich` reproduces the
pre-enrichment output byte for byte (verified for s1/s2/s7 stored and s3/s4/s5/s8 session-time against the old
generator). New per night (truth file `truth/sN_enrich.json`, written by the same `--night sN` command):

- s1, s2, s7: see the rows above (stored). s7 adds the `Petra_OSC_M33_nobayer/` stretch set.
- s3: per trail frame the line (frame and frame-1 coordinates), 3σ trail pixel counts (planes 6092 px each in frame
  coordinates, satellite 5783), star-free 64×64 patches for the NOISE-keyword stretch.
- s4: kept/rejected counts (60/52/8, or 60/51/9 with the half-cloud frame), bad frames by kind, frame 41 status,
  integration time (9360 s / 9180 s), max-reject numbers, light counts per night for range exports.
- s5: PIERSIDE counts (25/25, already in the headers), union canvas sizes (Jonas 1037×781, Petra non-mirrored
  1065×825, sky coordinates), 20 isolated flux stars inside all 80 frames for the bicubic-vs-Lanczos stretch.
- s8: **changed night output** (session-time only, s8 never ran): one hot column at x = 611 (+300 ADU, all rows, all
  24 frames; no RNG used) and `bad_columns` in s8.json; s8_enrich.json has unique hot (400) / cold (60) pixel lists,
  star cores for the false-positive test, drizzle weight sum 24 × 1024 × 768 = 18 874 368. `--no-enrich` gives the
  old s8.
- s6: no new fixture (progress bar / dry-run / resume checks need none). Input size for the dry-run check:
  120 × (2880·⌈header⌉ + ⌈3096·2080·2 / 2880⌉·2880) ≈ 1.55 GB.
- s9: no fixture; integration time and used-frame counts are in s4_enrich.json. A 6-frame set for "auto picks
  median" = any 6 frames of s1 (not generated).

Hand-checked values (measured on the generated files, not from the generator's own numbers):
- s1 frame 8 header read back: BITPIX −32, 1024×768, EXPTIME 180.0, DATE-OBS 2026-10-03T21:22:10.000; the two
  HISTORY2/CONTINUE cards join to the 105-character sentence in s1_enrich.json.
- s2 from the stored frames: median of master bias = 500.0; median of (master dark − master bias) = 6.0 ADU
  = 0.02 × 300. The *mean* is 9.43 because of the 250 hot pixels, so the stats CSV check must use a median/clipped
  level (trimmed mean 5.98).
- s7: aperture photometry on the 20 stored lights reproduces the corrected colours (star at 221.9,709.6: R/G 1.278
  measured vs 1.282 corrected vs 0.620 in s7.json; 108 of 109 stars in s7.json carry another star's colour).
- s8: column 611 median 1200 vs neighbours 900/901 in frame 1. s10: −64 vs −32 copies max relative difference 0;
  cube planes equal s1 frames 1–5 exactly; NFD name bytes `Hu\xcc\x88tte`.

Idea-file discrepancies (truth made correct; idea files untouched):
- s7 "white reference stars ... 1.00 ± 0.03": the field has only one bright near-white star, and truth/s7.json star
  colours are misaligned (zip bug). Use s7_enrich.json; the check becomes median(measured/true ratio) over the 7
  colour-reference stars = 1.00 ± 0.03.
- s4 "manual keep on frame 41": frame 41 is a good frame, so a keep there is a no-op; s4_enrich.json also suggests a
  keep on the first bad frame after it (frame 51, wind) and a drop on frame 42.
- s1 crop "1024×768 minus the max drift": the s1 drift span is 39.92 px in x and 31.55 px in y (not 38.6, which is
  the largest |shift| of the smooth drift before the ±0.5 px x jitter, and not a per-axis span); crop size ≈ 984×736 ±1.
- s4 `--max-reject 20%` never warns on this night (8–9 of 60 < 12); use 10 % to trigger.

**Gaps:** star profiles are Gaussian (no Moffat wings, no optical aberrations); noise is Poisson + Gaussian read noise
only. Good enough for the measured checks (centroids, transforms, calibration residuals, rejection counts).

## Port to the green-field pipeline (2026-12-11)

Ported unchanged (generator, stored nights and truth byte-identical). Every night — the three stored ones and the six
that used to be "generated at session time" — is now generated into `samples/sky/<night>/` and listed in
`MANIFEST.json` (sha256 + make command, `committed: false`, `.gitignore` in this folder), so every session's checks
have real inputs. Nothing under `samples/` is committed: single frames are 1.5–3 MB but a night is 37 MB–1.55 GB and
half a night in git would only confuse. Committed: `gen/`, `truth/` (≈ 0.2 MB), this file.

| Night folder (samples/sky/) | Session | Files | Size | make |
|---|---|---|---|---|
| 2026-10-03_M31 | s1, s5, s9 | 30 | 47 MB | `--night s1 --out samples/sky` |
| 2026-10-11_M31_calibrated | s2 | 56 | 84 MB | `--night s2 --out samples/sky` |
| 2026-10-17_M31_planes | s3 | 40 | 61 MB | `--night s3 --out samples/sky` |
| 2026-10-24_M31_windy | s4, s9, s10 | 60 | 91 MB | `--night s4 --out samples/sky` |
| 2026-11-02_NGC7000_flip | s5 | 80 | 121 MB | `--night s5 --out samples/sky` |
| 2026-11-20_IC1805_newcam | s6 | 120 | 1.55 GB | `--night s6 --out samples/sky/2026-11-20_IC1805_newcam` (≈ 2–6 min) |
| 2026-12-01_Petra_OSC | s7 | 40 | 61 MB | `--night s7 --out samples/sky` |
| 2027-01-09_M13_no_darks | s8 | 24 | 37 MB | `--night s8 --out samples/sky` |
| 2027-03-06_club_night | s10 | 44 | 110 MB | `--night s10 --out samples/sky` (reads the s1 folder) |

All commands are `python3 -I gen/gen_sky.py ... --truth truth` (numpy only). New: `gen/check_truth.py` writes
`truth/checks.json`, the flat per-spec truth (frame shifts with both sign conventions, rotation angles, bad-frame lists,
file names), after all nights are generated.

**Regeneration check (2026-12-11, numpy 2.3.5):** s1, s2 and s7 regenerated in a scratch folder match the stored
files and truth byte for byte; s3, s4, s5, s6, s8 and s10 were generated here for the first time and their sha256 are
in the manifest (a numpy major-version change may alter the random streams: regenerate truth with the frames).

**Web replacement:** the s9 beginners' report is now `report.md` + a PNG contact sheet (no HTML page, minijinja
dropped); the escaping trap moved from `M42 & Running Man <test>` (HTML) to `M42 | Running Man *test*` (Markdown
table), a folder the check adapter makes from the first 6 s1 frames — no new asset.
