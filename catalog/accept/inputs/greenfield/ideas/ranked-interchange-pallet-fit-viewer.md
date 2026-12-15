# palletplan — mixed-pallet stacking plans for multi-drop convenience deliveries, with a desktop viewer (C# / .NET 8, CsvHelper + xUnit from s1, Avalonia 11 + Avalonia.Headless.XUnit from s5, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal) · **Domain:** warehouse logistics / 3D packing ·
**Depth:** 3/5 · **Card id:** `ranked-interchange-pallet-fit-viewer` (product name palletplan)

**Persona:** Liam Doherty, 39, logistics engineer at a third-party logistics warehouse near Dublin (fictional) that
ships mixed pallets to convenience stores on multi-drop routes. Drivers complain that drop-2 cartons sit under drop-4
ones, and a pallet of bottled sauces collapsed last month. He writes C# for the WMS integration layer and has Visual
Studio and the internal NuGet feed. Uses the WMS order and SKU master exports (CSV), EUR pallets 1200 x 800 and UK
pallets 1200 x 1000, carton dimensions in mm, Excel load sheets, a Zebra label printer. Practical, used to arguing
with drivers and supervisors with numbers.

**Why not an existing tool:** the WMS builds pallets by pick sequence only; commercial load planners are for trucks and
containers, not for multi-drop roll-off pallets with crush rules; the team lead's sheet is paper.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK; `PalletPlan.sln` with `PalletPlan.Core` (master data, rules, planner,
checks, CoG, export), `PalletPlan.Cli` (`palletplan`), `PalletPlan.Viewer` (Avalonia, from s5) and `PalletPlan.Tests`
(xUnit + Avalonia.Headless.XUnit). NuGet restores only from `packages/`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| CsvHelper 33.0.1 (MS-PL / Apache-2.0) | WMS export (semicolons, CRLF), SKU master, plan and loader sheet CSV | `.nupkg` | s1 |
| xunit 2.9.2 + runner 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | `.nupkg` | s1 |
| Avalonia 11.2.1 + Themes.Fluent + Fonts.Inter + Skia (MIT) | the team lead's viewer | `.nupkg` | s5 |
| Avalonia.Headless.XUnit 11.2.1 (MIT) + SkiaSharp.NativeAssets.Linux 2.88.8 | render the window headless in tests and for checks | `.nupkg` | s5 |

**Kept hand-written (the measurable core):** case conversion, the planner (layers/columns, orientations, crush limits,
drop reachability, balance), the rule checker, CoG, strategy comparison, master-data diff, loader sheet export/import.

**System libraries:** libfontconfig1 (SkiaSharp runtime). **Size:** packages ≈ 120 MB, bin/obj ≈ 150 MB
(gitignored); fixtures 90 KB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 + local NuGet; Avalonia headless needs no display |
| Run offline | PASS | CSV/JSON in, CSV/PNG out |
| Assets obtainable | PASS | invented SKU master (23 SKUs on ISO 600 x 400 / 400 x 300 / 300 x 200 case modules, real-looking weights and crush limits), WMS exports, two pallet templates, an approved plan, SKU master v2 |
| Testable objectively | PASS | every rule is a geometric predicate on the plan CSV, measured by `check_inputs/plancheck.py`; a reference column packer proves each fixture can be planned under all rules (asserted at build time) and gives the pallet-count ceilings |
| Size | PASS | 90 KB |
| Growth | PASS | data → layers → upright → crush → viewer → drops → balance → strategies → bad data → loader sheet |

## Assets

**Where the persona keeps it:** `wms/` (order exports), `master/` (SKU master, `pallets.json`), `plans/`, `notes/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-interchange-pallet-fit-viewer/`. **Placement:**
`samples/<dir>/<file>` copied into the project as `<dir>/<file>` before the session that names it. **QA measurers
(never staged):** `check_inputs/plancheck.py` (rule counts for a plan CSV), `pngstat.py` (viewer frame: size, overlay,
hues).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `master/sku_master.csv` (23 SKUs: water, glass sauces/jam BOTTOM_ONLY, crisps 3 kg and eggs 5 kg top-load limits, a 1.7 m parasol) | generated, CC0 | 2 KB | s1+ |
| `master/pallets.json` (EUR 1200 x 800, deck 144, 1800 total, 750 kg; UK 1200 x 1000, deck 150, 900 kg) | generated | 1 KB | s1+ |
| `wms/orders_2026-05-12.csv` (6 stores, EA and CS lines, one split case) | seed 512 | 3 KB | s1, s2 |
| `wms/orders_2026-05-13.csv` (parasols; two UK-pallet stores) | seed 513 | 2 KB | s3 |
| `wms/orders_2026-05-14.csv` (route R11, 3 drops, fragile and glass SKUs) | seed 514 | 2 KB | s4, s5 |
| `wms/route_R12_2026-05-19.csv` (4 drops, 260 cartons) | seed 519 | 3 KB | s6, s7, s10 |
| `plans/cog_example_R12-06.csv`, `plans/R12_2026-05-12_approved.csv` | reference packer | 20 KB | s7, s9 |
| `wms/orders_week22.csv` (5 routes x 4 stores, 825 cartons) | seed 521 | 12 KB | s8 |
| `master/sku_master_v2.csv` (cola tray 300 → 310 mm; CAN-ORG-24 without height), `wms/route_R12_2026-05-26.csv` | generated | 3 KB | s9 |
| `notes/current_load_sheet.txt`, `notes/loader_sheet_columns.txt` | hand-written in the generator | 1 KB | s5, s10 |
| truth `truth/palletplan.json` + reference plans | generator | 60 KB | hidden checks |

