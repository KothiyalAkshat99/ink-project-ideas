# passplan — ground-station pass planner and uplink-plan editor for a student cubesat team (Rust 1.100, hand-written SGP4 and pass search, ratatui editor with a scripted dump mode, chrono from s1, serde_json from s2, ratatui + crossterm from s5, offline, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#9` "passplan", audit verdict KEEP,
applied: H9 is about two-digit TLE years, day-of-year epochs and passes across midnight and the year end, not leap
seconds; the Vallado check is a stated tolerance, not exactness; SGP4 is hand-written, not the `sgp4` crate) ·
**Domain:** space operations / small-satellite ground segment · **Depth:** 4/5 · **Card id:** `passplan` ·
**Hard milestones:** H9@s3, H1@s6, H7@s8 (plus the Tolerance check at s4)

**Persona:** Dewi Anggraini, 22, final-year aerospace engineering undergraduate at an institute in Bandung
(fictional, unnamed) and ground-station lead of its student cubesat team. The team flies BDG-SAT1, a 2U cubesat
launched in February, and shares its UHF station on the faculty roof (BDG-ITX, one az/el rotator) with KUSUMA-2, a
partner university's satellite. Today the week's plan is a spreadsheet filled from a MATLAB pass script she wrote in
her third year, and operators' uplink commands live in a group chat. She knows orbital mechanics from coursework,
reads Vallado for fun and wrote her own SGP4 port in MATLAB once; she is learning Rust because the team wants one tool
on the station PC and the operators' laptops. She is good at the maths and weak at software state: her scripts
recompute everything from scratch and keep no history, she has never written undo or merged two people's edits, and
she assumes dates "just work" because MATLAB's `datenum` did that for her.

**Why not an existing tool:** gpredict and predict track satellites and drive rotators; the SatNOGS network and its
auto-scheduler assign priority passes for a station; Orekit and the `sgp4` crate propagate. None of them is a team's
*plan*: two satellites on one antenna with a turnaround, Friday prayers and campus holidays with nobody on duty, a
per-pass uplink command list in the flight software's vocabulary, undo across a planning session, and merging two
operators' offline copies after a field campaign without losing anyone's edit.

## Stack

**Language / toolchain:** Rust 1.100.1 stable (edition 2021), cargo with `--offline` against a vendored
dependency set (`cargo vendor` into `vendor/`, `.cargo/config.toml` source replacement). One binary `passplan`.

| Crate (pinned) | Why | From |
|---|---|---|
| `chrono =0.4.38` (`default-features = false, features = ["std"]`; + `num-traits 0.2.19`, build-dep `autocfg 1.3.0`) | calendar arithmetic and WIB (UTC+7, fixed offset) display | s1 |
| `serde =1.0.210` (derive), `serde_json =1.0.128` (+ `serde_derive`, `itoa 1.0.11`, `ryu 1.0.18`, `memchr 2.7.4`, `proc-macro2 1.0.86`, `quote 1.0.37`, `syn 2.0.77`, `unicode-ident 1.0.13`) | plan files on disk | s2 |
| `ratatui =0.28.1`, `crossterm =0.28.1` (+ their transitive set as `cargo vendor` resolves it, about 45 crates, Cargo.lock committed) | the plan editor | s5 |

