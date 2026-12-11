# linetwin assets (card ranked-modular-digital-twin-reconciliation) — Jonas's logs/, mes/ and line/ folders

Everything is generated (own work, CC0) by a reference discrete-event model of the six-station line
(`gen/linesim.py`: FIFO, one carrier per station, blocking after service on conveyor segments, transport 4.0–4.4 s,
grey covers pass ST20). The true station behaviour exists only in `gen/build_all.py` and `truth/`: ST10 normal(6.0,
0.15), ST20 normal(11.0, 0.40), ST30 lognormal(mean 7.5, sd 0.9), ST40 lognormal(mean 16.8, sd 3.4), ST50
normal(1.5, 0.08), ST60 normal(5.0, 0.2); camera NOK 4 %. Jonas's line JSON holds his stopwatch guesses (press 14.0 s,
drilling 10.0 s, camera 7.0 s). Logger layout as his C# OPC UA logger writes it; MES exports in Windows-1252 with
German headers and `dd.mm.yyyy HH:MM` dates. No real company, person or production data.

Regenerate (from this folder): `python3 -I gen/build_all.py` (stdlib only, about 4 s).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/logs/events_2026-10-14.csv` | one teaching day: 392 parts, 30 orders, 20 NOK, 9 204 rows | s1–s3, s5, s9, s10 | generated (seed 1014) | CC0 | 0.6 MB | build_all |
| `samples/logs/README_logger.txt` | logger columns and event meanings | s1 | generated | CC0 | <1 KB | build_all |
| `samples/mes/orders_2026-10-14.csv` | MES export, cp1252, CRLF, `Menge (Stück)` | s1+ | generated | CC0 | 2 KB | build_all |
| `samples/line/cp-lab-line.json` | Jonas's line model (cycle guesses, segment capacities, transport) | s2+ | generated | CC0 | 1 KB | build_all |
| `samples/logs/s4/events_2026-10-20.csv`, `note_clocks.txt`, `samples/mes/orders_2026-10-20.csv` | press PLC +5.3 s, camera PLC +40 ppm since 06:00 | s4 | generated (seed 1020) | CC0 | 0.55 MB | build_all |
| `samples/logs/week44/events_2026-10-2{6..9}.csv`, `events_2026-10-30.csv` + `samples/mes/week44/*` | week 44 (Mon–Fri) for fitting | s6–s8 | generated (seeds 1026–1030) | CC0 | 2.9 MB | build_all |
| `samples/logs/s7/events_2026-11-04.csv`, `samples/mes/orders_2026-11-04.csv` | camera logger rows missing 10:12:05–10:52:41 | s7 | generated (seed 1104) | CC0 | 0.6 MB | build_all |
| `samples/logs/s8/events_2026-11-12.csv`, `README_thursday.txt`, `samples/mes/orders_2026-11-12.csv` | open-day double shift from 06:00, 70 orders, 834 parts | s8 | generated (seed 1112) | CC0 | 1.2 MB | build_all |
| `truth/linetwin.json` | per session: probe path and flow, totals, NOK per order; deterministic model metrics and snapshots; residuals and worst station; clock offsets, violations, true aligned metrics; what-if changed/unchanged; MLE fits; gap, kept-camera fit, affected parts; held-out actual metrics and the 30-replication prediction | s1–s10 | generator | — | 30 KB | build_all |

Totals: committed ≈ 4.7 MB (samples 4.6 MB, truth 30 KB, generators 22 KB); nothing uncommitted.

Truth notes: the deterministic (s2, s5, s9) numbers are exact under the rules in the s2 ask. Real-log statistics are
computed from the true (unshifted) events, which equal the file's except for the s4 clock offsets and the s7 dropout.
Fits are MLE (sd with n; the n−1 value is also stored). The s8 prediction is the mean of 30 replications of the
Mon–Wed fitted model (spread 286–307 s); specs use ±15 %.
