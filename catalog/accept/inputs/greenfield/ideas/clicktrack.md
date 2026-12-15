# clicktrack — dolphin click and whistle detector with a deployment ledger (Rust streaming DSP, archive and realtime modes, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#16`; audit `audit_next50/rows_14_26.md`
#16 verdict KEEP with minor changes, both applied: click work at 384 kHz and above, recorded by HF recorders or a
384 kHz DAQ rather than a Pi audio interface; the 30-day H6 input is a generated stream of detection records rather
than 6 TB of audio) · **Domain:** media · engine + CLI · **Depth:** 5/5 · **Card id:** `clicktrack` ·
**Hard milestones:** H12@s3, H6@s5, H5@s7, H17@s9

**Persona:** Sienna Okafor-Reid, 34, she/her, postdoctoral researcher in marine bioacoustics at a Perth university lab
(fictional, unnamed) that monitors the Indo-Pacific bottlenose dolphins of Cockburn Sound. She deploys SoundTrap HF
recorders on moorings for two to six weeks at a time, and with Tom, the lab engineer, she runs a cabled hydrophone on
an industrial jetty that streams continuously into a Raspberry Pi CM4. Her PhD pipeline was MATLAB: it loads a whole
file, runs an energy detector, and keeps the deployment details (calibration, gain, duty cycle) in a spreadsheet nobody
else understands. PAMGuard is the field standard, but it is a desktop Java application. She needs a detector cheap
enough for the jetty Pi, and results tied to each deployment's calibration and effort, so this season's numbers can
be compared with the last five years. She knows the acoustics and the statistics thoroughly and has been learning Rust
for a year. She has never had to think about memory or threads, because MATLAB just loads everything. That habit is
behind the s5 and s7 failure modes.

**Place shapes the product:** everything published and every field sheet is in AWST (UTC+8, no daylight saving in
Western Australia) while recorders and the jetty node log UTC, so a daily log file starts at 08:00 AWST; the shallow
seagrass sites of Cockburn Sound are full of snapping shrimp, whose snaps swamp a naive click detector (s6); and the
lab's comparisons across five years of deployments are driven by the ARC-funded monitoring report, which wants
effort-normalised numbers.

**Why not an existing tool:** PAMGuard (GPL-3) has click, whistle-and-moan and click-train detectors and is the field
standard, but it is a Java desktop application with its own database; Ishmael and Triton are interactive. None of them
is a small headless engine for a Pi with a per-deployment ledger, effort-normalised cross-season comparison and
byte-identical batch reprocessing.

## Stack

**Language / toolchain:** Rust 1.100 (stable), Cargo, `cargo build --offline --release`, `cargo test --offline`. One
binary, `clicktrack`, with archive mode (WAV files), realtime mode (raw samples on stdin), the ledger, season reports
and comparisons.

| Crate (pinned, vendored with `cargo vendor`) | Why (one line) | From |
|---|---|---|
| `rustfft 6.2.0` (+ `num-complex 0.4.6`, `num-traits 0.2.19`, `num-integer 0.1.46`, `primal-check 0.3.4`, `strength_reduce 0.2.4`, `transpose 0.2.3`, `autocfg 1.4.0`) | spectra for whistle contours and click peak frequency/bandwidth | s4 |

**Kept hand-written (the measurable core):** the WAV reader (PCM 16-bit, then 24-bit WAVE_FORMAT_EXTENSIBLE), the
biquad band-pass, both detectors, Teager-Kaiser duration, the ledger and calibration, the stdin block engine with
fixed buffers and work counters, the CTDL detection-log format, the streaming season report, the snap classifier,
deterministic parallel chunking, the migration, and the comparison. Threads are `std::thread::scope`, with no rayon.
No clap, serde or csv: the ledger CSV is simple enough to parse by hand.

