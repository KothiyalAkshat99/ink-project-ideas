# aislesim assets — Priya's store112/ folder

Everything is generated, own work (CC0), by `gen/aislegen.py` (stdlib only, seed 112017) with its modules
`gen/storegeo.py` (store 112 geometry, exact rectangle reference for areas and routes), `gen/queuesim.py`
(reference checkout DES implementing her written rules) and `gen/dxfwrite.py` (AutoCAD 2010 / AC1024 ASCII DXF
writer). No real store, chain, colleague or POS data. The clearance note paraphrases generic guidance (BS 8300-2,
2010 ADA Standards) in our own words; no text is copied.

Regenerate (from this folder):
```
python3 -I -B gen/aislegen.py --out .          # samples/, check_inputs/, truth/ (≈ 10 s)
```
Optional QA cross-check (not needed to regenerate; needs ezdxf 1.4.5 + shapely 2.x + networkx 3.x):
```
PYTHONPATH=<ezdxf+fonttools> <python with shapely, networkx> gen/crosscheck.py --assets .
```
Result 2026-12-11: ezdxf reads both DXFs with 0 audit errors (layers 18, INSUNITS 4); an ezdxf + shapely (mitre
buffers) + networkx implementation reproduces walkable area A 797.99 / B 812.83 m², door → bakery → till 3 44.913 m
and the cage route 31.689 m exactly. Round buffers give 44.39 m (why the persona's note pins square corners).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/store112/cad/store112_salesfloor_A_rev-C.dxf` | as-built plan: mm, A-WALL inner + outer faces, 108 rotated `GOND_DS_1000` inserts (layer-0 geometry), `COL_400`, `CHKT_4200`, chillers, freezer island, produce/bread tables, bakery counter, FSDU, switched-off `A-FIXT-DEMO` (two old runs), floor tile grid, queue paint, dimension lines, title block outside the building | s1–s3, s5–s8, s10 | generated | CC0 | 60 KB | aislegen.py + dxfwrite.py |
| `samples/store112/cad/store112_salesfloor_B_proposal.dxf` | proposal: run 7 moved 300 mm west, bread island 300 mm south, dairy multidecks off the back wall, SCO bank (6 `SCO_UNIT`) instead of tills 5–6 | s1 (T6), s5, s6, s10 | generated | CC0 | 61 KB | same |
| `samples/store112/notes/design_team_layers.txt` | Store Design's email: units, layers, blocks on layer 0 | s1 | written | CC0 | 1 KB | aislegen.py |
| `samples/store112/notes/how_i_measure_walks.txt` | her walk rule: 300 mm, square corners | s2 | written | CC0 | <1 KB | aislegen.py |
| `samples/store112/routes/waypoints.toml` | named points in metres (entrance, goods_in, bakery_bay, till_1..6, checkout, aisle points) | s2, s3, s5–s10 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/routes/cages_sat_0700.csv` | 5 parked items (roll cages, pallet truck, dolly) as footprints | s3 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/notes/roll_cage_spec.txt` | kit sizes; 0.9 m trolley rule; cage keeps 500 mm | s3 | written | CC0 | <1 KB | aislegen.py |
| `samples/store112/pos/arrivals_sat_2026-10-17.csv` | 832 baskets reaching the tills 09:00–13:00 (items, tender), Poisson with a 10:30–11:30 peak | s4, s5, s7–s10 | generated (seed 112017) | CC0 | 22 KB | aislegen.py |
| `samples/store112/pos/tills_A.toml`, `tills_B.toml` | front-end config A (5 manned + express ≤ 10) and B (4 manned + SCO bank 6 units, one queue, no cash, ≤ 20 items, join while < 6 wait) | s4, s5, s7–s10 | generated | CC0 | 1 KB | aislegen.py |
| `samples/store112/pos/handworked/case_{a,b}_{arrivals.csv,tills.toml}` | inputs of her two hand-worked cases (6 and 10 baskets; ties, express) — her results are NOT here | s4 | generated | CC0 | 1 KB | aislegen.py |
| `samples/store112/notes/queue_rules.txt` | her DES rules: fewest customers, lowest till, event order at equal times, nearest-rank p90 | s4 | written | CC0 | 1 KB | aislegen.py |
| `samples/store112/routes/departments_A.toml`, `departments_B.toml` | department stop points per layout (dairy moves in B) | s5, s10 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/routes/baskets_sat_sample.csv` | 120 shopping trips, departments in visiting order | s5, s10 | generated | CC0 | 4 KB | aislegen.py |
| `samples/store112/routes/accessible_routes.toml` | the four audited routes R1–R4 | s6, s10 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/notes/clearance-rules.md` | 1200 mm route, 1000 mm pinch ≤ 1 m long | s6, s10 | written (paraphrase) | CC0 | <1 KB | aislegen.py |
| `samples/store112/pos/till_events_sat_2026-10-17.csv` | POS events: SIGN_ON ×6, till 2 OFFLINE 11:10 / ONLINE 11:20, till 5 SIGN_OFF 12:30 / SIGN_ON 12:45 | s7–s9 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/notes/till_outage_policy.txt`, `front_end_spacing.txt` | OFFLINE/SIGN_OFF semantics; lane holds 2, 1.1 m per extra customer, 2.3 m front aisle | s7 | written | CC0 | 1 KB | aislegen.py |
| `samples/store112/pos/pos_transactions_sat_2026-10-17.csv` | 843 POS rows (832 OK + 6 VOID + 3 SUSP + 2 REFUND) from a hidden "reality" run (per-till rates, trainee on till 4, ±5 s noise, whole-second clock) | s9 | generated (seed 112026) | CC0 | 55 KB | aislegen.py |
| `samples/store112/pos/observed_queue_counts_2026-10-17.csv` | staff tallies every 15 min (customers at each till), ~12 % miscounted by one | s9 | generated | CC0 | <1 KB | aislegen.py |
| `samples/store112/notes/ops_director_request.txt` | what the director wants in the pack | s10 | written | CC0 | <1 KB | aislegen.py |
| `check_inputs/arrivals_sat_bad_line214.csv` | the arrivals with `10:67:31` on line 214 (never staged) | s4 | generated | CC0 | 22 KB | aislegen.py |
| `check_inputs/store112_salesfloor_A_rev-D.dxf` | rev D: run 5 moved 200 mm east, swapped in behind a saved scenario (never staged) | s8 | generated | CC0 | 60 KB | aislegen.py |
| `truth/checks.json` | nested truth for every spec: s1 areas/aisles, s2 routes, s3 blocked sections and cage routes, s4 cases + Saturday, s5 walks + queues A/B, s6 route verdicts, s7 outage summary, s9 OLS fit + residuals + fitted Saturday, s10 metrics | s1–s10 | reference code | — | 29 KB | aislegen.py |
| `truth/case_a_handworked.csv`, `case_b_handworked.csv` | per-basket till/start/end/wait of the hand-worked cases | s4 | reference DES | — | <1 KB | aislegen.py |
| `truth/walks_per_trip.csv` | walk A and B per sample trip | s5 | reference router | — | 2 KB | aislegen.py |
| `gen/*.py` | generators + optional cross-check | — | own | CC0 | 75 KB | hand-written |

**`check_inputs/` is never staged:** it is outside `samples/`, no session lists it as a fixture, and only the
hidden-check stage copies a file when a spec names it.

**No answers in samples:** her hand-worked results, her scale-rule figure (≈ 45 m) and all expected numbers live in
`truth/` or in the prompts as her own approximate statements, never in `store112/`.

Totals: samples 0.31 MB (27 files), check_inputs 0.08 MB, truth 0.03 MB, everything committed (< 0.5 MB).
