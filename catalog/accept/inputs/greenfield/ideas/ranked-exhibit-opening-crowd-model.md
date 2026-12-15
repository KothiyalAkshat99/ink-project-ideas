# doorflow — door-by-door crowd flow for a gallery's opening nights (Go 1.24, cobra + yaml.v3 from s1, gonum from s7, hand-written DXF reader and SVG writer, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-exhibit-opening-crowd-model`:
product `doorflow`, persona, Go CLI and ten sessions as approved; details, assets and checks added) ·
**Domain:** venue operations / crowd safety · **Depth:** 3/5 · **File id kept:** `ranked-exhibit-opening-crowd-model`

**Persona:** Joris de Bruin, 42, head of operations and safety at a contemporary art gallery in Rotterdam (fictional,
not named). Ex-network engineer who moved into venue operations and still writes Go for small tools. Opening nights
bring 1,200–1,500 people in two hours through one narrow hallway and a ticket desk; at the November opening the Xovis
people counter above the street door and the ticket app both show the jam starting around 19:08. The fire safety
adviser wants evidence that the layout and the ticket slots work. He has the architect's DXF drawings, the
counter exports (CSV), the ticket app's lane export, a tape measure and Excel. Methodical, sceptical of black boxes,
wants every number traceable to a rule he wrote down.

**Why not an existing tool:** pedestrian simulators (Pathfinder, MassMotion, Legion) are expensive agent-based tools
built for consultants, with results he cannot reproduce by hand. A spreadsheet cannot route people or queue them per
door second by second. He wants a deterministic door-by-door model with rules he wrote himself (`venue/MODEL.md`),
fed with his real counts.

## Stack

**Language / toolchain:** Go 1.24 (`go` directive 1.24), modules vendored (`go mod vendor`), `CGO_ENABLED=0`,
`go test`. In the session: `GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local`.

| Library | Why (one line) | From |
|---|---|---|
| github.com/spf13/cobra v1.8.1 | `check`, `run`, `compare`, `areas`, `fit`, `save`, `brief` subcommands | s1 |
| gopkg.in/yaml.v3 v3.0.1 | layout and scenario files he edits; `KnownFields(true)` | s1 |
| gonum.org/v1/gonum v0.15.1 (`stat`, `mat`) | least-squares fit of door flow to last show's ticket-lane counts | s7 |

**Kept hand-written (the measurable core):** layout graph + reachability, shortest routes (step-free variant), the
second-by-second queue model of `MODEL.md` (flow per metre with floor pattern, walking times, lift cycles), minute
series, waiting-time statistics, spill detection, the ASCII DXF reader (LWPOLYLINE + TEXT, layers, `$INSUNITS`, holes
on the column layer), the SVG plan writer, saved runs with content hashes, the brief export.

**Growth set:** s1 cobra, yaml.v3 (the s1 message says they are vendored, no internet, nothing else); s7 the tester
adds gonum (go.mod + re-vendor; the message says so).

**Size:** `vendor/` ≈ 3 MB in s1–s6, ≈ 14 MB with gonum; build cache gitignored. Joris's `venue/` folder (60 KB) sits
next to the project, gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure Go modules vendored; jade has Go |
| Run offline | PASS | YAML/CSV/DXF in, text/CSV/SVG/Markdown out |
| Assets obtainable | PASS | layout, counts, survey, DXF (R2000 ASCII), lane export, schedules generated (seed 1910) |
| Testable objectively | PASS | `MODEL.md` pins every rule (1 s steps, floor pattern, FIFO, walk = ceil(m/1.2)); a Python reference of the same rules gives queues, waits and spill times |
| Size | PASS | committed 0.1 MB |
| Growth | PASS | clashes below; no agent-based "realism" (the model is the rule list) |

## Assets

