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
| 2 | **Horizon mask, two satellites, one antenna, staffing** (add; X3 planted) | mask, KUSUMA-2, 60 s turnaround, priority, Friday prayers and holidays, 10-degree usable rule; plan file and logbook CSV | plan CSV; Friday pass unstaffed; priority loss; mask AOS; low pass left out | `tle/KUSUMA-2_2025-11.txt`, `config/horizon_mask_bdg-itx.csv`, `config/satellites.csv`, `config/operators.txt`, `config/campus_calendar_2025-2026.txt`, `notes/antenna_rules.txt` | B mask ignored at AOS, Q tie rule, add CSV | serde, serde_json |
| 3 | **The New Year plan was wrong** (reliability; **H9**) | operator report: New Year's Day passes were off; year-end TLEs and the archived 2024 first-contact TLE | first 2026 pass; last 2025 pass; pass across midnight; 26001 epoch; day 366 | `tle/BDG-SAT1_2025-12.txt`, `tle/KUSUMA-2_2026-01.txt`, `tle/archive/KUSUMA-2_first-contact_2024-12.txt` | B 1926, B day off by one, W old files break | none new |
| 4 | **Checking our SGP4 against Vallado** (support; Tolerance) | run the published verification set within 1 m / 1 mm/s; decay and deep-space handled; `--stats` | seven satellites' vectors; decay error; deep space refused; stats line | `verification/SGP4-VER.TLE` | B 1e-3 drift in one term, Q deep space, add stats | none new |
| 5 | **The plan editor with a scripted mode** (add; X2 planted) | ratatui editor; turn 1 also asks for `--script` and `--dump`; uplink commands, assign, take/skip, logbook export | January plan; scripted edits; dump shows assignment and status | `tle/BDG-SAT1_2026-01-11.txt`, `tle/KUSUMA-2_2026-01-11.txt`, `notes/editor_commands.txt`, `notes/uplink_commands.txt` | B refused command changes plan, add status line, B take on unstaffed | ratatui, crossterm |
| 6 | **Undo and redo across every edit** (add; **H1**) | undo/redo for all edits, compound take as one step, templates, refused commands no step | two scripted sessions equal truth; undo depth on status line | `notes/undo_redo.txt` | B take undo leaves skips, B redo after new edit, add templates | none new |
| 7 | **A second ground station** (refactor; X3) | Surabaya's station joins: station part of every plan; old plan files still open | Surabaya passes; Bandung plan unchanged | `config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv` | O old plan fails to open, B Bandung mask used | none new |
| 8 | **Merging two operators' copies** (add; **H7**) | merge base/ours/theirs by her rules; conflicts listed; same either way | merged CSV both orders; note conflict; order conflict | `notes/merge_rules.txt` | B last writer wins, B order depends on argument order, Q budget over 6 | none new |
| 9 | **Doppler tables go** (remove; X1) | new SDR corrects Doppler; remove the table and its code | no Doppler in help; plan unchanged | `notes/logbook_2026-03-04_new_radio.txt` | O tests reference Doppler, wrap | none new |
| 10 | **The consortium's 24 satellites** (optimise) | 24 satellites × 2 stations × 14 days within 750,000 SGP4 calls, same passes | usable counts; call bound; spot pass | `tle/consortium_2026-02.txt` | B coarse step misses passes, Q shared propagation | none new |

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
**Turn-1 intent:** the station serves KUSUMA-2 too (`tle/KUSUMA-2_2025-11.txt`, `config/satellites.csv`) with one
rotator; Dewi writes down the rules agreed with the station manager (`notes/antenna_rules.txt`): the measured mask
(`config/horizon_mask_bdg-itx.csv`), 60 s turnaround, BDG-SAT1 first, usable at 10 degrees, nobody on duty in Friday
prayers or on campus holidays (`config/campus_calendar_2025-2026.txt`); a plan file for the week and a logbook CSV
in the format the advisor's sheet takes (`notes/editor_commands.txt`, export section; `config/operators.txt`).

**Hidden checks:**
- The plan for 17–23 November equals the truth CSV (statuses PLANNED, LOST, UNSTAFFED per pass).
- The Friday 11:35:59 BDG-SAT1 pass is UNSTAFFED.
- KUSUMA-2's 09:59:38 Friday pass is LOST to BDG-SAT1's 10:01.
- With the mask the overhead pass rises at 22:54:12, not 22:53:35.
- The 8.8-degree pass on Saturday at 09:46 is not in the plan.

