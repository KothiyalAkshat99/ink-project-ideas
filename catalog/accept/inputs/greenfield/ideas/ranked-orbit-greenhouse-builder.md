# ringfarm — greenhouse level authoring and balancing tool for a ring-station builder game (Rust, serde + ron from s1, petgraph from s4, eframe/egui + egui_kittest + tiny-skia from s5, rand_chacha from s9, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal, reworked there from a vague game idea into an internal
balancing tool) · **Domain:** game design tooling / simulation · **Depth:** 3/5 · **Card id:**
`ranked-orbit-greenhouse-builder` (product name ringfarm)

**Persona:** Kasia Lindqvist, 33, systems designer at a fictional six-person studio in Malmö making a cosy
space-station builder in Rust (Bevy). She authors the greenhouse challenge levels: planters on a ring, crops with light
and water needs, a pipe network, an orbit schedule. Playtesters keep finding levels that became unsolvable after a
balance tweak, or trivially easy. The engine editor takes minutes to load; she wants a quick tool in the studio's
language whose code the gameplay programmer (Ola) can lift into the game. Uses Rust, RON level files, the crop sheet
(exported to `crops.ron`), git. Methodical, checks numbers against her own spreadsheet, says "the sheet says…".

**Why not an existing tool:** the game's editor has no batch simulation; a spreadsheet cannot route water through a
graph or run hundreds of seeded scenarios; generic max-flow tools know nothing of crops, light or goals.

## Stack

**Language / toolchain:** Rust 2021 (stable 1.80+), one crate `ringfarm` with a library (`level`, `crops`, `light`,
`water`, `score`, `disrupt`, `replay`, `render`, `editor`) and a binary; `cargo test --offline`. Crates come only from
`vendor/` (`cargo vendor`, source replacement in `.cargo/config.toml`). Argument parsing hand-written.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| serde 1.0.215 + ron 0.8.1 + serde_json 1.0.133 (MIT/Apache-2.0) | the game's RON levels, layouts, replays; JSON listings and state dumps | crate sources | s1 |
| petgraph 0.7.1 (MIT/Apache-2.0) | the pipe graph and its max flow | crate sources | s4 |
| eframe / egui 0.29.1, egui_kittest 0.29.1 (MIT/Apache-2.0) | the editor window and its headless tests (no wgpu) | crate sources | s5 |
| tiny-skia 0.11.4 (BSD-3-Clause) | ring picture to PNG without a GPU or display | crate sources | s5 |
| rand 0.8.5 + rand_chacha 0.3.1 (MIT/Apache-2.0) | seeded, platform-independent disruption draws | crate sources | s9 |

**Kept hand-written (the measurable core):** ring order and neighbours, the light simulation (sun angle, eclipse,
shadows), crop-priority water allocation on top of max flow, scoring against goals, orbit schema versions, disruption
runs, replay export.

**System:** none at build time (winit, xkbcommon, EGL/GLX are loaded with dlopen); a display only for the real
window, never in checks. **Size:** vendor ≈ 220 MB, target ≈ 1.8 GB (gitignored); fixtures 15 KB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | `cargo vendor` folder; jade has Rust/cargo |
| Run offline | PASS | RON in, text/JSON/PNG/RON out |
| Assets obtainable | PASS | hand-authored RON levels, crop table, two orbit schedules (one in a newer seconds-based schema), layouts, her light sheet, a disruption model, review cases, the loader's replay note |
| Testable objectively | PASS | every rule is stated in an ask and implemented in `check_inputs/ringsim.py` with exact fractions; tick boundaries are asserted to sit away from every cos = 0 and shadow edge; the s9 rate is an exact probability (enumeration of all 512 disruption states) checked with a 3σ band |
| GUI headless | PASS | egui_kittest drives the editor without a GPU; a script mode dumps state JSON; tiny-skia renders the PNG |
| Size | PASS | 15 KB |
| Growth | PASS | ring → crops → light → water → editor → closure → scoring → orbit schema → resilience → export |

## Assets

