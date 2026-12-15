# occtime — clock reconciliation and D/R timing for multi-station asteroid occultations (Python 3.12, numpy, scipy s3, astropy s5, matplotlib s8, offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of
`ranked-occultation-clock-reconciliation`; the file id is kept, the product is `occtime`) · **Domain:** amateur
astronomy / time metrology · **Depth:** 4/5 · **Platform:** CLI (CSV/JSON outputs, PNG plot)

**Persona:** Kenji Mori, 47, data technician at a university observatory in Hokkaido (invented), who also coordinates
a group of amateur occultation observers around the Okhotsk coast. He used to time events one station at a time with
Tangra and PyOTE; with eight stations on one event, inconsistent clocks make the chords disagree and he cannot tell a
bad clock from a real shift. Writes Python and some C. Tools: PyMovie CSV exports of IOTA-VTI-timestamped video,
QHY174M-GPS FITS frames, capture PCs synced with Windows `w32tm`, Occult Watcher predictions, a spreadsheet of stations.

**Why not an existing tool:** PyOTE fits D and R on one light curve whose timestamps it trusts; Tangra reads VTI
stamps. Neither reconciles a PC clock against 1PPS LED flashes, handles FITS in the GPS time scale, notices a
dropped frame from marker residuals, or cross-checks eight stations to find the one whose GPS had no fix.

## Stack

**Language / toolchain:** Python 3.12, `.venv` from vendored wheels (`pip install --no-index --find-links
vendor/wheels`), pytest. CSV via stdlib; FITS via astropy from s5 (s1–s4 never see FITS).

| Library (pinned) | Why (one line) | Vendored as | From |
|---|---|---|---|
| numpy 2.1.3, pytest 8.3.3 (+ iniconfig 2.0.0, pluggy 1.5.0, packaging 24.1) | light curves as arrays; tests | wheels in `vendor/wheels` | s1 |
| scipy 1.14.1 | least squares for clock models and the square-well fit | wheel | s3 |
| astropy 6.1.4 (+ pyerfa 2.0.1.4, astropy-iers-data 0.2024.10.28.0.34.7, PyYAML 6.0.2) | FITS headers and data, `Time` scales (GPS → UTC) | wheels | s5 |
| matplotlib 3.9.2 (+ contourpy 1.3.0, cycler 0.12.1, fonttools 4.54.1, kiwisolver 1.4.7, pillow 11.0.0, pyparsing 3.2.0, python-dateutil 2.9.0.post0, six 1.16.0) | the chord/time plot for the group (Agg) | wheels | s8 |

**Kept hand-written (the measurable core):** LED onset detection and the sub-frame fraction, marker-to-second pairing,
clock models (offset, offset+drift, piecewise, framecount) with residual flagging, square-well fit with exposure
integration and the uncertainty method, station combination with weights and outlier flagging, report writer.

**System libraries:** none (manylinux wheels; Agg backend).

**Vendoring:** cp312 manylinux wheels in `vendor/wheels/`; s3, s5 and s8 wheels are added by the tester before those
sessions (messages say so). astropy runs with `iers.conf.auto_download = False` (offline; the leap-second table in
astropy-iers-data covers 2026 as no leap second has been announced since 2017).

**Growth set:** s1 numpy + pytest; s3 scipy; s5 astropy; s8 matplotlib.

**Size:** wheels ≈ 25 MB (s1–s2), ≈ 65 MB from s3, ≈ 80 MB from s5, ≈ 100 MB from s8. Kenji's `occ/` folder: 10 MB
committed (two FITS folders of 400 frames each, a 40-minute CSV).

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | all pins have cp312 manylinux wheels |
| Run offline | PASS | local files; astropy auto-download off |
| Assets obtainable | PASS | `gen/occgen.py` (stdlib, seed 1114) simulates every exposure from true UTC; FITS written by hand |
| Testable objectively | PASS | true clocks (offsets, drifts, steps, drop, GPS scale, bad 1PPS) and true D/R are known; LED fractions recover offsets to ~1 ms (checked) |
| Size | PASS | 10 MB committed, largest file 2.8 MB |
| Growth | PASS | X1 (file timestamps are UTC), X2 (one recording = one clock fit), X3 (a marker is trustworthy) land on real asks |

