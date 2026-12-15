# flipboot — an A/B boot policy for solar irrigation controllers, proved on a host simulator: power cuts at every write step, valves safe before flash writes, no swaps while the farm is watering, a boot-log flight recorder, signed images, header version 2, Ramadan legal time, staged rollouts (C, CMake, no web)

**Status:** next50 card #30 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #30 and audit_next50/rows_27_38.md: KEEP) ·
**Domain:** embedded firmware (bootloader and update policy) · **Depth:** 5/5 · **Platform:** C11 boot and update code
built for the host, with a host simulator of the controller's flash and host tools; no network, no HTTP, no browser ·
**Hard milestones:** H4@s3, H15@s5, H16@s7, H9@s9

**Persona:** Youssef Tazi, 41, he, Casablanca. Youssef is the firmware lead at Saqya Systems (fictional: fourteen
people in Ain Sebaa who design and build the CX-8, a solar-powered irrigation controller for drip and canal-fed farms;
about 2,000 units in the field, sold mostly through water-users' cooperatives in the Souss-Massa and the Gharb). He
studied electronics in Rabat, spent eight years writing motor-control firmware for an automotive supplier in
Tangier, and has shipped two bootloaders before. He knows C, flash erase and program granularity, linker scripts and
what a watchdog reset looks like on a scope; he reads French and Arabic field reports from the two technicians in
Kenitra and Agadir and writes his own notes in English. His weak spot is the one that bites bootloaders: he thinks in
terms of "write the image, then flip the flag", and treats a flag write as atomic; he also tends to trust the
length fields in a header because his own build server wrote them. Power cuts in the middle of a sector erase and
headers whose sizes overflow when added are exactly where his first designs break.

**Why this tool:** the CX-8 updates over the farm's cellular link. Two units came back from Chtouka in January with
nothing to boot after a brown-out at dusk, and a Gharb nursery block was flooded when an update left a valve open
during the night window. He wants the boot and update policy written as plain C that compiles both for the MCU and
for the host, and a host simulator of the flash so that every rule can be proved with scripts, including a power cut
at any write step, before a single unit is flashed.

**Why not MCUboot:** he looked at it seriously. MCUboot's swap modes copy images between slots and would move flash
during an irrigation window; it knows nothing of valves, which must be driven to a safe state before any flash write;
it has no idea of the farm's schedule block, so it cannot refuse to swap while water is moving; and it gives him
neither a per-unit flight recorder with a host decoder for returned units nor a staged rollout over a 2,000-unit
fleet. What he needs is a narrower policy around a plain A/B scheme, with Monocypher's Ed25519 for signatures.

**Place, concretely:** Morocco shapes the product in four ways. (1) Legal time is UTC+01:00 all year except during
Ramadan, when it goes back to UTC+00:00 on dates announced each year (in 2026, from 03:00 on 15 February to 02:00 on
22 March); schedules are in the farm's local time, so the boot code's idea of "now" must follow the change, including
local times that happen twice or never. (2) Irrigation runs at night and at dawn to save water and power, and canal
water comes in turns (the tour d'eau: a fixed weekly slot per farm on the Wednesday or Saturday evening); a swap must
never happen while water may be moving, nor in the 15 minutes the pump needs to prime. (3) Units are solar-powered
at remote farms and brown out at dusk in winter, so a power cut can land on any flash write. (4) Returned units come
back to the Casablanca workshop with French notes from the field technicians ("redémarre tout seul") and the boot log
is the only witness; the export-harvest calendar in the Souss decides when a region may not be touched by a rollout.

## Stack

**Language / toolchain:** C11 with GCC 13 on the host, CMake 3.28 and Ninja (all on jade). The boot and update core
(`src/core/`) is written against a small flash interface (erase sector, program page, read) and a valves/clock
interface, so the same files build for the MCU (not part of this project) and for the host. Host programs:
`fbsim` (the simulator: runs the core against a 1 MiB flash file from a script), `fbimg` (checks and shows images),
`fblog` (decodes boot-log dumps from returned units, s4) and `fbroll` (rollout planning, s10). Tests with CTest and
plain C test programs, plus script-driven simulator runs.

| Package | Why (one line) | From |
|---|---|---|
| Monocypher 4.0.2 (vendored source, CC0 or BSD-2) | SHA-512 and Ed25519 for image hashes and signatures, the same code as on the MCU | s1 (signatures used from s5) |

**Kept hand-written (the measurable core):** the boot control and its torn-write safety, the install and swap logic,
trial counting and rollback, the image parser and its refusal order for both header versions, the valves rule, the
schedule parser and window logic with legal-time changes, the boot-log ring and its decoder, the flash simulator with
its write-step counter and cut hook, and the rollout planner.

**Offline:** Monocypher's source is in vendor/ from s1 (fetched once by the persona from monocypher.org; the card
records URL, licence and sha256). No other code from outside; no package manager.

**Size:** a few hundred KB of build output; flash files are 1 MiB each.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | GCC 13, CMake, Ninja on jade; Monocypher vendored as source |
| Run offline | PASS | files in, files out; the simulator is driven by scripts from s1 |
| Assets obtainable | PASS | Monocypher 4.0.2 (CC0/BSD-2); the 2026 Morocco legal-time changes (as in the public-domain tz database); everything else generated by `gen/flipgen.py` (seeded, stdlib, pure-Python Ed25519 per RFC 8032) |
| Testable objectively | PASS | Youssef fixes the image formats, refusal codes and their order, the boot policy, the status line, the script steps, the log record and CSV, the schedule and legal-time rules and the rollout rules in his docs; truth comes from the reference model `gen/fbmodel.py`; the power-cut checks judge outcomes at every write step |
| Size | PASS | ≈ 1.2 MB staged at most per session; check inputs ≈ 6.5 MB |
| jade | PASS | gcc 13, cmake 3.28, ninja present; no system packages |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (his specs), `vendor/monocypher-4.0.2/`,
`releases/` (the released v1 images), `notes/` (field notes and reports), and from their sessions `schedules/`,
`returns/`, `keys/`, `releases-v2/`, `schedules-2026/`, `fleet/` and `rollout/`.

| File | What it is | First session |
|---|---|---|
| `docs/LAYOUT.md`, `docs/IMAGE-V1.md`, `docs/ERRORS.md`, `docs/BOOTPOLICY.md`, `docs/SIM.md` | flash layout, the v1 header, refusal codes and order, the boot policy and status line, the simulator's script steps and `--trace` / `--stats` | s1 |
| `vendor/monocypher-4.0.2/` (5 files) | Monocypher 4.0.2 source and licence | s1 |
| `releases/cx8-app-{1.4.2,1.5.0,1.5.1,1.6.0,1.6.1}.fbi` | the released application images (v1 header, signed with the 2025 key) | s1 |
| `docs/SCHEDULE.md`, `schedules/souss.sched`, `schedules/gharb.sched`, `notes/valves-gharb.txt` | the schedule block, two farms' schedules, the flooded nursery and the SMS request | s2 |
| `notes/brownouts.txt` | the bricked units and the power-cut test he wants | s3 |
| `docs/BOOTLOG.md`, `returns/CX8-*.bin` (10), `notes/retours-fevrier.txt` | the log record and decoder, ten returned units' ring dumps, the technicians' notes | s4 |
| `keys/fleet-2025.pub`, `notes/security-review.txt` | the fleet key and the tender's review | s5 |
| `notes/solar-budget.txt` | boot cost on battery and the target | s6 |
| `docs/IMAGE-V2.md`, `keys/fleet-2026.pub`, `releases-v2/` (2), `notes/board-c3.txt` | header version 2, the 2026 key, the first v2 releases, the C3 board | s7 |
| `notes/sms-retired.txt` | why SMS alerts go | s8 |
| `notes/ramadan-2025.txt`, `docs/LEGAL-TIME.md`, `schedules-2026/souss-ramadan-2026.sched` | the field report, the legal-time rules, a schedule with the 2026 changes | s9 |
| `docs/ROLLOUT.md`, `fleet/units.csv` (2,000 units), `rollout/cx8-app-2.1.0.conf` | the rollout rules, the fleet, the first rollout file | s10 |

Check-time only (`check_inputs/`, never staged): the `sim/` folder (simulator scripts for every session, the three
power-cut sweeps' set-up, cut and after scripts, images including broken ones, schedules, the reviewer-style hostile
corpora `hostile/` (36 v1 files) and `hostile2/` (24 v2 files)), a folder of images for `fbimg verify`, all releases,
a full 1 MiB flash file, and two rollout files (a pilot without a rest ring, a draft adding up to 110%). Truth
(`truth/`, never staged): script outputs, decoded logs and summaries, hostile codes, rollout plans and counts.

## Product thinking

**Vision.** Every rule of the boot policy is a property of the flash contents after any sequence of steps, including
a power cut at any write; the simulator runs the real core against a flash file so each rule can be proved by a
script, and the boot log makes every unit's history readable when it comes back.

**Who uses it.** Youssef and the second firmware engineer at their desks; the field technicians through `fblog` on
returned units; the fleet team through `fbroll`; the outside reviewer of the cooperatives' tender through `fbimg` and
the simulator.

**Core domain model.** `Flash` (sectors, erase/program/read, write-step counter, cut point, read/hash counters),
`BootControl` (two copies, sequence, active slot, state, trial count, pending slot, security counter, verified mark),
`ImageHeader` v1/v2 (sizes, version, counter, hardware ids, key id, TLVs, hash, signature), `Verdict` (code),
`Schedule` (offset, legal-time changes, windows), `LogRecord` / `Ring`, `Rollout` (salt, canaries, exclusions,
rings), `Unit` (id, farm, region, board, version).

**Hard technical cores.**
- Boot control and slot writes that leave a bootable unit after a power cut at any erase or page program (H4).
- An image parser that refuses every malformed or tampered file with the right code and never touches a pending
  update while doing so: size arithmetic, signature edge cases, the security counter (H15).
- A second header version with variable size, several boards, key ids and critical TLVs, while every v1 image keeps
  its exact behaviour (H16).
- Local-time windows over a legal-time table with a repeated and a skipped hour (H9).
- A log ring that survives torn records and erases, with a decoder that reads what is left.
- Boots that stay cheap on battery without skipping verification of a new image.

**Planted clashes (X).**
- **X1 (s1 → s3): flag flips vs torn writes.** s1's boot control is naturally one record rewritten in place; the
  power-cut sweep shows that any erase-then-program of a single copy can leave nothing valid.
- **X2 (s2 → s8): SMS alerts.** s2 adds an SMS on rollback at a cooperative's request; s8 takes it out (C3 has no
  modem, the alerts were noise, the boot log replaced them), while old scripts with a number must still run.