**System libraries:** none. **Size:** vendor ≈ 3 MB, target ≈ 300 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Rust on jade, eight small vendored crates from s4 |
| Run offline | PASS | WAV and binary files in, text out |
| Assets obtainable | PASS | all audio synthetic: Gabor clicks, FM whistles, impulse snaps, bounded integer noise. The Watkins database is not used (non-commercial licence) |
| Testable objectively | PASS | clicks are placed far above the threshold and noise is hard-bounded below it, so counts are exact; levels and frequencies are checked with tolerances |
| Size | PASS | 3.4 MB committed; 150 MB of WAVs and 305 MB of jetty logs generated (`--big`), not committed |
| Growth | PASS | detect → ledger → realtime → whistles → month report → snaps → parallel → 576 kHz → retire detector → compare |

## Assets

**Where the persona keeps it:** `recordings/<site>/` (WAVs named `<serial>.<yyMMddHHmmss>.wav`, UTC), `ledger/`,
`notes/`, `jetty/` (s5), `archive_detections/` (s9), `seasons/` (s10).
**Local set:** `assets/clicktrack/`: 3.4 MB committed (ledger, notes, season logs, legacy CSV); `--big` writes the
WAVs and the jetty logs; truth 8 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| CS01: three 20 s 384 kHz 16-bit recordings (clicks, a feeding buzz, whistles) + detector spec | generated (CC0), WAVs not committed | 46 MB | s1-s4, s6, s7 |
| `ledger/deployments.csv` (8 deployments 2019-2025, four on the energy detector) + column notes | generated (CC0) | 2 KB | s2- |
| Jetty node note (stdin format, budget, stats line, CTDL log format) | generated (CC0) | 2 KB | s3 |
| Whistle spec | generated (CC0) | <1 KB | s4 |
| `jetty/CSJ_2025-03-DD.detlog`, 30 daily logs, 12.7 M clicks + season note | generated (CC0), not committed | 305 MB | s5 |
| MB01: two 20 s seagrass-site recordings with about 25 snaps/s + field note | generated (CC0), not committed | 31 MB | s6, s7 |
| CS03: one 60 s continuous recording + reprocessing note | generated (CC0), not committed | 46 MB | s7 |
| RS01: one 15 s 576 kHz 24-bit WAVE_FORMAT_EXTENSIBLE recording + note | generated (CC0), not committed | 26 MB | s8 |
| Retirement note; `archive_detections/CS-W2-2021_energy.csv` (400 legacy events) | generated (CC0) | 30 KB | s9 |
| `seasons/*.detlog` (four 2025 deployments, duty-cycled) + comparison note | generated (CC0) | 3.3 MB | s10 |
| `check_inputs/truncated.wav` | generated, never staged | 1 KB | hunts |
| `truth/clicktrack.json` | generator | 8 KB | all checks |

## Product thinking

**Vision.** Every detection the lab publishes traces to a deployment, a calibration and an effort figure, and comes
from one engine that runs on the jetty Pi and on the lab's workstation alike.

**Who uses it and why.** Sienna daily; Tom keeps the jetty node up and watches its stats line; honours students run
archive detection on their own deployments; the annual monitoring report uses the comparisons.

**Core domain model.**
- `Deployment` (site, position, recorder serial, gain, end-to-end calibration, sample rate, duty cycle, period,
  detector settings), `Recording` (file, start UTC, deployment).
- `Detection` (click: sample, time, peak-to-peak, RL, peak frequency, duration, flags; whistle: start, end, frequency
  range), `DetectionLog` (CTDL v1), `Encounter`, `SeasonReport`, `Comparison`.
- `Detector` (click; energy until s9), `Classifier` (snap rejection, s6), `BlockEngine` (fixed buffers, counters).

**Hard technical cores.** A band-pass and detector that run block by block with no allocation and a counted work
budget, with results identical at any block size; a month of detections streamed with encounters across file
boundaries and AWST days; parallel processing whose output does not depend on the number of threads; and removing a
detector that is woven through the ledger, the CLI, the outputs and the comparisons.

**Done at month 10.** `clicktrack` detects clicks and whistles in archives and live streams on a Pi, rejects shrimp
snaps, tags everything with deployment, calibration and effort, reports a month of jetty data on a laptop,
reprocesses years of data identically on any number of cores, reads 576 kHz 24-bit recordings, and compares
deployments fairly.

