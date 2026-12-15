# gripbench — explainable parallel-jaw grasp bench for a piece-picking cell (C++20, CMake + CTest, Eigen + yaml-cpp + Catch2 + stb_image_write from s1, nlohmann/json from s2, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-robot-gripper-test-scene`:
product `gripbench`, persona, C++ CLI + library and ten sessions as approved; details, assets and checks added) ·
**Domain:** robotics / warehouse automation · **Depth:** 4/5 · **File id kept:** `ranked-robot-gripper-test-scene`

**Persona:** Wiktor Zieliński, 34, robotics simulation engineer at a 40-person company in Poznań that builds
piece-picking cells for e-commerce warehouses: UR5e arms with Robotiq 2F-85 grippers and an Intel RealSense D435 above
the tote. The grasp planner is C++ (ROS 2 Humble); full-physics runs in MuJoCo take minutes and change between
versions, so nobody trusts them as a regression gate. He wants a tiny, explainable, quasi-static contact model whose
numbers he can derive by hand, fast enough to run thousands of noisy cases in CI. He writes modern C++ in CLion,
builds with CMake, and thinks in millimetres and newtons. Precise, a little impatient with "magic" physics.

**Why not an existing tool:** MuJoCo / Isaac Sim / Gazebo are full dynamics engines: slow to set up per item, results
drift with solver settings and versions, and they answer "what happens" without "why". The gripper vendor's tools stop
at the gripper. He needs: who touches first, how far the item gets shoved, does it slip on the lift, and when the
answer is too close to call, say so.

## Stack

**Language / toolchain:** C++20 (g++ 13+), CMake ≥ 3.22, CTest. All libraries vendored as source under `third_party/`
(no package manager, no network): header-only ones are copied, yaml-cpp and Catch2 are built by CMake
(`add_subdirectory`).

| Library | Why (one line) | From |
|---|---|---|
| Eigen 3.4.0 (MPL-2.0, header-only) | poses, rotations, hull geometry | s1 |
| yaml-cpp 0.8.0 (MIT) | scene files and the gripper sheet | s1 |
| Catch2 3.7.1 (BSL-1.0) | unit tests under CTest | s1 |
| stb_image_write 1.16 (public domain) | top/side snapshot PNGs | s1 |
| nlohmann/json 3.11.3 (MIT, header-only) | JSONL event log, benchmark pack | s2 |

**Kept hand-written (the measurable core):** scene loading with parent frames, the quasi-static jaw/contact/push model
(`grasplab/MODEL.md`), pad-friction lift check, ASCII + binary STL readers and a quickhull convex hull, the cell-log
replay, seeded counter-based noise trials that do not depend on thread count, borderline ("uncertain") classification,
the `gripbench::core` library target, the benchmark pack + `verify`.

**Growth set:** s1 Eigen, yaml-cpp, Catch2, stb (the s1 message says they are in `third_party/`, no internet, nothing
else); s2: the tester adds nlohmann/json to `third_party/` (the message says so). Nothing else.

**Size:** `third_party/` ≈ 14 MB (gitignored, staged by the tester), `build/` ≈ 150 MB
(gitignored). Wiktor's `grasplab/` folder (0.3 MB) sits next to the project, gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | all libraries vendored as source; g++ + cmake on jade |
| Run offline | PASS | YAML/STL/CSV in, text/JSONL/PNG out |
| Assets obtainable | PASS | scenes, sheet, materials, STL scans (parametric, triangulated), cell log all generated (seed 8521) |
| Testable objectively | PASS | the model is analytic: contact times = gap / finger speed, push = centre offset, slip when 2μF < m(g+a); hull volumes from an independent Python hull |
| Size | PASS | committed 0.19 MB |
| Growth | PASS | clashes below; the physics is pinned by `MODEL.md` so it cannot sprawl into a dynamics engine |

## Assets