- **X3 (s1/s5 → s7): what a header is.** v1's fixed 256-byte header and implicit key are baked into the parser and the
  signature check; v2 makes size, boards and key variable and adds TLVs, and every v1 file must keep its code.
- **X4 (s2 → s9): a fixed offset.** s2's schedule takes `offset +01:00` as the whole truth about local time; Ramadan
  breaks it.

**Done at month 10.** The core boots A/B images with trial boots and rollback, survives a power cut at any write step,
drives valves safe before any flash write and never swaps during a window or its priming time (Ramadan included),
keeps a flight-recorder log that `fblog` decodes from a returned unit, verifies Ed25519-signed images with an
anti-rollback counter and refuses hostile ones with codes, accepts header version 2 next to version 1, boots cheaply
when nothing is pending, and `fbroll` plans staged rollouts for the fleet.

**Prompt guards.** Turn 1 of s1 says it is C with CMake and Ninja, that Monocypher is in vendor/ and nothing else may
be fetched, that there is no internet, and that his specs are in docs/. No prompt asks for a page, a service or a
browser; everything is command-line programs and files.

**Test surface.** `fbsim run --flash FILE --script SCRIPT [--trace] [--stats]` (script steps in docs/SIM.md:
provision, time, install, reboot, crash, confirm, status, from s2 schedule, window, sms; `install:` and status lines
on stdout; with `--trace` one `STEP` line per step, `FLASH ERASE|PROG` lines, `VALVES SAFE`, `SMS` lines; `--stats`
`write_steps= flash_reads= hash_bytes=`), `FB_CUT_AT=k` (s3: power cut at write step k, `POWER CUT at write step k`,
non-zero exit), `fbimg verify IMAGE --board B [--counter N]`, `fblog decode DUMP --csv OUT`, `fbroll plan --fleet F
--conf C --today D --csv OUT`. `ctest` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **The A/B policy on a simulated flash** (add) | — | one good update from start to finish in the simulator (rules 1 to 4 of the boot policy); later turns: rollback, image checks, `fbimg verify`, stats | update, rollback after 3 trial boots, E_BUSY, refusals change nothing, pending replaced, ping-pong; verify codes; write steps counted | docs/LAYOUT.md, docs/IMAGE-V1.md, docs/ERRORS.md, docs/BOOTPOLICY.md, docs/SIM.md, vendor/monocypher-4.0.2/, releases/ | Monocypher 4.0.2 (vendored) |
| 2 | **Valves and watering windows** (add) | — | valves safe before any flash write (trace with STEP lines); later turns: no swap in a watering window or its priming time, SMS on rollback | Souss week and Gharb past midnight windows; deferred swap; valves before every write; SMS line | docs/SCHEDULE.md, schedules/, notes/valves-gharb.txt | — |
| 3 | **Power cut at every write step** (add) | H4 | FB_CUT_AT=k cuts at write step k; every k of an update and of a rollback leaves a bootable unit | after every cut: old or new image only; the update and the rollback can finish; every k really cut | notes/brownouts.txt | — |
| 4 | **The flight recorder** (add) | — | `fblog decode` for returned units; later turns: the log ring in the boot core itself, the ten returns side by side | sim logs; 1,100-boot wrap; ten returned units incl. a torn erase and torn records; full-flash file | docs/BOOTLOG.md, returns/, notes/retours-fevrier.txt | — |
| 5 | **Signed updates for the tender** (support (the cooperatives' tender and its reviewer)) | H15 | Ed25519 signatures with the fleet key and the security counter, hostile images refused with codes; later turns: a report for the tender, his own hostile files from a release | 36 hostile files' codes; refusals keep the pending update; counter rules; releases verify; log of refusals | keys/fleet-2025.pub, notes/security-review.txt | — |
| 6 | **Cheap boots on battery** (optimise) | — | confirmed boots without payload hashing, new images still hashed; later turns: under 16 KiB of flash reads, the cost of each script step | flash_reads ≤ 320 KiB / 20 boots; hash_bytes ≤ 64 KiB; new image ≥ payload hashed; ring and cuts still right | notes/solar-budget.txt | — |
| 7 | **Header version 2 and the C3 board** (support (the C3 board and the 2026 key)) | H16 | v2 headers (size, boards, key id, TLVs) next to v1 | 24 v2 files' codes; v1 corpus unchanged; v1→v2 unit; C3 unit; releases verify | docs/IMAGE-V2.md, keys/fleet-2026.pub, releases-v2/, notes/board-c3.txt | — |
| 8 | **SMS alerts go** (remove) | — | remove SMS sending, old scripts still run; later turn: rollbacks from the boot logs as a list | no SMS line; setting says gone; rollback and log unchanged | notes/sms-retired.txt | — |
| 9 | **Ramadan legal time** (reliability (field report from Ramadan 2025)) | H9 | schedules with legal-time change lines, windows and guard follow them; later turns: a printed calendar of the windows, a check of schedule files | windows around both 2026 changes and mid-Ramadan; swaps at the right moments; fixed-offset schedules unchanged | notes/ramadan-2025.txt, docs/LEGAL-TIME.md, schedules-2026/ | — |
| 10 | **Staged rollout for 2,000 units** (add) | — | `fbroll plan` writes every unit's ring; later turns: the counts line, bad files refused, two plans compared | December plan and counts; February plan; pilot with held units; bad file refused with its line | docs/ROLLOUT.md, fleet/units.csv, rollout/ | — |

Shape: two adds build the policy and the farm rules (s1–s2); the bricked units bring the first hard beat (s3, power
cuts); the workshop's returns bring the log (s4); the tender brings signatures and a hostile reviewer (s5, support);
battery boots force an optimisation (s6); the C3 board and the new key force a second header version (s7, support);
SMS alerts planted in s2 go (s8, remove); a field report from last Ramadan exposes the fixed offset (s9, reliability);
the fleet's size brings staged rollouts (s10). Non-add beats: s5, s6, s7, s8, s9.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The A/B policy on a simulated flash (add)
**Turn-1 intent:** about 2,000 CX-8 irrigation controllers take updates over the cellular link, and an update must never leave one dead in a field, so Youssef is rewriting their boot and update policy in C11 (CMake, Ninja): one core that builds for the MCU and the host, proved with scripts on a simulated flash before any unit is touched. First slice is one good update from start to finish: rules 1 to 4 of docs/BOOTPOLICY.md on the flash of docs/LAYOUT.md, driven by `fbsim run --flash FILE --script SCRIPT` with the script steps and printed lines of docs/SIM.md and no options yet. The images in releases/ (docs/IMAGE-V1.md) can be taken as good for now. Monocypher 4.0.2 is in vendor/; offline.
**Deps:** Monocypher 4.0.2 (vendored source).
**Fixtures:** docs/LAYOUT.md, docs/IMAGE-V1.md, docs/ERRORS.md, docs/BOOTPOLICY.md, docs/SIM.md, vendor/monocypher-4.0.2/, releases/.
**Hidden checks:** six scripts' printed lines equal truth (update and confirm; E_BUSY while on trial; (R_rollback; rule, turn 3) rollback on the fourth boot and a ping-pong through four releases; (R_image_checks; rule, turn 5) five broken images refused with their codes and nothing pending; (R_replace_pending; rule, turn 4) a second install replacing the pending one, the newest wins); (R_fbimg; rule, turn 7) `fbimg verify` codes for eight images equal truth; (R_sim_stats; rule, turn 8) `--stats` counts between 150 and 5,000 write steps for a 49 KB update.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | core, simulator |
| 2 | B? | a reboot of a confirmed unit with nothing pending changed the state | policy |
| 3 | add | now the bad update: an image that boots but never confirms must not stay, rule 5 of docs/BOOTPOLICY.md (R_rollback) | trial count, rollback |
| 4 | add | a second install before the reboot: the newest one should win | pending replaced |
| 5 | add | stop trusting the image: every install is checked as docs/ERRORS.md says, in that order, prints the code, and a refused image changes nothing; signatures not yet (R_image_checks) | refusal codes |
| 6 | B? | an image a few bytes longer than its header says was accepted | E_SIZE |
| 7 | add | the workshop wants to check an image before it goes on a unit: `fbimg verify IMAGE --board B2` with the codes and order of docs/ERRORS.md, signatures not checked yet (R_fbimg) | image check |
| 8 | add | he wants to see how hard an update works the flash: `--stats` on the simulator as docs/SIM.md says (R_sim_stats) | counters |
| 9 | T | CTest tests that run his own scripts against expected status lines | tests |
| 10 | wrap | README: building, the simulator's steps, the codes | — |

### S2 — Valves and watering windows (add)
**Turn-1 intent:** a nursery in the Gharb was flooded because an update wrote flash while a valve stood open (notes/valves-gharb.txt). Start with the first rule in that note: before any flash write, the code that writes drives the valves closed and the pump off, every time. He wants to read it in the simulator's `--trace` output as docs/SIM.md describes it: a `STEP` line for every script step, and `VALVES SAFE` before the first `FLASH` line of a step.
**Fixtures:** docs/SCHEDULE.md, schedules/souss.sched, schedules/gharb.sched, notes/valves-gharb.txt.
**Hidden checks:** (R_windows; rule, turn 3) `window` over three and a half days of the Souss schedule and a night of the Gharb one equals truth; a deferred swap script equals truth; in the trace of an update (ungated) and of the deferred swap (R_windows) every step that writes flash shows VALVES SAFE before its first FLASH line; (R_sms; rule, turn 5) the SMS line appears on rollback (after s8: the setting says it has gone); a number stored does not change what boots.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | valves, windows |
| 2 | B? | confirm wrote the boot control without the valves line | valves rule everywhere |
| 3 | add | the note's second rule: a pending update is never swapped in while the farm may be watering, as docs/SCHEDULE.md says, with the script steps `schedule FILE` (the application writing the block) and `window` (prints `window=NAME` or `window=-`) (R_windows) | windows, guard, deferred swap |
| 4 | B? | the Wednesday canal turn stopped blocking at midnight | crossing midnight |
| 5 | add | the Chtouka cooperative's manager wants an SMS when a unit rolls back: a `sms NUMBER` step stores the number and the trace shows `SMS NUMBER ROLLBACK VERSION` when it happens (R_sms) | alerts |
| 6 | T | tests for the guard time edges (exactly 15 minutes before, the minute the window ends) | edges |
| 7 | wrap | README: schedule block and the rules | — |

### S3 — Power cut at every write step (add)
**Hard part:** the update and the trial/rollback bookkeeping must leave the unit bootable whichever erase or page
program is the last to happen. Youssef sees it fail as: the boot control says "slot B, trial" while slot B is half
erased (the flag was written before the image was complete, or the single control sector was being erased when the
power went); the trial count is lost or counted twice so a bad image is never rolled back or a good one is rolled
back; a torn control record is read as valid. The check runs the update (install, swap, confirm) and the rollback
(three crashes and a fourth boot) with a power cut at every write step k from 1 to the clean run's `write_steps`,
powers up again, and requires that the unit shows only the old or the new image and that the update and the rollback
can still finish.
**Turn-1 intent:** two units came back from Chtouka with nothing to boot after brown-outs at dusk (notes/brownouts.txt). He wants the simulator to cut the power at write step k when FB_CUT_AT=k is set (that write left half done, `POWER CUT at write step k` and a non-zero exit, the flash file keeping what was written), and the boot control and slot writes reworked so that whatever k is, the next power-up boots the old image or the new one, the trial count survives and a bad image is still rolled back (rule 5 of docs/BOOTPOLICY.md), and an interrupted install can simply be repeated. He will run every k of an update and of a rollback, up to the write count `--stats` reports.
**Fixtures:** notes/brownouts.txt.
**Hidden checks:** for every write step of an update (install 1.5.0, swap, confirm) the first status after power-up is 1.4.2 confirmed in A or 1.5.0 on trial/confirmed in B, and installing again ends on 1.5.0 confirmed; for every write step of a rollback the unit shows 1.4.2 confirmed or 1.5.1 on trial and four more crashes end on 1.4.2; every k up to the clean write count really cuts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | cut hook, torn-write-safe boot control |
| 2 | B? | a cut in the middle of erasing the control sector left both copies invalid | two copies |
| 3 | add | he wants the sweep as a command instead of a shell loop: give it a setup and a script, it cuts at every write step, powers up again and writes a table, per step what was being written (slot, boot control), what booted afterwards and whether the script could be finished, with any step that left nothing bootable at the top and a non-zero exit | sweep report (no spec) |
| 4 | B? | after a cut during the third trial boot the bad image got a fourth chance | trial count |
| 5 | add | at dusk the power goes five or six times in ten minutes (notes/brownouts.txt): the same guarantee when the recovery itself is cut, so the sweep takes a second cut during the next power-up, and an update that is interrupted again and again still ends with a bootable unit | repeated cuts (no spec) |
| 6 | L | which write steps of an update are the dangerous ones and why (explain only) | design |
| 7 | T | a CTest that sweeps every k of his own update script | sweep |
| 8 | wrap | README: the power-cut guarantees | — |

### S4 — The flight recorder (add)
**Turn-1 intent:** returned units come back with stories nobody can tell (notes/retours-fevrier.txt), but the ten in returns/ ran a back-ported boot code that kept a log in flash. First the tool that reads it: `fblog decode DUMP --csv OUT` as docs/BOOTLOG.md says, for the 32 KiB ring dump the workshop reads out with the probe and for a full 1 MiB flash file. His own boot core does not write this log yet; that comes after he can read one.
**Fixtures:** docs/BOOTLOG.md, returns/, notes/retours-fevrier.txt.
**Hidden checks:** (R_ring; rule, turn 2) the simulator's log after a busy day and after a rollback day decode to truth; 1,100 boots wrap the ring to 972 records from seq 129; ungated from turn 1: four returned units decode to truth (one died mid-erase, one with a torn last record, one wrapped with torn records); summaries for three; a full-flash file decodes from 0x13000; (rule, turn 3) torn records are counted, not fatal.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ring, decoder |
| 2 | add | now the boot core keeps the same log itself: the ring of docs/BOOTLOG.md, recording installs, refusals with their code, swaps, deferrals, rollbacks, boots and confirms, so that a simulated flash can be decoded like a returned unit (R_ring) | ring in the core |
| 3 | B? | the summary stopped at a torn record instead of counting it (R_torn_count) | torn count |
| 4 | B? | after a power cut mid-record the next boot reused the slot and the old half-record corrupted the new one | torn slot skipped |
| 5 | add | Hamid wants all the returns on one page before he opens a single CSV: for a folder of dumps, per unit the time the log covers, boots per day, rollbacks, refusals by code, swaps put off, torn records and the last thing it did | overview of a folder of dumps (no spec) |
| 6 | Q | what the Sidi Slimane unit did in its last week (read the decoded log, explain) | use |
| 7 | wrap | README: reading a returned unit | — |

### S5 — Signed updates for the tender (support (the cooperatives' tender and its reviewer))
**Hard part:** an image is attacker-controlled input to code that runs before anything else. Youssef sees it fail
as: a payload size near 4 GiB that wraps when added to the header size and passes the bounds check; a signature
with s not reduced mod L, or an R not on the curve, accepted by a hand-rolled check; a field edited after signing,
or an old validly signed release with a lower security counter, installed; a refused image that erased the update
already waiting in the other slot. The check replays a committed corpus of 36 malformed and tampered v1 files
through `fbimg verify` with the unit's counter and compares each code with truth, installs eight of them on a unit
with a good update pending and requires that update to still boot, and runs the counter rules through scripts.
**Turn-1 intent:** the Souss water-users' federation's tender asks for signed updates, no downgrades, and an outside reviewer's folder of hostile images (notes/security-review.txt). He wants Ed25519 signature checks with Monocypher and the fleet key keys/fleet-2025.pub built in, and the unit's security counter as that note describes it. `fbimg verify IMAGE --board B2 --counter N` and the install both apply the full order of docs/ERRORS.md, refusals go into the boot log with their code, and a refused image must never damage an update waiting in the other slot. He will throw his own hostile files at it of the kinds the reviewer listed.
**Fixtures:** keys/fleet-2025.pub, notes/security-review.txt.
**Hidden checks:** codes for 36 hostile v1 files equal truth (sizes that wrap, exactly full and one byte too big, trailing bytes, board, flipped/zeroed/foreign/non-canonical signatures, fields edited after signing, payload swapped, counters 2/3/9, combined faults taking the earlier code); eight hostile installs leave the pending 1.6.1 bootable and are logged with codes; counter script equals truth; all v1 releases verify; s1 sequences unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | signatures, counter, hostile files |
| 2 | B? | a file claiming 4 GiB of payload got past the size check | size arithmetic |
| 3 | add | the tender also asks for evidence: check a whole folder of images in one go and write a report he can hand over, per file its SHA-256, size, the header fields that could be read, the code and in one sentence why, with the key's fingerprint, the board and the counter it was checked against, and the same bytes when it is run again | evidence report (no spec) |
| 4 | B? | the counter went up when an image that later rolled back was installed | counter on confirm |
| 5 | add | he has no hostile files until the reviewer's day: a small tool that takes one good release and writes a folder of damaged copies, one for each kind in notes/security-review.txt that can be made without the private key, with a list of the code he expects for each | hostile file maker (no spec) |
| 6 | L | how he would argue to the reviewer that a refused image cannot touch the other slot (explain only) | design |
| 7 | T | tests built from his own hostile files | corpus |
| 8 | wrap | README: signing and the codes | — |

### S6 — Cheap boots on battery (optimise)
**Turn-1 intent:** units in the Haouz reboot at every dawn on battery and a confirmed boot takes almost two seconds (notes/solar-budget.txt). Most of it is hashing, so that first: a confirmed boot with nothing pending hashes no payload, under 64 KiB for twenty reboots in `--stats`, while a new image is still hashed in full at install and on its first trial boot. What boots may not change, power cuts included, and neither may the log.
**Fixtures:** notes/solar-budget.txt.
**Hidden checks:** hash_bytes ≤ 65,536 over twenty confirmed boots; (R_flash_reads; rule, turn 3) flash_reads ≤ 327,680 over the same boots; install plus first boot of 1.5.0 hashes at least its 49,664-byte payload; the 1,100-boot ring summary unchanged; the update power-cut sweep still boots old or new; the rollback script unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | boot cost |
| 2 | B? | a unit that had a rollback booted the old image without checking it again | verified mark per image |
| 3 | L | now the flash reads: a confirmed boot still reads the whole log ring to find its end; he wants the note's other figure too, at most 16 KiB per boot and under 320 KiB for twenty (R_flash_reads) | log end search |
| 4 | B? | after the ring wrapped the faster search put new records in the wrong sector | log end search |
| 5 | add | one total at the end of a run does not show where the battery goes: the simulator's counters per script step, and per boot what was read for what (boot control, headers, log, payload), with a budget he can set so that a run over it fails | cost per step, budget (no spec) |
| 6 | wrap | README: boot cost | — |

### S7 — Header version 2 and the C3 board (support (the C3 board and the 2026 key))
**Hard part:** the parser must accept a variable-size header with a board list, a key id and TLVs while every
version 1 file, good or hostile, keeps exactly its old verdict. Youssef sees it fail as: the v1 fixed offsets
(signature at 128, header size 256) leaking into v2 parsing; a TLV whose length runs past the header read out of
bounds or an unknown critical TLV ignored; the 2025 key accepted under key id 2; or v1 images refused once version 2
is known. The check replays 24 v2 files (header sizes, key ids, board lists, TLV faults, loader requirement) and the
s5 v1 corpus with the new build, and runs a unit from v1 releases to v2 ones, a C3 unit, and a v1 unit taking v2
hostile files.
**Turn-1 intent:** the C3 board ships in July and the 2026 key replaces the 2025 one for new builds (notes/board-c3.txt). He wants header version 2 of docs/IMAGE-V2.md in `fbimg verify`, the install and the boot (hardware ids, key ids with fleet-2026 from keys/, TLVs with the critical bit, a minimum boot-code version; this boot code is 1.1), and `provision IMAGE board=C3` in the simulator. Every version 1 image, released or hostile, must keep exactly its behaviour; releases-v2/ has the first two v2 releases.
**Fixtures:** docs/IMAGE-V2.md, keys/fleet-2026.pub, releases-v2/, notes/board-c3.txt.
**Hidden checks:** codes for 24 v2 files equal truth; the 36 v1 hostile codes unchanged; a unit taken through every v1 release then 2.0.0 and a failing 2.0.1 equals truth (and its log); a C3 unit refuses a B2-only release and an old-counter C3 image and takes 2.0.1; a v1 unit with a pending update refuses four v2 hostile files and takes one with an unknown optional TLV; every release verifies; the rollback power-cut sweep still ends on 1.4.2.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | v2 header next to v1 |
| 2 | B? | a TLV with a length past the header read beyond the buffer | TLV bounds |
| 3 | B? | an image signed with the 2025 key under key id 2 was accepted | key id |
| 4 | refactor | one header parser for both versions instead of two copies | structure |
| 5 | T | tests over the v1 and v2 hostile sets | corpora |
| 6 | wrap | README: header versions | — |

### S8 — SMS alerts go (remove)
**Turn-1 intent:** the SMS alerts from s2 go: the C3 has no GSM modem, the AT-command code is 6 KB in the boot path that keeps needing patches, and nobody read the alerts (notes/sms-retired.txt). Remove the sending everywhere. Old scripts with an `sms` line must still run; the step just says that SMS alerts have been removed.
**Fixtures:** notes/sms-retired.txt.
**Hidden checks:** a rollback with a stored number shows no SMS line; the `sms` step says the alerts have gone; what boots and the boot log are unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | B? | an old flash with a stored number still sent a message after the update | stored number ignored |
| 3 | add | the cooperative still wants to know which units gave up on an update, from the boot log this time: from a folder of dumps or flash files, a list of every rollback with unit, date, the version that failed, the one it went back to and how many trial boots it had, for a period he gives | rollback list from the logs (no spec) |
| 4 | add | the README and docs no longer mention SMS | docs |
| 5 | wrap | changelog entry | — |

### S9 — Ramadan legal time (reliability (field report from Ramadan 2025))
**Hard part:** windows are in local time and local time is not UTC plus a constant. Youssef sees it fail as: the
offset applied from the wrong instant so the night window is an hour off for all of Ramadan, as at Ait Melloul; the
02:30 window starting twice on the night clocks go back, or an hour late; on the night clocks go forward, the 02:30
window (whose start never happens) skipped altogether or started at 03:30; the 15-minute guard computed in local
minutes across the jump. The check asks `window` every 5 minutes over both 2026 change nights and every 10 minutes
over a mid-Ramadan night, runs swaps at chosen instants, and requires the fixed-offset results of s2 to be unchanged.
**Turn-1 intent:** a field report from Ramadan 2025 (notes/ramadan-2025.txt): units swapped at about 03:30 in the middle of the night drip window because they took legal time to be UTC+01:00 all year. Schedule files should carry the legal-time changes as `change UTC OFFSET` lines, and the watering windows (what the `window` step prints) and the guard follow them as docs/LEGAL-TIME.md says; schedules-2026/souss-ramadan-2026.sched has the 2026 dates. A schedule without change lines must mean exactly what it meant before.
**Fixtures:** notes/ramadan-2025.txt, docs/LEGAL-TIME.md, schedules-2026/souss-ramadan-2026.sched.
**Hidden checks:** `window` at 168 instants around 15 February, 168 around 22 March and 72 in mid-Ramadan equals truth; a swap script across 1 March, 15 February and 22 March equals truth (and its log's deferrals); the s2 week of the fixed-offset schedule unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | legal-time table |
| 2 | B? | on 22 March the night window never blocked | skipped start |
| 3 | add | the farm managers do not believe it until they see it: print a schedule as a calendar for any range of days, each window with start and end in legal time and in UTC, when swaps are blocked because of it, and a mark on the days when the clocks change and what that does to each window | window calendar (no spec) |
| 4 | B? | the dawn window was an hour off on the morning after the change | offset at the instant |
| 5 | add | someone has to type next year's change lines: check a schedule file before it goes to a unit and say with line numbers what looks wrong, changes out of order or that change nothing, a Ramadan change without the one back, dates already past, windows that overlap on a change night | schedule check (no spec) |
| 6 | T | tests for both change nights | edges |
| 7 | wrap | README: legal time and schedules | — |

### S10 — Staged rollout for 2,000 units (add)
**Turn-1 intent:** at 2,000 units a bad release means hundreds of farm visits, so releases go out in rings from now on. He wants `fbroll plan --fleet fleet/units.csv --conf FILE --today DATE --csv OUT`, which says for every unit which ring it is in: exclusions, canaries and percentage rings as docs/ROLLOUT.md defines them. rollout/cx8-app-2.1.0.conf is the first real one. For now he only needs the CSV, from a correct file.
**Fixtures:** docs/ROLLOUT.md, fleet/units.csv, rollout/cx8-app-2.1.0.conf.
**Hidden checks:** the 2.1.0 plan on 14 December and on 1 February equals truth (a canary in an excluded region stays excluded); (R_counts; rule, turn 3) counts lines equal truth; a pilot file without a rest ring leaves 835 units held; (R_bad_conf; rule, turn 4) a draft adding up to 110% is refused at line 8 with a non-zero exit.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rollout planner |
| 2 | B? | a canary at a Souss farm got the update during the harvest | exclusion wins |
| 3 | add | before he pushes he wants to see the size of it: the counts line docs/ROLLOUT.md describes, and per ring how many farms, regions and boards are in it, with a warning when one farm has all its units in the same ring (R_counts) | counts, summary |
| 4 | add | he typed a file whose rings add up to more than the whole fleet and got a plan anyway: bad files are refused as docs/ROLLOUT.md says, with the line, and nothing is written (R_bad_conf); and all the mistakes in a file at once, not one per run | refusal |
| 5 | add | after the harvest the Souss comes back in: compare two plans and say which units change ring, why (an exclusion ended, canaries changed, the fleet changed), and whether a unit that already has the release would be moved to a later ring | plan comparison (no spec) |
| 6 | Q | which farms are in ring 1 and why the same farms will not always be first | salt |
| 7 | wrap | README: rollouts | — |

## Concerns

- **Web:** none. Command-line programs and files; the simulator is script-driven from s1.
- **Real data:** Monocypher 4.0.2 (https://monocypher.org/download/monocypher-4.0.2.tar.gz, CC0-1.0 or BSD-2-Clause,
  tarball sha256 38d07179738c0c90677dba3ceb7a7b8496bcfea758ba1a53e803fed30ae0879c; five files copied unchanged). The
  2026 Morocco legal-time changes are public facts (the same instants as the public-domain IANA tz database's
  Africa/Casablanca rules). Everything else is generated: the company, cooperatives, farms, units, people and phone
  number are fictional; images carry pseudo-random payloads; signatures come from keys derived from fixed seeds whose
  private halves are never written.
- **Removal story:** SMS alerts go because the new board has no modem, the code cost space, and users found them noise
  while the boot log already does the job; not an incident.
- **Spec leniency:** the power-cut checks judge outcomes after each cut (old or new image, finishing possible), not
  write order or the number of write steps; the cut count only has to match the product's own `write_steps`. Logs are
  compared as ordered CSV; the s6 bounds are generous ranges.
- **Removed-feature specs:** s2's SMS check accepts the SMS line or a "removed" message from the `sms` step.
- **Model conventions** the checks depend on are all in Youssef's docs: the refusal order, the status line, what each
  step logs, ring erase-before-first-record, window guard and overlap naming, the legal-time rules for repeated and
  skipped local times, and the rollout order and rounding.