## Product thinking

**Vision.** Every pallet that leaves the dock is legal, unloadable in drop order and balanced, and the night shift
has a sheet they trust.

**Who uses it and why.** Liam plans; the loading team lead views; the night shift loads from the sheet; drivers stop
complaining.

**Core domain model.** `Sku` (dims, kg, units per case, this-way-up, max top load, stack rule), `PalletType`,
`OrderLine` (cases), `Carton`, `Placement` (pallet, x, y, z, placed dims), `Pallet` (type, placements, drops),
`RuleResult`, `Strategy`, `LoaderSheet`.

**Hard technical cores.** Case conversion and split cases; 3D placement with support; orientation sets; load above a
carton; reachability (above and in front of the open face); CoG; two objective functions; plans kept stable under
master-data changes; byte-stable export/import.

**Done at month 10.** `palletplan` plans and checks any day's routes; the viewer is on the team lead's PC; the loader
sheet is printed nightly.

**Session-killer guards.** Turn 1 of every session: the files are in `wms/`, `master/`, `plans/`, `notes/`; nothing
else can be copied onto the machine; NuGet only from `packages/`; the viewer's tests run headless. Prompts quote what
Liam sees (a driver's complaint, a photo description, a supervisor's question), never truth.

**Planted clashes (X):**
- **X1 (s2 → s4/s6): densest stacking vs rules that fight it.** The s2 planner packs freely; crush limits (heavy low,
  crisps high) and drop order (later drops low and behind) pull in opposite directions and must both hold.
- **X2 (s6 → s7): reachability vs balance.** Earlier drops in front can make a pallet front-heavy; CoG must improve
  without breaking reach.
- **X3 (s1 → s9): the master is right vs the master changes.** Plans approved under one master must be re-checked under
  the next, and a missing height must stop that SKU, not the run.

