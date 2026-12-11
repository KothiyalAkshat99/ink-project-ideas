# wavelab assets — Lucía's metnum/ folder (ranked-wave-solver-boundary-lab)

Everything is own work (CC0): lecture notes and scenario files written for this project, and truth computed by our own
stdlib Python reference solver (`gen/refsolver.py`) that implements exactly the scheme in her notes. No real data, no
network. The university, the textbook (only a paraphrased excerpt with its sign error) and the students (common
surnames) are fictional.

Regenerate (stdlib only, Python ≥ 3.10, ~3 s; deterministic, the only randomness is `random.seed(3141)` for which
student made which mistake):
```
python3 -I gen/wavegen.py --out .        # writes samples/, check_inputs/, truth/
```
Two regenerations into a scratch folder were byte-identical to the committed files (2026-12-11).

Placement: `samples/metnum/` → `metnum/` next to the project before s1 (0.04 MB, 36 files). `check_inputs/` is read only
by the hidden-check stage (never staged, never listed as a fixture). `truth/` stays with the checks.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/metnum/apuntes/tema4_leapfrog.txt` | her lecture notes: grid, time-grid rule (ceil, reduce dt), leapfrog, Taylor and exact-shift start-up, Gaussian, CSV layout | s1 | own work | CC0 | 1.9 KB | wavegen.py (text constant) |
| `samples/metnum/apuntes/tema4_contornos.txt` | fixed and free (ghost node) ends; fixed-free period 4L/c | s2 | own work | CC0 | 0.9 KB | wavegen.py |
| `samples/metnum/apuntes/tema5_absorbentes.txt` | sponge damping, discrete energy, reflected fraction definition; distrust of the book's Mur | s3 (X1) | own work | CC0 | 1.5 KB | wavegen.py |
| `samples/metnum/apuntes/libro_mur_p214.txt` | transcribed textbook excerpt with the WRONG Mur coefficient (1−C)/(1+C) (trap) | s3 (X1) | own work (paraphrase of a generic textbook formula) | CC0 | 0.5 KB | wavegen.py |
| `samples/metnum/apuntes/tema6_interfaz.txt` | impedance, R, T, energy split, interface-node rule (mean of c²) | s6 | own work | CC0 | 1.0 KB | wavegen.py |
| `samples/metnum/apuntes/practica3_enunciado.txt` | practical 3: convergence study (max norm vs d'Alembert) and the 2-D membrane | s9 | own work | CC0 | 1.2 KB | wavegen.py |
| `samples/metnum/apuntes/guion_practica_contornos.txt` | TA handout outline for the boundary practical (CSV, PNG, LaTeX, README) | s10 | own work | CC0 | 0.6 KB | wavegen.py |
| `samples/metnum/escenarios/pulso.ini` | Gaussian at rest, nx 401, cfl 0.9, snapshots 0.1/0.2/0.3 | s1 | generated | CC0 | 0.2 KB | wavegen.py |
| `samples/metnum/escenarios/cuerda_{fija,libre,mixta}.ini` | fixed-fixed, free-free, fixed-free strings | s2 | generated | CC0 | 0.8 KB | wavegen.py |
| `samples/metnum/escenarios/viaje_{fijo,mur,esponja,libre}.ini` | right-travelling pulse into four right ends, energy_after 0.85 | s3, s10 | generated | CC0 | 1.3 KB | wavegen.py |
| `samples/metnum/escenarios/rejilla_{a,b}.ini` | cfl given vs dt = 0.0023 not dividing t_end | s4 | generated | CC0 | 0.5 KB | wavegen.py |
| `samples/metnum/entregas/garcia_inestable.ini` | student file with Courant 1.25 | s5 | generated | CC0 | 0.3 KB | wavegen.py |
| `samples/metnum/entregas/ruiz_sin_nx.ini`, `lopez_errata.ini` | student files: missing nx; `rigth = free` on line 23 | s5 | generated | CC0 | 0.4 KB | wavegen.py |
| `samples/metnum/escenarios/dos_medios.ini`, `dos_medios_inverso.ini` | speed 1 → 2 and 2 → 1 at x = 1 on a 2 m string | s6 (X2) | generated | CC0 | 0.6 KB | wavegen.py |
| `samples/metnum/escenarios/sensores.ini` | sensors at 0.3 and 0.7 | s7 | generated | CC0 | 0.3 KB | wavegen.py |
| `samples/metnum/gnuplot/trazas.gp`, `espaciotiempo.gp` | her gnuplot scripts (file names the traces must have; old colour map) | s7 | own work | CC0 | 0.7 KB | wavegen.py |
| `samples/metnum/curso2023/ej{1..5}_*.ini` | last year's Spanish-key scenarios (celdas = intervals, anchura = FWHM, absorbente = Mur, `[medio] velocidad`) | s8 (X3) | generated | CC0 | 1.3 KB | wavegen.py |
| `samples/metnum/curso2023/LEEME_2023.txt` | her note on the old format | s8 | own work | CC0 | 0.9 KB | wavegen.py |
| `samples/metnum/curso2023/salidas/ej1_fija_t0.6000.csv`, `ej3_mixta_t0.6000.csv` | the two stored outputs she kept from 2023 (`%.10e`) | s8 | reference solver through the legacy mapping | CC0 | 20.9 KB | wavegen.py + refsolver.py |
| `samples/metnum/escenarios/convergencia.ini`, `membrana_modo11.ini`, `membrana_pulso.ini` | convergence base file; 2-D (1,1) mode; 2-D off-centre Gaussian | s9 | generated | CC0 | 0.8 KB | wavegen.py |
| `check_inputs/pulso_ancho.ini` | hidden variant: L 2, nx 201, c 1.5, A 2, w 0.12 | s1 check | generated | CC0 | 0.2 KB | wavegen.py |
| `check_inputs/mur_c09.ini`, `mur_izquierda.ini` | Mur at cfl 0.9; Mur on the left with a left-going pulse | s3 checks | generated | CC0 | 0.5 KB | wavegen.py |
| `check_inputs/limite_c1.ini`, `inestable_c1001.ini` | Courant exactly 1 (must run, exact); 1.001 (refused) | s5 checks | generated | CC0 | 0.5 KB | wavegen.py |
| `check_inputs/ej2_libre_nuevo.ini` | ej2_libre rewritten in the new format (w = FWHM/(2√ln2) as repr) | s8 check | generated | CC0 | 0.3 KB | wavegen.py |
| `check_inputs/membrana_cfl08.ini` | 2-D file with cfl 0.8 (> 1/√2, refused) | s9 check | generated | CC0 | 0.2 KB | wavegen.py |
| `truth/s1_*.csv`, `s2_*.csv`, `s5_limite_c1_t0.5.csv`, `s6_*.csv` | reference snapshots (x,u `%.10e`) | s1, s2, s5, s6 | refsolver.py | — | 151 KB | wavegen.py |
| `truth/s7_sensor_x0.{3,7}.csv` | reference sensor traces (446 rows from t = 0) | s7 | refsolver.py | — | 31 KB | wavegen.py |
| `truth/s8_ej{1..5}_*_t0.6.csv` | reference outputs of all five 2023 files | s8 | refsolver.py | — | 69 KB | wavegen.py |
| `truth/s9_membrana_{modo11,pulso}_trace.csv` | 2-D reference sensor traces | s9 | refsolver.py (run2d_mode) | — | 7.6 KB | wavegen.py |
| `truth/truth.json` | time grids, reflected fractions (fixed 1.0000001, Mur 2.3e-7, sponge 0.01208, book Mur 0.360), R/T, blow-up step 34, convergence errors/orders, 2-D values, legacy grid facts | s1–s10 | refsolver.py | — | 5 KB | wavegen.py |
| `gen/refsolver.py`, `gen/wavegen.py` | reference solver and generator | — | own work | CC0 | 61 KB | hand-written |

Totals: samples 36.7 KB (36 files), check_inputs 1.7 KB (7), truth 251 KB (21), gen 61 KB. Everything committed
(largest file 27.7 KB); nothing uncommitted.

Cross-checks of the reference solver (2026-12-11): fixed-fixed u(L/c) = −0.99999 (d'Alembert −1); free-free +0.99999;
fixed-free u(2L/c) min −0.99996; two media R 0.33313 / T 1.33313 (theory 1/3, 4/3), inverse −0.33299 / 0.66723;
convergence orders 2.033, 2.005; 2-D mode (1,1) centre at t = 0.5 −0.605664 vs exact −0.605700. The textbook Mur
coefficient leaves 36 % of the energy at C = 0.5; the derived one 2.3e-7.

Checker notes: CSV comparisons are numeric with tolerances (1e-6 where the scheme is fully fixed by her notes, 1e-4
after boundaries, 1e-2 for two media, 1e-7..1e-9 for the 2023 files). The stored 2023 outputs in samples/ are the
persona's own material (the task is to reproduce them); the three other 2023 outputs exist only in truth/.
