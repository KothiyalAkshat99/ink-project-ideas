# rescueroute assets (ranked-volunteer-pickup-dependency-planner): Dan's planning/, travel/, report/

Everything is generated (own work, CC0). The charity, stores, pantries, volunteers and addresses are fictional.
Phone numbers are in Ofcom's ranges reserved for drama (0113 496 0xxx, 07700 900xxx).

Regenerate everything (≈ 5 s, Python 3.10+ with openpyxl; deterministic, seeded):
```
python3 -I gen/make_assets.py --out .
```
`gen/rrref.py` is the reference: timeline evaluator (rules of `ROUTING_NOTES.md`), depth-first exhaustive planner
with pruning, cheapest insertion for re-plans. The dock simulation (s7) is in `make_assets.py`.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/planning/plan_2026-03-14.xlsx` | Saturday: 7 offer rows (text time, merged store cell, Y/y/Yes, a withdrawn row), recipients with consent, drivers with a hidden private column, vans, Whiteboard routes | s1-s5, s8-s10 | generated | CC0 | 9 KB | make_assets.py |
| `samples/planning/ROUTING_NOTES.md` | Dan's rules | s1+ | hand-written | CC0 | 1 KB | make_assets.py |
| `samples/travel/travel_minutes.csv` + README | asymmetric minutes between 15 places | s1+ | generated | CC0 | 9 KB | make_assets.py |
| `samples/planning/plan_2026-03-17.xlsx` | two-window pantries; two impossible offers | s3 | generated | CC0 | 8 KB | make_assets.py |
| `samples/planning/approved_2026-03-14.csv`, `status_2026-03-14_1034.txt`, `cancel_2026-03-14_0805.txt` | the approved (optimal) plan; WhatsApp messages | s4, s5, s10 | generated | CC0 | 1 KB | make_assets.py |
| `samples/planning/plan_2026-03-21.xlsx`, `partial_offers_note.txt` | a 30-crate offer | s6 | generated | CC0 | 8 KB | make_assets.py |
| `samples/planning/plan_2026-03-28.xlsx`, `dock_rules.txt` | four vans to the depot | s7 | generated | CC0 | 8 KB | make_assets.py |
| `samples/planning/priorities_note.txt`, `privacy_note.txt` | objective definitions; consent rules | s8, s9 | hand-written | CC0 | 1 KB | make_assets.py |
| `samples/report/trustee_report_fields.csv` | handoff report sections | s10 | hand-written | CC0 | 1 KB | make_assets.py |
| `check_inputs/plan_check_tiny.xlsx` | four-offer day with a known optimum (check-only) | s2 checks | generated | CC0 | 8 KB | make_assets.py |
| `truth/s1_offers_2026-03-14.csv` | offers as read | s1 | generator | CC0 | 1 KB | make_assets.py |
| `truth/s2_whiteboard_timeline.csv`, `s2_whiteboard_violations.csv`, `s2_best.csv`, `s2_tiny_best.csv` | timeline, problems, optimum | s2+ | rrref.py | CC0 | 2 KB | make_assets.py |
| `truth/s3_unserved.csv`, `s3_best.csv` | reasons, optimum for the rest | s3 | rrref.py | CC0 | 1 KB | make_assets.py |
| `truth/s4_timeline_after_status.csv`, `s5_replan.csv`, `s5_unplaced.csv` | status re-timing, deterministic re-plan | s4, s5 | rrref.py | CC0 | 2 KB | make_assets.py |
| `truth/s6_offers_after_split.csv`, `s7_dock_timeline.csv`, `s8_objectives.csv`, `s9_phones.csv`, `s10_*.csv`, `truth.json` | split, dock, objectives, phones, reconciliation | s6-s10 | generator | CC0 | 3 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