**Test surface:** `palletplan orders O --skus S --pallets P`, `palletplan plan O --skus S --pallets P --out plan.csv`,
`palletplan view O ... --screenshot PNG [--side]`, `palletplan cog PLAN ...`, `palletplan check PLAN ...`,
`palletplan compare O ... --out DIR`, `palletplan export PLAN ... --out SHEET`, `palletplan import SHEET --out PLAN`
(GUESSES until built); `dotnet test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Cartons and pallets** (add) | order lines in cases, pallet limits | 24 EA = 4 cases; split case flagged; 1656 mm; SO-…-0003 39 / 316.7 kg / 1.608 m³ | `master/sku_master.csv`, `master/pallets.json`, `wms/orders_2026-05-12.csv` | start, B?, add, add, wrap | CsvHelper, xUnit |
| 2 | **Layers on a pallet** (add, X1) | plan CSV in the noted layout, physically sound | 0 overlap/overhang/height/weight/support; complete; same bytes; ≤ 11 pallets | `notes/plan_csv_format.txt` | start, B?, add, L, add | none new |
| 3 | **Upright and unplaceable cartons** (add) | this-way-up kept, impossible line reported | 0 orientation; parasols out and reported; UK pallets | `wms/orders_2026-05-13.csv` | start, B?, add, add, L, Q | none new |
| 4 | **Crush rules** (add, X1) | load above, bottom-only | 0 stackload/bottom-only; complete; load report | `wms/orders_2026-05-14.csv` | start, B?, add, add, O? | none new |
| 5 | **Viewer** (add) | a window for the team lead: one pallet from above, per layer, coloured by drop | headless frame with ≥ 3 hues; side view | `notes/current_load_sheet.txt` | start, B?, add, add, add, Q | Avalonia 11 |
| 6 | **Drop order** (add, X1) | reachability within the lorry | 0 reach; ≤ 16 pallets; rules kept; unload order | `wms/route_R12_2026-05-19.csv` | start, B?, add, add, add, Q | none new |
| 7 | **Centre of gravity** (add, X2) | centre of gravity of a pallet, flagged when over 100 mm off centre | 444.3/546.1/686.2, flag 213.5; R12-06 and R12-09 named; no worse | `plans/cog_example_R12-06.csv`, `plans/R12_2026-05-12_approved.csv` | start, B?, add, add, add, Q | none new |
| 8 | **Two strategies** (optimise) | a second planning mode, fewest pallets; week 22 planned both ways | both valid; easiest 0 reach; fewest ≤ 39 | `wms/orders_week22.csv` | start, C?, add, add, L, Q | none new |
| 9 | **Unknown and changed cartons** (reliability, X3) | check the approved plan against SKU master v2: which pallets break | R12-04, -06, -09 broken, R12-01 not; CAN-ORG-24 out and reported; rest valid | `master/sku_master_v2.csv`, `wms/route_R12_2026-05-26.csv` | start, add, B?, add, O?, add, add | none new |
| 10 | **Loader sheet** (support) | export the approved plan as the night shift's loader sheet | same bytes; columns; repeatable; README | `notes/loader_sheet_columns.txt` | start, add, B?, add, add, Q, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + xUnit test); merge small neighbours.

### S1 — Cartons and pallets (add)
**Turn-1 intent:** wants `palletplan`, his own C# tool that builds the mixed pallets for the multi-drop convenience
routes, so drop-2 cartons stop ending up under drop-4 and sauce pallets stop collapsing. First move: read the SKU master,
`master/pallets.json` and today's WMS export `wms/orders_2026-05-12.csv` (semicolons; CS = cases, EA = eaches) and list
each order line as cartons with their dimensions and weight; flag any line that is not whole cases and show the pallet
limits. CsvHelper and xUnit are in `packages/`.

**Hidden checks:** WAT-2L-6 24 EA → 4 cartons; CER-CRN-12 30 EA flagged (2.5 cases); dimensions shown; EUR 1200/800/
750 and UK 1000; (R_usable_height) 1656 mm; (R_order_totals) SO-260512-0003 39 cartons, 316.7 kg, 1.608 m³.

**Fixtures:** `master/sku_master.csv`, `master/pallets.json`, `wms/orders_2026-05-12.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parsing |
| 2 | B? (fallback Q) | an EA line shows 24 cartons | units per case |
| 3 | add | usable load height per pallet type once the deck is taken off, and from it, for every SKU, how many cases make a layer and how many layers go on a EUR and on a UK pallet | deck, cases per layer |
| 4 | add | totals per order in cartons, kg and cubic metres, and the same per route in stop order, with a first guess at the pallets it needs and what limits it (height, weight or floor) | totals |
| 5 | wrap | README | — |

### S2 — Layers on a pallet (add, X1)
**Turn-1 intent:** now the actual stacking: build a pallet per order (one order per pallet for now) and write the plan
CSV in the layout he wrote down for the dock (`notes/plan_csv_format.txt`), physically sound by the rules in that note:
nothing overlapping or hanging off the edge, under the height and weight limits, nothing floating. A split case
travels as a whole case.

**Hidden checks:** plancheck overlap/overhang/height/weight/support 0; missing/extra 0; (R_deterministic) same bytes
twice; (R_pallet_count) ≤ 11 pallets.

**Fixtures:** `notes/plan_csv_format.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | placement |
| 2 | B? | cartons float on layer 2 | support |
| 3 | add | the same orders must give the same plan file, byte for byte, also when the WMS exports the lines in another order | determinism |
| 4 | L | 15 pallets for 197 cartons is too many: use the layers better and show the count before and after | density |
| 5 | add | a summary per pallet for the dock: layers, cases per layer, kg, height with the deck, how full it is, and which limit stopped the next case | plan report |

### S3 — Upright and unplaceable cartons (add)
**Turn-1 intent:** `ThisWayUp = Y` cartons stay upright (others may turn any way); never break it; an order line that
cannot go on any pallet because of it is reported and left out, not forced.

**Hidden checks:** orientation 0; `missing_skus PAR-2M-1x2` with a reason in the tool output; geometry still 0;
(R_store_pallet) UK pallets for D0433/D0451.

**Fixtures:** `wms/orders_2026-05-13.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | orientation |
| 2 | B? | parasols laid across a pallet | upright |
| 3 | add | pallet type per order | UK pallets |
| 4 | add | the lines that cannot travel on a pallet come out as a separate exceptions list for the dock: store, drop, SKU, cases, kg, longest side and the reason | exceptions file |
| 5 | L | now use the freedom the other cartons have: try every allowed way of turning them when building a layer, and show per order what that saves | orientation search |
| 6 | Q | a cage for long items; explanation only | exceptions |