**Fixtures:** `tle/KUSUMA-2_2025-11.txt`, `config/horizon_mask_bdg-itx.csv`, `config/satellites.csv`,
`config/operators.txt`, `config/campus_calendar_2025-2026.txt`, `notes/antenna_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | mask + two satellites + resolver | rules |
| 2 | add | plan file and logbook CSV | persistence |
| 3 | B? | "the overhead pass starts before it clears Tangkuban Perahu" | mask at AOS |
| 4 | Q | equal priority: which pass keeps the antenna (explain, then follow the note) | tie rule |

### S3 — The New Year plan was wrong (reliability; hard H9)
**Turn-1 intent:** after the holidays Rini reports that the passes printed for New Year's Day were wrong and the
morning session was missed; the files are the year-end TLEs (`tle/BDG-SAT1_2025-12.txt` with epochs 25363 and
25365.91, `tle/KUSUMA-2_2026-01.txt` with 25362 and 26001.04) and, for the team's anniversary write-up, the archived
first-contact TLEs of KUSUMA-2 from December 2024 (`tle/archive/KUSUMA-2_first-contact_2024-12.txt`, epoch day
366). Dewi wants passes right across the year end for both satellites, the TLE chosen by her rule, and the
first-contact passes reproduced.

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
- First contact: 2024-12-31 21:56:21 (64.7) and 2025-01-01 09:51:29 (59.9).

**Fixtures:** `tle/BDG-SAT1_2025-12.txt`, `tle/KUSUMA-2_2026-01.txt`, `tle/archive/KUSUMA-2_first-contact_2024-12.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | year-end files right | epochs |
| 2 | B? | "the archive file says day 366 is invalid" | leap year |
| 3 | B? | "the pass before midnight shows twice" | date boundary |
| 4 | W? | "now November's file is a day off" | regression |

### S4 — Checking our SGP4 against Vallado (support; Tolerance)
**Turn-1 intent:** the advisor will not sign the flight-ops review until the propagator matches the published
verification set: Dewi adds `verification/SGP4-VER.TLE` and wants a `verify` command that prints position and
velocity at a time since epoch for any satellite in it, near-earth within 1 m and 1 mm/s of Vallado's output, the
decaying satellite reported as an error and deep-space orbits refused; and a `--stats` flag printing one line
exactly `stats: sgp4_calls=N`.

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
- (R_stats) `stats: sgp4_calls=N` line.

**Fixtures:** `verification/SGP4-VER.TLE`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | verify command + tolerance report | correctness |
| 2 | B? | "22312 is 400 m off at the end" | drag terms |
| 3 | add | `--stats` line | instrumentation |
| 4 | Q | deep space: implement SDP4 or refuse? (explain, then refuse per her notes) | scope |

### S5 — The plan editor with a scripted mode (add; X2 planted)
**Turn-1 intent:** operators keep editing the shared spreadsheet; Dewi wants a TUI editor (ratatui) over the plan
for January's week (`tle/BDG-SAT1_2026-01-11.txt`, `tle/KUSUMA-2_2026-01-11.txt`) with the keys and `:` commands in
`notes/editor_commands.txt`, the uplink vocabulary in `notes/uplink_commands.txt`, and from the start a scripted mode:
`passplan edit PLAN --script FILE` runs `:` commands with no terminal and `--dump FILE` writes the final screen as
plain text, so she can test sessions in CI.

