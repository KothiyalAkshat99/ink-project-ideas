# cuelite — an unattended lighting playback engine for a museum's foyer and facade: show files, a cue stack with exact crossfades, Art-Net output, sandboxed Lua effects from visiting designers, a schedule on Berlin's calendar and the district's light permit, an edit console with undo, a second show format, two stacks in one show (C with Lua 5.4 vendored as source, no web)

**Status:** next50 card #48 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #48 and audit_next50/rows_39_50.md:
REWORK, folded in: unattended-install twist, 44 Hz as a simulated clock, Art-Net facts with the Artistic Licence
credit, no live network in checks) ·
**Domain:** live entertainment / museum lighting · **Depth:** 5/5 · **Platform:** C program on a small Linux box in
the museum's cellar and on Jonas's laptop; files in, files out; DMX goes out as Art-Net over UDP 6454 in the building
only; no HTTP, no browser ·
**Hard milestones:** H11@s3, H12@s4, H1@s6, H16@s9

**Persona:** Jonas Brandt, 36, they, Berlin. Jonas is a lighting programmer: twelve years on desks for theatre and
touring, the last four mostly freelance for a museum of industrial culture in a converted boiler house in Moabit
(fictional, unnamed here), where they look after the permanent installation: the foyer, the main hall and the
lit brick facade that faces the canal. They program in C well enough to write their own tools (an Art-Net sniffer,
a DMX patch checker) and have read the Lua manual cover to cover because grandMA-style effect scripting is what
visiting designers expect. They know DMX, Art-Net, fades and patching better than anybody the museum could hire.
Their weak spots are a desk programmer's: they think of a frame as "about 23 ms", of a script as something a person
watches while it runs, and of a show file as something only they ever edit.

**Why this tool:** the installation runs unattended for months. The museum's old playback box was a Python prototype
Jonas wrote in a weekend; it drops frames, has no notion of the opening hours, and at the opening of the "Glut"
exhibition one guest designer's effect script froze the whole building. The museum lets guest designers bring Lua
effects for each exhibition, and nobody is in the building at 2 a.m. to press GO. What Jonas needs is a small,
dependable engine: show files under git, a cue stack with exact fades, Art-Net to the nodes, effects that cannot hurt
the show, a schedule that knows Berlin's holidays and the district's light permit, and a console with real undo.

**Why not an existing tool:** QLC+ (Apache-2.0) has cue lists, Art-Net and scripts, but it is a desktop application
with a GUI, its scripts are not sandboxed against a hostile loop or a 2 MB string, and its show files are not meant
to be diffed. OLA moves DMX but plays nothing. lightboard-rs is a programmer's experiment. The big consoles' Lua is
commercial and needs the console. An engine that is a command-line program with text show files, simulated-clock
rendering for testing, and a sandbox per effect is the gap.

**Place, concretely:** Berlin shapes the product in four ways. (1) Public holidays are Berlin's: International
Women's Day (8 March) is a holiday in Berlin and not in Brandenburg, and on holidays the museum opens 11:00-17:00 even
on its closed Mondays; Good Friday, Easter Monday, Ascension and Whit Monday move with Easter. (2) Local time is
CET/CEST: the 02:30 night look does not exist on the last Sunday of March and happens twice on the last Sunday of
October. (3) The district office's light permit caps the facade at 40 % of its installed output (102 of 255) between
22:00 and 06:00, whatever cue or guest effect runs. (4) The building runs European DMX/Art-Net practice: 44 frames
per second for a full universe, Art-Net nodes on a 2.x.x.x network, and the Artistic Licence credit on anything that
implements Art-Net.

## Stack

**Language / toolchain:** C11 with GCC 13 and make (on jade), Lua 5.4.7 vendored as source in third_party/ and built
into the engine with the same compiler (MIT licence; the official release tarball, src/ unchanged). The engine embeds
Lua through its C API (lua_newstate with its own allocator, lua_sethook, luaL_requiref for chosen libraries). Tests
are the project's own (a C test program and shell scripts over rendered frames); no test framework.

| Package | Why (one line) | From |
|---|---|---|
| Lua 5.4.7 (vendored source, third_party/lua-5.4.7) | the effect language the guest designers write in | s1 |