### S4 — Crush rules (add, X1)
**Turn-1 intent:** use `MaxTopLoad_kg` (weight of every carton above whose footprint overlaps); `BOTTOM_ONLY` cartons
(glass) only on the deck; crisps take at most 3 kg on top; route R11's three stores.

**Hidden checks:** stackload 0, bottom_only 0, all earlier rules 0, missing 0; (R_load_report) load vs limit for eggs /
crisps / tissue; 12 May still valid.

**Fixtures:** `wms/orders_2026-05-14.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | crush |
| 2 | B? | eggs under water | load above |
| 3 | add | load report | report |
| 4 | add | the supervisor says the crush rules cost pallets: plan the same day with each rule switched off in turn and show per store how many pallets each rule really costs | what-if comparison |
| 5 | O? | 12 May has a floating carton | regression |

### S5 — Viewer (add)
**Turn-1 intent:** the loading team lead works from a paper sheet pinned at dock 3 and will not read a CSV. Give
him a desktop window (Avalonia): pick a pallet and see it from above, layer by layer, with the cartons coloured
by drop. The tests render the window headless. The Avalonia packages are in `packages/`.

**Deps before this session:** Avalonia 11.2.1 family, Avalonia.Headless.XUnit 11.2.1.

**Hidden checks:** headless frame with drawing (`overlay yes`) and ≥ 3 hues for R11's three drops; (R_side_view) side
view renders; plans unchanged.

**Fixtures:** `notes/current_load_sheet.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | viewer |
| 2 | B? | one colour for all drops | colour |
| 3 | add | side view | side |
| 4 | add | what he marks by hand on the sheet (`notes/current_load_sheet.txt`): heavy cases and glass stand out in red, total kg and pallet height are beside the drawing, and the case list of the shown layer is next to it | detail panel |
| 5 | add | he wants something to pin up: save the pallet he is looking at as a one-page picture with all its layers, the side view and the totals | print page |
| 6 | Q | default pallet; explanation only | — |

### S6 — Drop order (add, X1)
**Turn-1 intent:** route R12 (four drops, unloaded 1 → 4); the rigid lorry takes 16 pallets; drops may share pallets
but no carton may have a later drop's carton above it or in front of it (overlapping across, nearer the open face).

**Hidden checks:** reach 0; pallets ≤ 16; all earlier rules 0 and missing 0; (R_unload_list) unload order per pallet;
R11 still valid.

**Fixtures:** `wms/route_R12_2026-05-19.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reachability |
| 2 | B? | drop 1 behind drop 3 | in front |
| 3 | add | unload order | list |
| 4 | add | the order the pallets go into the lorry, so that drop 1 ends up at the doors: a numbered loading list with the drops on each pallet and the kg | lorry loading list |
| 5 | add | a store cancels at the last minute: take its cartons out and plan again without touching pallets that had nothing for it, then list which pallets changed | stable re-plan |
| 6 | Q | one pallet per drop or shared; explanation only | trade-off |

### S7 — Centre of gravity (add, X2)
**Turn-1 intent:** after last month's collapsed pallet he wants to know how well each pallet is balanced.
Compute the centre of gravity from the cartons only (x and y from the pallet corner, z from the deck) and flag a
pallet that is more than 100 mm off the centre horizontally. He worked one pallet out by hand, so start with
that one: `plans/cog_example_R12-06.csv`.

**Hidden checks:** x 444.3, y 546.1, z 686.2 (or 830.2 from the floor) ±0.6; offset 213.5 flagged; (R_check_plan)
R12-06 and R12-09 named over 100 mm, R12-01 not; (R_balance) own R12 plan: ≤ 5 pallets over and still reach 0, stackload 0.

**Fixtures:** `plans/cog_example_R12-06.csv`, `plans/R12_2026-05-12_approved.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | CoG |
| 2 | B? | CoG at the exact centre for every pallet | carton centres |
| 3 | add | last week's approved plan (`plans/R12_2026-05-12_approved.csv`) went out before most of these rules existed: check a whole finished plan against all of them (edges, support, crush, drop order, balance) and list the pallets worst first with the rule each one breaks | check of an existing plan |
| 4 | add | now the planner itself: it should keep new pallets within the 100 mm wherever it can without breaking the drop order or the crush rules, and name the pallets where it could not | balance vs reach (X2) |
| 5 | add | show it in the viewer: the centre of gravity as a cross on the top view with the 100 mm circle, red when it is outside, and a list of the pallets worst first | viewer overlay |
| 6 | Q | include the pallet's own weight; explanation only | definition |