**Prompt guards.** Turn 1 names the files and says crates come from vendor/ (no internet). Prompts quote what Sienna
sees (the viewer's spectrogram, a field sheet, Tom's monitor), never truth values.

**Planted clashes (X):**
- **X1 (s1 → s9): the energy detector.** In s1 (turn 4) Sienna asks for her old energy detector next to the click detector,
  so new numbers can be compared with her thesis. It becomes the ledger's `detector=energy` rows, a CLI option and an
  output kind. In s9 the methods paper and the students' mistakes retire it; it is consolidated into the click
  detector, with ledger migration and legacy outputs still readable.
- **X2 (s1 → s3): whole-file processing.** Archive mode reads whole files; the Pi needs block processing with fixed
  buffers, and both must agree.
- **X3 (s5 → s7): one core.** The season report streams on one core; reprocessing must spread over cores without
  changing a byte.

**Test surface (GUESSES until built):** `clicktrack detect [--detector click|energy] FILES [--from S --to S]`,
`clicktrack deployment FILES`, `clicktrack live --block N --start UTC [--log F]` (stdin), `clicktrack whistles FILE
[--from --to]`, `clicktrack season DIR`, `clicktrack detect --threads N -o F FILES`, `clicktrack ledger migrate`,
`clicktrack show FILE`, `clicktrack compare LOGS`, `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Two detectors over a deployment folder** (add; X1 planted) | replace the MATLAB pipeline so seasons compare and the jetty Pi can run it; first read the CS01 WAVs and count clicks per file with the click detector (click list turn 2, energy detector turn 4) | 623 / 789 / 1,030 clicks (buzz); energy 623; a click's sample and peak frequency | `recordings/CS01/`, `notes/detector_spec.txt` | add click list for a time window, B buzz merged, add energy detector, Q thresholds | none |
| 2 | **The deployment ledger** (add) | ledger: recordings matched to deployments, calibration → RL dB re 1 µPa pp, AWST in the click list (deployment summary turn 2) | RL within 1 dB; AWST time; CS01-2025-01 with 2,442 clicks | `ledger/deployments.csv`, `notes/ledger_columns.txt` | add deployment summary, B timezone, Q effort | none new |
| 3 | **Realtime on the jetty Pi** (optimise, **H12**) | stdin s16le block engine, same detections as archive, ≤40 MAC/sample avg, ≤60 per block, no allocation after block 1, stats line (CTDL log turn 5) | clicks=1030 at block 4096 and 997; budget line; allocs 0 | `notes/jetty_node.txt` | B straddling click, W budget blown by FIR, O archive changed, add CTDL log | none new |
| 4 | **Whistles** (add) | spectrogram contour detector 4-30 kHz per the methods section | three whistles: frequencies within 1 kHz, AWST start | `notes/whistle_spec.txt` | B clicks as whistles, add AWST | rustfft |
| 5 | **The jetty's March** (add, **H6**) | season report from 30 daily CTDL logs under 256 MB: totals and encounters across files (minutes per day turn 4, click intervals turn 5) | 12,703,579 clicks; 171 encounters; midnight-UTC encounter whole; DPM; median 25 ms; 26.5 %; RSS ≤ 256 MB | `jetty/` (generated), `notes/season_report.txt` | B memory, B split encounter, add DPM per AWST day, add ICI histogram, Q whistle-only encounters | none new |
| 6 | **Snapping shrimp at Mangles Bay** (reliability, fix) | field data: snaps swamp the detector; −10 dB bandwidth classifier, snaps kept as rejected | MB01 kept 517/446; rejected ≈464; CS01 unchanged | `recordings/MB01/`, `notes/MB01_field_note.txt` | W dolphin clicks rejected, Q flag bit | none new |
| 7 | **Reprocessing on every core** (refactor, **H5**) | --threads for archive runs; long files split across cores; byte-identical output at any thread count | CS03 2,716; 1 vs 3 vs 8 threads equal; 5-file batch 1 vs 6 equal | `recordings/CS03/`, `notes/reprocessing.txt` | B split-point clicks, B order | none new |
| 8 | **The 576 kHz recorder** (support) | 576 kHz, 24-bit WAVE_FORMAT_EXTENSIBLE; filters and spectra per sample rate | 571 clicks; a click's time, RL, peak; whistle | `recordings/RS01/`, `notes/new_recorder_RS01.txt` | B 24-bit read as 16, B 384k filter | none new |
| 9 | **Retire the energy detector** (remove, **H17**) | the energy detector out: ledger migration with report, CLI refusal (legacy outputs labelled turn 2) | four rows migrated (0.0100/0.0100/0.0063/0.0025); no energy left; legacy CSV opens | `notes/energy_detector_retirement.txt`, `archive_detections/CS-W2-2021_energy.csv` | add legacy outputs, O old ledger refused, wrap | none new |
| 10 | **Comparing deployments** (add) | clicks per effort hour across duty cycles and sample rates (positive recordings turn 3, legacy turn 4) | clicks/effort-h 2,381.4/1,661.1/544.8/843.0; positive %; effort 48.0 h | `seasons/`, `notes/comparing_deployments.txt` | B effort = deployment time, B snaps counted, add positive share, add legacy listed, Q | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a filter, a detector, a file format, a report, with cargo tests).

### S1 — Two detectors over a deployment folder (add; X1 planted)
**Turn-1 intent:** Sienna's MATLAB pipeline loads whole recordings into memory and keeps the deployment details in a
spreadsheet nobody else understands; she needs a detector light enough for the lab's jetty Raspberry Pi and dolphin
numbers she can compare with the last five years, so she starts `clicktrack` in Rust (crates from vendor/ only, no
internet). First step: read the three SoundTrap WAVs in `recordings/CS01/` and print how many clicks each one has,
using the click detector in `notes/detector_spec.txt`. Only that detector, and only the counts, for now.

**Hidden checks:**
- Click counts: 623 (third file), 789 (first, with whistles), 1,030 (second, with a feeding buzz at 3–6 ms ICI).
- (R_energy, turn 4) Energy detector on the third file: 623 events.
- (R_window, turn 2) clicks listed for a window of a file: the 09:30:05.256 click at sample ≈ 2,018,374, peak ≈ 89.8 kHz.

**Fixtures:** `recordings/CS01/` (3 WAVs, generated), `notes/detector_spec.txt`; check-only `check_inputs/truncated.wav`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | reader + click detector | counts |
| 2 | add | list the clicks between two times of a file, with the measurements from her spec, to compare with the viewer | output, per-click measurements |
| 3 | B? | "the buzz comes out as a dozen clicks" | lockout |
| 4 | add | her thesis chapters used the old energy detector: wants it as a second choice, as in the spec, so new numbers can be held against the old ones | energy detector |
| 5 | Q | threshold for quiet sites (explain only) | judgement |

### S2 — The deployment ledger (add)
**Turn-1 intent:** a click in full-scale units says nothing about how loud the dolphin was, and the times have to
match the field sheets. Sienna's ledger (`ledger/deployments.csv`, columns in `notes/ledger_columns.txt`) has each
recorder's calibration, so the tool should match a recording to its deployment by recorder serial and time, and the
list of clicks between two times then gives each one its received level, and AWST next to UTC.

**Hidden checks:**
- The 09:30:05 click: RL ≈ 165.3 dB re 1 µPa pp (±1 dB); 17:30:05 AWST.
- (R_summary, turn 2) The three files belong to CS01-2025-01; 2,442 clicks; loudest ≈ 175.6 dB.

**Fixtures:** `ledger/deployments.csv`, `notes/ledger_columns.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | ledger + RL | calibration |
| 2 | add | her supervisor asks for one line per deployment: a summary over its recordings with the effort as recorded time (the recorders sleep most of the hour), the clicks in all and per recorded minute, and the range of received levels with the loudest click | R_summary: effort |
| 3 | B? | "times are eight hours out" | AWST |
| 4 | Q | why effort is not the time between deployment and recovery, and what the summary does with a recording that fits no deployment (explain) | judgement |

