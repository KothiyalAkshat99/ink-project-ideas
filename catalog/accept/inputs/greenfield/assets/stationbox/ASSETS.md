# stationbox assets: station files, the offices' QC scripts, batches

`gen/build_all.py` (stdlib only, deterministic, about 2 s) writes March 2026 hourly observations for 11 stations
(the towns are real; every value is generated, with planted spikes, stuck sensors, gaps and rain-with-dry-air rows),
the regional offices' QC scripts (written for the card), batch files and notes. Truth: the well-behaved scripts'
outputs are obtained by running them with python3 (they only read their input and print); ledger rows follow
`samples/notes/ledger.txt` (hashes of the actual files) and the verdict rules in the incident, quarantine and workers
notes; the report follows `notes/monthly_report.txt`. The agency, offices' staff and the contractor are fictional.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/data/2026-03/*.csv`, `samples/data/stations.csv` | hourly observations (UTC), Kazakh and Russian names | s1-s10 | generated | CC0 | 0.38 MB | station_file() |
| `samples/data/2026-03_redelivered/35708.csv` | Kulsary re-delivered with the gap filled | s7 | generated | CC0 | 35 KB | station_file() |
| `samples/scripts/{ALM,AST,ATR,SHY,UKG}/*/` (qc.py + manifest.txt) | six well-behaved checks, the archive listing | s1-s10 | written for the card | CC0 | 8 KB | SCRIPTS, BIG_OUT |
| `samples/scripts/ATR/parallel_spikes`, `SHY/debug_dump`, `UKG/reference_fetch`, `AST/cache_writer`, `ALM/endless` | bounded misbehaving scripts | s3-s6 | written for the card | CC0 | 3 KB | BAD |
| `samples/scripts/ALM/range_step/` (qc.py + manifest.json) | manifest v2 | s9 | written for the card | CC0 | 1 KB | V2_SCRIPT |
| `samples/batches/*.txt` | Almaty, incident, month-end, v2 pilot | s2-s10 | generated | CC0 | 2 KB | main() |
| `samples/notes/*.txt` | Aidos's notes per decision | s1-s10 | written for the card | CC0 | 6 KB | NOTES |
| `check_inputs/batches/heldback_mix.txt`, `archive_run.txt` | held-back batch; archive listing batch; never staged | s2, s4, s6, s8 | generated | CC0 | 2 KB | main() |
| `truth/` | script outputs, ledgers, report, `stationbox.json` | all | generator | — | 30 KB | main() |