### S8 — Two strategies (optimise)
**Turn-1 intent:** the supervisor says keeping the drop order wastes pallets, Liam says it saves the drivers'
time. Add a second way of planning, fewest pallets with the drops allowed to mix, next to the present
easiest-unloading one, and plan week 22's five routes (`wms/orders_week22.csv`) both ways.

**Hidden checks:** fewest violations_total 0 and missing 0; easiest reach 0 and missing 0; fewest pallets ≤ 39;
(R_side_by_side) per route R20…R24.

**Fixtures:** `wms/orders_week22.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | strategies |
| 2 | C? | fewest uses more than easiest on one route | strategy |
| 3 | add | the argument on one page: per route both pallet counts side by side with the difference, how many cartons the driver would have to move to reach an earlier drop, and the week's total | comparison |
| 4 | add | a mixed week: use easiest unloading, and switch only the routes that would not fit the lorry's 16 pallets to fewest, and say which and why | choice per route |
| 5 | L | fewest is still not few enough: after the first plan spend a set number of seconds trying to empty the weakest pallet into the others, with the same result for the same setting | improvement search |
| 6 | Q | tail-lift routes; explanation only | judgement |

### S9 — Unknown and changed cartons (reliability, X3)
**Turn-1 intent:** `master/sku_master_v2.csv` arrived and the cola tray in it is wider. Check last week's
approved plan (`plans/R12_2026-05-12_approved.csv`) against the new master: which pallets no longer hold?

**Hidden checks:** R12-04, R12-06 and R12-09 named broken, R12-01 not; (R_no_height) `missing_skus CAN-ORG-24x6` and reported; rest valid under v2 (cola 400 x 310); (R_broken_detail) the cola cartons now overlap or overhang.

**Fixtures:** `master/sku_master_v2.csv`, `wms/route_R12_2026-05-26.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | bad data |
| 2 | add | next week's R12 (`wms/route_R12_2026-05-26.csv`) has a new SKU the master gives no height for: plan the route with the new master, leave that SKU's cartons out as unresolved and report them, never guess | unresolved SKU |
| 3 | B? | orange cans planned with height 0 | unknown |
| 4 | add | which cartons and why | detail |
| 5 | O? | every pallet shows broken | precision |
| 6 | add | repair the approved plan: rebuild only the broken pallets under the new master, leave the others exactly as approved, and list what moved | minimal repair |
| 7 | add | a report on the master change itself: SKUs new, gone or changed with old and new values, which of the order files on disk use them, and the ones that cannot be planned yet | master diff |

### S10 — Loader sheet (support)
**Turn-1 intent:** the night shift loads from paper and has its own column order. Export an approved plan as
their loader sheet, one row per case in loading order, as described in `notes/loader_sheet_columns.txt`.

**Hidden checks:** (R_import) export → import → export identical; header Route, Pallet, LoadSeq, Drop, …, SKU in order; same bytes
twice; (R_readme) README; R12 plan still valid.

**Fixtures:** `notes/loader_sheet_columns.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | add | the shift lead corrects the sheet and sends it back: read a loader sheet in again as a plan, so that an untouched sheet gives exactly the same plan and the same sheet when exported once more | import, round trip |
| 3 | B? | re-import rounds positions | round trip |
| 4 | add | what did the night shift change: compare a returned sheet with the approved plan, list the cases that moved and run the rules over the result | sheet diff |
| 5 | add | a label per pallet for the Zebra printer, as a ZPL file: route, pallet number, drops in unloading order, cases, kg and height | label output |
| 6 | Q | xlsx too; explanation only | format |
| 7 | wrap | README | — |

## Concerns

- Packing quality is only bounded by a simple reference packer (pallet ceilings 11, 16, 39); checks never ask for an
  optimum.
- Every rule is defined in the turn-1 asks exactly as `plancheck.py` measures it; tools that use other definitions
  (e.g. CoG with the pallet's own weight) are steered by the persona.
- The 100 mm CoG target is checked against a simple balanced plan of the same route (no more than its 5 pallets over 100 mm), not as a hard limit: the reference
  packer cannot prove every pallet can be balanced.
- Avalonia headless rendering needs SkiaSharp's native library and fontconfig; jade is assumed to have
  `libfontconfig1` (verify).