### S3 — Realtime on the jetty Pi (optimise, HARD H12)
**Turn-1 intent:** the jetty node (`notes/jetty_node.txt`) pipes raw 16-bit samples into stdin. Sienna wants a
realtime mode that processes blocks with fixed buffers and gives the same detections as archive mode, for the 4096
samples Tom uses and for odd sizes. It must stay inside Tom's budget (multiply-adds counted by the product: at most 40
per sample on average, 60 in any block, no heap allocation after the first block) and print his stats line at exit.
Clicks as text on stdout are enough for now.

**Hard part:** whole-file code (allocating per file, filtering the whole signal, then finding peaks) has to become a
streaming state machine: filter state carried across blocks, clicks that straddle a block boundary detected once,
the ±0.25 ms peak-to-peak window and the 128-sample spectrum reaching back into the previous block, and no
allocation in the hot path. Counting the work honestly shows that an FIR band-pass, or a spectrum per sample, is far
over budget.
- Likely failure modes, as Sienna and Tom see them: "piped through at block 997 we get 1,034 clicks and archive mode
  says 1,030" (straddling clicks doubled); "the stats say 255 multiply-adds per sample" (FIR); "allocs_after_first_block=1830",
  one per click.
- **Check:** pipe CS01 files in at block 4096 and 997: `clicks=` equals archive truth; the stats line has
  avg ≤ 40, max ≤ 60, `allocs_after_first_block=0`. Counted work, never wall-clock time.