**Hidden checks:**
- The new January plan equals the truth CSV (Isra Mi'raj on Friday 16 January makes four passes UNSTAFFED).
- A scripted session (assign, add, move, refused operator, refused BEACON_RATE 5, take, skip, refused take of an
  unstaffed pass) exports to the truth CSV.
- The dumped screen shows Rini on the BDG-SAT1 pass and the taken KUSUMA-2 pass PLANNED with Fajar.

**Fixtures:** `tle/BDG-SAT1_2026-01-11.txt`, `tle/KUSUMA-2_2026-01-11.txt`, `notes/editor_commands.txt`,
`notes/uplink_commands.txt`; check-only `check_inputs/scripts/edit_basic.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | editor + `--script` + `--dump` | editor model |
| 2 | B? | "a refused command still added the beacon rate" | validation |
| 3 | add | status line with the last error | feedback |
| 4 | B? | "I could take a pass on the Isra Mi'raj holiday" | staffing |

### S6 — Undo and redo across every edit (add; hard H1)
**Turn-1 intent:** after the first week Putu undid a mistake by retyping half a pass; Dewi writes how undo should
work (`notes/undo_redo.txt`): every change undoable, a `:take` that skips other passes is one step, templates add
several commands as one step, refused commands and selection are no step, a new change after undo drops redo, and
the status line shows how many steps can be undone.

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
- Both scripted sessions export exactly the truth CSVs.
- (R_depth) the dump of `undo_sequence` shows 6 steps to undo.

**Fixtures:** `notes/undo_redo.txt`; check-only `check_inputs/scripts/undo_sequence.txt`,
`check_inputs/scripts/undo_branch.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | history of edits, undo/redo | edit model |
| 2 | add | status line undo count | visibility |
| 3 | B? | "undoing the take left Agus's pass skipped" | compound steps |
| 4 | add | templates as one step | grouping |

### S7 — A second ground station (refactor; X3)
**Turn-1 intent:** the partner campus in Surabaya brings its station into the arrangement
(`config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv`, 45 s turnaround); Dewi wants the station to be part
of every plan and pass instead of a constant, with plan files from before still opening.

**Hidden checks:**
- Surabaya's BDG-SAT1 passes on 12–13 January (first and last of the two days) equal the truth.
- The Bandung January plan is unchanged.

**Fixtures:** `config/station_sby-gs2.txt`, `config/horizon_mask_sby-gs2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | station in the model | structure |
| 2 | O? | "my December plan file no longer opens" | file compatibility |
| 3 | B? | "Surabaya's passes use our mountain" | per-station mask |

### S8 — Merging two operators' copies (add; hard H7)
**Turn-1 intent:** at the Surabaya campaign Rini and Agus each edited a copy of the same plan on their laptops with
no network; Dewi writes the merge rules (`notes/merge_rules.txt`): BASE, OURS, THEIRS; one-sided changes taken,
equal changes taken, different changes kept at BASE and listed; command lists merged by deletions, insertions and
order; nothing lost silently; the same result whichever copy is "ours".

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
- The note conflict lists "downlink and TLM dump" and "downlink only, pass 1 of 2"; the order conflict is listed.

**Fixtures:** `notes/merge_rules.txt`; check-only `check_inputs/scripts/merge_base.txt`, `merge_rini.txt`,
`merge_agus.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | three-way merge by her rules | merge |
| 2 | B? | "Agus's downlink is gone after the merge" | inserts |
| 3 | B? | "merging the other way gives a different plan" | symmetry |
| 4 | Q | more than 6 commands after merging (explain, then follow the note) | budget |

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

### S10 — The consortium's 24 satellites (optimise)
**Turn-1 intent:** the national cubesat consortium asks member stations for a fortnight's usable passes of its 24
satellites over Bandung and Surabaya (`tle/consortium_2026-02.txt`), recomputed nightly on the station's old
PC next to the rotator controller; the first run crawls and `--stats` shows millions of SGP4 calls (one per second
step per satellite per station). Dewi wants the same passes within 750,000 calls.

**Hidden checks:**
- Usable passes (≥10 degrees) over 1–14 February: BDG-ITX 1453 ±4, SBY-GS2 1431 ±4.
- `stats: sgp4_calls=N` with N ≤ 750,000.
- A KONS-07 pass over Bandung on 8 February is unchanged.

**Fixtures:** `tle/consortium_2026-02.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | fewer propagations, same passes | efficiency |
| 2 | B? | "the faster run lost short passes" | step size |
| 3 | Q | propagate once for both stations (explain, then do) | sharing |

## Concerns

- **Removed feature (s9):** `s1.doppler_aos` and `s1.doppler_los` also accept the refusal after s9.
- **Near-threshold passes:** a few January passes peak at 10.1–10.4 degrees; truth uses a geodetic up-vector, no
  refraction, as `notes/tle_rules.txt` states. A product using geocentric latitude for the horizon could flip one
  status; the notes are explicit about it.
- **Time tolerance:** pass times are checked within ±2 s and maximum elevation within ±0.1 degree; the logbook CSV
  carries dates only, so plan CSV checks are exact.
- **Vallado data:** `SGP4-VER.TLE` and `tcppver.out` are copied from python-sgp4's repository (MIT), which
  redistributes the AIAA 2006-6753 companion files CelesTrak publishes freely.
