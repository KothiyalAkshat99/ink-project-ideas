# floodcore assets: the group's network, events, legacy kernel material and notes

`gen/build_all.py` (stdlib only, deterministic, about 2 s) writes everything. River and gauge names are real places
in Bangladesh; reach geometry, hydrographs, ratings and danger levels are illustrative and generated (seeded
gamma-shaped monsoon waves). The research group, the 1998 consultant and the people are fictional. The legacy C
header, C driver and ctypes script were written for the card in the style of their era. Truth comes from the
generator's implementation of the method in `samples/notes/routing_method.txt`: float64 for the new kernel, every
operation rounded to float32 for the legacy outputs.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/networks/gbm_main.cfg`, `samples/notes/routing_method.txt`, `samples/notes/cli_output.txt` | 10-reach network in the old keyword format; the method; CLI output | s1-s10 | generated | CC0 | 4 KB | cfg_text(), constants |
| `samples/events/{2022,2023,2024}/boundary.csv`, `samples/events/2024/boundary_part{1,2}.csv` | 480 h monsoon boundaries; 2024 split at step 240 | s1-s4, s10 | generated | CC0 | 0.2 MB | event(), bnd_csv() |
| `samples/legacy/include/floodkern.h`, `samples/legacy/driver/ffdrive.c`, `samples/legacy/python/run_forecast.py` | v1 C ABI, C89 driver, ctypes script (all must work unchanged) | s2, s5, s9 | written for the card | CC0 | 6 KB | constants |
| `samples/legacy/outputs/{2022,2023}_outflow.csv` | legacy kernel outputs (float32, 2 decimals) | s3 | generated | CC0 | 0.2 MB | route(legacy=True) |
| `samples/networks/ratings_2024.csv`, `samples/config/station_names_bn.csv`, `samples/notes/danger_report.txt`, `samples/notes/bulletin_bn.txt` | ratings fitted to the 2024 event, danger levels, Bangla names | s4, s8 | generated | CC0 | 2 KB | fit_ratings() |
| `samples/notes/floodkern2_draft.h`, `samples/notes/ensemble.txt`, `samples/events/2024_ensemble/members.csv` | v2 ABI draft; 51-member ensemble (member 0 = control) | s5, s7 | generated | CC0 | 0.95 MB | main() |
| `samples/networks/haor_northeast.cfg`, `samples/networks/ratings_haor_2026.csv`, `samples/events/2026_flash/boundary.csv`, `samples/notes/field_report_sunamganj_2026-04-04.txt` | short fast reaches, Courant 2.8-5.6 at the peak | s6 | generated | CC0 | 12 KB | main() |
| `samples/networks/legacy/*_cusec.cfg`, `samples/events/1998/boundary_cusec.csv`, `samples/notes/retiring_cusec_mode.txt` | old cusec/feet configs and boundary | s9 | generated | CC0 | 16 KB | cfg_text(units="CUSEC") |
| `samples/notes/hot_start.txt` | save/resume state | s10 | generated | CC0 | <1 KB | constant |
| `check_inputs/abi/v1_caller.c`, `v2_caller.c`, `boundary_2024.f64`, `members3_2024.f64` | committed C callers and raw little-endian double inputs; never staged | s2, s5, s9 | generated | CC0 | 0.2 MB | main() |
| `check_inputs/networks/jamuna_one_reach.cfg`, `check_inputs/events/jam1_2024.csv` | one-reach network and boundary | s1 | generated | CC0 | 15 KB | main() |
| `truth/` | route/stage/danger/ensemble CSVs, legacy 2024, caller stdout, Python peaks, bulletin, migrated 1998 run, hot-start half, `floodcore.json` | all | generator | — | 0.3 MB | main() |