**Where the persona keeps it:** `levels/`, `balance/crops.ron`, `orbits/`, `sheets/`, `layouts/`, `disruptions/`,
`notes/`. **Local set:** `catalog/accept/inputs/greenfield/assets/ranked-orbit-greenhouse-builder/`. **Placement:**
`samples/<dir>/<file>` copied into the project as `<dir>/<file>` before the session that names it. **QA measurers
(never staged):** `check_inputs/pngstat.py` (ring picture), `replaycheck.py` (re-simulates a replay like the game's
loader, using `ringsim.py` and `ronlite.py`).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `levels/l03.ron` (6 sockets listed out of ring order, one airlock hatch, 9 pipes, J3 bottleneck) | hand-authored, CC0 | 2 KB | s1+ |
| `balance/crops.ron` (7 crops: water L/h, light need, yield, priority, cost) | hand-authored | 1 KB | s2+ |
| `orbits/orbit_leo.ron` (92 min, 1 min ticks, eclipse, docking-spine shadow), `sheets/light_check.csv` | hand-authored; sheet from the reference sim | 1 KB | s3 |
| `layouts/l03_kasia.ron` | hand-authored | 1 KB | s4–s6 |
| `levels/l07.ron` (8 sockets, solar-wing shadow, 13 pipes, 4 aged), `layouts/l07_a.ron`, `layouts/l07_b.ron` (same cost 460) | hand-authored | 3 KB | s7+ |
| `orbits/orbit_heo.ron` (schema 2: seconds; 720 min, 5 min ticks) | hand-authored | 1 KB | s8 |
| `disruptions/disruptions.ron`, `disruptions/review_cases.ron` (8 named cases) | hand-authored | 1 KB | s9 |
| `notes/replay_format.txt` (the game loader's replay shape and rules) | hand-written | 1 KB | s10 |
| truth `truth/ringfarm.json` | reference sim | 6 KB | hidden checks |

## Product thinking

**Vision.** Every greenhouse level that ships is solvable, balanced as intended, survives ordinary disruptions, and
carries a reference solution the game itself re-verifies.

**Who uses it and why.** Kasia authors and balances; Ola lifts the simulation code into the game and consumes the
replays; the producer asks "what if J2 is closed" and gets an answer in seconds.

**Core domain model.** `Level` (sockets, pipes, supply, goals, shadows), `Socket` (id, angle, kind), `Crop`, `Layout`,
`Orbit` (period, tick, eclipse, shadows; schema 1 minutes / schema 2 seconds), `LightReport`, `FlowReport`
(delivered per socket, unmet, full pipes), `Score` (yield, margin, parts, pass), `DisruptionModel`, `Scenario`,
`Replay`.

**Hard technical cores.** Ring adjacency independent of file order; tick-exact light with eclipse and wrapped shadow
arcs; lexicographic (priority) max flow, not just total max flow; units across orbit schemas; seeded scenario
generation that is reproducible; replay numbers that survive the loader's rounding; an egui editor that is testable
headless.

**Done at month 10.** All twelve greenhouse levels pass `ringfarm disrupt` before a playtest build; challenge replays
ship with the game; Ola reuses `water` and `light` in the game crate.

**Session-killer guards.** Turn 1 of every session: Kasia's files are in the folders above; crates only from
`vendor/`; no display (the editor is tested with egui_kittest and a script mode; pictures render with tiny-skia).
Each rule is stated where it first appears (ring order by angle; light: tick starts, `cos > 0`, eclipse and shadow
intervals half-open; water: crop priority then socket id, each socket served as fully as the pipes allow after the
earlier ones; score: the level's goals and weights). Numbers print with 2 decimals, scores with 3. Prompts quote what
Kasia sees (her sheet, a playtester's note, the producer's question), never truth.

**Planted clashes (X):**
- **X1 (s4 → s6/s9): one network vs changed networks.** The s4 router built for a fixed graph must accept closed
  junctions (s6) and halved pipes and a weaker pump (s9) without copies of the graph code.
- **X2 (s7 → s8): one orbit vs two schemas.** Scores proven on the low orbit must be recomputed on a seconds-based
  file; the ranking flips, and low-orbit numbers must not move.
- **X3 (s5 → s10): live editor numbers vs the loader's numbers.** What the editor shows, what `score` prints and what
  the replay states must be the same rounding of the same simulation.

**Test surface:** `ringfarm sockets L [--json]`, `ringfarm place L --crops C --put S=CROP…`, `ringfarm light L --orbit
O [--sheet CSV] [--trace S]`, `ringfarm flow L --crops C --layout Y [--closed J]`, `ringfarm render … --out PNG`,
`ringfarm editor … --script F --dump-state J`, `ringfarm score|compare …`, `ringfarm disrupt … --model M --runs N
--seed S [--cases F]`, `ringfarm export … --out REPLAY` (GUESSES until built); `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Ring model** (add) | load level 3 and list each socket with angle, kind and the two sockets beside it | 0: 5/1; 4: 3/5; hatch; ring order; JSON | `levels/l03.ron` | B file order, order, level check, JSON | serde, ron, serde_json |
| 2 | **Place crops** (add) | placement with totals | 11.5 L/h, 19 h; hatch refused; cost 130; unknown crop | `balance/crops.ron` | B hatch, cost, Q restrictions | none new |
| 3 | **Light cycle** (add) | light hours per socket | 6.00 / 10.17 / 12.00 / 3.13 / 2.09; trace; sheet diff | `orbits/orbit_leo.ron`, `sheets/light_check.csv` | B shadow, trace, diff | none new |
| 4 | **Water routing** (add, X1) | priority routing | basil 0.5, potato 5.5, tomatoes 7.5; 34/25/2.0; p3, p4 | `layouts/l03_kasia.ron` | B no priority, totals, bottleneck | petgraph |
| 5 | **Editor window** (add, X3) | egui editor, headless | soy on 2 → demand 31.0, potato 0; PNG; colours; hatch | no new files | B stale numbers, colours, hatch | eframe, egui_kittest, tiny-skia |
| 6 | **Closed junction** (support, X1) | J2 closed | tomato 0, potato 3.0, 0/1 untouched; loss by crop | no new files | B cuts too much, by crop, Q UI | none new |
| 7 | **Compare layouts** (add) | weighted scoring | B 0.703 > A 0.633; yields 17.92 / 16.40; 460 each; pass | `levels/l07.ron`, `layouts/l07_a.ron`, `layouts/l07_b.ron` | C "A yields more", breakdown, Q weights | none new |
| 8 | **New orbit** (add, X2) | seconds-based schema | 12.00 / 7.67 / 8.67 h; A 0.875 > B 0.798; 720 / 5 min | `orbits/orbit_heo.ron` | B 0 h, summary, O LEO moved | none new |
| 9 | **Resilience** (optimise, X1) | 500 seeded scenarios | rate within 0.07 of 0.596; same seed; < 10 s; named cases | `disruptions/disruptions.ron`, `disruptions/review_cases.ron` | B seeding, cases, L speed | rand, rand_chacha |
| 10 | **Challenge export** (support, X3) | replay for the loader | accepted; score/deliveries match; 8 placements; same bytes; README | `notes/replay_format.txt` | B rounding, README, Q batch | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + cargo test); merge small neighbours.

### S1 — Ring model (add)
**Turn-1 intent:** playtesters keep finding greenhouse levels that became unsolvable or far too easy after a balance
tweak, and the engine editor takes minutes to load, so Kasia wants her own quick tool in Rust, `ringfarm`, to check
the levels she designs; Ola should be able to lift its code into the game. To start, it only has to understand one
level: load `levels/l03.ron` and list each socket with its angle, its kind and the two sockets it sits between. Crates
only from `vendor/` (serde, ron, serde_json); no internet.

**Hidden checks:** socket 0 between 5 and 1; socket 4 between 3 and 5 (file order would give 1 and 5); socket 2
between 1 and 3; socket 3 marked hatch; (R_ring_order, turn 3) printed 0…5 by angle; (R_json, turn 5) `--json` with neighbours.

**Fixtures:** `levels/l03.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | RON model |
| 2 | B? (fallback Q) | socket 4 neighbours from file order | ring order |
| 3 | add | print the sockets in the order they sit on the ring (R_ring_order) | order |
| 4 | add | `ringfarm check LEVEL`: name what cannot be right in a level file before anyone playtests it, such as a pipe to a junction or socket that does not exist, or two sockets at the same angle | broken levels (no spec) |
| 5 | add | the same listing as JSON, for Ola (R_json) | json |

### S2 — Place crops (add)
**Turn-1 intent:** read `balance/crops.ron`; put crops into sockets from the command line (`--put 2=lettuce`) and show
the placement with total light need (h/day), water demand (L/h), yield and cost.

**Hidden checks:** lettuce in 2 + tomato in 5: water 11.5, light 19; listing; (R_hatch_refused) basil in 3 refused;
(R_cost) 130; unknown crop no crash.

**Fixtures:** `balance/crops.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | totals |
| 2 | B? | basil in the hatch | kinds |
| 3 | add | cost | totals |
| 4 | Q | per-socket restrictions; explanation only | rules |

### S3 — Light cycle (add)
**Turn-1 intent:** simulate one low orbit (`orbits/orbit_leo.ron`): ticks at t = k × tick from 0; sun angle in the
ring frame = sun_phase + 360 × t / period; a socket is lit when not in eclipse (start ≤ t < end), cos(sun − socket
angle) > 0 and no shadow covers it (from ≤ sun < to, wrapping; socket listed). Light hours per day = lit ticks × tick ×
(1440 / period) / 60, 2 decimals. Must match `sheets/light_check.csv`.

**Hidden checks:** 0: 6.00, 1: 10.17, 2: 12.00, 4: 3.13, 5: 2.09; (R_per_tick) trace with eclipse; (R_sheet_diff)
no differences.

**Fixtures:** `orbits/orbit_leo.ron`, `sheets/light_check.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | light |
| 2 | B? | spine shadow ignored on 4 | shadow |
| 3 | add | per-tick trace | trace |
| 4 | add | sheet diff | diff |

### S4 — Water routing (add, X1)
**Turn-1 intent:** route water from the tank (supply) through the pipes to the planted sockets of
`layouts/l03_kasia.ron`; sockets are served in crop priority (1 first, ties by socket id), each getting as much as the
pipes allow after the earlier ones; one line per planted socket: socket, crop, demand, delivered (L/h, 2 decimals).
petgraph is in `vendor/`.

**Hidden checks:** S2 basil 2.50 → 0.50; S4 potato 5.50 → 5.50; S1, S5 tomato 7.50 → 7.50; S0 lettuce 4.00 → 4.00;
(R_totals) supply 34, delivered 25, unmet 2.0; (R_bottleneck) p3, p4 full; light unchanged.

**Fixtures:** `layouts/l03_kasia.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | max flow + priority |
| 2 | B? | basil full, potato short | priority |
| 3 | add | totals | reconcile |
| 4 | add | full pipes | bottleneck |

### S5 — Editor window (add, X3)
**Turn-1 intent:** an egui window: the ring as a circle with sockets, crops dragged from a palette into sockets,
numbers (demand, delivered per socket, totals) update; tests drive it with egui_kittest (no GPU); a script mode
(`drag CROP SOCKET` lines) applies drags headless and dumps the state JSON (per socket `socket`, `crop`, `demand_lph`,
`delivered_lph`; totals `water_demand_lph`, `delivered_lph`); `render` draws the ring to PNG with tiny-skia.

**Hidden checks:** after `drag soy 2`: socket 2 soy, `water_demand_lph` 31, potato `delivered_lph` 0; PNG with ring
drawn; (R_screenshot_hues) ≥ 3 crop colours; (R_hatch_drag) basil not on 3; routing unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | editor |
| 2 | B? | totals do not update | live numbers |
| 3 | add | crop colours | picture |
| 4 | add | hatch refuses a drop | rules |

### S6 — Closed junction (support, X1)
**Turn-1 intent:** the producer asks: J2 is closed for repair next playtest; which crops lose water and how much?
A closed junction loses every pipe touching it.

**Hidden checks:** S5 tomato 0; S4 potato 3.00; S0, S1 unchanged; (R_by_crop) tomato 7.5, potato 2.5, basil 0.5;
open network unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | closure |
| 2 | B? | socket 0 cut as well | scope |
| 3 | add | loss by crop | grouping |
| 4 | Q | in the editor; explanation only | UI |

### S7 — Compare layouts (add)
**Turn-1 intent:** `levels/l07.ron` and two layouts of the same cost; score = w_yield × min(1, yield / target) +
w_margin × clamp(margin / target margin), yield = Σ yield_kg × min(1, light / need) × delivered / demand, margin =
supply − delivered; with her weights (0.6 / 0.4) which layout better meets the goals? Scores 3 decimals.

**Hidden checks:** B 0.703 beats A 0.633 and is named; costs 460; B passes (≥ 0.70); (R_breakdown) yields 17.92 and
16.40; l03 routing unchanged.

**Fixtures:** `levels/l07.ron`, `layouts/l07_a.ron`, `layouts/l07_b.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | scoring |
| 2 | C? | "A yields more, so A" | weights |
| 3 | add | yield and margin parts | breakdown |
| 4 | Q | weights in the level file; explanation only | goals |

### S8 — New orbit (add, X2)
**Turn-1 intent:** the late-game rings use `orbits/orbit_heo.ron`, a newer schema with times in seconds; every result
uses one tick length and period internally; re-run light and the l07 comparison on it.

**Hidden checks:** l07 HEO socket 3 12.00, 1 7.67, 5 8.67; A 0.875, B 0.798; (R_orbit_summary) 720 min, 5 min; low
orbit unchanged.

**Fixtures:** `orbits/orbit_heo.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | schema |
| 2 | B? | 0 h everywhere | units |
| 3 | add | period and tick | summary |
| 4 | O? | LEO numbers moved | regression |

### S9 — Resilience (optimise, X1)
**Turn-1 intent:** `disruptions/disruptions.ron`: per scenario each junction closed with p, each aged pipe at half
capacity with p, the pump at a factor with p, all independent; 500 scenarios seeded (rand_chacha) against option B on
the low orbit; success = score ≥ pass score; print the rate as a fraction with 3 decimals; fast.

**Hidden checks:** rate within 0.07 of 0.596 (exact); same seed same bytes; ≤ 10 s; (R_cases) pump at 70 % and J1
closed fail, quiet orbit, J4 loop closed and cross-link aged pass; scores unchanged.

**Fixtures:** `disruptions/disruptions.ron`, `disruptions/review_cases.ron`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | sampling |
| 2 | B? | two seed-42 runs differ | seeding |
| 3 | add | named cases | cases |
| 4 | L | 500 runs take a minute | speed |

### S10 — Challenge export (support, X3)
**Turn-1 intent:** export level 7 with option B as reference solution on the low orbit in the shape of
`notes/replay_format.txt` (the game re-simulates and rejects mismatches); notes for the other designer.

**Hidden checks:** replaycheck verdict accept; score and deliveries match; 8 placements, goal_met true; same bytes
twice; (R_readme) README; score unchanged.

**Fixtures:** `notes/replay_format.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | 6-decimal score rejected | format |
| 3 | wrap | README | — |
| 4 | Q | batch export; explanation only | — |

## Concerns

- The s9 rate check accepts ±0.07 around the exact probability (3.2 σ for 500 draws): a correct implementation fails
  with probability ≈ 0.1 % for an unlucky seed; the persona can ask for another seed.
- The game framing could pull the writer toward "build a game"; every ask stays inside the tool.
- egui_kittest is used without its wgpu snapshot feature, so the picture check goes through the tiny-skia `render`
  path, not a screenshot of the egui frame.
- The scoring rewards water margin, so closing the J4 loop scores slightly higher than the quiet orbit (0.705 vs
  0.703); that quirk is in the truth and a natural design question for Kasia.