**Kept hand-written (the measurable core):** the TLE reader (columns, checksums, two-digit years, day-of-year
epochs), near-earth SGP4 with WGS-72 constants in AFSPC mode (from Vallado's published report, not a crate), GMST
and the TEME → Earth-fixed → topocentric chain, pass search with root finding against a horizon mask, Doppler, the
antenna/staffing resolver, the plan model with its command history (undo/redo), the three-way merge, the
`--script`/`--dump` driver. No `sgp4` crate: checking her own propagator against Vallado is the point of s4.

**Architecture:** a library (`tle`, `sgp4`, `frames`, `passes`, `plan`, `history`, `merge`) and a thin binary with
subcommands; the TUI is one front end over the same `plan` + `history` API that `--script` drives, so scripted
sessions and key presses take the same path.

**System libraries:** none. **Size:** vendor ≈ 30 MB at s5, `target/` ≈ 350 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Rust 1.100.1 on jade (x86_64, enough); vendored crates; ratatui renders to any terminal and is never needed for checks thanks to `--script`/`--dump` |
| Run offline | PASS | files in, text/CSV/JSON out |
| Assets obtainable | PASS | the Vallado verification set (SGP4-VER.TLE and its reference output) is public; team TLEs, stations, masks and notes are generated with checksums by `gen/build_all.py` |
| Testable objectively | PASS | `gen/sgp4_ref.py` (stdlib Python, near-earth SGP4) reproduces Vallado's vectors to 5e-9 km; truth passes, plans, edit and merge results come from it and from Dewi's written rules |
| Size | PASS | 0.6 MB committed |
| Growth | PASS | passes → plan with rules → year end → verification → editor → undo → second station → merge → removal → constellation scale |

## Assets

**Where the persona keeps it:** `tle/` (team TLE files as the operators save them, `tle/archive/`), `config/`
(stations, horizon masks, satellites, operators, campus calendar), `notes/`, `verification/` (from s4).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| BDG-SAT1 and KUSUMA-2 TLE files (Nov 2025, year end, Jan 2026), archived first-contact TLEs from Dec 2024 (epoch day 366) | generated (CC0), fictional catalogue numbers 99101/99102 | 4 KB | s1, s2, s3, s5 |
| Station files, horizon masks (BDG-ITX with Tangkuban Perahu to the north; SBY-GS2), satellites, operators, campus holiday calendar | generated (CC0) | 3 KB | s1, s2, s5, s7 |
| Dewi's notes: TLE and SGP4 rules, antenna and staffing rules, editor commands, undo/redo, uplink command set, merge rules, the new-radio logbook entry | generated (CC0) | 8 KB | s1–s9 |
| `verification/SGP4-VER.TLE` | Vallado, Crawford, Hujsak, Kelso, "Revisiting Spacetrack Report #3", AIAA 2006-6753, companion data distributed freely by CelesTrak; copy as redistributed in python-sgp4 (MIT) | 8.4 KB | s4 |
| Consortium constellation TLEs (24 satellites) | generated (CC0) | 4 KB | s10 |
| `check_inputs/scripts/` (6 editor scripts), `check_inputs/tle/BDG-SAT1_typo.txt` | generated, never staged | 3 KB | s1, s5, s6, s8 |
| `truth/passplan.json`, `truth/*.csv`, `truth/tcppver.out` (Vallado's reference output) | generator; tcppver.out from the same AIAA 2006-6753 companion data | 0.2 MB | all checks |

## Product thinking

**Vision.** The station's week is a plan everyone trusts: every usable pass of every satellite the station serves,
who sits at the console, what goes up, and why a pass was given away; edited safely, merged without losing anyone's
work, and computed by a propagator the team has checked against the published reference.

**Who uses it and why.** Dewi each Sunday evening for the coming week; the six operators open it on their laptops
before a shift to see their passes and commands; the partner team in Surabaya from s7; the faculty advisor reads the
logbook export.

**Core domain model.**
- `Tle` (catalogue number, epoch, elements, checksum), `Satellite` (name, priority, TLE history), `Station`
  (geodetic position, horizon mask, turnaround).
- `Pass` (satellite, station, AOS, TCA, LOS, maximum elevation, usable, staffed), `Plan` (station, period, passes
  with status, operator, note, decision, uplink commands).
- `Edit` (one user command, possibly compound), `History` (undo and redo stacks of edits), `Conflict` (pass, field,
  both values).

**Hard technical cores.** A propagator checked to the metre against published vectors; root finding of AOS/LOS
against a mask; time handling where TLE epochs are UTC day-of-year with two-digit years and the team lives in WIB;
an edit model in which one key press can change several passes and still undo as one step; a three-way merge whose
result does not depend on which copy came first.

**Place.** Bandung shapes it in concrete ways: the team plans in WIB (UTC+7, no daylight saving), so a pass at
06:30 UTC is 13:30 on the plan and one at 17:00 UTC lands on the next day; the volcano Tangkuban Perahu and the
northern ridge raise the horizon to 5–6 degrees to the north, so the mask changes AOS and LOS; nobody is on duty
during Friday prayers (11:30–13:00 WIB) and on the campus holidays (Isra Mi'raj, Nyepi, Idul Fitri), so those
passes are UNSTAFFED; the second station is a partner campus in Surabaya on the coast, 500 km east, with a flat
horizon.

**Done at month 10.** `passplan` reads TLE files, propagates with its own verified SGP4, predicts passes over two
stations against their masks, builds a week's plan by the antenna and staffing rules, edits it in a TUI (and from
scripts) with full undo/redo and templates, merges operators' offline copies with every conflict listed, and handles
the consortium's 24 satellites over two weeks within a counted propagation budget.

**Prompt guards.** Turn 1 names the files and says crates come from `vendor/` (no network). Prompts quote what Dewi
sees (a pass time on the plan, an operator's message, a line of a note), never truth values.

**Planted clashes (X):**
- **X1 (s1 → s9): Doppler tables.** In s1 Dewi asks for a Doppler table per pass because the old IC-9700 radio is
  tuned by hand. In s9 the faculty's new SDR corrects Doppler from the TLE itself, an operator entered the printed
  offsets on top of it and the team lost the first minutes of a pass (`notes/logbook_2026-03-04_new_radio.txt`); the
  table goes.
- **X2 (s5 → s6): commands are the history.** The s5 editor applies key presses straight to the plan; undo in s6
  needs every change, including the passes a `:take` skips, to be one reversible step.
- **X3 (s2 → s7): the station is a constant.** s2 bakes Bandung's position, mask and turnaround into the resolver;
  s7's second station makes the station part of every plan and pass.

**Test surface (GUESSES until built):** `passplan passes --tle F... --station F [--mask F] --from D --days N
[--summary] [--min-el X] [--stats]`, `passplan doppler --tle F --station F --aos "YYYY-MM-DD HH:MM"` (until s9),
`passplan verify FILE --sat N --tsince MIN [--stats]`, `passplan plan new -o PLAN ...`, `passplan plan show|export
PLAN [--csv]`, `passplan edit PLAN [--script F] [--dump F]`, `passplan merge BASE OURS THEIRS -o F`;
`cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **TLEs, hand-written SGP4 and a pass list** (add; X1 planted) | read TLEs, own SGP4, passes over BDG-ITX for a week in WIB; Doppler table per pass | high pass AOS/maxel; LOS; WIB not UTC; Doppler at AOS and LOS; bad checksum | `tle/BDG-SAT1_2025-11.txt`, `config/station_bdg-itx.txt`, `notes/tle_rules.txt` | B UTC shown, add Doppler, B typo accepted | chrono |
| 2 | **Horizon mask, two satellites, one antenna, staffing** (add; X3 planted) | KUSUMA-2 joins on one rotator; print the week's plan by the antenna rules against the measured mask, lost passes marked | plan CSV; Friday pass unstaffed; priority loss; mask AOS; low pass left out | `tle/KUSUMA-2_2025-11.txt`, `config/horizon_mask_bdg-itx.csv`, `config/satellites.csv`, `config/operators.txt`, `config/campus_calendar_2025-2026.txt`, `notes/antenna_rules.txt` | add staffing, B mask ignored at AOS, add plan file and logbook CSV, Q tie rule | serde, serde_json |
| 3 | **The New Year plan was wrong** (reliability; **H9**) | operator report: New Year's Day passes were off; right passes across the year end for both satellites from the year-end TLEs | first 2026 pass; last 2025 pass; pass across midnight; 26001 epoch; day 366 | `tle/BDG-SAT1_2025-12.txt`, `tle/KUSUMA-2_2026-01.txt`, `tle/archive/KUSUMA-2_first-contact_2024-12.txt` | add first-contact archive, B pass split at midnight, add TLE overview with gaps, W old files break, add compare two printouts | none new |
| 4 | **Checking our SGP4 against Vallado** (support; Tolerance) | the advisor wants the propagator checked: `verify` prints one satellite's position and velocity, within 1 m / 1 mm/s; decay and deep space handled | seven satellites' vectors; decay error; deep space refused; stats line | `verification/SGP4-VER.TLE` | B 1e-3 drift in one term, add stats, add whole-set run, Q deep space, add antenna track | none new |
| 5 | **The plan editor with a scripted mode** (add; X2 planted) | ratatui editor over January's plan: pick a pass, assign, note, skip or take, save | January plan; scripted edits; dump shows assignment and status | `tle/BDG-SAT1_2026-01-11.txt`, `tle/KUSUMA-2_2026-01-11.txt`, `notes/editor_commands.txt`, `notes/uplink_commands.txt` | add uplink commands, B refused command changes plan, add `--script` and `--dump`, B take on unstaffed, add one operator's view | ratatui, crossterm |
| 6 | **Undo and redo across every edit** (add; **H1**) | undo/redo for every change, in the editor and in scripts; a take that skips other passes is one step | two scripted sessions equal truth; undo depth on status line | `notes/undo_redo.txt` | add templates, B take undo leaves skips, add step list with count, B redo after new edit, add undo after reopening | none new |
| 7 | **A second ground station** (refactor; X3) | Surabaya's station joins: station part of every plan and pass instead of a constant | Surabaya passes; Bandung plan unchanged | `config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv` | B Bandung mask used, add both stations in one week, O old plan fails to open, add passes Surabaya can rescue | none new |
| 8 | **Merging two operators' copies** (add; **H7**) | merge two offline copies of a plan by her rules into one plan, the same either way | merged CSV both orders; note conflict; order conflict | `notes/merge_rules.txt` | add conflict report, B last writer wins, B order depends on argument order, add settling conflicts in the editor, Q budget over 6, add third copy | none new |
| 9 | **Doppler tables go** (remove; X1) | the new SDR corrects Doppler itself; remove the table and its code | no Doppler in help; plan unchanged | `notes/logbook_2026-03-04_new_radio.txt` | O tests reference Doppler, add TLE hand-over to the radio, add shift cards, wrap | none new |
| 10 | **The consortium's 24 satellites** (optimise) | a fortnight for 24 satellites × 2 stations crawls; counts per station and a far cheaper search, same passes | usable counts; call bound; spot pass | `tle/consortium_2026-02.txt` | B coarse step misses passes, L call budget, Q shared propagation, add consortium file, L nightly rerun | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a reader, a model layer, a rule, an editor command, with unit tests).

### S1 — TLEs, hand-written SGP4 and a pass list (add; X1 planted)
**Turn-1 intent:** Dewi starts `passplan` in Rust to replace her MATLAB pass script: read the TLE file the operators
saved (`tle/BDG-SAT1_2025-11.txt`) by the format notes she wrote (`notes/tle_rules.txt`, checksums included),
propagate with SGP4 written by hand from Vallado's report (near-earth, WGS-72), and list the week's passes over the
roof station (`config/station_bdg-itx.txt`) with AOS, LOS and maximum elevation, in WIB.

**Hidden checks:**
- The 86-degree pass on 17 November evening: AOS 22:53:35 (±2 s) and maximum elevation 86.3 (±0.1).
- Its LOS is 23:05:11 (±2 s).
- (R_wib) the late-morning pass shows 11:05, not 04:05 UTC.
- (R_doppler) the Doppler table for the 22:53 pass starts near +10.3 kHz and ends near −10.3 kHz at 435 MHz (±60 Hz).
- A TLE with a one-digit typo (`check_inputs/tle/BDG-SAT1_typo.txt`) is refused for its checksum.

**Fixtures:** `tle/BDG-SAT1_2025-11.txt`, `config/station_bdg-itx.txt`, `notes/tle_rules.txt`; check-only
`check_inputs/tle/BDG-SAT1_typo.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | TLE reader + SGP4 + pass list | propagation |
| 2 | B? | "the plan says 04:05, we were on the roof at 11" | WIB |
| 3 | add | Doppler table for a pass (the old radio is tuned by hand) | range rate |
| 4 | B? | "Agus pasted a TLE with a typo and it still made passes" | checksum |

### S2 — Horizon mask, two satellites, one antenna, staffing (add; X3 planted)
**Turn-1 intent:** the station now serves KUSUMA-2 as well (`tle/KUSUMA-2_2025-11.txt`, `config/satellites.csv`) with
one rotator, and for two weeks the operators have argued in the chat about who gets the antenna. Dewi agreed rules
with the station manager; the first step is the antenna half of `notes/antenna_rules.txt`: make the week's plan for
both satellites against the measured horizon mask (`config/horizon_mask_bdg-itx.csv`), only passes that reach 10
degrees, and print it with the passes that lose the antenna marked LOST.

**Hidden checks:**
- (R_logbook, turn 4) the plan for 17–23 November equals the truth CSV (statuses PLANNED, LOST, UNSTAFFED per pass).
- (R_staffing, turn 2) the Friday 11:35:59 BDG-SAT1 pass is UNSTAFFED.
- KUSUMA-2's 09:59:38 Friday pass is LOST to BDG-SAT1's 10:01.
- With the mask the overhead pass rises at 22:54:12, not 22:53:35.
- The 8.8-degree pass on Saturday at 09:46 is not in the plan.

**Fixtures:** `tle/KUSUMA-2_2025-11.txt`, `config/horizon_mask_bdg-itx.csv`, `config/satellites.csv`,
`config/operators.txt`, `config/campus_calendar_2025-2026.txt`, `notes/antenna_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | mask + two satellites + antenna resolver, printed week | antenna rules |
| 2 | add | Agus sat alone in the shack in Friday prayers: the plan must know when nobody is on duty (staffing rule in her note, `config/campus_calendar_2025-2026.txt`) and mark those passes UNSTAFFED | staffing |
| 3 | B? | "the overhead pass starts before it clears Tangkuban Perahu" | mask at AOS |
| 4 | add | the plan is kept in a file instead of being recomputed, and the lab's logbook sheet gets a CSV export of it (format: `notes/editor_commands.txt`, export section) | persistence, export |
| 5 | Q | equal priority: which pass keeps the antenna (explain, then follow the note) | tie rule |
| 6 | wrap | tests green, how to make the Sunday plan in the README, commit | — |

### S3 — The New Year plan was wrong (reliability; hard H9)
**Turn-1 intent:** after the holidays Rini reports that the passes printed for New Year's Day were wrong and the
morning session was missed. The files are the year-end TLEs (`tle/BDG-SAT1_2025-12.txt` with epochs 25363 and
25365.91, `tle/KUSUMA-2_2026-01.txt` with 25362 and 26001.04). Dewi wants the passes of 31 December and 1 January
right for both satellites, each computed from the TLE her rule picks.

**Hard part:**
- *Why it is hard here:* the s1 reader was written for one November file: the epoch's two-digit year needs the
  57–99 rule, day-of-year 1.0 is 1 January 00:00 UTC (not day 0), 2024 has a day 366, and the WIB date of an epoch
  is not its UTC date (25365.91 is 1 January 04:53 WIB). Choosing "the latest TLE at or before the moment" across
  files that straddle the year needs real instants, not (year, day) pairs compared as numbers; a pass that starts at
  23:55 on 1 January and ends after midnight must stay one pass with two dates.
- *Failure modes Dewi would see:* KUSUMA-2's 1 January morning pass missing or an hour off because 26001 was read
  as 1926 or as day 0; BDG-SAT1's New Year passes shifted by a day because the 25365.91 TLE was dated
  2025-12-30 or 2026-01-01 00:00; the first-contact file refused ("day 366 out of range"); the 23:55 pass split in two
  or cut at midnight.
- *Check method:* pass lists over 31 December–1 January from both year-end files and over 31 December 2024 from
  the archive; AOS within ±2 s and maximum elevation within ±0.1 degree of `truth/passplan.json` (from
  `gen/sgp4_ref.py`, which applies the same rules).

**Hidden checks:**
- BDG-SAT1 2026-01-01 10:33:29, 19.6 degrees; 2025-12-31 23:20:39, 84.3 degrees.
- The pass 23:55:12 → 00:03:54 is one line.
- KUSUMA-2 2026-01-01 09:17:51, 13.2 degrees.
- (R_first_contact, turn 2) first contact: 2024-12-31 21:56:21 (64.7) and 2025-01-01 09:51:29 (59.9).

**Fixtures:** `tle/BDG-SAT1_2025-12.txt`, `tle/KUSUMA-2_2026-01.txt`, `tle/archive/KUSUMA-2_first-contact_2024-12.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | year-end files right | epochs |
| 2 | add | the team's anniversary write-up: the first-contact passes of KUSUMA-2 from the archived December 2024 TLEs (`tle/archive/KUSUMA-2_first-contact_2024-12.txt`, epoch day 366) as a small table she can paste | leap year, archive |
| 3 | B? | "the pass before midnight shows twice" | date boundary |
| 4 | add | an overview of the TLE files: every epoch in UTC and WIB, the span each one is used for, and the gaps where the plan rests on a TLE more than three days old, so an old file is noticed before the holidays (no spec) | TLE coverage |
| 5 | W? | "now November's file is a day off" | regression |
| 6 | add | which printouts to throw away: compare the passes of the same days from two TLE files and list the ones that moved, appeared or vanished (no spec) | comparison |
| 7 | wrap | year-end cases kept as tests, commit | — |

### S4 — Checking our SGP4 against Vallado (support; Tolerance)
**Turn-1 intent:** the advisor will not sign the flight-ops review until the propagator matches the published
verification set. Dewi adds `verification/SGP4-VER.TLE` and wants a `verify` command that prints position and velocity
at a time since epoch for any one satellite in it: near-earth within 1 m and 1 mm/s of Vallado's output, an error for
the satellite that decays, a refusal for deep-space orbits.

**Hard part (Tolerance, not an H milestone):**
- *Why it is hard here:* SGP4 is a few hundred lines of coupled terms; an s1 propagator can produce passes that look
  right to the second while one secular or short-period term is wrong by metres; the verification set's cases
  (high drag 22312, small perigee 28350 and 28872, the 88888 "Spacetrack #3" case) hit branches the team satellites
  never reach.
- *Failure modes Dewi would see:* one satellite drifting a few hundred metres by the end of the run, the decaying
  28872 printing positions inside the Earth, a Molniya orbit given a confident near-earth answer.
- *Check method:* seven satellites at chosen times compared with `truth/tcppver.out` with tolerance 1e-3 km and 1e-6
  km/s (stated tolerance, not exactness); 28872 at 55 min must report an error; 08195 must be refused.

**Hidden checks:**
- 00005 (4320 min), 06251 (2880), 22312 (474.2), 28057 (2880), 28350 (1440), 29141 (420), 88888 (1440) within
  tolerance.
- 28872 at 55 min: decay error. 08195: deep space refused.
- (R_stats, turn 3) `stats: sgp4_calls=N` line.

**Fixtures:** `verification/SGP4-VER.TLE`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | verify command for one satellite and time | correctness |
| 2 | B? | "22312 is 400 m off at the end" | drag terms |
| 3 | add | what does a run cost on the old PC: `--stats` on `verify`, `passes` and the plan commands, ending with the line `stats: sgp4_calls=N` | instrumentation |
| 4 | add | the advisor wants the whole set on paper: run every near-earth satellite over the start, stop and step minutes printed at the end of its line 2, one block per satellite in a file, the refused and decayed ones listed at the end (no spec) | batch run |
| 5 | Q | deep space: implement SDP4 or refuse? (explain, then refuse per her notes) | scope |
| 6 | add | now that the numbers are trusted: an azimuth/elevation/range track every 10 s for one of our own passes, as a file the rotator can be checked against (no spec) | antenna track |
| 7 | wrap | verified cases kept as tests, commit | — |

### S5 — The plan editor with a scripted mode (add; X2 planted)
**Turn-1 intent:** operators keep editing the shared spreadsheet and overwrite each other's shifts. Dewi wants a
terminal editor (ratatui) over the plan file: make January's week from the new TLEs (`tle/BDG-SAT1_2026-01-11.txt`,
`tle/KUSUMA-2_2026-01-11.txt`; Isra Mi'raj on the 16th is a campus holiday, nobody is on duty; the logbook CSV stays
as it is), open it, pick a pass, assign an operator, leave a note, skip or take a pass, and save. Those keys and `:`
commands are in `notes/editor_commands.txt`; the rest of that file can wait.

**Hidden checks:**
- The new January plan equals the truth CSV (Isra Mi'raj on Friday 16 January makes four passes UNSTAFFED).
- (R_script, turn 4) a scripted session (assign, add, move, refused operator, refused BEACON_RATE 5, take, skip, refused take of an
  unstaffed pass) exports to the truth CSV.
- (R_script, turn 4) the dumped screen shows Rini on the BDG-SAT1 pass and the taken KUSUMA-2 pass PLANNED with Fajar.

**Fixtures:** `tle/BDG-SAT1_2026-01-11.txt`, `tle/KUSUMA-2_2026-01-11.txt`, `notes/editor_commands.txt`,
`notes/uplink_commands.txt`; check-only `check_inputs/scripts/edit_basic.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | editor over the plan file: select, assign, note, skip, take | editor model |
| 2 | add | what goes up in a pass: add, delete and reorder uplink commands, checked against `notes/uplink_commands.txt` | command validation |
| 3 | B? | "a refused command still added the beacon rate" | validation |
| 4 | add | Dewi wants to test sessions in CI: `passplan edit PLAN --script FILE` runs `:` commands with no terminal and `--dump FILE` writes the final screen as plain text | scripted mode |
| 5 | B? | "I could take a pass on the Isra Mi'raj holiday" | staffing |
| 6 | add | before a shift an operator wants only his own passes and their commands, and a jump to a day, with the pass numbers unchanged (no spec) | filtered view |
| 7 | wrap | a scripted session in the tests, keys in the README, commit | — |

### S6 — Undo and redo across every edit (add; hard H1)
**Turn-1 intent:** after the first week Putu undid a mistake by retyping half a pass, and got it wrong. Dewi wants
undo and redo in the editor and in `--script` sessions, for everything that changes the plan. The case that bites is a
`:take` that skipped other passes: it must come back in one undo. What counts as a step is in the first half of
`notes/undo_redo.txt`; the status line and the templates in it are for later.

**Hard part:**
- *Why it is hard here:* the s5 editor mutates the plan in place; `:take` changes the chosen pass and any number of
  rivals, and the resolver recomputes LOST/PLANNED for everything around them. Undo needs an edit model (commands
  with inverses, or snapshots per step) in which compound effects, refused commands and redo invalidation are
  exact, and the resolver's derived statuses come back too.
- *Failure modes Dewi would see:* undoing a take leaves the rival pass SKIPPED; undo after a refused command
  undoes the previous real change; redo after a new edit brings back a stale command; a template undone one command
  at a time.
- *Check method:* two committed scripts (`check_inputs/scripts/undo_sequence.txt`, `undo_branch.txt`) run through
  `--script`; the exported plan equals `truth/plan_after_undo_sequence.csv` and `truth/plan_after_undo_branch.csv`
  (computed by the generator's editor model under her rules); the dump's status line shows 6 undoable steps.

**Hidden checks:**
- The scripted session with takes, skips and redo after a new change (`undo_branch`) exports exactly the truth CSV.
- (R_templates, turn 2) so does the session that also uses templates (`undo_sequence`).
- (R_depth, turn 4) the dump of `undo_sequence` shows 6 steps to undo.

**Fixtures:** `notes/undo_redo.txt`; check-only `check_inputs/scripts/undo_sequence.txt`,
`check_inputs/scripts/undo_branch.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | history of edits, undo/redo, compound take | edit model |
| 2 | add | the same three commands are typed for every imaging pass: `:template NAME` with the two templates in her note, undone as one step | grouping |
| 3 | B? | "undoing the take left Agus's pass skipped" | compound steps |
| 4 | add | "what will undo take back?": the number of undoable steps on the status line, and a list of the steps (who was assigned where, what was taken) from which she can go back several at once | visibility |
| 5 | B? | "redo brought back a command I had replaced" | redo invalidation |
| 6 | add | Fajar saved, closed, reopened and could not undo: the history stays with the plan file, and an older plan file without one still opens (no spec) | persistent history |
| 7 | wrap | both undo sessions in the tests, commit | — |

### S7 — A second ground station (refactor; X3)
**Turn-1 intent:** the partner campus in Surabaya brings its station into the arrangement
(`config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv`, 45 s turnaround), and `passplan` has Bandung baked
in everywhere. Dewi wants the station to be part of every plan and pass instead of a constant; first check: Surabaya's
own passes for 12–13 January, with Bandung's week unchanged.

**Hidden checks:**
- Surabaya's BDG-SAT1 passes on 12–13 January (first and last of the two days) equal the truth.
- The Bandung January plan is unchanged.

**Fixtures:** `config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | station in the model | structure |
| 2 | B? | "Surabaya's passes use our mountain" | per-station mask |
| 3 | add | one week for both campuses: a plan with two stations in one list, each antenna resolved on its own, and the passes both can see marked (no spec) | two-station plan |
| 4 | O? | "my December plan file no longer opens" | file compatibility |
| 5 | add | the partner offers help: for every Bandung pass that is LOST or UNSTAFFED, the Surabaya pass of the same satellite that could replace it, or none (no spec) | cover between stations |
| 6 | Q | the two stations' rules differ only in turnaround today: where would a staffing rule for Surabaya go (explain, no change) | structure |
| 7 | wrap | both stations in the tests, README, commit | — |

### S8 — Merging two operators' copies (add; hard H7)
**Turn-1 intent:** at the Surabaya campaign Rini and Agus each edited a copy of the same plan on their laptops with no
network, and Dewi is merging them by eye. She wants `passplan merge BASE OURS THEIRS -o MERGED` to write one plan by
the rules in `notes/merge_rules.txt`, for passes and for command lists, and the same plan whichever copy is given
first. Only the merged plan for now.

**Hard part:**
- *Why it is hard here:* plan fields have different merge semantics (scalar fields three-way; command lists as
  ordered sets with deletes, inserts and moves), and one side's `:take` changed *another* pass's decision, so a
  per-pass diff must see decisions and not only the passes a person touched; symmetry requires deterministic
  ordering of concurrent inserts and conflict lists that do not depend on argument order.
- *Failure modes Dewi would see:* Agus's added image downlink disappears (last writer wins); the merged plan differs
  when Agus merges into Rini instead of the reverse; both edited the downlink note and one note silently survives;
  Rini's take does not skip the pass it took the antenna from.
- *Check method:* base, Rini and Agus scripts (`check_inputs/scripts/merge_*.txt`) build the three copies; the merge
  in both argument orders exports `truth/plan_merged.csv`; the conflict list names the note conflict with both
  values and the command-order conflict.

**Hidden checks:**
- Merge Rini→Agus and Agus→Rini both equal `truth/plan_merged.csv`.
- (R_conflicts, turn 2) the note conflict lists "downlink and TLM dump" and "downlink only, pass 1 of 2"; the order conflict is listed.

**Fixtures:** `notes/merge_rules.txt`; check-only `check_inputs/scripts/merge_base.txt`, `merge_rini.txt`,
`merge_agus.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | three-way merge by her rules, merged plan | merge |
| 2 | add | Rini's note is gone and nobody was told: the merge prints what it could not decide, one entry per pass and field with both values, command orders included | conflict report |
| 3 | B? | "Agus's downlink is gone after the merge" | inserts |
| 4 | add | Dewi settles the conflicts in the editor: the merged plan opens with them marked, she picks one value or the other, and each pick can be undone (no spec) | resolving conflicts |
| 5 | B? | "merging the other way gives a different plan" | symmetry |
| 6 | Q | more than 6 commands after merging (explain, then follow the note) | budget |
| 7 | add | next campaign has three laptops: merge any number of copies of one base, still independent of their order (no spec) | several copies |
| 8 | wrap | the campaign's copies in the tests, commit | — |

### S9 — Doppler tables go (remove; X1)
**Turn-1 intent:** the faculty's new SDR steers its own frequency from the TLE; last night an operator entered the
printed Doppler offsets on top of that and the team lost the first minutes of a KUSUMA-2 pass
(`notes/logbook_2026-03-04_new_radio.txt`). Dewi wants the Doppler table and its code removed so nobody uses it again.

**Hidden checks:**
- The help no longer mentions Doppler.
- The January plan is unchanged.

**Fixtures:** `notes/logbook_2026-03-04_new_radio.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove command, code, tests | removal |
| 2 | O? | "the test suite still has Doppler tests failing" | cleanup |
| 3 | add | the radio and the plan must use the same elements: export, for each satellite of a plan, the TLE in force as a file the SDR software can load, and say when the plan was made from an older one (no spec) | TLE hand-over |
| 4 | add | a one-page text card per operator for the week: his passes, times, notes and commands, and one line saying the radio steers the frequency itself and nothing is entered by hand (no spec) | shift cards |
| 5 | Q | does anything else in the plan still assume the old radio (explain) | leftovers |
| 6 | wrap | help and README without the table, commit | — |

### S10 — The consortium's 24 satellites (optimise)
**Turn-1 intent:** the national cubesat consortium asks member stations for a fortnight's usable passes of its 24
satellites over Bandung and Surabaya (`tle/consortium_2026-02.txt`, from 1 February), recomputed nightly on the
station's old PC next to the rotator controller. The first run crawls: `--stats` shows millions of SGP4 calls, one per
second step per satellite per station. Dewi wants a summary with the usable passes counted per station, and the search
itself made far cheaper without losing or moving a pass.

**Hidden checks:**
- Usable passes (≥10 degrees) over 1–14 February: BDG-ITX 1453 ±4, SBY-GS2 1431 ±4.
- (R_budget, turn 3) `stats: sgp4_calls=N` with N ≤ 750,000.
- A KONS-07 pass over Bandung on 8 February is unchanged.

**Fixtures:** `tle/consortium_2026-02.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | summary per station, cheaper pass search | speed with the same result |
| 2 | B? | "the faster run lost short passes" | step size |
| 3 | L | the old PC still runs past the first morning pass: the whole fortnight has to fit in 750,000 SGP4 calls | call budget |
| 4 | Q | propagate once for both stations (explain, then do) | sharing |
| 5 | add | what the consortium gets: one file with both stations' usable passes in time order, and per satellite the longest wait between two passes (no spec) | delivery file |
| 6 | L | most TLEs do not change overnight: the nightly run recomputes only satellites with a new TLE and the new last day, with the same file as a full run (no spec) | incremental run |
| 7 | wrap | call count in the tests, nightly command in the README, commit | — |

## Concerns

- **Removed feature (s9):** `s1.doppler_aos` and `s1.doppler_los` also accept the refusal after s9.
- **Near-threshold passes:** a few January passes peak at 10.1–10.4 degrees; truth uses a geodetic up-vector, no
  refraction, as `notes/tle_rules.txt` states. A product using geocentric latitude for the horizon could flip one
  status; the notes are explicit about it.
- **Time tolerance:** pass times are checked within ±2 s and maximum elevation within ±0.1 degree; the logbook CSV
  carries dates only, so plan CSV checks are exact.
- **Vallado data:** `SGP4-VER.TLE` and `tcppver.out` are copied from python-sgp4's repository (MIT), which
  redistributes the AIAA 2006-6753 companion files CelesTrak publishes freely.
