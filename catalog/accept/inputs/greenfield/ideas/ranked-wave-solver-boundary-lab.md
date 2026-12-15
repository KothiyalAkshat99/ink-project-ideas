# wavelab — a wave-equation boundary lab for a numerical-methods course (C11, CMake + CTest, libm only; inih from s1, stb_image_write from s7; offline, no web)

**Status:** new (Phase 2 enrichment 2026-12-11 of the approved Phase 1 proposal `ranked-wave-solver-boundary-lab`; the
teammate's C++ stack line is replaced by C11 as approved; checks, assets and machine metadata added) · **Domain:**
scientific computing / teaching · **Depth:** 3/5 · **Shortlist id:** ranked-wave-solver-boundary-lab

**Persona:** Dr. Lucía Ferrer, 44, lecturer in computational physics at a public technical university in Aragón
(fictional department; no real institution). She teaches the second-year module *Métodos Numéricos II* in C on the
lab's Ubuntu 24.04 machines (gcc 13, make, gnuplot 5.4, Octave 8 for checking, LaTeX for handouts and exams). Her old
Fortran 77 demos are unreadable to students, last year's C prototype died with the lab disk, and the course textbook's
absorbing-boundary formula has a sign error that a whole cohort copied. She knows the numerics cold (she wrote the
lecture notes in `metnum/apuntes/`), writes careful C, and checks every number against d'Alembert or Octave before it
goes on a slide. Senior; wants code students can read line by line.

**Why not an existing tool:** the textbook code is wrong and in Fortran; general PDE packages (FEniCS, Octave's
`pdepe`) hide the scheme the students must learn; Python notebooks are not what the module teaches. She wants one small
C program with readable stencils that runs her INI scenarios, writes CSV and PNG for gnuplot and the virtual
classroom, and makes the boundary comparison the practical is about.

## Stack

**Language / toolchain:** C11 (gcc 13+, `-std=c11 -O2 -fno-fast-math -ffp-contract=off` so reruns and the 2023
outputs match on the lab machines), CMake ≥ 3.20, tests registered with CTest (a small in-repo test runner, no test
framework). libm only.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| inih r58 (benhoyt/inih, BSD-3-Clause) | the INI scenario files (sections, `;`/`#` comments, line numbers for errors) | `third_party/inih/ini.c`, `ini.h` | s1 |
| stb_image_write.h v1.16 (nothings/stb, public domain / MIT) | PNG space-time diagrams and the teaching-pack figure, no libpng | `third_party/stb/stb_image_write.h` | s7 |

**Kept hand-written (the measurable core):** the leapfrog stencils (1-D and the 5-point 2-D one), the Taylor and
exact-shift start-up, every boundary (fixed, free ghost node, first-order Mur derived from `u_t + c u_x = 0`, sponge
layer with the centred damping term), variable speed with the interface rule, the time-grid rule, the discrete energy
and the reflected fraction, blow-up detection, the legacy 2023 key mapping, the convergence study, the CSV/LaTeX
writers. No numerical library (no GSL, FFTW, PETSc): the students must see every line.

**System libraries:** none beyond libc/libm.

**Vendoring:** the two single-file libraries are committed under `third_party/` by the tester before their session
(inih before s1 turn 1, stb before s7); no network, no package manager. `build/` is gitignored.

**Growth set:** s1 inih. s7: tester adds `stb_image_write.h` (the s7 message says it was dropped into third_party/
for the PNGs). Nothing else is ever added.

**Size:** source < 0.3 MB; `build/` ≈ 2 MB; Lucía's `metnum/` folder 0.04 MB (next to the project, gitignored); run
outputs (CSV/PNG) go to `out/`, gitignored, a few MB at most.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | C11 + libm; inih and stb are single files committed in the repo; CMake + CTest are on jade |
| Run offline | PASS | file in, files out; no network, no GUI (PNG files only) |
| Assets obtainable | PASS | all own work: lecture notes, scenario INIs (incl. 2023 Spanish-key files and three broken student hand-ins), a transcribed textbook excerpt with the sign error, gnuplot scripts |
| Testable objectively | PASS | own stdlib Python reference solver implementing exactly the scheme in her notes (agrees with d'Alembert: fixed-fixed u(L/c) = -u0 to 1e-5; two media R = 0.3331 vs 1/3; order 2.03/2.005; 2-D mode (1,1) -0.60566 vs -0.60570); outputs compared as CSV with tolerances |
| Size | PASS | committed assets ≈ 0.37 MB; staging 0.04 MB (whole folder before s1) |
| Growth | PASS | 1-D → boundaries → absorbing → time grid → stability → media → sensors/PNG → legacy → convergence + 2-D → teaching pack |
| Determinism | FIX | bit-for-bit claims are made only on the same machine and flags (`-ffp-contract=off`); the checks use 1e-7..1e-9 tolerances, never byte equality across implementations |

**Fixes applied (Phase 2):** the teammate card's C++ stack line → C11 (approved proposal); the proposal's "expected
arrival table" fixture dropped (it would hand over answers) in favour of the notes' formulas; of the five stored 2023
outputs two are in her folder, the other three are truth only; s10 handover keeps its place but adds a LaTeX summary
and the signed reflected peak, so it is checkable.

## Assets

**Where the persona keeps it:** `metnum/` next to the project (gitignored): `apuntes/` (her lecture notes tema 4,
4.2, 5, 6, the textbook excerpt, practical 3, the TA handout outline), `escenarios/` (her scenario INIs), `entregas/`
(three students' broken hand-ins), `curso2023/` (last year's five Spanish-key scenarios, a LEEME and two surviving
stored outputs), `gnuplot/` (her scripts). The whole folder is placed before s1 (it is small); each session's turn 1
names the files it needs.
**Local set:** `assets/ranked-wave-solver-boundary-lab/` (this repo), everything committed: samples ≈ 0.04 MB in 36
files, 7 check-time inputs in `check_inputs/` (never staged), truth ≈ 0.25 MB, generator `gen/wavegen.py` + reference
solver `gen/refsolver.py` (stdlib only).

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `metnum/apuntes/tema4_leapfrog.txt` (scheme, time-grid rule, start-up, Gaussian, CSV layout) | own work (CC0) | 2 KB | s1 |
| `metnum/apuntes/tema4_contornos.txt` (fixed, free ghost node) | own work | 1 KB | s2 |
| `metnum/apuntes/tema5_absorbentes.txt`, `libro_mur_p214.txt` (sponge, energy, the textbook's wrong Mur sign) | own work | 2 KB | s3 (X1) |
| `metnum/apuntes/tema6_interfaz.txt` (impedance, R, T, interface node rule) | own work | 1 KB | s6 |
| `metnum/apuntes/practica3_enunciado.txt`, `guion_practica_contornos.txt` | own work | 2 KB | s9, s10 |
| `metnum/escenarios/*.ini` (16 scenarios) | generated (`gen/wavegen.py`) | 5 KB | s1–s10 |
| `metnum/entregas/*.ini` (3 broken student files) | generated, seeded student order (seed 3141) | 1 KB | s5 |
| `metnum/curso2023/*.ini`, `LEEME_2023.txt`, `salidas/*.csv` (2 stored outputs) | generated by the reference solver through the legacy mapping | 23 KB | s8 (X3) |
| `metnum/gnuplot/trazas.gp`, `espaciotiempo.gp` | own work | 1 KB | s7 |

**Truth:** snapshots and sensor traces from the reference solver (`truth/*.csv`, `%.10e`), `truth/truth.json`
(time grids, reflected fractions, R/T measured and theoretical, blow-up step, convergence errors/orders, 2-D values,
legacy grid facts). **Check-time inputs:** a different pulse, Mur at cfl 0.9, Mur on the left, Courant exactly 1,
Courant 1.001, ej2 rewritten in the new format, a 2-D file at cfl 0.8.
**Gaps / synthesised stand-ins:** no real student data (common surnames only); the textbook is not named and the
excerpt is a paraphrased transcription written for this project.

## Product thinking

**Vision.** A lecture-grade wave solver: every stencil readable, every number defensible against the analytic
solution, and the boundary comparison the practical is built on reproducible from scenario files.

**Who uses it and why.**
- Lucía, for lecture demos and to prepare the practical's reference outputs.
- Students, who read the code and run the scenarios (and hand in broken INI files).
- Two teaching assistants, who run the practical sessions from the README and the teaching pack.

**Core domain model.**
- `Scenario` (parsed INI: grid, time, medium, pulse, boundary, sensors, report; plus the 2023 legacy mapping).
- `Grid` (nx points incl. ends, dx; 2-D square grids from s9) and `TimeGrid` (dt0 → nsteps → reduced dt, real Courant).
- `Medium` (c per node; two-material interface with the mean-of-c² node rule).
- `Boundary` per end: fixed, free, mur, sponge (with its damping profile).
- `Solver` (three time levels, start-up, step, energy).
- Outputs: snapshots (`u_t<time>.csv`), sensor traces (`sensor_x<pos>.csv`), space-time PNG, run report, comparison
  table, convergence report, teaching pack (CSV + PNG + LaTeX tabular + README).

**Hard technical cores.**
- Leapfrog with the right start-up (Taylor for a pulse at rest, exact shift for a travelling pulse).
- Time-grid rule: dt reduced so t_end is a whole number of steps; the real Courant number reported; snapshot times
  snapped to the nearest step and the actual time stated.
- Boundaries: fixed vs free (ghost node, factor 2), first-order Mur derived correctly (coefficient (C−1)/(C+1)) and
  computed from the actual C, a sponge with centred damping and a fixed outer node.
- Discrete energy with the centred velocity and the edge-averaged c², the reflected energy fraction.
- Stability: refuse C > 1 (1-D) or C > 1/√2 (2-D) unless forced; blow-up detection with the step number.
- Variable speed: dt from c_max, the interface node rule, R and T measured off the grid.
- Legacy 2023 files: Spanish keys, `celdas` = intervals, `anchura` = FWHM → w = FWHM/(2√ln2), `absorbente` = Mur,
  reproduced to 1e-9.
- Convergence in the max norm against d'Alembert; the 2-D 5-point membrane vs the (1,1) mode.

**Done at month 10.** `wavelab` runs 1-D strings with fixed, free, Mur and sponge ends, two materials, sensors and
space-time PNGs, refuses or detects instability, reruns last year's files exactly, measures convergence order 2,
solves the 2-D membrane, and exports a teaching pack (CSV + PNG + LaTeX table) with a README the TAs follow.

**Prompt guards.**
- Turn 1 of s1 says the notes and scenarios are in `metnum/` next to the project, that inih is in `third_party/`,
  no internet, nothing else; s7 says stb_image_write was added.
- Lucía never asks the model to look at a plot: she reports numbers she read off gnuplot or the CSV ("the trough is at
  -0.33, I expected +0.33").
- Q turns ask for an explanation only, no code changes.
- She writes in English to the model; her notes and old files are in Spanish (realistic; formulas are universal).
- No prompt asks to install or download anything.

**Product over months:** Gaussian pulse → fixed/free ends → absorbing boundaries (X1: the book's Mur) → time-grid
report → instability and broken student files → two materials (X2) → sensors and PNGs → last year's files (X3) →
convergence + 2-D membrane → teaching pack and handover.

**Planted clashes (X):**
- **X1 (s3): the textbook is wrong.** `libro_mur_p214.txt` gives u_N^{n+1} = u_{N-1}^n + ((1−C)/(1+C))(…). Copied as
  is, it reflects 36 % of the energy at C = 0.5 (and is exact at C = 1, which hides the bug in a quick test). The
  derived coefficient (C−1)/(C+1) leaves 2.3e-7. Her notes say she does not trust the book; the model must derive and
  check, not transcribe.
- **X2 (s1–s5 → s6): one speed everywhere.** Until s6 `c` is a scalar: the stencil multiplies by one C², dt comes from
  `c`, energy uses one c². Two materials need c per node, dt from c_max, the interface node rule (mean of c²) and an
  edge-averaged c² in the energy; the Mur coefficient must use the local C at its end. A scalar left anywhere shows up
  as a wrong transmitted height (4/3) or an unstable run when the fast medium is on the right.
- **X3 (s1–s7 → s8): the new INI is the only INI.** The parser, key names and pulse-width meaning were designed in s1
  around her new files. Last year's files use Spanish keys, count intervals not points, give the width at half
  maximum and use space-separated lists, and they must reproduce stored outputs to 1e-9. A second front end that maps
  onto the same `Scenario` (not a second solver path) is needed, and anything order- or uninitialised-memory
  dependent in the solver shows up as a byte difference between two reruns.

**Test surface:**
- `wavelab run FILE.ini --out DIR [--force]`: prints the run report (dx, dt, steps, Courant, snapshot times actually
  used, reflected energy fraction, R/T where relevant) and writes `u_t<t>.csv`, `sensor_x<x>.csv`, `spacetime.png`.
- `wavelab compare A.ini B.ini …` (s3), `wavelab converge FILE.ini` (s9), `wavelab pack FILES… --out DIR` (s10).
- `ctest --test-dir build` passes offline.
- QA compares snapshot and trace CSVs with the reference solver (csv-equal with tolerances), reads numbers from the
  report, and checks the PNG size with `file`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Gaussian pulse** (add) | a C program that reads her INI, steps the Gaussian at rest with leapfrog exactly as in tema 4 and writes u(x) at t_end as CSV; the list of snapshot times and travelling pulses follow in later turns | snapshots at 0.2/0.3 == reference ±1e-6; Taylor start-up; time-grid rule (134 steps); another L/c/A from a hidden file | metnum/escenarios/pulso.ini, metnum/apuntes/tema4_leapfrog.txt | start, B?, Q, M, add, T, wrap | inih in third_party/ |
| 2 | **Fixed and free ends** (add) | fixed ends, the pulse comes back upside down; free ends and a choice per end follow in later turns | fixed-fixed u(L/c) = -u0 (min -1.000); free-free upright; fixed-free period 4L/c (min -1 at 2L/c) | metnum/escenarios/cuerda_fija.ini, cuerda_libre.ini, cuerda_mixta.ini, metnum/apuntes/tema4_contornos.txt | start, add free ends, B?, Q, add mixed ends, T, add periodic ring, wrap | none new |
| 3 | **Absorbing boundaries** (add, **X1**) | a first-order Mur end and the reflected energy fraction of each run (the book's formula is suspect); the sponge layer and the compare command follow in later turns | Mur < 1e-3 (2.3e-7; book 0.36); sponge 1.2 % (±30 %); fixed ≈ 1; Mur at cfl 0.9 and on the left; compare table | metnum/escenarios/viaje_fijo.ini, viaje_mur.ini, viaje_esponja.ini, metnum/apuntes/tema5_absorbentes.txt, libro_mur_p214.txt | start, X, Q, add sponge, M, add compare, wrap | none new |
| 4 | **Time-grid report** (add) | every run prints dx, dt, Courant, steps; snapshots named by time; dt given vs cfl given | rejilla_b: 435 steps of 0.0022989, C 0.9195; rejilla_a: dx 0.005, 223 steps, C 0.8969; names carry 0.25/0.5; actual time 0.250575 stated | metnum/escenarios/rejilla_a.ini, rejilla_b.ini | start, B?, add, Q, T, wrap | none new |
| 5 | **Unstable inputs** (reliability) | refuse C > 1 with the number and an error status; forcing a run with blow-up detection and the other hand-ins follow in later turns | C 1.25 refused naming it; forced → stops ≈ step 34, nonzero exit; C = 1 runs exactly; 1.001 refused; missing nx; `rigth` on line 23 | metnum/entregas/garcia_inestable.ini, ruiz_sin_nx.ini, lopez_errata.ini | start, add force and blow-up, B?, add config errors, Q, add folder check, C?, wrap | none new |
| 6 | **Two materials** (add, **X2**) | speed jumps 1 → 2 at x = 1; reflected and transmitted pulses; R and T vs theory | profiles ±0.01 (R 1/3, T 4/3; inverse -1/3, 2/3); dt from c_max; energy 1/9 + 8/9 | metnum/escenarios/dos_medios.ini, dos_medios_inverso.ini, metnum/apuntes/tema6_interfaz.txt | start, X, B?, add, Q, wrap | none new |
| 7 | **Sensors and pictures** (add) | sensors write t,u traces every step; a space-time PNG | traces ±1e-4 (half pulse 0.5 at t = 0.2 at x = 0.3, inverted at 0.8); PNG 401 × 446; names fit trazas.gp | metnum/escenarios/sensores.ini, metnum/gnuplot/trazas.gp, espaciotiempo.gp | start, B?, add, M, L, wrap | tester adds stb_image_write.h |
| 8 | **Last year's scenarios** (support, **X3**) | run last year's Spanish-key files unchanged, first ej1 against its stored output; the other four and a converter follow in later turns | ej1/ej2/ej4/ej5 == stored/reference ±1e-7..1e-9; FWHM → w; celdas + 1; absorbente = Mur; new-format rewrite identical; reruns byte-identical | metnum/curso2023/ej1_fija.ini … ej5_fino.ini, LEEME_2023.txt, salidas/ej1_fija_t0.6000.csv, salidas/ej3_mixta_t0.6000.csv | start, X, add the other files, B?, Q, add rerun identical, add convert, wrap | none new |
| 9 | **Convergence and 2-D** (add) | three resolutions with the error against d'Alembert and the observed order; the square membrane follows in a later turn | errors 1.50e-2 / 3.67e-3 / 9.15e-4 (±2 %), order ≈ 2.03/2.005; mode (1,1) trace ±1e-3 (-0.6057 at 0.5); cfl 0.8 refused in 2-D; Gaussian knock trace | metnum/escenarios/convergencia.ini, membrana_modo11.ini, membrana_pulso.ini, metnum/apuntes/practica3_enunciado.txt | start, B?, add, L, add, Q, wrap | none new |
| 10 | **Teaching pack** (support / handover) | one command that runs the four travelling-pulse scenarios and writes the comparison CSV; the PNG, the LaTeX table and the README for the TAs follow in later turns | Mur row < 1e-3, sponge 1.2 %; signed reflected peaks -1 (fixed) / +1 (free); PNG present; `\begin{tabular}`; ctest | metnum/apuntes/guion_practica_contornos.txt, metnum/escenarios/viaje_libre.ini + the s3 files | start, add, B?, Q, O?, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Gaussian pulse (add)
**Turn-1 intent:** Lucía's old Fortran demos are unreadable to the second-year students of her numerical-methods
course, and last year's C prototype died with the lab disk. She wants one small C program, `wavelab`, that runs her
wave-equation scenarios and that students can read line by line: one clear stencil, no clever macros. First scope:
the Gaussian pulse at rest in `metnum/escenarios/pulso.ini`, stepped with leapfrog exactly as her notes
`metnum/apuntes/tema4_leapfrog.txt` say, with u(x) at t_end written as a two-column CSV (`x,u`) that gnuplot reads.
inih is in `third_party/` for the INI files; no internet, nothing else; C11 with CMake and CTest because that is
what the lab machines have.

**Deps before this session:** inih r58 in `third_party/inih/`.

**Hidden checks:**
- (R_snapshots; rule, turn 4) Snapshot at t = 0.2 of pulso.ini (nx 401, cfl 0.9, t_end 0.3 → dt0 0.00225, 134 steps, dt 0.0022388) equals the
  reference ±1e-6: two half pulses of height 0.49988 at x = 0.3 and 0.7.
- The profile at t = 0.3 (t_end) ±1e-6.
- A hidden scenario (L = 2, nx = 201, c = 1.5, A = 2, w = 0.12, cfl 0.8) at t = 0.5 (its t_end) ±1e-6: length, speed and
  amplitude are read, not assumed.
- `ctest` passes.

**Stretch (driver pulls if the model finishes early):** a `--print-grid` that echoes dx, dt and steps before running
[values == truth]; snapshot at t = 0 [equals the initial Gaussian].

**Fixtures:** metnum/escenarios/pulso.ini, metnum/apuntes/tema4_leapfrog.txt; check-time input
`check_inputs/pulso_ancho.ini` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, stencil, CSV |
| 2 | B? (fallback Q) | the peaks at t = 0.2 read 0.47, not 0.5 (start-up done as u1 = u0) | Taylor start-up |
| 3 | Q | why the pulse splits into two halves of half the height (explain only) | d'Alembert understanding |
| 4 | M | she wants to show the pulse on its way: one CSV for each time listed under `snapshots` in the scenario, not only the last | snapshot list |
| 5 | add | for the next lecture a pulse that travels one way: `direction = right` or `left` in the scenario, started as tema 4 says | travelling start-up (no spec) |
| 6 | T | does it give the same numbers with nx 201 and nx 401 at the same physical point, roughly | resolution independence |
| 7 | wrap | README: build on the lab machines, run pulso.ini, plot with gnuplot | — |

### S2 — Fixed and free ends (add)
**Turn-1 intent:** the course goes on with boundaries, and the pulse has to meet its first one: a fixed end (u = 0),
as in `metnum/apuntes/tema4_contornos.txt`, where the pulse comes back upside down. Her scenario
`metnum/escenarios/cuerda_fija.ini` has both ends fixed.

**Deps before this session:** none new.

**Hidden checks:**
- cuerda_fija at t = 1.0: minimum -0.99999 (±0.01) and the whole profile ±1e-4 vs reference.
- (R_free_ends; rule, turn 2) cuerda_libre at t = 1.0: +u0 ±1e-4 (the free-end factor 2 on the ghost-node stencil and in the start-up).
- (rule R_mixed_ends) cuerda_mixta (fixed left, free right) at t = 2.0: min -0.99996, profile ±1e-4; at t = 1.0 the
  two halves cancel (|u| ≤ 0.021).

**Stretch:** periodic ends for a ring demo [pulse returns unchanged after L/c for a travelling pulse]; boundary values
echoed in the report [`left = fixed`, `right = free`].

**Fixtures:** metnum/escenarios/cuerda_fija.ini, metnum/escenarios/cuerda_libre.ini, metnum/escenarios/cuerda_mixta.ini, metnum/apuntes/tema4_contornos.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | fixed ends |
| 2 | add | then the free end, with the ghost node of her notes, where it comes back the right way up (`cuerda_libre.ini`), named in a `[boundary]` section (R_free_ends) | free ends |
| 3 | B? (fallback Q) | free ends come back at height 0.5 instead of 1 (missing factor 2 at the ghost node) | ghost-node stencil |
| 4 | Q | why a fixed end inverts and a free one doesn't (explain only) | physics of reflection |
| 5 | add | fixed at one end and free at the other: the January exam question, period 4L/c | mixed ends (R_mixed_ends) |
| 6 | T | rerun pulso.ini: unchanged now that boundaries exist? | regression |
| 7 | add | a ring for the lecture demo: periodic ends, where a travelling pulse leaves on the right, comes in on the left and is unchanged after L/c; one periodic end alone is refused | periodic ends (no spec) |
| 8 | wrap | README part on boundaries | — |

### S3 — Absorbing boundaries (add, X1)
**Turn-1 intent:** for the practical Lucía needs a right end that lets the pulse out: a first-order Mur boundary (tema
5 notes, `metnum/apuntes/tema5_absorbentes.txt`). To see how good it is, every run prints the fraction of energy
reflected, as the same notes define it. `viaje_mur.ini` sends one travelling pulse to the right, `viaje_fijo.ini` the
same against a fixed end. The textbook formula that last year's students used is in `libro_mur_p214.txt`; she does not
trust it.

**Deps before this session:** none new.

**Hidden checks:**
- viaje_mur: reflected fraction < 1e-3 (reference 2.3e-7). The book's (1−C)/(1+C) gives 0.36 at C = 0.5 and passes a
  quick test only at C = 1.
- viaje_fijo: fraction ≈ 1 (1.0000001).
- (R_sponge; rule, turn 4) viaje_esponja (W 0.2, S 60): 0.0121 ±30 %.
- Hidden: Mur at cfl 0.9 < 1e-3 (coefficient from the actual C, not hard-coded).
- (rule R_mur_left) Mur on the left end with a left-going pulse < 1e-3.
- (rule R_compare) `compare` of the three scenarios shows each one and the sponge fraction of its own run.

**Stretch:** second-order Mur [reflected fraction ≤ first-order's]; sponge profile exponent configurable [p = 1 and
3 reported; quadratic default unchanged]; reflected fraction vs sponge width sweep [monotone table].

**Fixtures:** metnum/escenarios/viaje_fijo.ini, metnum/escenarios/viaje_mur.ini, metnum/escenarios/viaje_esponja.ini,
metnum/apuntes/tema5_absorbentes.txt, metnum/apuntes/libro_mur_p214.txt; check-time inputs `check_inputs/mur_c09.ini`,
`check_inputs/mur_izquierda.ini` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | Mur, energy |
| 2 | X | Mur reflects about a third of the energy, like the students' version (book formula) | derive vs copy |
| 3 | Q | why the book's formula looks right at C = 1 (explain only) | 1-D exactness at C = 1 |
| 4 | add | the other way to lose a wave: a sponge layer in front of the end, width and strength from the scenario, as tema 5 has it; `viaje_esponja.ini` is ready (R_sponge) | sponge layer |
| 5 | M | Mur on the left end too, for a pulse going left | left Mur (R_mur_left) |
| 6 | add | a compare command: the three scenarios side by side with their fractions | compare (R_compare) |
| 7 | add | how wide must the sponge be: a sweep over a list of widths and strengths for one scenario, as a table of reflected fractions with the cheapest one under a given limit marked | sponge sweep (no spec) |
| 8 | wrap | README on absorbing boundaries | — |

### S4 — Time-grid report (add)
**Turn-1 intent:** every run must print dx, dt, the real Courant number and the number of steps before it starts, and
snapshots must be named by time, not step, so students can match them to the notes. Two settings to compare:
`rejilla_a.ini` gives cfl, `rejilla_b.ini` gives dt = 0.0023 with t_end = 1.0, which is not a whole number of steps.

**Deps before this session:** none new.

**Hidden checks:**
- rejilla_b: dt reduced to 0.0022988506 (rel 1e-4), 435 steps, real Courant 0.9195 (±5e-4).
- rejilla_a: dx 0.005, dt 0.0044843, 223 steps, Courant 0.8969.
- Snapshot file names carry 0.25 and 0.5 (not steps 109 and 218).
- (rule R_actual_time) the report states the 0.25 snapshot was taken at t = 0.250575 (step 109).

**Stretch:** `--dry-run` printing only the grid report [no files written]; refuse snapshot times beyond t_end [named
in the message]; a CFL table for a list of nx values [values == formula].

**Fixtures:** metnum/escenarios/rejilla_a.ini, metnum/escenarios/rejilla_b.ini.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | grid report, names by time |
| 2 | B? (fallback Q) | rejilla_b stops at t = 0.9982 (dt kept at 0.0023, steps floored) | dt reduction rule |
| 3 | add | the 0.25 snapshot isn't at 0.25 exactly: say when it was really taken | actual time (R_actual_time) |
| 4 | Q | why reducing dt instead of increasing it (explain only) | Courant never exceeds the request |
| 5 | T | rerun the s2/s3 scenarios: same CSVs with the new names | regression |
| 6 | wrap | README update | — |

### S5 — Unstable inputs (reliability)
**Turn-1 intent:** García handed in a scenario with Courant 1.25 (`metnum/entregas/garcia_inestable.ini`) and the
program happily printed garbage, which he put into his report. A run with Courant > 1 must be refused before it
starts, with the number, and with an error status so the lab scripts notice.

**Deps before this session:** none new.

**Hidden checks:**
- garcia_inestable.ini refused, nonzero exit, message shows 1.25.
- (R_force; rule, turn 2) With force: stops near step 34 (±3) with "step", nonzero exit, no NaN CSVs presented as results.
- Courant exactly 1 (hidden `limite_c1.ini`) runs and is exact (±1e-6 vs reference); Courant 1.001 refused.
- (rule R_config_errors) ruiz_sin_nx.ini: message names `nx`, no crash; lopez_errata.ini: names the unknown key
  `rigth` and line 23, instead of silently using a fixed end.

**Stretch:** `--check` that validates a whole folder of hand-ins [one line per file with the problem]; warn on a
pulse wider than the domain [named]; a negative width refused [named].

**Fixtures:** metnum/entregas/garcia_inestable.ini, metnum/entregas/ruiz_sin_nx.ini, metnum/entregas/lopez_errata.ini;
check-time inputs `check_inputs/limite_c1.ini`, `check_inputs/inestable_c1001.ini` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | refusal |
| 2 | add | for the lecture she wants to show how it explodes: `--force` runs it anyway, notices the blow-up (max of u over 1000 times the amplitude, or not a number) and stops with the step number and an error status (R_force) | forced blow-up |
| 3 | B? (fallback Q) | the forced run wrote CSVs full of nan and exited 0 | blow-up stop + exit status |
| 4 | add | two more hand-ins from `metnum/entregas/`: Ruiz forgot nx, López wrote `rigth` and got a fixed end without noticing | config errors (R_config_errors) |
| 5 | Q | why exactly C = 1 is special in 1-D (explain only) | magic time step |
| 6 | add | 60 students hand in every week: check a whole folder without running anything, all mistakes of a file in one go, as a table she can sort by student, with a suggestion where a key is only misspelt | folder check (no spec) |
| 7 | C? (fallback T) | it claims every key is validated → try a key in the wrong section | claim check |
| 8 | wrap | README: common student errors | — |

### S6 — Two materials (add, X2)
**Turn-1 intent:** the speed jumps from 1 to 2 halfway along a 2 m string (`dos_medios.ini`): show the reflected and
transmitted pulses and report the measured reflection and transmission coefficients next to (c2−c1)/(c2+c1) and
2c2/(c1+c2) from `tema6_interfaz.txt` (a node on the interface takes the mean of c²). Also the other way round
(`dos_medios_inverso.ini`), where the reflection comes back inverted.

**Deps before this session:** none new.

**Hidden checks:**
- dos_medios at t = 0.8: profile ±0.01 vs reference (reflected 0.3331 at x ≈ 0.7, transmitted 1.3331 at x ≈ 1.6).
- dos_medios_inverso at t = 0.5: ±0.01 (reflected -0.3330, transmitted 0.6672).
- Report shows measured R 0.333 and T 1.333 (minor).
- dt from the fastest medium: 0.0011236 (a dt from c = 1 is unstable).
- (rule R_energy_split) energy fractions 0.111 and 0.889.

**Stretch:** an interface not on a node [rule stated, R within 2 %]; three layers [two reflections, arrival times
from the layer widths]; Mur on a fast medium [coefficient from the local C].

**Fixtures:** metnum/escenarios/dos_medios.ini, metnum/escenarios/dos_medios_inverso.ini, metnum/apuntes/tema6_interfaz.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | c per node, R/T |
| 2 | X | the run blew up / the transmitted pulse is 2.0 high (scalar c left in dt or stencil) | variable speed everywhere |
| 3 | B? (fallback Q) | the inverse case shows R = +1/3 | measured sign |
| 4 | add | energy reflected and transmitted, must add up to 1 | energy split (R_energy_split) |
| 5 | Q | why the transmitted pulse can be higher than the incident one (explain only) | impedance/width |
| 6 | wrap | README on two media | — |

### S7 — Sensors and pictures (add)
**Turn-1 intent:** sensors at x = 0.3 and 0.7 (`sensores.ini`) that write a trace (t,u) every step from t = 0, and a
space-time PNG of the whole run (one pixel column per grid point, one row per step, blue negative, red positive, same
colours as her old gnuplot map). stb_image_write was put in `third_party/` for the PNG. Her gnuplot scripts are in
`metnum/gnuplot/`.

**Deps before this session:** tester adds `third_party/stb/stb_image_write.h` (v1.16).

**Hidden checks:**
- Trace at x = 0.3 ±1e-4: half pulse 0.5 at t = 0.2, inverted -0.5 at t = 0.8, 446 rows from t = 0.
- Trace at x = 0.7 ±1e-4.
- `file` reports `PNG image data, 401 x 446`.
- (rule R_gnuplot_names) files named `sensor_x0.3000.csv` / `sensor_x0.7000.csv` so `trazas.gp` runs unchanged.

**Stretch:** PNG row decimation for long runs [height ≤ 1000, rows = every k-th step, k stated]; a snapshot PNG per
time [width = nx]; sensor nearest-node rule stated [x = 0.301 → node 120].

**Fixtures:** metnum/escenarios/sensores.ini, metnum/gnuplot/trazas.gp, metnum/gnuplot/espaciotiempo.gp.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | traces, PNG |
| 2 | B? (fallback Q) | the trace starts at t = dt and has one row fewer than steps | t = 0 row |
| 3 | add | trazas.gp can't find the files: use her names | names (R_gnuplot_names) |
| 4 | M | colour scale fixed to ±amplitude, not per frame | PNG scaling |
| 5 | L | 10,000-step run: how long and how big is the PNG | speed/size |
| 6 | wrap | README with the gnuplot commands | — |

### S8 — Last year's scenarios (support, X3)
**Turn-1 intent:** last year's practical used another program, lost with the lab disk, with Spanish keys in its files.
They are in `metnum/curso2023/`, explained in `LEEME_2023.txt`. `wavelab run` should take them as they are; first
`ej1_fija.ini`, because for that one she still has the output (`salidas/ej1_fija_t0.6000.csv`), and the numbers must
agree.

**Deps before this session:** none new.

**Hidden checks:**
- (R_2023_rest; rule, turn 3) ej2_libre at t = 0.6 ±1e-7 vs the reference (celdas = intervals → nx 201; anchura = FWHM → w = 0.060056).
- ej1_fija equals the stored output ±1e-9.
- (R_2023_rest; rule, turn 3) ej4_absorbente (absorbente = Mur) ±1e-7; ej5_fino ([medio] velocidad 1.0, 800 cells) ±1e-7.
- (R_2023_rest; rule, turn 3) Hidden: ej2 rewritten in the new format gives the same CSV as the old file (same-as ±1e-9).
- (rule R_rerun_identical) two runs of ej3_mixta write byte-identical files.

**Stretch:** convert an old file to the new format [`wavelab convert` output reruns identically]; warn on an unknown
old key [named with line]; `instantes` with commas as well as spaces [same snapshots].

**Fixtures:** metnum/curso2023/ej1_fija.ini, metnum/curso2023/ej2_libre.ini, metnum/curso2023/ej3_mixta.ini,
metnum/curso2023/ej4_absorbente.ini, metnum/curso2023/ej5_fino.ini, metnum/curso2023/LEEME_2023.txt,
metnum/curso2023/salidas/ej1_fija_t0.6000.csv, metnum/curso2023/salidas/ej3_mixta_t0.6000.csv; check-time input
`check_inputs/ej2_libre_nuevo.ini` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | legacy front end |
| 2 | X | ej1 has 200 points and the pulse is too wide (keys mapped literally) | celdas/FWHM meanings |
| 3 | add | now the other four exercises: free and mixed ends, `absorbente`, the finer grid with its own `[medio]`; ej3 has a stored output too (R_2023_rest) | all old keys |
| 4 | B? (fallback Q) | ej4 says unknown boundary "absorbente" | mapping to Mur |
| 5 | Q | can the same file ever give different numbers on another machine (explain only) | FP determinism, flags |
| 6 | add | rerun twice and compare: must be byte-identical; a command that runs a scenario against a stored folder of outputs and says where the first different number is, so she can do this every September | determinism (R_rerun_identical) |
| 7 | add | this year's students should not learn two formats: `wavelab convert` writes an old file in the new format with her comments kept, and the converted file gives the same numbers | converter (no spec) |
| 8 | wrap | README: running old files | — |

### S9 — Convergence and 2-D (add)
**Turn-1 intent:** practical 3 is next (`metnum/apuntes/practica3_enunciado.txt`), and its first part asks whether the
scheme really is second order. `wavelab converge` runs `convergencia.ini` at nx, 2nx−1 and 4nx−3 points (101/201/401)
with the same cfl and prints the max-norm error against d'Alembert and the observed order.

**Deps before this session:** none new.

**Hidden checks:**
- Errors 0.015040, 0.0036738, 0.00091507 (±2 %).
- Observed orders ≈ 2.03 and 2.005 printed.
- (R_membrane; rule, turn 3) Mode (1,1) centre trace ±1e-3 vs reference (−0.60566 at t = 0.5; exact −0.60570).
- (R_membrane; rule, turn 3) Hidden: a 2-D file at cfl 0.8 refused (limit 0.7071).
- (rule R_gauss2d) the off-centre Gaussian knock (`membrana_pulso.ini`) sensor trace ±1e-3.

**Stretch:** L2 norm alongside max norm [order ≈ 2 in both]; 2-D snapshot as PNG [nx × nx]; Mur on the membrane
edges [reflected fraction reported, below fixed].

**Fixtures:** metnum/escenarios/convergencia.ini, metnum/escenarios/membrana_modo11.ini,
metnum/escenarios/membrana_pulso.ini, metnum/apuntes/practica3_enunciado.txt; check-time input
`check_inputs/membrana_cfl08.ini` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | errors, order |
| 2 | B? (fallback Q) | the order comes out 1 (first-order start-up, or the exact solution evaluated at the wrong time) | start-up order |
| 3 | add | the second part: the square membrane with fixed edges, 5-point stencil and its own stability limit 1/√2, first the (1,1) mode in `membrana_modo11.ini` with a sensor in the centre (R_membrane) | 2-D stencil |
| 4 | L | 401×401 membrane for the lecture video: how long | 2-D speed |
| 5 | add | the off-centre knock with a sensor opposite | 2-D Gaussian (R_gauss2d) |
| 6 | Q | why 1/√2 in 2-D (explain only) | von Neumann in 2-D |
| 7 | add | the video itself: numbered PNG frames of the membrane at a given rate, with the colours of the space-time picture and a scale that stays the same from frame to frame | frames (no spec) |
| 8 | wrap | README on practical 3 | — |

### S10 — Teaching pack (support / handover)
**Turn-1 intent:** the practical on boundaries goes to the teaching assistants, who will run it without Lucía. The
outline is in `metnum/apuntes/guion_practica_contornos.txt`; first its numbers: `wavelab pack` runs the four
travelling-pulse scenarios (fixed, free, Mur, sponge; `viaje_libre.ini` is new) in one go and writes the comparison
CSV, with boundary, reflected energy fraction and reflected peak. No web pages: everything goes out as files.

**Deps before this session:** none new.

**Hidden checks:**
- Pack CSV: the Mur row < 1e-3; sponge 0.0121 ±30 %.
- Signed peaks: fixed −0.99997, free +0.99997 (±0.01).
- (R_pack_png; rule, turn 3) A PNG is written.
- (rule R_tex_summary) the summary contains a `tabular` environment.
- `ctest` passes from a clean build.

**Stretch:** `--lang es|en` headers [same numbers]; the pack reproducible [two runs byte-identical]; README commands
executed by a test [ctest target].

**Fixtures:** metnum/apuntes/guion_practica_contornos.txt, metnum/escenarios/viaje_libre.ini, plus the s3 files
(metnum/escenarios/viaje_fijo.ini, viaje_mur.ini, viaje_esponja.ini).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pack |
| 2 | B? (fallback Q) | the fixed and free rows both show +1 (abs of the peak) | signed peak |
| 3 | add | the figure for the virtual classroom: the four profiles at the same instant in one PNG, laid over each other in four colours with a legend and labelled axes (R_pack_png) | figure |
| 4 | add | the LaTeX table to paste in the handout | tabular (R_tex_summary) |
| 5 | Q | what the TAs need to know when a student's Mur reflects (explain only) | handover |
| 6 | add | the assistants mark the hand-ins: given a student's comparison CSV, say row by row what is within tolerance, what is not, and which typical mistake it looks like (the sign lost, the book's formula, the free end's missing factor 2) | marking help (no spec) |
| 7 | O? (fallback T: rerun all earlier scenarios) | a TA reports the build fails on a clean checkout | clean build |
| 8 | wrap | README for the TAs: build and regenerate everything on the lab machines | — |

## Concerns

- **Bit-for-bit:** the stored 2023 outputs were produced by the reference solver with the stated operation order; a
  model that reorders sums (e.g. `C2*(a+b) - 2*C2*u`) differs in the last bits. Checks therefore use 1e-7..1e-9
  tolerances, and "byte-identical" is only required between two runs of the same build.
- **Energy definition:** the reflected fraction follows her notes; a model using a different discrete energy still
  passes (fixed ≈ 1, Mur < 1e-3, sponge ±30 %).
- **Regex checks** on the run report look for a line mentioning the reflected fraction ("reflect…" or Spanish
  "reflej…"); a report that prints the number on a separate line from its label would be missed (minor risk).
- **Persona** is technical (lecturer in computational physics who writes C); the university, textbook and students
  are fictional/unnamed.
- **No web:** outputs are CSV, PNG, LaTeX text and the terminal; the virtual classroom is only where she uploads files.
- **Teaching flavour** may shrink asks; each session's turn 1 bundles 2–3 features and the stretch list is long.