**Kept hand-written (the measurable core):** the show file parser and canonical writer, the patch, the cue stack and
the integer crossfade, the frame renderer and the simulated clock, the ArtDmx packet writer, the effect host (one Lua
state per effect, the out table, value rules), the sandbox (instruction budget, counting allocator, library
selection, stop rules), the counters, the Berlin calendar and CET/CEST rule (no tz database needed), the schedule and
the permit cap, the edit console with undo/redo, format 2 with 16-bit channels and palettes, stacks with HTP.

**Offline:** nothing to install: GCC, make and the vendored Lua source are all the build needs. No prompt asks to
install anything; no packages at any session.

**Size:** the engine is a few thousand lines; the vendored Lua is 1 MB of source; build output < 2 MB.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | GCC 13 and make on jade; Lua 5.4.7 source in the project from s1 |
| Run offline | PASS | `--clock sim` renders frames as fast as it can; Art-Net goes to a dump file in every check; no network |
| Assets obtainable | PASS | Lua 5.4.7 from lua.org (MIT, sha256 recorded); everything else generated by `gen/cuegen.py` (seeded) or hand-written by Jonas (docs, notes, effects, guest scripts); Art-Net facts from the public spec with the credit |
| Testable objectively | PASS | frames and packets are bytes compared by sha256; the crossfade is integer arithmetic; effect values follow fixed rules; truth from `gen/cuemodel.py` with `gen/luaref.c` running the real vendored Lua; counters judged against bounds |
| Size | PASS | ≈ 1.3 MB staged at most per session (s1 with the Lua source); check inputs and truth ≈ 0.4 MB |
| jade | PASS | GCC 13, make; no system packages |

## Assets

**Where the persona keeps it:** one folder: `docs/` (their specs), `notes/` (incident notes, letters, decisions),
`shows/` (show files, under git), `effects/` (the house effects), `guest/` (scripts from guest designers, as sent),
`scripts/` (control scripts for testing) and `third_party/` (the Lua source).

| File | What it is | First session |
|---|---|---|
| `docs/SHOW.md`, `docs/PLAYBACK.md`, `docs/ARTNET.md`, `shows/foyer.show`, `scripts/foyer-evening.txt`, `third_party/lua-5.4.7/`, `third_party/LUA-LICENSE.txt` | show format 1 and canonical form; stack, crossfade, render, log; ArtDmx; the foyer; an evening script; Lua 5.4.7 | s1 |
| `docs/EFFECTS.md`, `effects/` (wave, chase, breathe, flicker, comet, sparkle), `shows/hall.show`, `scripts/hall-rehearsal.txt` | the effect API; the house effects; the main hall | s2 |
| `docs/SANDBOX.md`, `notes/glut-opening.txt`, `guest/` (9 scripts and a README), `shows/glut.show`, `scripts/glut.txt` | limits and stop rules; the incident; the guest scripts | s3 |
| `docs/STATS.md`, `notes/pi-load.txt`, `shows/facade.show`, `scripts/facade-night.txt` | the counters; the load report and targets; the 96-bar facade | s4 |
| `docs/SCHEDULE.md`, `notes/opening-hours.txt`, `notes/permit-2026.txt`, `shows/museum.show` | schedule, holidays, CET/CEST, the cap; the hours; the permit | s5 |
| `docs/EDITING.md`, `notes/night-edit.txt` | the console commands and undo; the lost night | s6 |
| `notes/node-report.txt`, `shows/annex.show` | the installer's report; the annex patch | s7 |
| `notes/sd-card.txt` | why effects stop logging | s8 |
| `docs/SHOW2.md`, `notes/gallery-heads.txt`, `shows/gallery.show` | format 2; the moving heads; the gallery | s9 |
| `docs/STACKS.md`, `notes/one-engine.txt`, `shows/house.show` | stacks and HTP; one box for both; the house | s10 |

Check-time only (`check_inputs/`, never staged): copies of the shows and second shows per session (`foyer-b`,
`hall-b` with an effect that does not compile, `guest-b`, `facade-b`, `foyer-broken`, `future` in format 3), their
control scripts, copies of effects/ and guest/, and edit command files (1,500 random edits then undo-all, a mixed
edit/undo/redo/save file, hall edits, 400 edits on a second show). Truth (`truth/`, never staged): frame and packet
sha256s, sampled channel CSVs, logs (with and without effect prints), ArtDmx header CSVs, schedule listings, saved
shows and console answers, upgraded shows, and the s4 calibration (exact counts of an efficient and a naive host).

## Product thinking

