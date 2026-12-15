# ringfarm assets (card ranked-orbit-greenhouse-builder) — Kasia's levels/, balance/, orbits/, sheets/, layouts/, disruptions/, notes/

Everything is original (own work, CC0). Levels, the crop table and the two orbit schedules are hand-authored RON text
kept in `gen/data.py`; `gen/build_all.py` writes them with the layouts, Kasia's light sheet (computed by the
reference simulator), the disruption model, the producer's review cases and the game loader's replay note, and writes
the truth. The studio, people and game are fictional.

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 2 s; Python stdlib only).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/levels/l03.ron` | 6 sockets in file order 0,1,4,5,2,3; hatch at 3; J3 bottleneck (p3 + p4 = 6 L/h) | s1+ | hand-authored | CC0 | 2 KB | data.py |
| `samples/balance/crops.ron` | 7 crops with water, light need, yield, priority, cost | s2+ | hand-authored | CC0 | 1 KB | data.py |
| `samples/orbits/orbit_leo.ron`, `samples/sheets/light_check.csv` | low orbit (schema 1, minutes); Kasia's sheet (planters only) | s3+ | hand-authored / ringsim | CC0 | 1 KB | build_all |
| `samples/layouts/l03_kasia.ron` | her current l03 layout | s4–s6 | hand-authored | CC0 | 1 KB | build_all |
| `samples/levels/l07.ron`, `samples/layouts/l07_a.ron`, `samples/layouts/l07_b.ron` | 8 sockets, solar-wing shadow, aged pipes; two layouts costing 460 | s7+ | hand-authored | CC0 | 3 KB | data.py / build_all |
| `samples/orbits/orbit_heo.ron` | high orbit, schema 2 (seconds) | s8 | hand-authored | CC0 | 1 KB | data.py |
| `samples/disruptions/disruptions.ron`, `samples/disruptions/review_cases.ron` | disruption probabilities; 8 named scenarios | s9 | hand-authored | CC0 | 1 KB | build_all |
| `samples/notes/replay_format.txt` | the loader's replay shape and rules | s10 | hand-written | CC0 | 1 KB | build_all |
| `truth/ringfarm.json` | neighbours, light hours, deliveries, losses, scores, HEO results, exact s9 probability, case outcomes, replay expectation | s1–s10 | ringsim | — | 6 KB | build_all |
| `check_inputs/ringsim.py`, `ronlite.py`, `replaycheck.py`, `pngstat.py` | reference simulator, RON reader, replay measurer, PNG measurer (never staged) | s5, s10 | hand-written | CC0 | 20 KB | hand-written |

Totals: committed ≈ 0.05 MB; nothing uncommitted.

Truth notes: all rules are in `check_inputs/ringsim.py`'s docstring and are stated in the asks (light: tick starts,
cos > 0, half-open eclipse and shadow intervals; water: crop priority then socket id, lexicographic maximum flow;
score: the level's goals). Arithmetic is exact (fractions) and rounded only for output. `build_all.py` asserts that
no tick of either orbit falls within 1e-6 of a cos = 0 or shadow boundary, so float implementations agree. The s9
probability is exact over all 2^9 junction / aged-pipe / pump states (1861551 / 3125000 = 0.596); the check allows
±0.07 for 500 draws (σ = 0.022).
