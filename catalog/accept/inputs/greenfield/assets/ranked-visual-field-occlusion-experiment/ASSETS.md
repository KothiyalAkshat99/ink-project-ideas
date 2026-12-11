# fieldmask (ranked-visual-field-occlusion-experiment) — asset set

Lukas's `hmi/` folder for a fictional home dialysis machine (10.1-inch 1024x600 panel, rotary knob). Everything is own
work, written by `gen/make_all.py` (stdlib only, seed 62366): Qt Designer `.ui` forms (ui version 4.0, absolute
geometry, no layouts, `<tabstops>` for the knob order), the essential-widget list, the tasks, the eight field-loss
masks, three viewing conditions, the geometry method agreed with usability engineering and the reviewer's request.
The device, company and texts are invented. Truth is computed from the `.ui` files with the rules in
`notes/method.md` by exact row-wise pixel counting; checked items are chosen away from status boundaries except the
deliberate exact-half case (alarms `lblAlarmTitle` under right hemianopia, an integer count).

- Regenerate (from this folder): `python3 -I gen/make_all.py` (1 s).
- Placement: `samples/hmi/` → `hmi/` next to the project. `check_inputs/` is check-only, never staged.

## Files

| File(s) | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `hmi/ui/treatment.ui`, `confirm.ui`, `alarms.ui`, `settings.ui` | s1– device screens | generated | own work | 17 KB | make_all.py |
| `hmi/ui/treatment_banner_left.ui` | s4 variant with the alarm banner top-left | generated | own work | 5 KB | make_all.py |
| `hmi/essential.json`, `hmi/masks.json`, `hmi/notes/method.md`, `hmi/notes/usability_request.txt` | s1– essential widgets, masks, geometry rules, request | written | own work | 6 KB | make_all.py |
| `hmi/tasks.json` | s5 tasks (screen + widget steps) | written | own work | 2 KB | make_all.py |
| `hmi/conditions.csv` | s7 bedside 50 cm, wall 80 cm, 125% build on 12.1-inch 1280x800 | written | own work | <1 KB | make_all.py |
| `hmi/ui/regression/scr_01.ui`–`scr_60.ui` | s9 regression screens | generated (seeded) | own work | 0.17 MB | make_all.py |
| `check_inputs/ui_bad/settings_truncated.ui`, `service.ui` | s1 hunts: half-saved form, tab stop naming a missing widget | generated | own work | 3 KB | make_all.py |
| `truth/truth.json`, `truth/checks.json` | rectangles, statuses, tasks, access, spot statuses | generated | own work | 7 KB | make_all.py |

Samples contain no answers (the notes state the geometry rules and the request only).