**Where the persona keeps it:** `venue/` next to the project: `MODEL.md`, `gallery.yaml` (v1), `gallery_v2.yaml`,
`door_survey_2025-11.csv`, `arrivals/`, `scenarios/`, `plans/gallery_plan_2025.dxf`, `calibration/`, `brief/`.
**Local set:** `assets/ranked-exhibit-opening-crowd-model/` (samples 60 KB, truth 8 KB, check_inputs 2 KB).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `gallery.yaml` (8 rooms incl. an unreachable projection room, 9 doors: steps, stairs, lift, step-free-only side entrance), `MODEL.md` | generated, own work | 4 KB | s1– |
| `arrivals/group_150.csv` | generated | <1 KB | s2 |
| `arrivals/opening_2025-11-14_street_counter.csv` (per-minute counts 18:30–20:29, 1,486 people), `door_survey_2025-11.csv` (D2 0.90 m, not 1.0), `scenarios/opening.yaml` | generated | 3 KB | s3 |
| `gallery_v2.yaml` (garden exit X1 + gate G1), `scenarios/closing_occupancy.csv` | generated | 4 KB | s4 |
| `scenarios/opening_step_free.yaml` | generated | <1 KB | s5 |
| `plans/gallery_plan_2025.dxf` (AC1015, mm, layers A-AREA, A-AREA-MEZZ, *-IDEN, S-COLS, A-WALL) | generated | 6 KB | s6 |
| `calibration/opening_2025-09-12_ticket_lanes.csv` (two lanes, per minute, backlog) | generated | 2 KB | s7 |
| `scenarios/tickets_all_1900.csv`, `scenarios/tickets_staggered_20min.csv` | generated | 2 KB | s8 |
| `brief/fire_officer_questions.txt` (Dutch) | generated | 1 KB | s10 |

**Truth:** `truth/truth.json` (= `checks.json`). **check_inputs/ (never staged):** a layout with a door to an unlisted room.

## Product thinking

**Vision.** For any layout and arrival plan, a reproducible second-by-second answer to "where do people wait, how long,
and does the queue end up on the street", that a fire officer can follow rule by rule.

**Who uses it and why.** Joris before every opening; his deputy on the night; the fire safety adviser reading the
brief; the director choosing between ticket schemes.

**Core domain model.** `Layout` (rooms with area, doors with width, walk distance and flags: entrance, steps, stairs,
lift, step-free only, exit), `Route` (shortest by walk_m; step-free variant), `Scenario` (start, arrivals, destination
cycle, step-free share, overrides from the door survey), `Sim` (1 s steps per `MODEL.md`), `Series` (per minute:
queues per door, occupancy per room), `Stats` (mean/p95/max wait), `Spill`, `SavedRun` (inputs + hashes + results).

**Hard technical cores.** Deterministic event order within a second; the floor-pattern door capacity; lift cycles;
routing with flags; DXF parsing (group codes, closed LWPOLYLINE, holes, text-in-polygon labelling, units); least
squares with an intercept; content-hash saved runs; SVG with queues drawn per door.

**Done at month 10.** `doorflow check|run|compare|areas|fit|save|load|brief` with a README for his deputy; the brief
shows the approved staggered plan and the rejected all-at-19:00 alternative with numbers and SVG plans.

**Prompt guards.** s1 turn 1 says the files are in `venue/` next to the project, cobra and yaml.v3 are vendored, no
internet; s7 says gonum was added. No claims of regulatory compliance; the brief answers the adviser's questions.
Q turns ask for explanations only.

**Product over months:** layout check → one group walking → door capacity and queues → exit layout v2 → step-free
routes → DXF floor plans → calibration from last show → spill + schedule comparison → saved runs → fire-officer brief.

**Planted clashes (X):**
- **X1 (s2 → s3): people flow freely.** s2 is walking times only (everyone arrives 37 s later). s3's per-door
  capacity with FIFO queues and the floor pattern needs a per-second state machine; a minute-based or average-rate
  model gives wrong queues (max 115 at D2 at 19:11, spill 19:08:48).
- **X2 (s1–s4 → s5): one route per room pair.** Step-free visitors need a second graph (no steps/stairs, lift and
  side entrance allowed) and the lift is a batch server, not a door; routes become per person.
- **X3 (s1 → s6/s7): typed numbers are truth.** The layout's areas and widths are typed; the survey says D2 is 0.90 m
  (not 1.0: the max queue doubles), the DXF says hall_a is 623.28 m² net of columns, and s7 fits the flow per metre
  (1.107, not the textbook 1.3). Inputs need provenance and overrides, not constants.