## Assets

**Where the persona keeps it:** `occ/` next to the project (gitignored): `stations.csv` (8 stations with Occult's
predicted mid-times), `recordings/` (one file or FITS folder per station, the w32tm log for B, H's log, J and K for
s9), `README_kenji.txt` (conventions), `report_format.txt` (what the reduction team wants).
**Local set:** `assets/ranked-occultation-clock-reconciliation/` (this repo): 813 committed sample files (800 of them
FITS frames), 2 check-time files, truth, generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| recordings/A_kitami_vti.csv (PyMovie export, VTI times, 29.97 fps, 22 flashes, event) | generated, own (CC0) | 0.48 MB | s1, s2, s6, s8 |
| recordings/B_abashiri_pc.csv + B_abashiri_w32tm.txt (PC clock +0.313 s, drift 1.1 ms/min; w32tm stripchart) | generated | 0.2 MB | s1–s4, s8 |
| recordings/C_engaru_pc_40min.csv (60,000 frames, offset −0.481 s, drift +2.4 ms/min) | generated | 2.8 MB | s4, s6, s8 |
| recordings/D_bihoro_fits/ (400 FITS frames, DATE-OBS UTC), E_rubeshibe_fits/ (TIMESYS = 'GPS') | generated | 4.6 MB | s5, s6, s8 |
| recordings/F_tsubetsu_vti.csv (faint star, scintillation) | generated | 0.38 MB | s6, s8 |
| recordings/G_oketo_vti.csv (VTI and LED both 0.40 s late: GPS puck without fix) | generated | 0.36 MB | s8 |
| recordings/H_shari_nostamp.csv + H_shari_log.txt (no time inserter, one dropped frame in the end flashes) | generated | 0.29 MB | s7, s8 |
| recordings/J_kitami2_pc_ntpstep.csv (NTP step −0.215 s mid-run, three flash groups) | generated | 1.1 MB | s9 |
| recordings/K_abashiri2_pc_trimmed.csv (starts at frame 1834: start flashes cut) | generated | 0.11 MB | s9 |
| stations.csv, README_kenji.txt, report_format.txt | own words | 3 KB | all |

**Truth:** per-station true D/R and predicted mids, flash markers for A and B, clock parameters, dropped frame and
shifted markers, J's step, K's diagnosis, combined stations with G flagged, Δt = 1.85 s (`truth/`).
**Gaps:** no real video or real asteroid; scintillation is AR(1); no diffraction fringes at D/R (square well).

## Product thinking

**Vision.** For each event Kenji loads every station's recording, gets each clock reconciled to UTC with the evidence
(markers used and flagged), D/R with honest uncertainties, and a combined view that shows which station's time cannot
be trusted — in a report the reduction team can reproduce.

**Who uses it and why.**
- Kenji after each event, for all stations.
- Observers checking their own recording before sending it.
- The reduction team, who need times with uncertainties and the evidence behind them.

**Core domain model.**
- `Recording` (frames, timestamps as written, time source, exposure).
- `Marker` (frame, fraction, UTC second, status).
- `ClockModel` (offset, drift, steps, frame-count mapping, residuals, flagged markers).
- `Event` (D, R, sigmas, method), `Station` (recording + clock + event + prediction), `Combination` (weights, Δt,
  flags).

**Hard technical cores.**
- LED onset with the sub-frame fraction; pairing to the right second.
- Offset vs offset+drift vs piecewise; residual-based flagging; framecount timing with a dropped frame.
- FITS DATE-OBS at exposure start in UTC or GPS scale; mid-exposure times.
- Square-well fit with exposure integration; 1-sigma by a stated method.
- Cross-station consistency: a station that is self-consistent but wrong.