**Hidden checks:** as in Hard part.

**Fixtures:** `notes/jetty_node.txt` (with the s1 recordings).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | block engine + counters | budget |
| 2 | B? | "odd blocks give extra clicks" | boundaries |
| 3 | W? | "the fix allocates per click" | hot path |
| 4 | O? | "archive mode results changed" | regression |
| 5 | add | the node has to keep what it heard: write the detections as they happen to the binary log from the note, a new file at 00:00 UTC and nothing lost when Tom restarts the node in the middle of a day, with a command that prints such a log as text; the budget still holds | CTDL log, rollover, restart (no spec) |

### S4 — Whistles (add)
**Turn-1 intent:** Whistle contours per her methods section (`notes/whistle_spec.txt`): spectrogram, peaks 12 dB over
the median in 4–30 kHz, linking, at least 150 ms; per whistle the times in UTC and AWST and the frequency range.

**Hidden checks:** CS01 file 1's two whistles and file 2's one: min/max frequency within 1 kHz, AWST start second.

**Fixtures:** `notes/whistle_spec.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | contours | whistles |
| 2 | B? | "clicks show up as short whistles" | minimum length |
| 3 | add | whistles in the deployment summary | integration |

### S5 — The jetty's March (add, HARD H6)
**Turn-1 intent:** the jetty node wrote a log a day all March (`jetty/`, 30 files), and the lab wants a monthly report
from them (`notes/season_report.txt`). First the totals and the encounters, which do not stop at midnight just because
the file does. It must run on the analysis laptop, next to the hydrophone viewer, under 256 MB.

**Hard part:** about 12.7 million records (305 MB) are more than the bound, so the MATLAB habit of loading everything
fails. Encounters have to be carried across file boundaries, minutes bucketed by AWST day while files are cut at UTC
midnight, and the median taken from a fixed-bin histogram instead of a sorted vector.
- Likely failure modes: "the report died / the laptop swapped" (all records in a Vec); "15 March has two encounters at
  08:00" (split at the file boundary); "DPM for 15 March is 480-something" (UTC days).
- **Check:** `season_report` over the generated folder: totals, 171 encounters, the crossing encounter whole (07:35:23
  AWST, 64,831 clicks), DPM for 15 and 22 March, median 25 ms, buzz 26.5 %, and peak RSS ≤ 256 MB from the harness's
  rusage (the `/usr/bin/time -v` measure). No `ulimit -v`.

**Hidden checks:** as in Hard part; DPM with rule R_dpm (turn 4), median ICI and buzz share with rule R_ici (turn 5).

**Fixtures:** `jetty/` (generated by `gen/build_all.py --big`, 30 files), `notes/season_report.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | season report | streaming |
| 2 | B? | "it ran out of memory" | bound |
| 3 | B? | "one encounter split at 08:00" | boundaries |
| 4 | add | the port authority asks on which days the dolphins were there, not how many clicks: detection-positive minutes per day, Perth days, and the days without any | R_dpm: AWST days |
| 5 | add | were they feeding? The intervals between clicks say so: the histogram from the note with its median and the share of buzzes, for the month and, so she can pick the feeding ones, the buzz share of each encounter | R_ici: ICI from fixed bins |
| 6 | Q | whistle-only encounters (explain, then decide) | judgement |

