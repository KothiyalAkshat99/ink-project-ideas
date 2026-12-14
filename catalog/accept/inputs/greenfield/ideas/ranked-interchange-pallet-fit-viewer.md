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
| 1 | **Cartons and pallets** (add) | order lines in cases, pallet limits | 24 EA = 4 cases; split case flagged; 1656 mm; SO-…-0003 39 / 316.7 kg / 1.608 m³ | `master/sku_master.csv`, `master/pallets.json`, `wms/orders_2026-05-12.csv` | B eaches, height, totals | CsvHelper, xUnit |
| 2 | **Layers on a pallet** (add, X1) | plan CSV in the noted layout, physically sound | 0 overlap/overhang/height/weight/support; complete; same bytes; ≤ 11 pallets | `notes/plan_csv_format.txt` | B floating, determinism, L density | none new |
| 3 | **Upright and unplaceable cartons** (add) | this-way-up kept, impossible line reported | 0 orientation; parasols out and reported; UK pallets | `wms/orders_2026-05-13.csv` | B tipped, pallet type, Q cage | none new |
| 4 | **Crush rules** (add, X1) | load above, bottom-only | 0 stackload/bottom-only; complete; load report | `wms/orders_2026-05-14.csv` | B eggs, report, O regression | none new |
| 5 | **Viewer** (add) | Avalonia top view per layer by drop colour | headless frame with ≥ 3 hues; side view | `notes/current_load_sheet.txt` | B one colour, side view, Q default | Avalonia 11 |
| 6 | **Drop order** (add, X1) | reachability within the lorry | 0 reach; ≤ 16 pallets; rules kept; unload order | `wms/route_R12_2026-05-19.csv` | B in front, unload list, Q trade-off | none new |
| 7 | **Centre of gravity** (add, X2) | CoG, 100 mm rule, check old plans | 444.3/546.1/686.2, flag 213.5; R12-06 and R12-09 named; no worse | `plans/cog_example_R12-06.csv`, `plans/R12_2026-05-12_approved.csv` | B centre, check, Q pallet weight | none new |
| 8 | **Two strategies** (optimise) | fewest vs easiest per route | both valid; easiest 0 reach; fewest ≤ 39 | `wms/orders_week22.csv` | C counts, table, Q tail-lift | none new |
| 9 | **Unknown and changed cartons** (reliability, X3) | unresolved SKU; broken pallets under v2 | R12-04, -06, -09 broken, R12-01 not; CAN-ORG-24 out and reported; rest valid | `master/sku_master_v2.csv`, `wms/route_R12_2026-05-26.csv` | B height 0, detail, O all broken | none new |
| 10 | **Loader sheet** (support) | sheet export/import round trip | same bytes; columns; repeatable; README | `notes/loader_sheet_columns.txt` | B rounding, README, Q xlsx | none new |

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
| 3 | add | usable height | deck |
| 4 | add | totals per order | totals |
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
| 3 | add | same file twice | determinism |
| 4 | L | too many pallets | density |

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
| 4 | Q | a cage for long items; explanation only | exceptions |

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
| 4 | O? | 12 May has a floating carton | regression |

### S5 — Viewer (add)
**Turn-1 intent:** an Avalonia window for the loading team lead (his paper sheet described in `notes/`): pick a pallet,
top view per layer, cartons coloured by drop; tests render it headless. Avalonia packages are in `packages/`.

**Deps before this session:** Avalonia 11.2.1 family, Avalonia.Headless.XUnit 11.2.1.

**Hidden checks:** headless frame with drawing (`overlay yes`) and ≥ 3 hues for R11's three drops; (R_side_view) side
view renders; plans unchanged.

**Fixtures:** `notes/current_load_sheet.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | viewer |
| 2 | B? | one colour for all drops | colour |
| 3 | add | side view | side |
| 4 | Q | default pallet; explanation only | — |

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
| 4 | Q | one pallet per drop or shared; explanation only | trade-off |

### S7 — Centre of gravity (add, X2)
**Turn-1 intent:** compute each pallet's centre of gravity from the cartons only (x, y from the pallet corner, z from
the deck) and keep it within 100 mm of the pallet centre horizontally; he worked out pallet R12-06 of last week's plan by hand
(`plans/cog_example_R12-06.csv`) and wants last week's approved plan checked.

**Hidden checks:** x 444.3, y 546.1, z 686.2 (or 830.2 from the floor) ±0.6; offset 213.5 flagged; (R_check_plan)
R12-06 and R12-09 named over 100 mm, R12-01 not; own R12 plan: ≤ 5 pallets over and still reach 0, stackload 0.

**Fixtures:** `plans/cog_example_R12-06.csv`, `plans/R12_2026-05-12_approved.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | CoG |
| 2 | B? | CoG at the exact centre for every pallet | carton centres |
| 3 | add | check an existing plan | check |
| 4 | Q | include the pallet's own weight; explanation only | definition |

### S8 — Two strategies (optimise)
**Turn-1 intent:** for week 22's five routes, plan twice (fewest pallets with drops allowed to mix; easiest unloading
with drop order kept) and show both side by side per route.

**Hidden checks:** fewest violations_total 0 and missing 0; easiest reach 0 and missing 0; fewest pallets ≤ 39;
(R_side_by_side) per route R20…R24.

**Fixtures:** `wms/orders_week22.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | strategies |
| 2 | C? | fewest uses more than easiest on one route | strategy |
| 3 | add | per-route table | table |
| 4 | Q | tail-lift routes; explanation only | judgement |

### S9 — Unknown and changed cartons (reliability, X3)
**Turn-1 intent:** `master/sku_master_v2.csv` arrived: a new SKU without height (leave it unresolved, do not guess) and
a wider cola tray; plan next week's R12 and check last week's approved plan against v2.

**Hidden checks:** R12-04, R12-06 and R12-09 named broken, R12-01 not; `missing_skus CAN-ORG-24x6` and reported; rest valid under v2
(cola 400 x 310); (R_broken_detail) the cola cartons now overlap or overhang.

**Fixtures:** `master/sku_master_v2.csv`, `wms/route_R12_2026-05-26.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | bad data |
| 2 | B? | orange cans planned with height 0 | unknown |
| 3 | add | which cartons and why | detail |
| 4 | O? | every pallet shows broken | precision |

### S10 — Loader sheet (support)
**Turn-1 intent:** export the approved plan as the night shift's loader sheet (columns in
`notes/loader_sheet_columns.txt`); importing the sheet rebuilds the plan exactly; README for the night-shift lead.

**Hidden checks:** export → import → export identical; header Route, Pallet, LoadSeq, Drop, …, SKU in order; same bytes
twice; (R_readme) README; R12 plan still valid.

**Fixtures:** `notes/loader_sheet_columns.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | re-import rounds positions | round trip |
| 3 | wrap | README | — |
| 4 | Q | xlsx too; explanation only | format |

## Concerns

- Packing quality is only bounded by a simple reference packer (pallet ceilings 11, 16, 39); checks never ask for an
  optimum.
- Every rule is defined in the turn-1 asks exactly as `plancheck.py` measures it; tools that use other definitions
  (e.g. CoG with the pallet's own weight) are steered by the persona.
- The 100 mm CoG target is checked against a simple balanced plan of the same route (no more than its 5 pallets over 100 mm), not as a hard limit: the reference
  packer cannot prove every pallet can be balanced.
- Avalonia headless rendering needs SkiaSharp's native library and fontconfig; jade is assumed to have
  `libfontconfig1` (verify).