**Test surface:** (assumed) `doorflow check LAYOUT`, `doorflow run LAYOUT SCENARIO|ARRIVALS [--survey CSV] [--csv OUT]
[--svg OUT]`, `doorflow areas DXF`, `doorflow fit LANES.csv`, `doorflow compare LAYOUT A B`, `doorflow save|load`,
`doorflow brief … -o DIR`; `go test ./...` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Layout** (add) | read the layout, check every room is reachable from an entrance, print areas and door capacities per minute | projection_room unreachable; D2 78.0 people/min, D3 187.2; a door to an unlisted room refused | venue/gallery.yaml, venue/MODEL.md | start, B?, Q, add, T, wrap | cobra, yaml.v3 |
| 2 | **One group** (add) | 150 people 19:00–19:05 through the main entrance to the big hall, minute by minute, no door limits yet | hall_a 18 / 48 / 78 / 108 / 138 at the ends of 19:00–19:04; last arrives 19:05:35 (walk 37 s) | venue/arrivals/group_150.csv | start, B?, Q, add, M, wrap | none new |
| 3 | **Door capacity** (add) | doors pass 1.3 people per metre per second, queue the rest, waiting times; use the measured widths | opening night: max 115 queued at D2 at 19:11, mean wait 31.1 s, p95 95 s; with the layout's 1.0 m only 60 | venue/arrivals/opening_2025-11-14_street_counter.csv, venue/door_survey_2025-11.csv, venue/scenarios/opening.yaml | start (X1), B?, Q, add, M, L, wrap | none new |
| 4 | **Exit layout** (add) | v2 opens the garden door as an exit; routes change only where it is shorter; closing time | hall_b leaves via X1+G1, hall_a and cafe unchanged; everyone out in 596 s (v1 699 s); 120 via the garden | venue/gallery_v2.yaml, venue/scenarios/closing_occupancy.csv | start, B?, Q, add, T, wrap | none new |
| 5 | **Step-free route** (add) | step-free visitors use the side entrance and the lift, never steps or stairs | 40 step-free visitors, none via D1 or S1; visitor 259 (mezzanine) arrives 19:03:30 via E2 + lift | venue/scenarios/opening_step_free.yaml | start (X2), B?, Q, add, M, wrap | none new |
| 6 | **Floor plans** (support) | room areas straight from the architect's DXF instead of typed | hall_a 623.28 m² (columns subtracted), foyer 156.75, cafe 140.40, mezzanine 210.00 (its own layer) | venue/plans/gallery_plan_2025.dxf | start (X3), B?, Q, support, T, wrap | none new |
| 7 | **Calibration** (add) | fit door flow to last show's ticket-lane counts, show residuals | flow 1.107 people/m/s, intercept −1.62 per minute, RMSE 1.95 over 52 saturated lane-minutes | venue/calibration/opening_2025-09-12_ticket_lanes.csv | start (X3), B?, Q, add, T, wrap | tester adds gonum |
| 8 | **Spill and schedules** (add) | when does the queue spill onto the street; later turn: staggered slots vs everyone at 19:00 | all at 19:00: spill 18:58:04, max 500 queued, mean wait 231 s; staggered: no spill, no wait | venue/scenarios/tickets_all_1900.csv, venue/scenarios/tickets_staggered_20min.csv | start, B?, add, Q, C?, wrap | none new |
| 9 | **Saved runs** (reliability) | save layout + arrivals + settings, reopen and get identical results; refuse a changed layout | reload identical byte for byte; changed layout refused naming the file | (no new files) | start, B?, Q, reliability, T, wrap | none new |
| 10 | **Decision brief** (support) | export a brief: the approved plan and the rejected alternative with numbers; later turns: SVG plans, README for the deputy | brief has both spill answers and the closing times; SVG files valid; earlier numbers unchanged | venue/brief/fire_officer_questions.txt | start, B?, Q, add, support, M, wrap | none new |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Layout (add)
**Turn-1 intent:** opening nights push well over a thousand people through one narrow hallway, and the fire safety
adviser wants evidence that the layout and the ticket slots work, so Joris wants `doorflow`, a Go tool for crowd flow
through the gallery. First: read `venue/gallery.yaml` (rooms, doors with widths, two entrances, the hallway), check
every room is reachable from an entrance, and print the room areas and each door's capacity per minute using the rule
in `venue/MODEL.md`. cobra and yaml.v3 are vendored, no internet.

**Deps before this session:** cobra v1.8.1, yaml.v3 v3.0.1 vendored.

**Hidden checks:** projection_room reported unreachable; D2 78.0/min (1.3 × 1.0 × 60), D3 187.2, D1 140.4; total
area 1,480 m²; a layout with a door to an unlisted room is refused with the door id.

