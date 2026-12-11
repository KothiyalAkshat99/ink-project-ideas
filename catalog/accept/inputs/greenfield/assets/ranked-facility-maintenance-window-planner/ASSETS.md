# shutdownboard assets (ranked-facility-maintenance-window-planner): Siobhan's cmms/, production/, crews/, planning/

Everything is generated (own work, CC0). The plant, crews, contractors and people are fictional; e-mail domains use
`.example`.

Regenerate everything (stdlib only, deterministic, ≈ 2 s):
```
python3 -I gen/make_assets.py --out .
```
`gen/sbref.py` is the reference planner: earliest starts, Kahn order and cycle naming, the serial planner of
`PLANNING_RULES.md` (lowest WO first, quarter-hour grid, one shift, lower crew id), buffers, locks, isolation holds
and the push-forward knock-on.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/cmms/workorders_SD-2026-05.csv` | 44 rows: 42 APPR, 1 CANC, 1 COMP; two preamble lines, CRLF, some lower-case isolation ids | s1+ | generated | CC0 | 5 KB | make_assets.py |
| `samples/cmms/isolation_register.csv` | 10 isolation points (one unused) | s1, s4 | generated | CC0 | 1 KB | make_assets.py |
| `samples/planning/PLANNING_RULES.md` | planning rules incl. order and tie-break | s1+ | hand-written | CC0 | 1 KB | make_assets.py |
| `samples/production/production_rundown.csv` | hand-over time per area | s3+ | generated | CC0 | 1 KB | make_assets.py |
| `samples/crews/crew_roster.csv` | 8 crews, crafts, shifts | s5+ | generated | CC0 | 1 KB | make_assets.py |
| `samples/planning/buffers.csv` | 2 cooldowns, 2 cures | s6+ | generated | CC0 | 1 KB | make_assets.py |
| `samples/planning/plan_options_note.txt` | plans A and B | s7 | hand-written | CC0 | 1 KB | make_assets.py |
| `samples/planning/contractor_confirmation.txt` | the lock (WO-104533, Sun 07:00, C4) | s8 | hand-written | CC0 | 1 KB | make_assets.py |
| `samples/planning/status_0645.txt` | radio log: drain 60 min late | s9 | hand-written | CC0 | 1 KB | make_assets.py |
| `check_inputs/workorders_check.csv`, `workorders_cycle.csv` | unseen export; a three-job loop (check-only) | s2 checks | generated | CC0 | 2 KB | make_assets.py |
| `truth/s1_*.csv` … `truth/s10_export.csv`, `truth/truth.json` | expected pairs, hours, earliest, board, plans, unresolved, comparison, knock-on, export | s1-s10 | sbref.py | CC0 | 25 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