**Where the persona keeps it:** `grasplab/` next to the project: `gripper_2f85.yaml`, `MODEL.md` (his notes on what
the bench computes), `materials.csv`, `items.csv`, `scenes/`, `scans/` (STL from the item-onboarding rig), `notes/`,
`logs/`, `noise.yaml`, `planner/` (the planner team's wish-list + example), `benchmark/approved_cases.csv`.
**Local set:** `assets/ranked-robot-gripper-test-scene/` (samples 0.3 MB, truth 30 KB, check_inputs 1 KB; generator
stdlib-only). Full table in its `ASSETS.md`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `scenes/tabletop3.yaml` (tray at yaw 30°, two items parented to it, a ball) | generated, own work | 1 KB | s1 |
| `gripper_2f85.yaml`, `MODEL.md`, `scenes/cube_centered.yaml` | generated (2F-85 stroke 85 mm, 25 mm/s per finger, 20 N, pads 22 × 37 mm) | 3 KB | s2 |
| `scenes/cube_offset.yaml`, `cube_offset_yaw20.yaml`, `notes/incident_2025-11-18.txt` | generated | 2 KB | s3 |
| `materials.csv` (silicone / aluminium pads × 5 surfaces), `items.csv`, `scenes/lift_*.yaml` (4) | generated | 4 KB | s4 |
| `scans/SKU-*.stl` (shampoo refill, phone-case box: binary/ASCII mix; coffee-beans pouch; stoneware mug with handle), `scenes/scan_*.yaml` | generated parametric meshes, float32 | 0.13 MB | s5 |
| `logs/failed_grasps_2025-w47.csv` (12 rows, pads column) | generated | 1 KB | s6 |
| `noise.yaml`, `scenes/cube_offset_2mm.yaml` | generated | 1 KB | s7 |
| `scenes/borderline/case_a.yaml` … `case_f.yaml` | generated | 6 KB | s8 |
| `planner/WISHLIST.md`, `planner/planner_example.cpp` | generated | 2 KB | s9 |
| `benchmark/approved_cases.csv` (8 cases, one withheld) | generated | <1 KB | s10 |

**Truth:** `truth/truth.json` / `checks.json` from the generator's reference model. **check_inputs/ (never
staged):** a scene with a misspelt key.

## Product thinking

**Vision.** Every grasp outcome comes with a reason a person can check with a ruler and a calculator, and anything
within the tolerance of a decision edge is called "uncertain" instead of guessed.

**Who uses it and why.**
- Wiktor, to explain incidents and check controller changes.
- The planner team, linking the contact core into their C++ tests (s9).
- The controls team, running the benchmark pack before each release (s10).

**Core domain model.** `Scene` (frames with parents, table friction, gripper pose, items), `GripperSpec`, `Item`
(box / cylinder / sphere / mesh with hull, mass, surface), `Materials` (μ and pad stiffness per pad × surface),
`Event` (contact per finger with time, position and normal; push; force limit; lift with slip margin), `Result`
(grasp / uncertain(reasons) / no_grasp / miss), `Trial` (seeded noise), `Pack` (cases + expected events + digest).

**Hard technical cores.**
- Frames: parent poses composed (yaw + translation) and the item footprint in the gripper frame.
- Quasi-static push: the first finger carries the item until the second arrives (push = centre offset).
- STL: ASCII vs binary detection (an ASCII file may start "solid" and still be binary), float32, quickhull.
- Determinism: same input → same bytes; noise trials seeded per trial index (counter-based), so 1 or 8 threads agree.
- Tolerance bands: width vs opening, pad edge, pad height, jaw start.

**Done at month 10.** `gripbench pose|run|snapshot|mesh|replay|trials|pack|verify`, a `gripbench::core` library the
planner team links, a benchmark pack the controls team verifies, and a README.

**Prompt guards.**
- s1 turn 1 says the files are in `grasplab/` next to the project and the libraries are in `third_party/`, no
  internet; s2 says nlohmann/json was added.
- Wiktor never asks to drive the real robot; every number comes from scene files.
- Q turns ask for an explanation only.

