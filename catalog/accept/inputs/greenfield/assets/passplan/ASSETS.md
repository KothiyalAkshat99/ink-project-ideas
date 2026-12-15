# passplan assets: TLEs, stations, plan rules and the SGP4 verification set

`gen/build_all.py` (stdlib only, deterministic) writes everything except the two Vallado files, which it copies
from `gen/vallado/`. The satellites BDG-SAT1 (99101) and KUSUMA-2 (99102), the consortium's KONS-01..24, the
stations, operators and the institute are fictional; their TLEs are generated with valid checksums. Truth comes from
`gen/sgp4_ref.py`, a stdlib Python near-earth SGP4 (WGS-72, AFSPC mode) written from Vallado et al. (2006); while
carding it reproduced `tcppver.out` for every near-earth case of the verification set to within 5.03e-9 km. Plans,
editor sessions and merges are computed by the generator's model of Dewi's written rules (`samples/notes/`).

Regenerate: `python3 -I gen/build_all.py` (about 50 s; the 24-satellite fortnight is most of it).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/tle/BDG-SAT1_2025-11.txt`, `samples/tle/KUSUMA-2_2025-11.txt` | November week: passes, Doppler, the first plan | s1, s2 | generated | CC0 | 1 KB | sat_tles() |
| `samples/tle/BDG-SAT1_2025-12.txt`, `samples/tle/KUSUMA-2_2026-01.txt`, `samples/tle/archive/KUSUMA-2_first-contact_2024-12.txt` | year-end epochs 25363/25365.91 and 25362/26001.04; leap-year epoch 24366.40 | s3 | generated | CC0 | 1.4 KB | main() |
| `samples/tle/BDG-SAT1_2026-01-11.txt`, `samples/tle/KUSUMA-2_2026-01-11.txt` | January week: editor, undo, merge, second station | s5-s9 | generated | CC0 | 0.4 KB | main() |
| `samples/tle/consortium_2026-02.txt` | 24 satellites (SSO, 51.6, 45 and 6 degree inclinations), seed 2026 | s10 | generated | CC0 | 4 KB | main() |
| `samples/config/station_*.txt`, `samples/config/horizon_mask_*.csv` | BDG-ITX (-6.8915, 107.6107, 780 m; Tangkuban Perahu raises the north to 6 degrees); SBY-GS2 (Surabaya, flat) | s1, s2, s7 | generated | CC0 | 1.5 KB | MASK, SBY_MASK |
| `samples/config/satellites.csv`, `operators.txt`, `campus_calendar_2025-2026.txt` | priorities, operator names, holidays (Isra Mi'raj, Nyepi, Idul Fitri...) | s2, s5 | generated | CC0 | 0.5 KB | main() |
| `samples/notes/*.txt` | TLE/SGP4 rules, antenna and staffing rules, editor commands and export format, undo/redo, uplink commands, merge rules, the new-radio logbook entry | s1-s9 | generated | CC0 | 8 KB | constants |
| `samples/verification/SGP4-VER.TLE` | Vallado's SGP4 verification TLEs | s4 | Vallado, Crawford, Hujsak, Kelso, AIAA 2006-6753 companion data (CelesTrak), copy from github.com/brandon-rhodes/python-sgp4 `sgp4/SGP4-VER.TLE` | freely distributed by CelesTrak; redistributed under python-sgp4's MIT licence | 8.4 KB | copied from gen/vallado/ |
| `check_inputs/tle/BDG-SAT1_typo.txt` | one digit changed on line 2 (checksum fails); never staged | s1 | generated | CC0 | 0.2 KB | main() |
| `check_inputs/scripts/*.txt` | editor scripts: edit_basic, undo_sequence, undo_branch, merge_base, merge_rini, merge_agus; never staged | s5, s6, s8 | generated | CC0 | 2 KB | scripts() |
| `truth/passplan.json` | passes (AOS/LOS/TCA/max elevation), Doppler, epochs, verification rows, script results, merge conflicts, constellation counts | all | generator | — | 20 KB | main() |
| `truth/*.csv` | logbook exports: November plan, January plan, after each script, merged | s2, s5-s9 | generator | — | 10 KB | export() |
| `truth/tcppver.out` | Vallado's reference output for SGP4-VER.TLE | s4 | as SGP4-VER.TLE (`sgp4/tcppver.out`) | as above | 137 KB | copied from gen/vallado/ |
| `gen/vallado/` | the two source files above, byte-identical | — | as above | as above | 146 KB | downloaded 2026-12-14 |