**Vision.** The building's lights are a pure function of the show file, the schedule and the clock: every frame can
be rendered on a laptop on a simulated clock and comes out byte for byte as the box in the cellar sends it, and no
guest script, tired edit at 2 a.m. or format change can break that.

**Who uses it.** Jonas (programming, testing, the box), visiting designers (effects, edits on site), the museum's
technical director (the schedule, the permit), the installer of the Art-Net nodes, and nobody at night.

**Core domain model.** `Show` (format, universes, types, fixtures, groups, palettes, stacks, cues, schedule),
`Universe` (Port-Address), `FixtureType` (channels, widths), `Cue` (number, label, fade, entries, effects), `Stack`
(current cue, fade start values, effect activations), `Effect` (script, target, channel, params; one Lua state per
activation with budget and allocator), `Frame` (512 slots per universe), `ArtDmx`, `Event` (go / cap on / cap off at
an instant), `EditHistory` (undo and redo stacks).

**Hard technical cores.**
- A sandbox in which a hostile or careless script is stopped deterministically (instruction hook, counting
  allocator, own state, no escape through pcall) without changing any other frame (H11).
- Effects hosted so the Lua side does only the effects' own work per frame: compiled once, tables reused (H12).
- Undo and redo over every edit of a session, back to the original bytes (H1).
- A second show format that old shows, old scripts and old consoles survive unchanged (H16).
- Integer crossfades and a simulated clock that make every frame reproducible; Berlin's calendar and clock changes.

**Planted clashes (X).**
- **X1 (s1 → s4): one loop for everything.** s1's render loop calls the effect code inline; s2's API invites a fresh
  table and a fresh chunk per call; s4's facade makes that the box's whole CPU.
- **X2 (s2 → s3): trusting the script.** s2's effects are the house's own; nothing limits them until guest scripts
  arrive.
- **X3 (s2 → s8): print to the log.** s2 gives effects a print that writes to the log; the SD card dies of it.
- **X4 (s1 → s7): one universe address.** s1's universes are all on net 0 subnet 0, so a Port-Address that is only
  the universe number works until the annex.
- **X5 (s1 → s9): the show format.** format 1 has 8-bit levels only; moving heads need 16 bits, and old shows and
  the guest designers' editor must not notice.
- **X6 (s1 → s10): one stack.** commands, the log and the schedule assume a single cue stack.

**Done at month 10.** `cuelite` plays show files with exact crossfades and Art-Net, renders any stretch of a show on a
simulated clock for testing, runs guest effects in a sandbox that stops them without touching anything else, keeps
the Lua work per frame to what the effects need, follows Berlin's calendar and the permit, edits shows with full undo,
reads two show formats, and plays several stacks in one show.

**Prompt guards.** Turn 1 of s1 says it is C with the Lua 5.4.7 source in third_party/ (to be built in, no system
Lua), GCC and make only, no internet, and the specs are in docs/. No prompt asks for a page, a service or a browser;
the only network use is the live Art-Net output in the building, which no check uses.