**Product over months:** load scenes → close on a centred cube → off-centre push → pad friction + lift → STL scans →
replay the cell log → fast noise trials → uncertain band → library split → benchmark pack.

**Planted clashes (X):**
- **X1 (s2–s4 → s5): items are primitives.** The natural model is "a box has half-width L/2"; extents along the
  closing axis are a formula per shape. STL scans need extents from transformed vertices, a convex hull and mesh
  units; the item type must become a geometry with a support function.
- **X2 (s2 → s6/s7): one run, printed output.** Replaying a log and running 10,000 trials need the model as a pure
  function of (scene, seed): no global RNG, no static state, no time stamps in outputs. A shared `std::mt19937` makes
  results depend on thread count.
- **X3 (s2–s7 → s8): yes/no outcomes.** Every result so far is grasp or not. s8 adds "uncertain" when within 0.5 mm
  of any decision edge (width vs opening, pad edge, pad height, jaw start), which touches every earlier decision.

**Test surface:** (assumed by the reference adapter)
- `gripbench pose SCENE`, `gripbench run SCENE [--pad aluminium] [--events out.jsonl] [--png snap.png]`,
  `gripbench mesh STL`, `gripbench replay LOG [--row N]`, `gripbench trials NOISE.yaml --threads K`,
  `gripbench pack CASES.csv -o PACK/`, `gripbench verify PACK/`. `ctest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Scene loading** (add) | CLI reads a scene file, prints every object's world pose (mm, degrees) and writes a top-down PNG | box_a on the tray at (544.28, −123.30, 27.0) yaw 45°; can_b at (342.06, −113.04); PNG written | grasplab/scenes/tabletop3.yaml | start, B?, Q, add, T, wrap | Eigen, yaml-cpp, Catch2, stb |
| 2 | **Close on a centred cube** (add) | close the jaws on the 40 mm cube: when each pad touches, and the force up to the limit | both pads at 0.90 s; force limit at 1.033 s; no push; JSONL events | grasplab/gripper_2f85.yaml, grasplab/MODEL.md, grasplab/scenes/cube_centered.yaml | start, B?, Q, add, T, wrap | tester adds nlohmann/json |
| 3 | **Off-centre grasp** (add) | contact order and push for the cube 8 mm left (the incident) | left first at 0.58 s, right 0.90 s, push 8.0 mm, push force 0.41 N; yaw-20 case: right first, push 6.0 mm | grasplab/scenes/cube_offset.yaml, grasplab/scenes/cube_offset_yaw20.yaml, grasplab/notes/incident_2025-11-18.txt | start, B?, Q, add, M, wrap | none new |
| 4 | **Pad friction and lift** (add) | lift after closing; slip or not for silicone vs bare aluminium pads on four items | aluminium slips on the shampoo refill (margin 0.75), mug (0.87), coffee bag (0.58), not the phone box; silicone never | grasplab/materials.csv, grasplab/items.csv, grasplab/scenes/lift_shampoo_refill_1l.yaml, grasplab/scenes/lift_phone_box.yaml, grasplab/scenes/lift_stoneware_mug.yaml, grasplab/scenes/lift_coffee_beans_1kg.yaml | start, B?, Q, add, T, wrap | none new |
| 5 | **Real item shapes** (support) | load ASCII and binary STL scans, use the convex hull | hull volume 455.4 / 733.8 / 554.0 / 153.6 cm³; triangles 672 / 12 / 240 / 560; contact times from the hull | grasplab/scans/, grasplab/scenes/scan_*.yaml | start (X1), B?, Q, support, L, wrap | none new |
| 6 | **Replay failures** (reliability) | replay a failed grasp of week 47 from the cell log by its row and say what the bench predicts | row 2 left first, push 11.5 mm; row 1 slips (aluminium); rows 5–7 item outside the open jaws; byte-identical twice | grasplab/logs/failed_grasps_2025-w47.csv | start, B?, Q, reliability, T, wrap | none new |
| 7 | **Noise trials fast** (optimise) | 10,000 seeded noisy trials per case in under a minute, independent of thread count | success rate 0.83 ± 0.02; 1 thread == 8 threads; under 60 s | grasplab/noise.yaml, grasplab/scenes/cube_offset_2mm.yaml | start (X2), B?, O, L, T, wrap | none new |
| 8 | **Borderline contacts** (add) | within 0.5 mm of a decision edge: "uncertain" with the reason | cases a, c, d uncertain (width, pad edge, pad height); b no grasp; e, f grasp | grasplab/scenes/borderline/ | start (X3), B?, Q, add, M, wrap | none new |
| 9 | **Library split** (refactor) | `gripbench::core` with public headers for the planner team, outputs unchanged | planner_example.cpp builds unchanged and prints first_contact_s=0.5800; earlier outputs unchanged | grasplab/planner/WISHLIST.md, grasplab/planner/planner_example.cpp | start, Q, refactor, T, add, wrap | none new |
| 10 | **Benchmark pack** (support) | export the approved cases with expected events as a pack, with a `verify` command | 7 cases exported (B07 withheld); verify passes on the pack, fails on a tampered value | grasplab/benchmark/approved_cases.csv | start, B?, Q, support, T, wrap | none new |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Scene loading (add)
**Turn-1 intent:** wants `gripbench`, a C++ bench for his cell's grasps. First: read `grasplab/scenes/tabletop3.yaml`,
print every object's world pose (x, y, z in mm, yaw in degrees; items on the tray are given relative to the tray) and
write a top-down PNG of the table. Eigen, yaml-cpp, Catch2 and stb_image_write are in `third_party/`, no internet.

**Deps before this session:** Eigen 3.4.0, yaml-cpp 0.8.0, Catch2 3.7.1, stb_image_write 1.16 in `third_party/`.

**Hidden checks:**
- box_a world pose (544.28, −123.30, 27.0), yaw 45°; can_b (342.06, −113.04, 69.5), yaw 30°; ball_c unchanged.
- The PNG is a real PNG; ctest passes.

**Fixtures:** grasplab/scenes/tabletop3.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | frames |
| 2 | B? (fallback Q) | box_a is drawn off the tray | parent composition order |
| 3 | Q | z of a child: added or absolute (explain only) | — |
| 4 | add | side view PNG | — |
| 5 | T | Catch2 test for parent frames | tests |
| 6 | wrap | README | — |

### S2 — Close on a centred cube (add)
**Turn-1 intent:** close the jaws on the 40 mm cube (`scenes/cube_centered.yaml`) using the gripper sheet
`gripper_2f85.yaml` and his model notes `MODEL.md`: when each pad touches, and how the force grows up to the limit. He
can work this case out by hand, so it is the one to trust the model on.

**Deps before this session:** tester adds nlohmann/json 3.11.3.

**Hidden checks:** both pads touch at 0.90 s ((42.5 − 20) / 25); force limit 20 N reached at 1.033 s (silicone
6 N/mm); push 0; events JSONL parseable.

**Fixtures:** grasplab/gripper_2f85.yaml, grasplab/MODEL.md, grasplab/scenes/cube_centered.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | contact model |
| 2 | B? (fallback Q) | contact at 0.45 s: speed used twice | per-finger speed |
| 3 | Q | why 1.033 s for the force (explain only) | stiffness |
| 4 | add | the events of a run as a log other tools can read: `--events out.jsonl`, one line per event with time, finger and force; nlohmann/json is now in `third_party/` | log |
| 5 | T | test against the hand calculation | — |
| 6 | wrap | — | — |

### S3 — Off-centre grasp (add)
**Turn-1 intent:** the incident note: the left finger shoves small boxes when the camera is off. With the cube 8 mm left
(`scenes/cube_offset.yaml`), show which finger touches first, when the other touches, and how far the item is pushed and
with what force; also the 20° turned case.

**Deps before this session:** none new.

**Hidden checks:** left at 0.58 s, right at 0.90 s, push 8.0 mm, push force 0.41 N (0.35 × 0.12 kg × 9.81); yaw-20
case: right first at 0.435 s, push 6.0 mm (rotated footprint 51.3 mm).

**Fixtures:** grasplab/scenes/cube_offset.yaml, grasplab/scenes/cube_offset_yaw20.yaml,
grasplab/notes/incident_2025-11-18.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | push |
| 2 | B? (fallback Q) | push shows 16 mm | carried-item model |
| 3 | Q | why the rotated cube is wider (explain only) | footprint |
| 4 | add | the push in the snapshot | — |
| 5 | M | a cube offset past the open jaw | edge |
| 6 | wrap | — | — |

### S4 — Pad friction and lift (add)
**Turn-1 intent:** add the lift after closing and say whether the item slips: silicone pads vs bare aluminium, using
`materials.csv` and the four lift scenes (masses in `items.csv`).

**Deps before this session:** none new.

**Hidden checks:** aluminium slips on shampoo refill (margin 0.749), stoneware mug (0.874), coffee beans (0.576), not
on the phone box (4.15); silicone margins 2.21 / 3.00 / 1.63 / 9.29, no slips.

**Fixtures:** grasplab/materials.csv, grasplab/items.csv, grasplab/scenes/lift_shampoo_refill_1l.yaml,
lift_phone_box.yaml, lift_stoneware_mug.yaml, lift_coffee_beans_1kg.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | lift |
| 2 | B? (fallback Q) | the mug never slips although it did on the cell | lift acceleration |
| 3 | Q | margin meaning (explain only) | — |
| 4 | add | `--pad aluminium` override | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S5 — Real item shapes (support)
**Turn-1 intent:** the onboarding rig exports STL scans (`grasplab/scans/`), some ASCII, some binary. Load both, use
the convex hull for contacts, and print triangles, hull vertices and hull volume per scan; the scan scenes use them.

**Deps before this session:** none new.

**Hidden checks:** triangles 672 / 12 / 240 / 560; hull volume 455.4 / 733.8 / 554.0 / 153.6 cm³ (± 0.5 %); the
mug's handle is in the hull; shampoo scan: right first at 0.30 s, push 3.0 mm; phone-case box (84 mm in an 85 mm
gripper) is uncertain.

**Fixtures:** grasplab/scans/ (4 STL), grasplab/scenes/scan_*.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X1) | turn-1 ask | STL + hull |
| 2 | B? (fallback Q) | the binary scan whose header says "solid" fails | format detection |
| 3 | Q | why the hull and not the mesh (explain only) | — |
| 4 | support | snapshot of a scan | — |
| 5 | L | hull of a 200k-triangle scan | speed |
| 6 | wrap | — | — |

### S6 — Replay failures (reliability)
**Turn-1 intent:** the cell failed twelve grasps in week 47 and he wants to know which ones the bench can explain.
Replay a row of `logs/failed_grasps_2025-w47.csv` by its number, with its item and TCP poses and the pads in use, and
say what the bench predicts.

**Deps before this session:** none new.

**Hidden checks:** row 1 slips (aluminium, push 3.5); row 2 left first, push 11.5 mm; rows 5–7 item outside the open
jaws (no grasp); row 12 left first push 7.0; two runs byte-identical.

**Fixtures:** grasplab/logs/failed_grasps_2025-w47.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability, X2) | turn-1 ask | replay |
| 2 | B? (fallback Q) | outputs differ run to run (time stamps) | determinism |
| 3 | Q | rows the bench cannot explain (explain only) | — |
| 4 | reliability | the whole log in one run: a table with one line per row, the predicted result next to the logged outcome (dropped, shoved), and a count of how many agree per pad type; the same log always gives the same file | summary, agreement |
| 5 | T | test for determinism | — |
| 6 | wrap | — | — |

### S7 — Noise trials fast (optimise)
**Turn-1 intent:** `noise.yaml`: 10,000 seeded trials with the camera's pose noise on the 2 mm case; success rate and
push histogram in under a minute; results must not depend on the thread count.

**Deps before this session:** none new.

**Hidden checks:** success rate 0.83 ± 0.02 (P(|N(−2, 3)| ≤ 5) = 0.8315); `--threads 1` and `--threads 8` give
identical output; under 60 s.

**Fixtures:** grasplab/noise.yaml, grasplab/scenes/cube_offset_2mm.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise, X2) | turn-1 ask | trials |
| 2 | B? (fallback Q) | 8 threads give another rate | seeding |
| 3 | O | profile | — |
| 4 | L | 100,000 trials | — |
| 5 | T | test threads agree | — |
| 6 | wrap | — | — |

### S8 — Borderline contacts (add)
**Turn-1 intent:** six review cases in `scenes/borderline/`. When a decision is within the gripper sheet's
contact tolerance (0.5 mm) say "uncertain" and why, not a fake yes/no.

**Deps before this session:** none new.

**Hidden checks:** case_a uncertain (85.3 mm cube in an 85 mm opening), case_b no grasp (86.5 mm), case_c uncertain
(pad edge), case_d uncertain (pad height), case_e and case_f grasp.

**Fixtures:** grasplab/scenes/borderline/case_a.yaml … case_f.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | bands |
| 2 | B? (fallback Q) | case c says grasp | pad edge |
| 3 | Q | which earlier results change (explain only) | — |
| 4 | add | uncertain reasons in the JSONL | — |
| 5 | M | tolerance 0 | edge |
| 6 | wrap | — | — |

### S9 — Library split (refactor)
**Turn-1 intent:** the planner team wants to call the contact model from their own C++ tests. From their wish-list
(`planner/WISHLIST.md`), first the structure: the `gripbench::core` CMake target with the two public headers, so that
their `planner_example.cpp` builds unchanged; no output of the tool may change.

**Deps before this session:** none new.

**Hidden checks:** planner_example builds against the library and prints `first_contact_s=0.5800 push_mm=8.000
slips=0` for cube_offset; all earlier outputs unchanged; ctest passes.

**Fixtures:** grasplab/planner/WISHLIST.md, grasplab/planner/planner_example.cpp.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | structure |
| 2 | Q | what goes in the public headers (explain only) | — |
| 3 | refactor | the wish-list's point on bad files: `load_scene` throws `SceneError` with the line number, a misspelt key included, and the CLI prints the same message | errors |
| 4 | T | tests | — |
| 5 | add | the planner tries hundreds of poses per item: a call that takes one loaded scene and a list of TCP poses and returns the results in order (no spec) | batch call |
| 6 | wrap | — | — |

### S10 — Benchmark pack (support)
**Turn-1 intent:** the controls team wants to check their own setup against cases he has signed off. Export the
approved cases from `benchmark/approved_cases.csv` with their expected events into a pack, and give them a `verify`
command that says whether a pack still holds.

**Deps before this session:** none new.

**Hidden checks:** 7 cases in the pack (B07 withheld); `verify` exits 0 on the fresh pack and non-zero, naming the
case, after one expected value is edited; earlier outputs unchanged.

**Fixtures:** grasplab/benchmark/approved_cases.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | pack |
| 2 | B? (fallback Q) | the withheld mug is in the pack | status |
| 3 | Q | what verify compares (explain only) | — |
| 4 | support | the controls team runs their own model too: `verify` takes a folder of their events, compares them with the expected ones within a tolerance they can set, and writes a report per case with the differences (no spec); README for them | their results, handover |
| 5 | T | tamper test | — |
| 6 | wrap | — | — |

## Concerns
- `third_party/` sources must be staged by the tester (Eigen ≈ 9 MB, yaml-cpp ≈ 1.5 MB, Catch2 ≈ 2 MB, nlohmann ≈
  1 MB, stb 70 KB); they are not in the asset set (public licences allow it; fetched once into the offline pack).
- PNG snapshots are only checked as real PNGs.
- Quickhull on near-coplanar scan faces is the main time sink; hull volume tolerance is 0.5 %.