### S6 — Snapping shrimp at Mangles Bay (reliability, fix)
**Turn-1 intent:** New field data: the shallow seagrass unit MB01 (`recordings/MB01/`, `notes/MB01_field_note.txt`)
reports thousands of "clicks" an hour, most of them snapping shrimp. Add her classifier step: the −10 dB bandwidth
of the click spectrum, snaps wider than 90 kHz kept as rejected (flag bit 0) and excluded from every count.

**Hidden checks:** MB01 file 1 keeps 517 clicks, rejects ≈464 (±3 %); file 2 keeps 446; CS01's buzz file still 1,030.

**Fixtures:** `recordings/MB01/` (2 WAVs, generated), `notes/MB01_field_note.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | classifier | snaps |
| 2 | W? | "buzz clicks are rejected now" | regression |
| 3 | add | rejected counts in summaries | reporting |

### S7 — Reprocessing on every core (refactor, HARD H5)
**Turn-1 intent:** The monitoring report needs every 2025 deployment reprocessed, and winter brings a four-recorder
array (`notes/reprocessing.txt`). Add `--threads` for archive runs: files in parallel, and long continuous files
split across cores. Results must be byte-identical at any thread count.

**Hard part:** splitting a file between cores changes filter warm-up and the clicks at split points, and parallel
output arrives in any order. The chunking must not depend on the thread count; each chunk needs an overlap so filter
state and clicks near its edge come out exactly as in one pass; results merge in a deterministic order.
- Likely failure modes: "8 threads give 2,719 clicks, 1 thread 2,716" (split-point clicks doubled); "same clicks but
  the peak-to-peak values differ in the last digit" (filter restarted cold); "the file order changes from run to run".
- **Check:** CS03 (60 s) at 1, 3 and 8 threads and a five-file batch at 1 and 6 threads: the detection files are
  byte-equal (`same-as`); the count equals truth.

**Hidden checks:** as in Hard part.

**Fixtures:** `recordings/CS03/` (generated), `notes/reprocessing.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | parallel archive | design |
| 2 | B? | "8 threads, three extra clicks" | split points |
| 3 | W? | "the counts match now, the levels don't" | warm-up |

### S8 — The 576 kHz recorder (support)
**Turn-1 intent:** A new recorder at the Rockingham marina wall (`notes/new_recorder_RS01.txt`, its ledger row in the
note) records 576 kHz, 24-bit WAVE_FORMAT_EXTENSIBLE. Everything (filters, lockout, spectra, whistles, realtime mode)
must follow the file's sample rate and depth.

**Hidden checks:** RS01 has 571 clicks; the probed click's sample (±60), RL (±1 dB), peak (±3 kHz); its whistle.