**Test surface.** `cuelite render SHOW --frames N --clock sim --out FRAMES [--script FILE] [--log FILE] [--artnet
FILE] [--at INSTANT] [--stats]` (frames: 512 bytes per universe per frame; log lines as PLAYBACK/EFFECTS/SANDBOX/
STACKS say; `stats frames=N lua_instructions=I lua_allocs=A` on stderr from s4); `cuelite schedule SHOW --from D --to
D` (s5); `cuelite edit SHOW --script FILE` (answers `ok`/`error: ...`, SAVE writes the show; s6); `cuelite upgrade
SHOW --out NEW` (s9); show errors `error: FILE:LINE: message`, exit 2; `cuelite run SHOW --artnet-to ADDRESS`
(live, never checked).

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **Show files, the stack and Art-Net** (add) | — | show format 1, cue stack, integer crossfades, render on a simulated clock with scripts and a log, ArtDmx dump, live run | foyer frames and fades, scripts with GO during fades, BACK, GOTO, ignored commands; second show; packets and sequence wrap; broken show line | docs/SHOW.md, docs/PLAYBACK.md, docs/ARTNET.md, shows/foyer.show, scripts/foyer-evening.txt, third_party/lua-5.4.7/, third_party/LUA-LICENSE.txt | Lua 5.4.7 (vendored) |
| 2 | **Lua effects** (add) | — | effect lines, one state per effect, frame(t, out), value rules, print to the log, stop on error | hall frames and effect channels, logs with prints, an effect that does not compile | docs/EFFECTS.md, effects/, shows/hall.show, scripts/hall-rehearsal.txt | — |
| 3 | **Guest scripts cannot hurt the show** (add) | H11 | instruction budgets, counting allocator, own state per effect, library selection, stop rules that pcall cannot dodge | Glut and a second guest show: frames, stop frames and reasons, fallback to cue levels | docs/SANDBOX.md, notes/glut-opening.txt, guest/, shows/glut.show, scripts/glut.txt | — |
| 4 | **The facade box at 100 %** (optimise) | H12 | --stats counters; Lua work per frame down to the effects' own; same frames | facade frames; instructions ≤ 12M and allocations ≤ 40k over 4,400 frames, two shows | docs/STATS.md, notes/pi-load.txt, shows/facade.show, scripts/facade-night.txt | — |
| 5 | **Opening hours, holidays and the permit** (support (the museum office and the district's light permit)) | — | schedule section, Berlin holidays, CET/CEST rule, permit cap, `schedule` listing, render --at with restore after a restart | four listings; 8 March night with cap; spring and autumn changes; Monday restart | docs/SCHEDULE.md, notes/opening-hours.txt, notes/permit-2026.txt, shows/museum.show | — |
| 6 | **Undo on the console** (add) | H1 | edit console with SET/CLEAR/FADE/LABEL/COPY/DELETE, UNDO/REDO, SAVE in canonical form, a scripted mode | undo-all gives the original bytes; mixed edit/undo/redo; hall with effects; a second show | docs/EDITING.md, notes/night-edit.txt | — |
| 7 | **The annex nodes stay dark** (reliability (the installer's node report)) | — | Port-Address with subnet and net, sequence per universe, never 0 | annex packets and headers; hall packets | notes/node-report.txt, shows/annex.show | — |
| 8 | **Effects stop writing to the log** (remove) | — | print becomes a no-op; stop and cue lines stay | hall and guest logs without prints; frames unchanged | notes/sd-card.txt | — |
| 9 | **Moving heads and show format 2** (support (the new gallery's 16-bit heads)) | H16 | format 2: 16-bit channels, percent levels, palettes; upgrade; format 1 unchanged; format 3 refused | gallery frames and 16-bit values; upgraded files and their frames; old shows and scripts; v3 refused | docs/SHOW2.md, notes/gallery-heads.txt, shows/gallery.show | — |
| 10 | **One box for foyer and facade** (refactor (growth: two shows become one)) | — | stacks in one show, HTP, stack names in commands and the log, one-stack scripts unchanged | house frames, log, door channels; a script without stack names | docs/STACKS.md, notes/one-engine.txt, shows/house.show | — |

Shape: two adds build the engine and its effects (s1–s2); the guest-script incident brings the sandbox (s3, hard);
the facade box at 100 % forces the effect host to stop wasting work (s4, optimise, hard); the museum office and the
district permit bring the schedule (s5, support); a lost night of edits brings undo (s6, hard); the installer's node
report fixes the Art-Net addressing (s7, reliability); the SD card dies of effect prints planted in s2 (s8, remove);
the gallery's moving heads bring a second format that must not disturb the old one (s9, support, hard); one box for
two stacks forces the single-stack code apart (s10, refactor). Non-add beats: s4, s5, s7, s8, s9, s10.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Show files, the stack and Art-Net (add)
**Turn-1 intent:** wants a headless playback engine `cuelite` in C for the museum's permanent installation, replacing their weekend Python prototype: show files in format 1 as docs/SHOW.md says (patch, groups, cues as complete looks, errors as `error: FILE:LINE: message` with exit 2, the canonical form), a cue stack with GO/BACK/GOTO and the integer crossfade of docs/PLAYBACK.md, and ArtDmx exactly as docs/ARTNET.md says (with the Artistic Licence credit in the README). Because nobody can test at 44 frames a second by eye, Jonas tests everything with `cuelite render SHOW --frames N --clock sim --out FRAMES [--script FILE] [--log FILE] [--artnet FILE]`: frames as raw bytes, control scripts of `@FRAME COMMAND` lines, the log lines of PLAYBACK.md, the packets dumped back to back; `cuelite run SHOW --artnet-to ADDRESS` is the live mode for the building. Lua 5.4.7's source is in third_party/ and is to be compiled into the engine from day one (effects come next); GCC and make only, no system Lua, no internet.
**Deps:** Lua 5.4.7 source (vendored in third_party/, MIT).
**Fixtures:** docs/SHOW.md, docs/PLAYBACK.md, docs/ARTNET.md, shows/foyer.show, scripts/foyer-evening.txt, third_party/lua-5.4.7/, third_party/LUA-LICENSE.txt.
**Hidden checks:** the foyer for 600 frames (one GO) and with the evening script (GO during a fade, BACK, GOTO 4.5, GO past the last cue, GOTO a missing cue) gives the truth's frames, F01/F09 channels on every frame and the log; a second foyer show with two universes and its own script gives the truth's frames and log; the ArtDmx dumps of both are byte for byte the truth's, and packets 250-261 show the sequence going 254, 255, 1; a show with an unknown fixture in cue 3 is refused naming line 34; the README carries the Art-Net credit.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, stack, fades, render, packets |
| 2 | B? | a fade from 0 to 255 over 2.5 s is at 127 where the old desk showed 128 | rounding half away from zero |
| 3 | B? | GO in the middle of the 10 s fade jumped back to the old cue's levels before fading | fade from current output |
| 4 | B? | the node logs a sequence jump after packet 255 | wrap to 1, never 0 |
| 5 | T | tests that render short shows and compare frames | tests |
| 6 | wrap | README: the format, the commands, the Art-Net credit | — |

### S2 — Lua effects (add)
**Turn-1 intent:** the house effects in effects/ go into cues as docs/EFFECTS.md says: `effect` lines, a fresh Lua state per effect each time its cue starts, the main chunk run once, `frame(t, out)` once per frame with t = frames since the cue started / 44 and out preset to the cue's levels, numbers clamped and rounded with floor(x + 0.5) and anything else leaving the cue level, effects as the crossfade's moving target, `print` writing `frame F effect NAME: TEXT` lines to the log, and a script that errors stopped with `frame F effect NAME stopped: error: MESSAGE` and its channels back on the cue's levels. Only the basic, string, table, math and utf8 libraries, without math.random. shows/hall.show and scripts/hall-rehearsal.txt are the hall.
**Fixtures:** docs/EFFECTS.md, effects/, shows/hall.show, scripts/hall-rehearsal.txt.
**Hidden checks:** the hall rehearsal (flicker on candles, wave, chase and breathe together, a fade out of effects, BACK restarting a cue's effects) gives the truth's frames, effect channels every 4th frame and log with the print lines; a second hall show with other parameters and an effect that does not compile gives the truth's frames and its stop line at the frame its cue starts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | effect host |
| 2 | B? | going back to the wave cue continued the chase where it had stopped | fresh state per start |
| 3 | B? | the breathe effect starts from 0 instead of the cue's level | out preset |
| 4 | B? | a designer's `out[i] = "200"` lit the fixture | numbers only |
| 5 | T | tests rendering each house effect on a small show | tests |
| 6 | wrap | README: writing an effect | — |

### S3 — Guest scripts cannot hurt the show (add)
**Hard part:** a guest script runs inside the engine and the engine has to stop it, deterministically, whatever it
does, without changing a single frame of anything else. Jonas sees it fail as: the whole render hanging on
`while not ready do end` (as at the Glut opening); a script that wraps its endless loop in `pcall` and keeps
running after the budget error; a 2 MB `string.rep` inside `pcall` swallowed so the script goes on; the wall wave
going flat because another effect replaced `math.sin` in a shared state; a stopped effect's fixtures freezing on its
last values instead of the cue's levels; a script stopped one frame late, or on a different frame on the laptop and
on the box. The check renders shows/glut.show and a second guest show on the simulated clock and compares the frames,
a channel of every group on every frame, and the stop lines (frame, effect, reason) with truth.
**Turn-1 intent:** after the Glut opening (notes/glut-opening.txt, the scripts in guest/ as sent), the engine must survive guest scripts as docs/SANDBOX.md says: each effect in its own Lua state with a counting allocator capped at 512 KiB, a count hook giving 500,000 instructions for the main chunk and 50,000 per frame call, no io/os/debug/package/load/require/collectgarbage, stop lines `frame F effect NAME stopped: instructions|memory|error: MESSAGE`, and pcall never letting a script past its budget or a refused allocation. Jonas tests it the way they test everything: render shows/glut.show with scripts/glut.txt on the simulated clock and read the log; every frame of the effects that behave must be what it would be without the bad ones.
**Fixtures:** docs/SANDBOX.md, notes/glut-opening.txt, guest/, shows/glut.show, scripts/glut.txt.
**Hidden checks:** the Glut show (aurora, tidy replacing math.sin, stuck, patient with a pcall-wrapped loop, greedy with a 2 MB string in pcall, shell calling os.execute, hoard with a 2-million-entry table, odd writing NaN, strings and out-of-range values, loader calling load, the house wave and breathe next to them) gives the truth's frames, one channel per group on every frame and stop lines (stuck at frame 111, greedy 322, patient 344, shell and hoard at 600, loader 732); a second show with the same scripts in other combinations likewise.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sandbox |
| 2 | B? | patient.lua still runs forever even though the hook fires | pcall cannot catch the stop |
| 3 | B? | after tidy.lua the wave in the next cue is flat | own state per effect |
| 4 | B? | greedy.lua is never stopped: its pcall gets false and it carries on | refused allocation stops it |
| 5 | L | why the budget is in instructions and not in milliseconds (explain only) | determinism |
| 6 | T | a test per guest script | tests |
| 7 | wrap | README: what guest designers may and may not do | — |

### S4 — The facade box at 100 % (optimise)
**Hard part:** the frames must stay exactly the same while the Lua side does only what the effects themselves need.
Jonas sees it fail as: the box at 100 % with the effects' main chunks (their 256-entry tables) rerun every frame; a
new `out` table and new strings built for every effect on every frame, so the collector runs constantly and the
facade stutters every few seconds; a faster engine that changed a frame because it skipped effects or cached values
it should not have. The check renders the facade night (96 bars on four universes, 4,400 frames on the simulated
clock) and a second facade show, compares the frames with truth and reads the product's own `--stats` counters
against the bounds of notes/pi-load.txt (an efficient host needs about 9.2 million instructions and 6,800
allocations; one that reloads chunks and builds tables per frame needs 26 million and 1.3 million).
**Turn-1 intent:** the facade (shows/facade.show) puts the box at 100 % (notes/pi-load.txt). Jonas wants the same frames with the Lua side doing only the effects' own work, and measures it the way docs/STATS.md says: `--stats` on render prints `stats frames=N lua_instructions=I lua_allocs=A` on stderr (instructions from the sandbox's count hook, allocations from the effects' allocators). Over scripts/facade-night.txt (4,400 frames on the simulated clock) the targets are at most 12,000,000 instructions and 40,000 allocations.
**Fixtures:** docs/STATS.md, notes/pi-load.txt, shows/facade.show, scripts/facade-night.txt.
**Hidden checks:** the facade night and a second facade show give the truth's frames; for each, --stats reports at most 12,000,000 Lua instructions and at most 40,000 allocations over the 4,400 frames.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | counters, effect host |
| 2 | B? | the counters say 0 instructions for a show with effects | the hook counts |
| 3 | B? | after the change, the comet on row 3 is one frame behind | same frames |
| 4 | L | where the allocations went (explain only) | design |
| 5 | wrap | README: the counters | — |

### S5 — Opening hours, holidays and the permit (support (the museum office and the district's light permit))
**Turn-1 intent:** nobody presses GO in the building: shows get a schedule section as docs/SCHEDULE.md says (at HH:MM DAYS go N, Berlin's public holidays including 8 March, CET/CEST with the missing and repeated hour, the permit cap on the facade from 22:00 to 06:00 at 102, notes/permit-2026.txt and notes/opening-hours.txt), `cuelite schedule SHOW --from D --to D` listing the events, and `render ... --at INSTANT` so Jonas can render any night on the simulated clock, starting the way the box does after a power cut. shows/museum.show has the museum's schedule.
**Fixtures:** docs/SCHEDULE.md, notes/opening-hours.txt, notes/permit-2026.txt, shows/museum.show.
**Hidden checks:** the listings for March 2026, October 2026, March-April 2027 and Christmas to New Year equal truth; from 21:59:50 on 8 March the frames, facade and foyer channels (cap at 102 from 22:00, the late look fading from uncapped values) and log equal truth; the night look fires at 03:00 CEST on 29 March (frame 88) and once at 02:30 on 25 October; after a restart on Monday 9 March at 09:00 the engine comes up in the night look.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | schedule, calendar, cap |
| 2 | B? | 8 March 2026 opened at 10:00 like any Sunday | holiday replaces weekday rules |
| 3 | B? | on 25 October the night look ran twice | repeated hour once |
| 4 | B? | after the cap the late look jumped instead of fading | fades from the stack's own values |
| 5 | T | tests for the Easter-based holidays of 2026 and 2027 | calendar |
| 6 | wrap | README: the schedule | — |

### S6 — Undo on the console (add)
**Hard part:** every edit must be undoable back to the start of the session, and undoing everything must give the
file back byte for byte. Jonas sees it fail as: undo that restores the cue but at the end of the list or with its
entries reordered; a deleted cue's effect lines gone after undo; redo still possible after a new edit; undo that
stops at the last SAVE; a refused command (cue 99 does not exist) counted as a step, so one undo too many takes back a
real edit; the saved file in a different number format (`fade 3.0`) so git shows a diff after undoing everything.
The check runs command files through the scripted console: 1,500 random edits then undo all and SAVE (the original
bytes), a mixed file with saves, 120 undos, redos and new edits (the truth's file and answers, and it renders as the
truth's), edits of the hall with effect lines, and 400 edits with 250 undos on a second show.
**Turn-1 intent:** after the night of 9 June (notes/night-edit.txt): `cuelite edit SHOW` as docs/EDITING.md says, with SET, CLEAR, FADE, LABEL, COPY, DELETE, UNDO, REDO and SAVE, `ok` or `error: ...` per command, SAVE writing the canonical form of docs/SHOW.md, undo back to the start of the session (at least 2,000 steps, across saves) and redo until a new edit. Jonas tests it with `cuelite edit SHOW --script FILE` (the same commands from a file): a few hundred random edits, then undo all the way, and the file must have an empty git diff.
**Fixtures:** docs/EDITING.md, notes/night-edit.txt.
**Hidden checks:** 1,500 random edits then 1,501 UNDOs and SAVE give the original foyer bytes and the truth's answers; the mixed file gives the truth's saved show, answers and frames; the hall edits (copy, delete and undo cues with effects) give the truth's show and answers; 400 edits and 250 undos on the second foyer show give the truth's file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | console, history |
| 2 | B? | undoing a DELETE put the cue back without its effect lines | whole-cue undo |
| 3 | B? | after undoing everything git shows `fade 3.0` instead of `fade 3` | canonical writer |
| 4 | B? | an UNDO after a refused command took back the edit before it | refused commands are not steps |
| 5 | T | a test with random edits and undo-all | property test |
| 6 | wrap | README: the console | — |

### S7 — The annex nodes stay dark (reliability (the installer's node report))
**Turn-1 intent:** the installer's report on the annex nodes (notes/node-report.txt, shows/annex.show): the new universes on subnet 1, net 1 and net 127 subnet 15 uni 15 get packets with the wrong Port-Address, the foyer node sees sequence jumps because one counter is shared, and sequence 0 shows up; ArtDmx must follow docs/ARTNET.md for every universe of the address space. Jonas checks it on the `--artnet` dump.
**Fixtures:** notes/node-report.txt, shows/annex.show.
**Hidden checks:** the annex packets for 600 frames are byte for byte the truth's, packets 1265-1289 (frames 253-257) show per-universe sequences wrapping to 1 and SubUni/Net 0/0, 16/0, 17/0, 2/1 and 255/127; the annex frames and the hall's packets equal truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | addressing, sequences |
| 2 | B? | D9 at the top of the address space gets net 0 | 15-bit Port-Address |
| 3 | T | tests for the packet header of every annex universe | tests |
| 4 | wrap | changelog entry | — |

### S8 — Effects stop writing to the log (remove)
**Turn-1 intent:** the facade box's SD card died of effect prints (notes/sd-card.txt): with the technical director, Jonas decided that effects no longer write to the log; `print` stays callable and does nothing, so guest scripts that call it keep working; cue lines and stop lines stay. The print logging goes from the code, the docs and the tests.
**Fixtures:** notes/sd-card.txt.
**Hidden checks:** the hall log and the second hall log have no print lines and keep cue and stop lines; the hall frames are unchanged; the Glut log keeps every stop line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | B? | the chase effect is now stopped with an error because print is nil | print stays callable |
| 3 | add | EFFECTS.md and the README no longer mention print logging | docs |
| 4 | wrap | changelog entry | — |

### S9 — Moving heads and show format 2 (support (the new gallery's 16-bit heads))
**Hard part:** a second show format that adds 16-bit channels, percent levels and palettes, while every format 1
show, every old script and the guest designers' format 1 editor go on exactly as before. Jonas sees it fail as: the
foyer playing a frame differently after the change because the fade now works on a percent scale; 50 % of a 16-bit
dimmer coming out as 32767; an edited format 1 show saved as format 2, which the guest editor cannot open; the
upgraded file playing differently from the original; a format 3 file from a newer box played half-understood. The
check renders the gallery (16-bit values every 5th frame), upgrades the foyer and the hall and compares the files and
the upgraded foyer's frames with the old truth, renders the old hall and the old evening script against their s1/s2
truths, and refuses a format 3 file.
**Turn-1 intent:** the new gallery's eight moving heads (notes/gallery-heads.txt, shows/gallery.show) need format 2 as docs/SHOW2.md says: 16-bit channels (`dim:16`, coarse then fine, fading in 16 bits), levels as `#N` or percent, palettes, effects on 16-bit channels with the 257 rule, format 3 refused. Every format 1 show must play exactly as before, the console saves a show in its own format, and `cuelite upgrade OLD --out NEW` writes a format 1 show as format 2. Jonas checks old shows by rendering them against frames from before the change.
**Fixtures:** docs/SHOW2.md, notes/gallery-heads.txt, shows/gallery.show.
**Hidden checks:** the gallery gives the truth's frames and 16-bit values (75 %, 33.3 %, 12.5 %, 0.1 %, palettes, the breathe effect on the 16-bit dimmer); the upgraded foyer and hall equal truth and the upgraded foyer plays the s1 frames; the format 1 hall and the old evening script give their s2 and s1 frames; a format 3 show is refused naming version 3.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | format 2, upgrade |
| 2 | B? | a slow 16-bit fade still steps at the bottom | 16-bit fades |
| 3 | B? | the guest editor cannot open the foyer after an edit | save in the show's own format |
| 4 | T | tests rendering every format 1 show against stored frames | old shows |
| 5 | wrap | README: format 2 and upgrading | — |

### S10 — One box for foyer and facade (refactor (growth: two shows become one))
**Turn-1 intent:** the museum wants one box (notes/one-engine.txt): a format 2 show may have several stacks as docs/STACKS.md says, playing independently on the same frames with HTP where they meet (the door), commands and the log with stack names, a command without a name going to the first stack, and everything written for one stack unchanged. shows/house.show has the foyer and facade stacks. The code assumes one stack in many places.
**Fixtures:** docs/STACKS.md, notes/one-engine.txt, shows/house.show.
**Hidden checks:** the house show with a two-stack script gives the truth's frames, log (stack names, GO at the last cue ignored) and door channels (the higher of the two stacks, each stack fading from its own values); a script without stack names drives the first stack, frames and log equal truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | stacks, HTP |
| 2 | B? | the facade's fade started from the foyer's door level | per-stack fade start |
| 3 | B? | the old foyer script now does nothing | default stack |
| 4 | refactor | one playback object per stack instead of globals | structure |
| 5 | wrap | README: stacks | — |

## Concerns

- **Web:** none. Command-line programs and files; the only network use is live Art-Net in the building (UDP 6454),
  never used by a check.
- **Real data:** none. Lua 5.4.7 is the official release (MIT, credit kept). Shows, scripts, edit files and truth are
  generated by `gen/cuegen.py`; docs, notes, house effects and guest scripts are hand-written for the card. The
  museum, its exhibitions, the district office and the installer are fictional and unnamed; Berlin's holidays,
  CET/CEST and the Art-Net packet layout are public facts.
- **Removal story:** print logging goes because the facade box's SD card died of guest effects printing every frame
  and nobody read the log; not a security or design decision.
- **Spec leniency:** frames and packets are compared by sha256 with samples as evidence; error messages are cut
  after `error` in logs and console answers; the s4 bounds are on the product's own counters (counting in steps of
  100 is allowed), not time; nothing depends on wall-clock speed or the network.
- **Removed-feature specs:** s2's hall logs and s3's guest logs accept the log with the effects' print lines (before
  s8) or without them (truth *_after_s8).
- **Model conventions** the checks depend on are all in Jonas's docs: the canonical form, the crossfade formula,
  the frame and log layout, the effect value rules and preset, the sandbox limits and stop rules, the counters, the
  calendar and clock rules, the event order, the console's answers, format 2's percent and 257 rules, HTP.
