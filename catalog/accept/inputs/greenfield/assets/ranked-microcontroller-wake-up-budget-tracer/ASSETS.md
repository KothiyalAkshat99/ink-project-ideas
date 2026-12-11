# wakebudget assets (ranked-microcontroller-wake-up-budget-tracer): Henrik's logs/, ppk/, replay/, week/

Everything is generated (own work, CC0). The startup, probes, device EUIs and people are fictional. Log lines follow
Zephyr's `[hh:mm:ss.mmm,uuu] <lvl> module: message` format; captures follow the Power Profiler export columns
`Timestamp(ms),Current(uA),D0-D7` (D0 first in the bit string), averaged to 10 kS/s.

Regenerate everything (Python 3.10+ with numpy; deterministic; ≈ 10 s, writes ≈ 225 MB):
```
python3 -I gen/make_assets.py --out .
```
The large captures are listed in `gen/UNCOMMITTED` and `.gitignore`; MANIFEST.json records their sha256 so a
regenerated file can be verified.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/logs/probe07-uart.log` | a night (uptime 08:00-16:00): RTC, LoRa TX/RX1/RX2, GPIO rain tips, one wake without reason | s1+ | generated | CC0 | 65 KB | make_assets.py |
| `samples/ppk/probe07-ppk2-1000.csv` (not committed) | 10 min from log uptime 10:00:00.347, 6 M rows, +38 ppm, 5 unlogged spikes | s2-s4, s6, s9, s10 | generated | CC0 | 131 MB | make_assets.py |
| `samples/replay/replay-fw1.4-*`, `replay-fw1.5-*` (captures not committed) | same 3-min workload on two firmwares (RX2 120 vs 25 ms) | s5 | generated | CC0 | 77 MB | make_assets.py |
| `samples/logs/probe11-uart.log` | firmware 1.2 with 24-bit RTC stamps (wrap every 512 s) and a brown-out | s7 | generated | CC0 | 4 KB | make_assets.py |
| `samples/week/probe07-week-windows.csv`, `cell-notes.txt` | 168 hourly windows (bench and partial ones mixed in); the projection model | s8 | generated / hand-written | CC0 | 10 KB | make_assets.py |
| `check_inputs/probe09-uart.log`, `probe09-ppk2.csv` (capture not committed) | unseen probe, −44 ppm, 60 s (check-only) | s3, s4 checks | generated | CC0 | 13 MB | make_assets.py |
| `check_inputs/probe09-noD0-ppk2.csv` | 15 s without the D0 wire (check-only) | s10 checks | generated | CC0 | 3.1 MB | make_assets.py |
| `truth/*.csv`, `truth/truth.json` | counts, totals, offset/drift, per-reason charges, comparison, spikes, segments, projection, per-wake export | s1-s10 | generator | CC0 | 6 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