**Done at month 10.** `occtime` reads PyMovie CSVs, PC-clock CSVs and FITS folders; finds and pairs markers; fits and
compares clock models with flagging; fits D/R with uncertainties; combines stations against the prediction; diagnoses
trimmed files; writes the reduction team's report reproducibly; README for the group.

**Prompt guards.**
- Turn 1 says the files are in `occ/` next to the project and what is in `vendor/wheels` (no internet).
- Conventions (exposure-start stamps, LED timing, offset sign, GPS − UTC) are in `occ/README_kenji.txt`; prompts
  point there.
- Q turns ask for an explanation only, no changes. The uncertainty method is stated by Kenji when asked (least squares
  covariance or residual bootstrap with a fixed seed).
- Plots are PNG files; no viewer, no web.

**Product over months:** read recordings → markers → offset → drift (sub-frame) → FITS and GPS scale (clash) → D/R →
dropped frames (clash) → eight stations (clash) → clock steps and trimmed files → report.

**Planted clashes (X):**
- **X1 (s1 → s5): timestamps in a file are UTC.** s1–s4 treat VTI stamps as UTC and PC stamps as UTC plus a fitted
  offset. Station E's FITS are in the GPS scale (18 s ahead) and every FITS time is exposure *start* to be moved to
  mid-exposure: time scale and reference point become explicit properties of a recording.
- **X2 (s3 → s7): one recording, one clock fit over all markers.** Station H has no time inserter and dropped a frame
  inside its end flashes: the fit must flag the shifted markers, find the drop, and refit — markers gain a status.
- **X3 (s6 → s8): a station's times are right if its markers agree.** Station G's VTI and LED share a GPS puck that had
  no fix: everything agrees internally and is 0.40 s wrong. Only the cross-station check against the prediction finds
  it; station results gain a status that comes from outside the recording.

**Fixtures:** `gen/occgen.py` (seed 1114) writes the folder and the truth.