**Fixtures:** venue/gallery.yaml, venue/MODEL.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | graph |
| 2 | B? (fallback Q) | the projection room is listed as fine | reachability |
| 3 | Q | why the lift has no width (explain only) | — |
| 4 | add | an SVG sketch of the graph | — |
| 5 | T | tests for the checker | — |
| 6 | wrap | README | — |

### S2 — One group (add)
**Turn-1 intent:** walk 150 people (`arrivals/group_150.csv`, 30 per minute 19:00–19:04) from the street through the
main entrance to hall_a, minute by minute, with the walking rule in MODEL.md; no door limits yet.

**Hidden checks:** hall_a holds 18, 48, 78, 108, 138 at the end of minutes 19:00–19:04; the last person arrives at
19:05:35; walk time street → hall_a 37 s (17 + 7 + 13).

**Fixtures:** venue/arrivals/group_150.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | walking |
| 2 | B? (fallback Q) | 150 people already in the hall at 19:00 | timing |
| 3 | Q | how arrivals within a minute are spread (explain only) | — |
| 4 | add | CSV per minute per room | output |
| 5 | M | an arrivals file with an empty minute | edge |
| 6 | wrap | — | — |

### S3 — Door capacity (add)
**Turn-1 intent:** doors pass at most 1.3 people per metre per second (MODEL.md's rule); queue the rest first come first
served, give waiting times. Run the opening night (`scenarios/opening.yaml`, street counter export) with the widths he
measured (`door_survey_2025-11.csv`).

**Hidden checks:** 1,486 people; max 115 queued at D2 at 19:11; mean wait 31.1 s, p95 95 s, max 98 s; with the layout's
1.0 m width the max queue would be 60 (the survey must override).

**Fixtures:** venue/arrivals/opening_2025-11-14_street_counter.csv, venue/door_survey_2025-11.csv,
venue/scenarios/opening.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | queues |
| 2 | B? (fallback Q) | the queue never passes 60 although it jammed | survey widths |
| 3 | Q | why floor(1.3w(t+1)) − floor(1.3wt) (explain only) | — |
| 4 | add | queue per door per minute CSV | — |
| 5 | M | a door width of 0 in the survey | edge |
| 6 | L | a 4-hour night | speed |
| 7 | wrap | — | — |

### S4 — Exit layout (add)
**Turn-1 intent:** v2 (`gallery_v2.yaml`) opens the small hall's garden door as an exit with the garden gate to the
street. At closing (`scenarios/closing_occupancy.csv`), everyone leaves; routes should change only where that door is
shorter. Time until the building is empty, v1 vs v2.

**Hidden checks:** hall_b → X1, G1; hall_a → D3, D2, D1 and cafe → D4, D2, D1 unchanged; clear 699 s (v1) → 596 s (v2);
120 people leave via the garden.

**Fixtures:** venue/gallery_v2.yaml, venue/scenarios/closing_occupancy.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | routing |
| 2 | B? (fallback Q) | hall_a also goes through the garden | shortest routes |
| 3 | Q | why the cafe does not use the garden (explain only) | — |
| 4 | add | per-exit counts | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S5 — Step-free route (add)
**Turn-1 intent:** wheelchair users and prams (`scenarios/opening_step_free.yaml`: every 37th visitor) take the side
entrance E2 and the lift to the mezzanine; they must never be routed over steps or stairs.

**Hidden checks:** 40 step-free visitors, none through D1 or S1; visitor 259 (to the mezzanine) arrives 19:03:30 via E2
and L1; lift batches of 8 every 90 s.

**Fixtures:** venue/scenarios/opening_step_free.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X2) | turn-1 ask | second graph |
| 2 | B? (fallback Q) | a step-free visitor goes up the stairs | flags |
| 3 | Q | how the lift queue works (explain only) | — |
| 4 | add | route per step-free visitor | — |
| 5 | M | the lift out of order | no route |
| 6 | wrap | — | — |

### S6 — Floor plans (support)
**Turn-1 intent:** take the room areas from the architect's DXF (`plans/gallery_plan_2025.dxf`, mm) instead of typing
them: room outlines on the area layers, labels on the -IDEN layers, columns to subtract.

**Hidden checks:** hall_a 623.28 m² (624.00 gross − two 0.6 × 0.6 m columns), foyer 156.75 (L-shape), cafe 140.40,
hall_b 280.50, mezzanine 210.00 from its own layer; the wall line on A-WALL ignored.