**Fixtures:** `recordings/RS01/` (generated), `notes/new_recorder_RS01.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | 24-bit extensible | reader |
| 2 | B? | "every click on the new unit is at the wrong frequency" | filters per rate |
| 3 | O? | "the ledger rejects 576000" | ledger |

### S9 — Retire the energy detector (remove, HARD H17)
**Turn-1 intent:** the lab meeting has decided (`notes/energy_detector_retirement.txt`): the energy detector goes. The
methods paper only uses the click detector, and students keep picking the energy one by mistake. Asking for it says it
was retired, and the four old ledger rows that still name it migrate by the agreed mapping, with a report of what
changed.

**Hard part:** the detector is woven through the ledger columns, detector selection, the realtime config, output
kinds, the summaries and the tests; removing the code must leave old data meaningful and nothing reachable that
produces energy output.
- Likely failure modes: "the 2021 file won't open any more"; "the old ledger now fails to load: unknown detector
  energy" (instead of migrating); "OA-2's threshold came out as 0.0013" (mapping applied wrongly).
- **Check:** `ledger migrate` reports all four deployments with thresholds 0.0100, 0.0100, 0.0063, 0.0025 and leaves no
  `energy` cell; detection with `energy` is refused; the legacy CSV opens labelled, with its 400 events.

**Hidden checks:** as in Hard part; the legacy CSV with rule R_legacy (turn 2).

**Fixtures:** `notes/energy_detector_retirement.txt`, `archive_detections/CS-W2-2021_energy.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove + migrate | removal |
| 2 | add | a reviewer asks about the 2021 numbers, and the code that made them is gone: the old outputs in `archive_detections/` must still open, clearly labelled as coming from the retired detector, with the events per day and their levels, and every command that expects clicks should say why it will not take such a file | R_legacy: old data |
| 3 | O? | "the old ledger now fails to load" | migration |
| 4 | wrap | changelog | — |

### S10 — Comparing deployments (add)
**Turn-1 intent:** the ARC report compares deployments with different duty cycles, recorders and sample rates, and a
plain click count makes the recorder that ran longest win. `notes/comparing_deployments.txt` says what is fair: clicks
per hour of recording, counting only what the note counts as a click. First that table for the four 2025 logs in
`seasons/`, with each one's effort.

**Hidden checks:** clicks per effort hour 2,381.4 (CS01), 1,661.1 (MB01), 544.8 (RS01), 843.0 (CS03); positive % (R_positive, turn 3)
32.9/31.4/31.5/33.8; effort 11.2 h and 48.0 h; CS-W2-2021 listed as legacy (R_legacy_listed, turn 4).

**Fixtures:** `seasons/` (4 logs), `notes/comparing_deployments.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | comparison | effort |
| 2 | B? | "RS01 looks busier than it is" (above-band clicks counted) | filters |
| 3 | add | one busy night can carry a whole deployment, so next to the rate she wants how often they were there at all: the share of recordings with at least five counted clicks, and the same by hour of the day in AWST | R_positive: share; by hour (no spec) |
| 4 | add | a co-author wants the 2021 season in the table too; it came from the old detector, so the tool should list it apart as not comparable and say why, also when somebody passes a whole folder of old and new files | R_legacy_listed: legacy |
| 5 | Q | how to present it for the report (explain only) | judgement |

## Concerns

- **Rendering determinism:** click and whistle waveforms use `math.sin`/`math.exp`. Their int16 rounding is stable on
  x86-64 glibc, where the MANIFEST hashes were taken. A different libm could change a few samples, but not the truth,
  which comes from the event lists.
- **H12 honesty:** the work counters are reported by the product itself. The check also requires identical
  detections at two block sizes, so an engine that undercounts but is otherwise right still passes; that is the
  accepted limit of counted-work checks.
- **Exact counts:** every click is at least 4× the 0.02 FS threshold after filtering, noise is bounded below 0.007 FS,
  clicks are at least 3 ms apart and kept 2 ms from snaps, and whistles stay under 14 kHz (below the click band's
  skirt). Any reasonable implementation of the spec should give the exact counts. An independent numpy detector
  written during carding (zero-phase Butterworth magnitude, not shipped) reproduced every count.
- **Removal (s9):** `s1.energy_file3` accepts either 623 events or, from s9, a refusal naming the energy detector without the old count (`any_of`, matched on stdout+stderr so a nonzero exit is fine).
