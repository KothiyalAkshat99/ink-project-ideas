# Ready cards

231 finished ideas: the 181 of `cards/ready`, and 50 new ones that need no packages ([list](#new-50-more-ideas)). Of the 181, 18 can run now; the rest need packages added first. Every card here opens with one step instead of the whole product, has valid check specs, and imports into the live pipeline (with one flag for the 14 cards named below). These are static checks: no end-to-end run is recorded for these cards yet, so try a few before starting many.

Import one, from the pipeline folder:

```sh
python3 tools/import_card.py path/to/this/checkout <id>
```

- Work from one fixed commit of this branch, and do not re-import a card in the middle of its run.
- If the importer says the destination exists and differs, the pipeline holds an older version of the card (`labelforge` and `stackr` for sure). Add `--force`, unless that card is running.
- Most of the 181 older cards need packages that are not in the repo. [PACKAGES.md](PACKAGES.md) lists them per card and session. They must be in place before the session that needs them, because the runs have no network.

## New: 50 more ideas

A batch of different products for different people: games, creative tools, old machines, AI, search, maths and science, language, accessibility, teaching, home life. The list with personas and hard parts is in [more-ideas-50/README.md](more-ideas-50/README.md).

- None of them needs extra packages. They need only a compiler or runtime: Go, Rust, C++ with CMake, C, TypeScript on Node 24, Python 3, or .NET 8 (C# and F#).
- Their data is in the repo, and they import without flags.
- They have not been built or run end to end yet. Try two or three first.
- For 9 of them, some checks get an incomplete folder until the pipeline copies whole folders for checks, and a good product can then fail: `bytesmith`, `cardcalc`, `driftcart`, `fablelock`, `fairshare`, `longrun`, `qubitbench`, `saltmarsh`, `workspan`. Start with the others until that fix is in the pipeline.

| # | Idea | Language | Product |
| --- | --- | --- | --- |
| 1 | `trucodeck` | Rust | Truco for the terminal with opponents that bluff: envido, truco, retruco, flor; matches, replays, house rules |
| 2 | `saltmarsh` | C++ | A roguelike on a tidal marsh whose world remembers: animals, plants and tides live on without you |
| 3 | `fablelock` | TypeScript | A language and player for text adventures that proves a story can always be finished |
| 4 | `kolamgrid` | Python | Makes kolam loop puzzles with exactly one solution, graded by difficulty, printed as SVG/PDF sheets |
| 5 | `bao` | Go | A lab for mancala games: describe a family's rules, play them, solve endings, meet a good opponent |
| 6 | `driftcart` | C++ | A kart racing core with rollback netcode, ghosts and a text track format, watched in the terminal |
| 7 | `beltworks` | C# | A terminal factory game for his daughter: belts, machines, blueprints, and a world that runs while you sleep |
| 8 | `kimerge` | Rust | A git merge and diff driver for KiCad schematics and boards |
| 9 | `workspan` | C | An SQLite extension for working calendars and time spans: shifts, holidays, overlaps, gaps |
| 10 | `gitcourier` | Go | A git remote that travels on USB sticks between island schools |
| 11 | `talalang` | Rust | A live pattern language for rhythm cycles that renders to audio |
| 12 | `plotfern` | TypeScript | A small language for pen-plotter art that plans its own strokes; SVG and plotter files out |
| 13 | `stitchwise` | F# | A knitting pattern compiler: charts, written rows and every size from one source, checked stitch by stitch |
| 14 | `adlamforge` | C++ | Turns pen strokes into a working font for a joined script |
| 15 | `atollgen` | Go | Worlds for tabletop role-playing: terrain, rivers, peoples and centuries of history, any corner on demand |
| 16 | `foleybox` | C | Sound effects made by rule, not recorded: patches, variations, budgets for small game consoles |
| 17 | `pebblevm` | Rust | A tiny made-up game console: its language, its cartridges and a debugger that runs backwards |
| 18 | `cardcalc` | C | Brings a 1970s programmable calculator back from its manual, quirks and magnetic cards included (the machine is invented) |
| 19 | `bytesmith` | C++ | An assembler and linker that squeezes programs into an old 8-bit home computer |
| 20 | `chiproll` | Python | A tracker for three-voice chip music that writes register logs and audio |
| 21 | `sproutnet` | C++ | A small neural-network trainer whose models run on an 8-bit chip |
| 22 | `botleague` | Go | A league for homemade game bots: matches, ratings, replays, seasons |
| 23 | `guesswork` | Rust | A small language for reasoning under uncertainty, exact where it can be |
| 24 | `magpie` | Go | Finds anything in twenty years of her own notes, in three languages and two scripts |
| 25 | `swarmgrid` | C# | Plans paths for many warehouse robots and repairs the plan when one breaks down |
| 26 | `byexample` | TypeScript | Learns a text clean-up rule from two or three examples and shows it as readable steps |
| 27 | `rulerproof` | Python | Ruler-and-compass constructions that are checked exactly, not by eye |
| 28 | `qubitbench` | C++ | Simulates and simplifies quantum circuits, and proves the simpler one is the same |
| 29 | `brewkin` | Rust | Simulates chemical reaction networks from a few written lines |
| 30 | `tilewright` | C | Decides whether a set of tiles can cover a shape, and hands over a proof either way |
| 31 | `sozdik` | Rust | Takes Kyrgyz words apart, checks spelling and suggests what was meant |
| 32 | `dotwise` | Python | Braille with maths, both ways, laid out for an embosser |
| 33 | `glossline` | TypeScript | A field linguist's notebook: recordings, glossed sentences and a dictionary that stay in step |
| 34 | `signscore` | C++ | Writes sign language down, finds signs by shape and plays them as stick figures in image files |
| 35 | `speakboard` | Go | A talking board driven by one switch, for his daughter: scanning, prediction, phrases |
| 36 | `stepwise` | TypeScript | A beginner's language that shows what the program is doing and can walk backwards |
| 37 | `marblebox` | F# | Writes physics problems in Somali and English with one right answer and the wrong answers pupils really give |
| 38 | `recallrun` | Go | Spaced repetition that knows what builds on what, across a phone and a laptop that rarely meet |
| 39 | `chordcoach` | C++ | Writes singing and listening exercises in his choir's number notation, plays them and marks answers |
| 40 | `punchroom` | Python | A working punched-card office: decks, sorters and plugboard-wired tabulators |
| 41 | `kinweave` | Rust | A family history that keeps every conflicting record and says what it believes and why |
| 42 | `rainyday` | Python | "What if" for household money when prices and the currency will not sit still |
| 43 | `dapurku` | TypeScript | Plans a family's meals from what is in the kitchen before it spoils |
| 44 | `sunhoard` | C | Runs an off-grid solar house through power cuts, and a simulator to prove it first |
| 45 | `longrun` | Go | A running coach that reads watch files and adapts when life gets in the way |
| 46 | `hushmesh` | Go | Group chat for mountain volunteers with no server and often no signal |
| 47 | `tallyroom` | C# | Counts elections under several voting systems and lets anyone check the count |
| 48 | `fairshare` | Python | Helps heirs and housemates split things nobody can cut in half |
| 49 | `cowright` | TypeScript | Two or more people write a play together, offline, with suggestions and parts |
| 50 | `jamlink` | C | Keeps far-apart musicians in time over bad connections |

## Can run now (18 of the older cards)

Data, libraries and tools are available for all 10 sessions: `stationrun`, `tslog`, `furnaced`, `cuelite`, `flipboot`, `gpreflight`, `strait`, `yardplan`, `ranked-actuator-backlash-visualization`, `ranked-constraint-failure-minimizer`, `ranked-deterministic-embedded-concurrency-harness`, `ranked-deterministic-fault-scheduler`, `ranked-paper-folding-clearance-simulator`, `ranked-robot-gripper-test-scene`, `ranked-sensor-channel-crosswalk-calibrator`, `ranked-surface-articulation-planner`, `ranked-visual-motion-aliasing-lab`, `ranked-wave-solver-boundary-lab`.

For the C and C++ cards that use libraries, run this before session 1, where the pipeline runs:

```sh
python3 tools/fetch_libs.py --out ~/card-libs <id>
```

Then copy the contents of `~/card-libs/<id>/setup_trees.yaml` into the project config. If the script says no libraries are listed, the card needs none.

## Cards the importer refuses for now (14)

`edigate`, `ranked-wetland-hydroperiod-explorer`, `ranked-simulation-instruction-playback`, `bdxintake`, `lexpress`, `portcalls`, `cookhouse`, `clockwatch`, `stackr`, `linkpath`, `kpiforge`, `tsfold`, `pixmill`, `viewshed`

These are fine: their data is generated during the run, and the importer wrongly counts a folder of generated files as missing. Until the importer is fixed, add `--allow-invalid` for these cards only.

## Cards with a lot of data (27)

The pipeline drops session data beyond its limit, together with the checks that need it. For these cards, set `fixes.fixtures_untracked_mb` in the project config to at least the number shown.

| Idea | Set to (MB) |
| --- | --- |
| `asof` | 1700 |
| `bandwidth` | 1050 |
| `clicktrack` | 500 |
| `fatrescue` | 1150 |
| `flamediff` | 2350 |
| `kpiforge` | 350 |
| `mboxer` | 300 |
| `metervee` | 150 |
| `otsift` | 2900 |
| `pixmill` | 450 |
| `ranked-halftone-alignment-simulator` | 250 |
| `ranked-hermeticity-trace-report` | 150 |
| `ranked-large-file-removal-simulator` | 200 |
| `ranked-map-datum-change-preview` | 300 |
| `ranked-microcontroller-wake-up-budget-tracer` | 250 |
| `ranked-repeat-transect-deviation-guide` | 150 |
| `ranked-reproducible-archive-lab` | 250 |
| `ranked-simulation-instruction-playback` | 200 |
| `ranked-smart-plug-standby-diary` | 150 |
| `ranked-structured-document-migration-rehearsal` | 250 |
| `ranked-ui-interaction-trace-scrubber` | 250 |
| `ratingshift` | 250 |
| `stackr` | 350 |
| `trail-stitch` | 150 |
| `unmix` | 2200 |
| `voicebank` | 350 |
| `wafersort` | 350 |

## The 181 older cards

Session 1 and the later sessions have been reworked.

| Rank | Idea | Title | Language | Extra system packages |
| --- | --- | --- | --- | --- |
| 101 | `ranked-rig-constraint-causality-mapper` | Rig constraint causality mapper | C++20 |  |
| 102 | `ranked-robot-gripper-test-scene` | Robot gripper test scene | C++ |  |
| 103 | `ranked-scene-order-consequence-mapper` | Scene order consequence mapper | C# 12 / .NET 8 |  |
| 104 | `slugline` | Screenplay formatting workbench | Rust | not listed, see the card |
| 105 | `ranked-segmentation-disagreement-navigator` | Segmentation disagreement navigator | Python 3.12 | libgl1, libegl1, libxkbcommon0, libfontconfig1, libdbus-1-3 |
| 106 | `ranked-sensor-channel-crosswalk-calibrator` | Sensor channel crosswalk calibrator | C |  |
| 107 | `ranked-settlement-duration-waterfall` | Settlement duration waterfall | C# 12 / .NET 8 |  |
| 108 | `ranked-shared-rehearsal-space-broker` | Shared rehearsal space broker | Go 1.22 |  |
| 109 | `ranked-shoreline-position-register` | Shoreline position register | Python 3.12 |  |
| 110 | `ranked-smart-plug-standby-diary` | Smart-plug standby diary | Go 1.27 |  |
| 111 | `ranked-stained-glass-piece-planner` | Stained-glass piece planner | Rust |  |
| 112 | `ranked-store-aisle-layout-tradeoff` | Store aisle layout tradeoff | Python |  |
| 113 | `ranked-structured-document-migration-rehearsal` | Structured document migration rehearsal | TypeScript 5.6 on Node 22 LTS |  |
| 114 | `ranked-student-proof-branch-explorer` | Student proof branch explorer | Rust |  |
| 115 | `ranked-transfer-buffer-sensitivity-lab` | Transfer buffer sensitivity lab | Go 1.21+ |  |
| 116 | `ranked-ui-interaction-trace-scrubber` | UI interaction trace scrubber | C++17 | qt6-base-dev, qt6-base-dev-tools, qt6-qpa-plugins, libgl-dev, libvulkan-dev, libxkbcommon-dev, fonts-dejavu-core |
| 117 | `ranked-uncertainty-aware-volume-landmarks` | Uncertainty-aware volume landmarks | C++20 |  |
| 119 | `ranked-visual-inspection-alignment-notebook` | Visual inspection alignment notebook | C# 12 / .NET 8 | libfontconfig1 |
| 120 | `warp-draft` | Warp Draft | Python | not listed, see the card |
| 121 | `ranked-hermeticity-trace-report` | Hermeticity trace report | Go |  |
| 122 | `ranked-microcontroller-wake-up-budget-tracer` | Microcontroller wake-up budget tracer | C11 |  |
| 123 | `ranked-exhibition-humidity-exposure-replay` | Exhibition humidity exposure replay | Python |  |
| 125 | `ranked-glacier-stake-uncertainty-mapper` | Glacier stake uncertainty mapper | Python |  |
| 126 | `fatrescue` | Read-only disk image recovery | C11 | not listed, see the card |
| 127 | `ranked-sunroom-geometry-puzzle` | Sunroom geometry puzzle | C# |  |
| 128 | `ranked-surface-articulation-planner` | Surface articulation planner | C++20 |  |
| 129 | `ranked-wave-solver-boundary-lab` | Wave solver boundary lab | C |  |
| 130 | `ranked-code-review-experiment-attachment` | Code-review experiment attachment | TypeScript 5.6 on Node 20+ | git, tar |
| 131 | `ranked-git-history-rehearsal` | Git history rehearsal | Rust |  |
| 132 | `ranked-neighborhood-event-rain-relocation` | Neighborhood event rain relocation | TypeScript 5.6 on Node 22 LTS |  |
| 133 | `ranked-accessible-kerb-survey` | Accessible kerb survey | TypeScript / Node.js 22 |  |
| 134 | `ranked-actuator-backlash-visualization` | Actuator backlash visualization | C11 |  |
| 135 | `stackr` | Astronomical image stacker | Rust 1.100 (edition 2021) | not listed, see the card |
| 136 | `labelforge` | Barcode label generator | Go 1.27 | not listed, see the card |
| 137 | `ranked-boundary-negotiation-layer` | Boundary negotiation layer | C# |  |
| 138 | `ranked-civic-works-project-evidence-register` | Civic works project evidence register | C# 12 / .NET 8 |  |
| 139 | `ranked-community-monitoring-coverage` | Community monitoring coverage | Python |  |
| 140 | `ranked-daylight-retrofit-scenario-lab` | Daylight retrofit scenario lab | C++17 |  |
| 141 | `redline` | Document revision comparison | Python 3.12 | not listed, see the card |
| 142 | `ranked-editorial-revision-restoration-lab` | Editorial revision restoration lab | TypeScript |  |
| 143 | `ranked-evidence-first-outline-editor` | Evidence-first outline editor | Python 3.11 |  |
| 144 | `ranked-exhibit-opening-crowd-model` | Exhibit opening crowd model | Go |  |
| 145 | `ranked-facility-maintenance-window-planner` | Facility maintenance window planner | C# | libfontconfig1 |
| 146 | `ranked-grant-restriction-cost-planner` | Grant restriction cost planner | C# 12 / .NET 8 |  |
| 147 | `ranked-inclusive-chart-description-builder` | Inclusive chart description builder | TypeScript |  |
| 148 | `invoicer` | Invoicing and payment ledger | C# 12 / .NET 8 | not listed, see the card |
| 149 | `ranked-microscope-tile-seam-inspector` | Microscope tile seam inspector | C++20 | build-essential, cmake, pkg-config, libtiff-dev, qt6-base-dev, libgl-dev, libeigen3-dev, catch2, fonts-dejavu-core, python3 |
| 150 | `ranked-multi-team-handoff-change-map` | Multi-team handoff change map | TypeScript | git (>= 2.30, base image) |
| 151 | `ranked-museum-object-handling-calendar` | Museum object handling calendar | Go 1.23 |  |
| 152 | `ranked-neighborhood-walk-catchment` | Neighborhood walk catchment | Rust |  |
| 153 | `mboxer` | Offline mail archive organizer | Go 1.27 | not listed, see the card |
| 154 | `ranked-pitch-bend-channel-allocator` | Pitch bend channel allocator | Rust stable |  |
| 155 | `ranked-queue-delay-decomposition` | Queue delay decomposition | Go 1.27 (go 1.22 directive) |  |
| 156 | `ranked-release-dependency-simulator` | Release dependency simulator | TypeScript 5.6 / Node 22 |  |
| 157 | `ranked-repeat-transect-deviation-guide` | Repeat transect deviation guide | Go |  |
| 158 | `ranked-repository-time-capsule` | Repository time capsule | TypeScript 5.6 / Node 22 |  |
| 159 | `ranked-shared-stage-accessibility-scenarios` | Shared stage accessibility scenarios | C# |  |
| 160 | `ranked-simulation-instruction-playback` | Simulation instruction playback | Python 3.12 |  |
| 161 | `shelfmark` | Small library catalog and circulation | Go 1.27 | not listed, see the card |
| 162 | `ranked-statistical-recipe-diff` | Statistical recipe diff | Python |  |
| 163 | `traverse` | Survey calculation workbench | Python 3.12 | not listed, see the card |
| 164 | `trail-stitch` | Trail Stitch | Python | not listed, see the card |
| 165 | `ranked-volunteer-pickup-dependency-planner` | Volunteer pickup dependency planner | Python 3.12 |  |
| 166 | `ranked-wetland-hydroperiod-explorer` | Wetland hydroperiod explorer | Python 3.11+ |  |
| 167 | `embedded-relational-database` | Embedded relational database | Rust | not listed, see the card |
| 169 | `ranked-modular-digital-twin-reconciliation` | Modular digital twin reconciliation | C# 12 / .NET 8 |  |
| 171 | `ranked-orbit-greenhouse-builder` | Orbit greenhouse builder | Rust 2021 |  |
| 172 | `audio-dsp-language-and-compiler` | Audio DSP language and compiler | C++ | not listed, see the card |
| 173 | `ranked-constraint-failure-minimizer` | Constraint failure minimizer | C++ |  |
| 174 | `treebuild` | Phylogenetic tree workbench | Rust | not listed, see the card |
| 175 | `ranked-damaged-parcel-photo-sequence` | Damaged parcel photo sequence | C# 12 on .NET 8 SDK |  |
| 176 | `ranked-exhibit-label-distance-audit` | Exhibit label distance audit | TypeScript / Node.js |  |
| 177 | `fwpack` | Firmware image inspection tool | Rust 1.100 | not listed, see the card |
| 178 | `ranked-listening-panel-double-blind-tool` | Listening panel double-blind tool | Python 3.11+ | python3-tk, xvfb |
| 179 | `ranked-notebook-to-sample-link-verifier` | Notebook-to-sample link verifier | TypeScript / Node.js |  |
| 180 | `ranked-publication-errata-dependency-map` | Publication errata dependency map | TypeScript 5.6 / Node 20+ |  |
| 181 | `ranked-incremental-build-drift-watcher` | Incremental build drift watcher | Go |  |
| 182 | `qpcr` | Amplification curve analysis | Python | not listed, see the card |
| 183 | `ranked-generated-file-forensic-diff` | Generated-file forensic diff | Rust |  |
| 184 | `ranked-halftone-alignment-simulator` | Halftone alignment simulator | Rust |  |
| 185 | `ranked-heat-recovery-design-comparer` | Heat recovery design comparer | Python 3.11 |  |
| 186 | `ranked-occultation-clock-reconciliation` | Occultation clock reconciliation | Python |  |
| 187 | `ranked-paper-folding-clearance-simulator` | Paper folding clearance simulator | C++ |  |
| 188 | `ranked-visual-field-occlusion-experiment` | Visual field occlusion experiment | C++ | qt6-base-dev, qt6-base-dev-tools, qt6-tools-dev, qt6-tools-dev-tools, libgl-dev, ninja-build, cmake, g++, file |
| 189 | `ranked-deterministic-embedded-concurrency-harness` | Deterministic embedded concurrency harness | C++ |  |
| 190 | `ranked-deterministic-fault-scheduler` | Deterministic fault scheduler | C |  |
| 191 | `ranked-stock-reservation-simulator` | Stock reservation simulator | TypeScript |  |
| 192 | `ranked-technical-decision-timeline-diff` | Technical decision timeline diff | Go 1.23 | git |
| 193 | `pixmill` | Image derivative pipeline | C# 12 / .NET 8 SDK | not listed, see the card |
| 194 | `ranked-review-code-change-alignment` | Review-code-change alignment | Go |  |
| 195 | `ranked-interchange-pallet-fit-viewer` | Interchange pallet fit viewer | C# 12 / .NET 8 | libfontconfig1 |
| 196 | `ranked-large-file-removal-simulator` | Large-file removal simulator | C |  |
| 197 | `ranked-map-datum-change-preview` | Map datum change preview | C11 |  |
| 198 | `ranked-reproducible-archive-lab` | Reproducible archive lab | C |  |
| 199 | `ranked-visual-motion-aliasing-lab` | Visual motion aliasing lab | C++20 |  |
| 200 | `ranked-accessibility-reading-order-editor` | Accessibility reading-order editor | TypeScript |  |
| 201 | `breakdesk` | breakdesk - FIX drop-copy break reconciler and break queue for a trade support desk | Java 21 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 202 | `caadjust` | caadjust - corporate-actions event desk for a fund administrator | Kotlin 2.0.21 on Temurin JDK 21 (Maven 3 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 203 | `nettingrun` | nettingrun - monthly intercompany netting with bank statement intake for an industrial group | C# 12 / .NET 8 |  |
| 204 | `restatewatch` | restatewatch - restatement watch over SEC financial statement data | Python 3.12 |  |
| 205 | `assetbook` | assetbook - fixed-asset register and month-end depreciation for a geotechnical consultancy | Python 3.12 |  |
| 206 | `clockwatch` | clockwatch - clock-sync evidence daemon for trading hosts | Go 1.23 (modules vendored |  |
| 207 | `collateralloc` | collateralloc - daily collateral allocation planner for a mortgage bank's treasury | Java 21 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 208 | `ratebook` | ratebook - versioned rating tables and in-force impact studies for small-business package policies | TypeScript 5.6 on Node 22 |  |
| 209 | `accumulate` | accumulate - flood-zone exposure accumulation for a homeowners book on real FIRM zones | Rust stable (2021 edition) |  |
| 210 | `bdxintake` | bdxintake - bordereaux intake for a delegated-authority desk | C# 12 / .NET 8 SDK |  |
| 211 | `treatyrec` | treatyrec - reinsurance recoveries and statement reconciliation desk | F# 8 / .NET 8 SDK |  |
| 212 | `adjusterdesk` | adjusterdesk - case diary, SLA clocks, reserves and fee notes for an independent loss-adjusting firm | Go 1.23 |  |
| 213 | `portcalls` | portcalls - AIS port-call register for a river port and its anchorage | Rust stable (1.82) |  |
| 214 | `edigate` | edigate - EDIFACT partner conformance gate for a freight forwarder | Java 21 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 215 | `adtrack` | adtrack - airworthiness directive compliance tracker for a small turboprop fleet | C# 12 / .NET 8 |  |
| 216 | `yardplan` | Container depot yard stacking planner | C++20 |  |
| 217 | `lottrace` | lottrace - lot genealogy and recall case desk for a two-plant snack maker | Go 1.23 |  |
| 218 | `wafersort` | wafersort - STDF wafer-sort yield history, patterns and excursions | Rust stable |  |
| 219 | `stationrun` | stationrun - end-of-line test station runner for a contract manufacturer | C11 |  |
| 220 | `gpreflight` | gpreflight: CNC program preflight against the shop's machines | C++ |  |
| 221 | `furnaced` | furnaced - furnace run supervisor with recipe and pyrometry registers | C11 |  |
| 222 | `switchsheet` | switchsheet - switching schedule desk-checker for an 11 kV network | Python 3.12 |  |
| 223 | `sunspec-commission` | scom: inverter Modbus commissioning tool with a device simulator | TypeScript |  |
| 224 | `metervee` | metervee - interval meter data validation, estimation and editing | Go 1.23 |  |
| 225 | `faultrep` | faultrep: fault recording register and relay operation review | C11 |  |
| 226 | `dxf2assets` | dxf2assets: gas network CAD drawings to a connected asset register | C# 12 |  |
| 227 | `kpiforge` | kpiforge: RAN performance counter KPI compiler | Python 3.12 |  |
| 228 | `splicebook` | Fibre splice records with field changesets and merge | Go |  |
| 229 | `ipdrift` | IP address management drift reconciler | Rust |  |
| 230 | `linkpath` | Licensed microwave path checker | Rust stable (1.100) |  |
| 231 | `pciplan` | pciplan: PCI planner for a neutral host's indoor and small-cell networks | C++20 |  |
| 232 | `relayd` | relayd: telemetry relay that lives within a satellite link budget | Elixir 1.17.3 on Erlang/OTP 27.3.4.9 (us | erlang-otp 27.3 (user-space bob build, see toolchain), elixir 1.17.3 (user-space precompiled zip, see toolchain) |
| 233 | `blockplan` | blockplan: operating-theatre block-time planner with release rules, plan versions and a suggested allocation | Java 21 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 234 | `trayflow` | trayflow: sterile services tray turnaround planner for a contract decontamination unit | Go |  |
| 235 | `analyzerlink` | analyzerlink: analyser middleware for a veterinary diagnostic lab | TypeScript 5.6 on Node 22 |  |
| 236 | `cfrwatch` | cfrwatch: regulatory obligation register with change review | Go 1.23 (stdlib only) |  |
| 237 | `pactd` | pactd: contract obligations daemon with a query language | Python 3.12 |  |
| 238 | `retainrule` | retainrule: the records retention schedule as code for a research funding agency (revisions with transitions, classification, holds, approval chain, storage-team manifests and destruction certificates) | C# 12 / .NET 8 |  |
| 239 | `spendpub` | spendpub: council spending-over-£500 publication desk (publication profiles for two councils, supplier register driving redaction, review queue, immutable publication history, netting, checks pack) | Python 3.12 |  |
| 240 | `playlog-royalty` | playlog: playout logs to music-royalty returns for a small group of local FM stations | TypeScript 5.6 / Node 22 |  |
| 241 | `asrun` | asrun: TV as-run reconciliation and make-goods (traffic schedules vs two playout systems' logs, broadcast days, breaks, make-good proposals, rate-card value, group delivery, affidavits) | TypeScript 5.6 on Node.js 22 |  |
| 242 | `wiredesk` | wiredesk: news-wire ingest daemon for a newsroom (NewsML-G2 + legacy text wire, versions, embargoes, kills) | TypeScript 5.6 / Node 22 |  |
| 243 | `harvestsim` | harvestsim: harvest-day simulator, crew planner and dispatcher practice for a custom harvesting business | C# 12 / .NET 8 |  |
| 244 | `grainsettle` | grainsettle: grain elevator settlement for a farmer-owned co-op | Kotlin 2.0.21 on Temurin JDK 21 | temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine) |
| 245 | `msqueue` | msqueue: LC-MS platform run-queue planner with instrument sequence export | Python 3.12 |  |
| 246 | `ratingshift` | ratingshift: stage-discharge ratings, shifts and approved flow records for a contract gauge network | C11 | libncurses-dev (s10 only; ncursesw 6.x headers + libs) |
| 247 | `chromqc` | chromqc: chromatography batch QC with a method register and trending (ANDI netCDF reader, integration, calibration, bracketing, system suitability, review and sign-off, column trending) | C++20 |  |
| 248 | `articulate` | articulate: transfer credit articulation engine (a rule language for course-equivalency agreements, transcript evaluation with explanations, legacy import, effective dating, best allocation, faculty review) | Rust |  |
| 249 | `ossreturn` | ossreturn: EU VAT one-stop-shop returns ledger (a finance-owned rule file, ECB conversion, filed-returns ledger, cross-quarter corrections, adviser export, marketplace reconciliation) | TypeScript 5.6 on Node.js 22 |  |
| 250 | `blueroom` | blueroom: synthetic attack range for detection testing (seeded worlds of company logs, a scenario language with exact ground truth, rule scoring, rule-change regression, a minimal query and terminal view) | Rust |  |
| 251 | `bayrelay` | bayrelay - store-and-forward relay for 900 matatu ticket machines on patchy cellular | Rust 1.100.1 (edition 2024) |  |
| 252 | `tsfold` | tsfold - embedded store for a seismic network's miniSEED streams | Rust 1.100.1 (edition 2024) |  |
| 253 | `ladder` | ladder - training and grading bench for a PLC course | Rust 1.100.1 |  |
| 254 | `gcodels` | gcodels - language server for a machine shop's Macro B programs | Rust 1.100.1 (edition 2024) |  |
| 255 | `hivecell` | hivecell - firmware and bench sim for beehive weight loggers | Rust 1.100.1 |  |
| 256 | `lexpress` | lexpress - statute conversion engine for a legal publisher | Rust 1.100.1 (edition 2024) |  |
| 257 | `viewshed` | viewshed - wind-farm visibility engine for EIA studies | Rust 1.100.1 (edition 2024) |  |
| 258 | `otsift` | otsift - substation control commands in DNP3 and IEC 104 captures, reconciled against approved switching orders | Rust 1.100 stable |  |
| 259 | `passplan` | passplan - ground-station pass planner and uplink-plan editor for a student cubesat team | Rust 1.100 stable |  |
| 260 | `skylane` | skylane - 4D reservation index and conflict detection for a drone-delivery corridor network | Rust 1.100 stable |  |
| 261 | `floodcore` | floodcore - Rust rewrite of a flood-routing kernel behind its old C ABI, called by a legacy C driver and Python | Rust 1.100 stable | gcc, python3 |
| 262 | `fieldbook` | fieldbook - offline excavation notebook synced between dig tablets by USB bundle, with a Harris matrix and a find register | Rust 1.100 stable |  |
| 263 | `lockstep` | lockstep - deterministic RTS simulation core with fixed-point combat, lockstep over a simulated lossy link, and replays | Rust 1.100 stable |  |
| 264 | `stationbox` | stationbox - sandboxed runner for regional offices' QC scripts in a hydromet station-data pipeline, without root | Rust 1.100 stable | python3 |
| 265 | `pktgen` | pktgen - CCSDS space-packet code generator and decoder for a two-satellite mission | Rust 1.100 |  |
| 266 | `clicktrack` | clicktrack - dolphin click and whistle detector with a deployment ledger | Rust 1.100 (stable) |  |
| 267 | `shoreline` | shoreline - reliable file transfer for a sail-training ship's satellite link | Rust 1.100 |  |
| 268 | `inkrail` | inkrail - e-paper departure-sign renderer with Thai shaping and a panel cost model | Rust 1.100 |  |
| 269 | `asof` | asof - bitemporal feature engine for a fraud ML team | Rust 1.100 |  |
| 270 | `flamediff` | flamediff - offline profiler for a robot vacuum's main MCU | Rust 1.100 |  |
| 271 | `voicebank` | voicebank - speech-corpus ledger for an Accra speech lab | Python 3.12 |  |
| 272 | `unmix` | unmix - field-season late-blight survey on hyperspectral flights, built on spectral unmixing | Python 3.12 |  |
| 273 | `geezeval` | geezeval - evaluation harness for Amharic and Tigrinya OCR models | Python 3.12 (venv |  |
| 274 | `strait` | strait - ship-transit simulator for the Strait of Istanbul | C++20 |  |
| 275 | `cookhouse` | cookhouse - incremental asset cooker for a Montreal studio's in-house engine | C++20 (g++ 13) |  |
| 276 | `bandwidth` | bandwidth - NetFlow/IPFIX collector and Bikram Sambat billing for a community ISP in Solukhumbu | Go 1.22+ standard library only |  |
| 277 | `labelspool` | labelspool - specimen label spooler for a hospital lab's Zebra printers in Lima | Go 1.22+ standard library only |  |
| 278 | `i18nmod` | i18nmod - codemod moving a Jakarta marketplace monorepo from its in-house i18n API to the new one | TypeScript 5.6 on Node.js 24 |  |
| 279 | `overs` | overs: a ball-by-ball scoring REPL for a Lahore club cricket league (undo and edit, season figures, the league office's scoresheets, merging two scorers' books, a query language, smog and Ramadan interruptions with revised targets, a ten-season archive) | TypeScript 5.8 / Node 24 |  |
| 280 | `flipboot` | flipboot: an A/B boot policy for solar irrigation controllers, proved on a host simulator (power cuts at every write step, valves safe before flash writes, no swaps while the farm is watering, a boot-log flight recorder, signed images, header version 2, Ramadan legal time, staged rollouts) | C11 |  |
| 281 | `tslog` | tslog: a crash-consistent time-series store for SD-card river loggers in the Apuseni, with a host CLI (retention ring, seek by time, per-channel CSV, fsck after brown-outs, legacy v2 cards and their migration, hydrological days, 2 GB cards in 64 MB, a bounded power-up check, 4096-byte blocks, stitching a station's cards) | C11 |  |
| 288 | `cdledger` | cdledger: a tamper-evident controlled-drugs register for a hospital pharmacy (hash-chained entries, witness signatures with .NET ECDsa, signed checkpoints, exact quantities in mL and mg, corrections by dated note, crash-safe appends, an inspectors' verify naming the first bad entry, the night the clocks go back, two hospitals on one register) | F# 8 on .NET 8 SDK |  |
| 289 | `fixturegen` | fixturegen: a fixture scheduler for a regional netball zone (circle-method draws, a checker that explains every problem, travel and the harbour bridge, a constraint language with exact error positions, a whole-zone search under a counted node budget, washouts, an editor with undo, merging two convenors' copies, Wednesday grades) | F# 8 on .NET 8 SDK |  |
| 298 | `cuelite` | cuelite: an unattended lighting playback engine for a museum's foyer and facade (show files, a cue stack with exact crossfades, Art-Net output, sandboxed Lua effects from visiting designers with counted work, a schedule on Berlin's calendar and the district's light permit, an edit console with undo, show format 2 with 16-bit channels, several stacks in one show) | C11 |  |
| 300 | `credledger` | credledger: a credential inventory and rotation planner for 300 git repositories (gitleaks JSON and SARIF ingest, CODEOWNERS owners, consumers and a dependency-ordered rotation plan, PIPEDA breach records kept 24 months, its own scan of bare mirrors through git cat-file, hostile mirrors, history read once across forks, a trace of each credential to its commits, a monorepo under a heap limit, a second organisation) | C# 12 on .NET 8 SDK |  |