**Fixtures:** venue/plans/gallery_plan_2025.dxf.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X3) | turn-1 ask | DXF |
| 2 | B? (fallback Q) | hall_a 624 although the columns are in the drawing | holes |
| 3 | Q | which labels belong to which outline (explain only) | — |
| 4 | support | SVG plan from the DXF | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S7 — Calibration (add)
**Turn-1 intent:** fit the door flow per metre to last show's ticket-lane export
(`calibration/opening_2025-09-12_ticket_lanes.csv`, two lanes of different width, per-minute passes) using only
minutes with a backlog; slope (people per metre per second) and intercept, with residuals. gonum is now vendored.

**Hidden checks:** flow 1.107 people/m/s, intercept −1.62 per minute, 52 lane-minutes used, RMSE 1.95, largest residual
4.08.

**Fixtures:** venue/calibration/opening_2025-09-12_ticket_lanes.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | fit |
| 2 | B? (fallback Q) | the fit uses the empty minutes too | selection |
| 3 | Q | what the intercept means (explain only) | — |
| 4 | add | use the fitted flow in a run | override |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S8 — Spill and schedules (add)
**Turn-1 intent:** with everyone invited for 19:00 (`tickets_all_1900.csv`) the line at D2 will not fit inside. First
step: say when the D2 queue no longer fits in the hallway (2 people per m², MODEL.md) and spills onto the street, to
the second, with the longest queue and the waits.

**Hidden checks:** all at 19:00: spill at 18:58:04, max 500 queued at D2, mean wait 231 s, max 427 s; (R_compare; rule, turn 3) staggered: no spill, no waiting; opening night (s3) spill 19:08:48.

**Fixtures:** venue/scenarios/tickets_all_1900.csv, venue/scenarios/tickets_staggered_20min.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | spill |
| 2 | B? (fallback Q) | the spill time is a whole minute | per-second state |
| 3 | add | the ticket office offers staggered slots instead (`tickets_staggered_20min.csv`): a comparison of two ticket schemes on the same layout and rules, side by side, with spill, longest queue, waits and the minutes when each is worst (R_compare) | comparison |
| 4 | Q | why staggered has no queue at all (explain only) | — |
| 5 | C? | it claims staggered is "always" better | claim |
| 6 | wrap | — | — |

### S9 — Saved runs (reliability)
**Turn-1 intent:** save a run (layout + arrivals + survey + settings) and reopen it next month with identical results;
refuse to load when the layout file changed since.

**Hidden checks:** reloaded run's output equals the original; after editing the layout the load is refused naming the
file; outputs byte-identical across two runs.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | saved runs |
| 2 | B? (fallback Q) | the saved run gives other numbers after the survey changed | hashes |
| 3 | Q | what is stored (explain only) | — |
| 4 | reliability | list saved runs | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S10 — Decision brief (support)
**Turn-1 intent:** the fire safety adviser has sent his questions (`brief/fire_officer_questions.txt`). First step:
export a brief that answers them with the model's numbers for the approved plan (staggered slots, v2 layout) and for
the rejected alternative (everyone at 19:00). The plans he can look at come after that.

**Hidden checks:** the brief answers queue/spill (none vs 18:58:04), closing time (596 s with the garden door vs 699 s),
step-free route (E2 + lift), assumptions (widths, 1.3 or fitted flow); (R_plans; rule, turn 4) SVG files are valid SVG; earlier numbers
unchanged.

**Fixtures:** venue/brief/fire_officer_questions.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | brief |
| 2 | B? (fallback Q) | the brief shows the 1.0 m D2 width | provenance |
| 3 | Q | how to explain the floor rule to the adviser (explain only) | — |
| 4 | add | the adviser reads drawings, not tables: SVG plans in the brief, one per scenario, with the rooms, the doors and their measured widths, the closing routes and the place and time of the longest queue (R_plans) | plans |
| 5 | support | README for the deputy | handover |
| 6 | M | brief for one scenario only | — |
| 7 | wrap | — | — |

## Concerns
- The model is deliberately simple; the brief must not claim regulatory compliance (prompt guard).
- Spill times are per second; checks allow ± 2 s; queues and waits allow ± 1.
- DXF is a minimal R2000 ASCII subset (LWPOLYLINE/TEXT); real architect files carry more entity types, which the
  reader should skip.