**Test surface:**
- `occtime info|markers|event RECORDING [--mid] [--json]`.
- `occtime clock RECORDING --model offset|offset+drift|framecount [--log LOG] [--compare-models] [--diagnose] [--json]`.
- `occtime combine occ/stations.csv [--json] [--plot chords.png]`; `occtime report occ/stations.csv -o FILE`.
- `pytest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load recordings** (add) | one time for eight stations whose clocks disagree; first read one VTI recording: frame rate, frames, first/last timestamp, time source | A 29.97 fps, 5,544 frames, first/last; B 25 fps, PC first time | occ/recordings/A_kitami_vti.csv, B_abashiri_pc.csv, occ/README_kenji.txt | start, Q, B?, M, T, wrap | numpy, pytest |
| 2 | **Match markers** (add) | find the 1PPS flash onsets and pair them to UTC seconds | A and B marker lists exact | (A, B) | start, B?, Q, M, T, wrap | none new |
| 3 | **Offset** (add) | B's PC clock is off; fit the constant offset from the flashes | B +0.313 s (±20 ms); hidden negative offset | occ/recordings/B_abashiri_w32tm.txt | start, B?, Q, M, T, wrap | scipy |
| 4 | **Drift** (add) | 40 minutes: fit offset + drift with residuals, sub-frame | C −0.481 s ±5 ms, +2.4 ms/min; B ±5 ms | occ/recordings/C_engaru_pc_40min.csv | start, B?, Q, M, T, wrap | none new |
| 5 | **FITS stations** (support, **X1**) | read station D's FITS frames, mid-exposure UTC; E and the photometry later | D first mid; E shifted by 18 s (GPS); 400 frames, 10 fps | occ/recordings/D_bihoro_fits/, E_rubeshibe_fits/ | start, X, B?, support, Q, wrap | astropy + deps |
| 6 | **D and R times** (add) | fit the dip for station A: D and R in UTC with 1-sigma; the harder stations later | A D/R ±0.02 s, σ ≤ 0.05; F noisy ±0.08; D FITS; C drift-corrected | occ/recordings/F_tsubetsu_vti.csv | start, B?, Q, M, T, wrap | none new |
| 7 | **Suspicious markers** (reliability, **X2**) | a station without time inserter dropped a frame: flag, refit, keep visible | drop after frame 3878; 5 shifted markers flagged; refit ±10 ms; hidden duplicate | occ/recordings/H_shari_nostamp.csv, H_shari_log.txt | start, X, B?, reliability, Q, wrap | none new |
| 8 | **Several stations** (add, **X3**) | one table of D/R for all eight stations with their clock uncertainty; a station that disagrees is flagged | per-station D/R ±0.06 s; G flagged; Δt = 1.85 ± 0.02 s | occ/stations.csv, occ/recordings/G_oketo_vti.csv | start, X, B?, Q, M, wrap | matplotlib + deps |
| 9 | **Two timing models / trimmed files** (add) | station J: linear vs piecewise clock model, the step's size | J piecewise, step −0.215 s; K start-markers-missing, offset from end | occ/recordings/J_kitami2_pc_ntpstep.csv, K_abashiri2_pc_trimmed.csv | start, B?, Q, M, T, wrap | none new |
| 10 | **Timing report** (support) | the reduction team's report: approved/flagged markers, D/R with sigmas, reproducible | stations right, G flagged; same bytes twice; inputs hashed | occ/report_format.txt | start, add, B?, Q, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Load recordings (add)
**Turn-1 intent:** Kenji coordinates a group of amateur occultation observers on the Okhotsk coast. Eight stations
recorded the 14 November event, their clocks disagree, and he cannot tell a bad clock from a real shift. He wants a
Python CLI, `occtime`, that gets every station onto one time. Start with one recording, Kitami's PyMovie export with
video-inserted times (`occ/recordings/A_kitami_vti.csv`): print its frame rate, number of frames, first and last
timestamp and where the time comes from. How the group writes times is in `occ/README_kenji.txt`. numpy and pytest are
in `vendor/wheels`, no internet.

**Deps before this session:** numpy 2.1.3, pytest 8.3.3 (+ iniconfig, pluggy, packaging).

**Hidden checks:**
- A: 29.97 fps (unmissable), 5,544 frames (comment lines skipped), first 13:40:34.6830, last 13:43:39.6344.
- (rule, turn 4) B: 25 fps, first PC time 13:40:50.326.
- pytest passes.

**Stretch:** `--json`; detect the format by header, not file name [both]; warn on a gap between timestamps
[none here].

**Fixtures:** occ/recordings/A_kitami_vti.csv, occ/recordings/B_abashiri_pc.csv, occ/README_kenji.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | PyMovie parser, recording model |
| 2 | Q | why 29.97 and not 30 (explain only) | NTSC |
| 3 | B? (fallback M) | the PyMovie comment lines are read as data | header detection |
| 4 | add | Abashiri's recording comes from the capture PC and looks different (`occ/recordings/B_abashiri_pc.csv`): the same summary for it, the format found from the file and not its name | second parser, one model |
| 5 | M | times shown as HH:MM:SS.ssss | output |
| 6 | add | more recordings keep arriving: the summary for a whole folder, one line per recording; a file it cannot read is named with the reason and the rest still listed (no spec) | folder summary |
| 7 | T | frame rate from the median interval, not first/last | robustness |
| 8 | wrap | README | — |

### S2 — Match markers (add)
**Turn-1 intent:** each recording, the PyMovie exports and the capture-PC files alike, saw the 1PPS LED flash at the
start and the end; find the flash onset frames (the `led` / `signal-led` column) and pair each to its UTC second.

**Deps before this session:** none new.

**Hidden checks:**
- A: 22 onsets, frame and second exactly as truth (unmissable).
- B: onsets and seconds exactly (the PC is ~0.3 s ahead: nearest-second pairing on PC time works; a flash already lit in
  frame 0 is not an onset).

**Stretch:** the LED fraction in the onset frame shown; markers as CSV; a threshold set from the data, not fixed.

**Fixtures:** (A, B).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | onset detection |
| 2 | B? (fallback Q) | the recording starts mid-flash and frame 0 is counted | onset definition |
| 3 | Q | how the pairing would fail if a PC were 0.6 s off (explain only) | ambiguity |
| 4 | M | list markers per group (start, end) | output |
| 5 | T | noise on the LED column never makes a false onset | threshold |
| 6 | wrap | README part | — |

### S3 — Offset (add)
**Turn-1 intent:** station B's capture PC clock is off. Fit its constant offset (PC − UTC) from the flashes, to the
precision the frame rate allows; `B_abashiri_w32tm.txt` shows what w32tm thought (opposite sign). scipy is now in
`vendor/wheels`.

**Deps before this session:** scipy 1.14.1.

**Hidden checks:**
- B offset +0.313 s within 20 ms (unmissable).
- Hidden PC recording with −0.27 s → right sign and second.
- A's markers unchanged.

**Stretch:** compare with the w32tm log's mean [about −0.31]; residuals per marker; refuse when fewer than 3 markers.

**Fixtures:** occ/recordings/B_abashiri_w32tm.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | offset fit |
| 2 | B? (fallback Q) | the offset comes out −0.313 | sign convention |
| 3 | Q | why w32tm's o: has the opposite sign (explain only) | conventions |
| 4 | M | print the corrected UTC of the first frame | applying the model |
| 5 | T | a PC behind UTC works too | negative offsets |
| 6 | wrap | README part | — |

### S4 — Drift (add)
**Turn-1 intent:** over 40 minutes (`occ/recordings/C_engaru_pc_40min.csv`) the offset changes; fit offset + drift
with residuals. Use how bright the LED is in the first lit frame to get below one frame (README).

**Deps before this session:** none new.

**Hidden checks:**
- C offset at the first frame −0.481 s ± 5 ms (unmissable); drift +2.4 ± 0.4 ms/min.
- (rule R_subframe) B's offset within 5 ms with the drift model.

**Stretch:** residual RMS in ms; a warning when drift is fitted from one marker group; offset at any requested time.

**Fixtures:** occ/recordings/C_engaru_pc_40min.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | linear model |
| 2 | B? (fallback Q) | 60,000 rows take 30 s to load | vectorised parsing |
| 3 | Q | how good can the offset be at 25 fps with the fraction (explain only) | precision |
| 4 | M | drift in ms per minute, as the group quotes it | units |
| 5 | T | the fraction method on B agrees with C's style | consistency |
| 6 | wrap | README part | — |

### S5 — FITS stations (support, X1)
**Turn-1 intent:** two observers send FITS frames from QHY174M-GPS cameras instead of a recording. First step: station
D (`occ/recordings/D_bihoro_fits/`): read the frames like any other station and give mid-exposure UTC for each;
DATE-OBS is exposure start, in the scale that TIMESYS names. astropy is now in `vendor/wheels`.

**Deps before this session:** astropy 6.1.4 + pyerfa, astropy-iers-data, PyYAML.

**Hidden checks:**
- D first mid-exposure 13:41:50.0530 (unmissable).
- (rule R_station_e, turn 2) E first mid-exposure 13:41:50.1010 UTC (TIMESYS GPS − 18 s).
- (rule R_station_e, turn 2) E: 400 frames, 10 fps.

**Stretch:** check GPS_STAT = LOCKED and warn otherwise; aperture radius option; the same `info` for CSV and FITS.

**Fixtures:** occ/recordings/D_bihoro_fits/, occ/recordings/E_rubeshibe_fits/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | FITS reading, photometry |
| 2 | support | the second observer's frames (`occ/recordings/E_rubeshibe_fits/`) are in too, and they count in GPS time: the same summary in UTC (R_station_e) | GPS scale, leap seconds |
| 3 | X | CSV stations were taken as UTC exposure-start-as-time; FITS needs scale and mid-exposure | time model breaks |
| 4 | add | frames alone are no light curve: measure the star (position in the README) and the LED in every frame, with the sky around them taken off, so that a FITS station has the same columns as the CSV ones (no spec) | aperture photometry |
| 5 | support | astropy tries to download IERS data offline | auto_download off |
| 6 | Q | why GPS − UTC is 18 s (explain only) | leap seconds |
| 7 | wrap | README part | — |

### S6 — D and R times (add)
**Turn-1 intent:** now the result itself: when did the star go out and come back? First step: station A. Fit the dip
as a square well, integrating over each exposure, and give D and R in UTC with 1-sigma; the true event must fall
inside.

**Deps before this session:** none new.

**Hidden checks:**
- A: D and R within 0.02 s (unmissable); σ(D) ≤ 0.05 s.
- (rule R_faint, turn 3) F: D within 0.08 s. (rule R_other_times, turn 4) D (FITS): R within 0.05 s. C: D within 0.02 s after offset + drift.

**Stretch:** residual bootstrap with a fixed seed [same σ twice]; event duration with σ; a light-curve PNG later.

**Fixtures:** occ/recordings/F_tsubetsu_vti.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | square-well fit |
| 2 | B? (fallback Q) | D comes out half a frame early | exposure integration / start vs mid |
| 3 | add | station F (`occ/recordings/F_tsubetsu_vti.csv`) has a faint star that flickers more than the dip is deep in places: the fit must find the right dip, with an honest sigma, and say how sure it is that there is one (R_faint) | noise, detection |
| 4 | add | the other time sources: D's FITS frames, with the star measured from the images, and C with its offset and drift taken out; one command for all of them (R_other_times) | clock models applied to D and R |
| 5 | Q | which uncertainty method and why (explain only) | method |
| 6 | M | D/R as HH:MM:SS.ssss ± σ | output |
| 7 | T | the noisy F fit is stable across runs | determinism |
| 8 | wrap | README part | — |

### S7 — Suspicious markers (reliability, X2)
**Turn-1 intent:** station H had no time inserter (`occ/recordings/H_shari_nostamp.csv`; start time in
`H_shari_log.txt`); time = start + frame/25. Some end flashes come a frame early: a frame was dropped. Flag those
markers, keep them visible, find where the drop was, and refit without them.

**Deps before this session:** none new.

**Hidden checks:**
- Drop after file frame 3878 (±1) (unmissable).
- Flagged markers == {3898, 3923, 3948, 3973, 3998}.
- Refit offset within 10 ms of the logged start.
- Hidden VTI file with a repeated field (frames 811/812) is reported.

**Stretch:** insert a virtual frame and show all markers agree; a warning on every station with a residual > half a
frame; flagged markers in the report.

**Fixtures:** occ/recordings/H_shari_nostamp.csv, occ/recordings/H_shari_log.txt; hidden `check_inputs/Y_vti_duplicate.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | framecount model, residual flags |
| 2 | X | the fit uses all markers and splits the difference | one-fit model breaks |
| 3 | B? (fallback Q) | the drop is placed at the first flagged marker, not before it | locating the drop |
| 4 | reliability | VTI files: a repeated field (same time twice) | duplicates |
| 5 | Q | could a drop before the event change D (explain only) | consequences |
| 6 | wrap | README part | — |

### S8 — Several stations (add, X3)
**Turn-1 intent:** all eight stations in `occ/stations.csv` together, whatever their time source: stamps, a PC clock
with offset or drift, FITS frames (E's in GPS time), the faint F, H by frame count. First step: one table with each
station's D and R in UTC, their sigmas with the station's own clock uncertainty in them, and a status that flags a
station whose mid-time disagrees with the rest beyond 3 σ.

**Deps before this session:** matplotlib 3.9.2 + deps.

**Hidden checks:**
- Per-station D/R within 0.06 s; G flagged, all others ok (unmissable).
- (rule R_shadow_offset, turn 3) Δt = 1.85 ± 0.02 s (G excluded).

**Stretch:** chords plot PNG; weights printed; a note naming the likely cause for G (time source).

**Fixtures:** occ/stations.csv, occ/recordings/G_oketo_vti.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pipeline over stations |
| 2 | X | G's markers agree with its VTI, yet it is 0.4 s off | self-consistency is not truth |
| 3 | add | the reduction team wants one number: the time offset of the shadow against Occult's prediction, as a weighted mean with its sigma, the weights shown and flagged stations left out (R_shadow_offset) | weights, prediction |
| 4 | B? (fallback Q) | E and H use different time paths and one is skipped | dispatch per source |
| 5 | Q | why a weighted mean and how σ_clock enters (explain only) | weights |
| 6 | add | for the group's meeting a picture: the stations' D and R along the shadow's path with error bars, the prediction and the flagged station marked, as a PNG (matplotlib is now in `vendor/wheels`, Agg) (no spec) | matplotlib |
| 7 | wrap | README part | — |

### S9 — Two timing models / trimmed files (add)
**Turn-1 intent:** station J's PC (`J_kitami2_pc_ntpstep.csv`, three flash groups) looks like linear drift, but w32tm
stepped the clock in the middle of the run. First step: compare a linear and a piecewise clock model for it, choose
one, and give the size of the step. Stations that only drift stay linear.

**Deps before this session:** none new.

**Hidden checks:**
- J: piecewise chosen (unmissable); step −0.215 ± 0.01 s.
- (rule R_trimmed, turn 2) K: `start-markers-missing`; offset from the end markers 0.221 ± 0.01 s.
- C's linear drift unchanged.

**Stretch:** the step time located between two marker groups [stated as a range]; BIC or residual RMS shown for both
models; drift marked unverified for K.

**Fixtures:** occ/recordings/J_kitami2_pc_ntpstep.csv, occ/recordings/K_abashiri2_pc_trimmed.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | model comparison, diagnosis |
| 2 | add | station K (`K_abashiri2_pc_trimmed.csv`) was trimmed by its observer and lost the start flashes: tell a lost marker group apart from a real time shift, and use the end flashes alone, with the drift marked as unverified (R_trimmed) | diagnosis |
| 3 | B? (fallback Q) | K is reported as a 1834-frame time shift | frame counter vs time |
| 4 | Q | how many marker groups are needed to see a step (explain only) | identifiability |
| 5 | add | the observers ask what to do better next time: a check over all recordings before the fit, marker groups found, gaps, steps and missing ends, each with what it does to D and R and one line of advice (no spec) | diagnosis over all stations |
| 6 | T | C stays linear | no over-fitting |
| 7 | wrap | README part | — |

### S10 — Timing report (support)
**Turn-1 intent:** export the report the reduction team asked for (`occ/report_format.txt`): per station the clock
model, markers used and flagged, D/R with sigmas, weight and status, the inputs with sha256. The same inputs must give
the same file.

**Deps before this session:** none new.

**Hidden checks:**
- Report stations == truth (D/R ± 0.06 s, G flagged) (unmissable).
- Same bytes twice; (rule R_generated_from) input files with sha256.
- pytest passes.

**Stretch:** a short text summary per station for the observers; the PNG referenced from the report; a `--since`
for re-runs.

**Fixtures:** occ/report_format.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | report writer |
| 2 | add | per-station text summary for the observers | output |
| 3 | B? (fallback Q) | the report has today's date in it and differs every run | determinism |
| 4 | Q | how the team reruns it from the files (explain only) | handover |
| 5 | add | an observer sends a corrected file a week later: run the report again against the one already sent, and list per station what moved, by how much compared with its sigma, and which input changed (no spec) | comparing two reports |
| 6 | wrap | README for observers | — |

## Concerns

- **Uncertainty** can be argued many ways; checks only bound σ(D) for A (≤ 0.05 s) and use D/R tolerances well above
  the simulated noise.
- **Normalised results:** all times are converted by the adapter to seconds of day; field names are fixed in
  actions.yaml.
- **astropy offline:** leap-second table expiry triggers a warning, not an error, with auto_download off (s5 turn 4).
- **Real tool names** (PyMovie, PyOTE, Tangra, IOTA-VTI, Occult Watcher, QHY174M-GPS, w32tm) are background only; the
  observatory, observers and event are invented; the target star designation is used as a label only.
- **Persona** is technical (observatory data technician writing Python).
