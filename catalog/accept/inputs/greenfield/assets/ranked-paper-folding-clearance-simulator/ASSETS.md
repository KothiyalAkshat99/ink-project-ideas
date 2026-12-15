# creasecheck assets (ranked-paper-folding-clearance-simulator): Elif's dielines/, boards/, sequences/, rules/

Everything is generated (own work, CC0). Carton designs, board grades, the mill sheet and people are fictional.
Dielines are written as a minimal AC1015 DXF subset the way CAD exports look (CRLF, group-code pairs, LAYER table,
LWPOLYLINE outline or separate LINEs, TEXT labels, ignored DIM/REG layers).

Regenerate everything (Python 3.10+ with numpy; deterministic, ≈ 10 s):
```
python3 -I gen/make_assets.py --out .
```
`gen/ccref.py` is the reference model of `rules/FOLDING_RULES.md`: hinge tree, rigid transforms with the thickness
pivot, reverse scores, separating-axis penetration between convex panel prisms, per-step sweeps with bisected
onsets.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/dielines/sleeve4.dxf`, `sleeve4_control_points.csv` | 4-panel sleeve + glue flap; hinge labels not left to right | s1-s4, s6 | generated | CC0 | 9 KB | make_assets.py |
| `samples/rules/FOLDING_RULES.md` | the fold model and clash rule | s1+ | hand-written | CC0 | 2 KB | make_assets.py |
| `samples/boards/boards.csv` | five grades with caliper | s2+ | generated | CC0 | 1 KB | make_assets.py |
| `samples/sequences/fs_sleeve_one.txt`, `fs_sleeve_closed.txt` | one fold; closed tube on GC1-400 | s2, s3 | generated | CC0 | 1 KB | make_assets.py |
| `samples/dielines/tuck3.dxf`, `samples/sequences/fs_tuck3_A.txt`, `fs_tuck3_B.txt` | front, side, top, tuck, dust flap; two orders | s4, s5, s8-s10 | generated | CC0 | 9 KB | make_assets.py |
| `samples/dielines/sleeve4_rev.dxf`, `samples/sequences/fs_sleeve_rev.txt` | two reverse creases | s6 | generated | CC0 | 8 KB | make_assets.py |
| `samples/dielines/crashlock_base.dxf`, `crashlock_control_points.csv`, `samples/sequences/fs_crashlock.txt` | diagonal crease, mountain folds, pre-break | s7 | generated | CC0 | 6 KB | make_assets.py |
| `samples/dielines/tuck3_rev.dxf` | dust crease 0.4 mm lower (revised allowance) | s8-s10 | generated | CC0 | 9 KB | make_assets.py |
| `samples/boards/mill_sheet_GC1-400.txt` | caliper 380-420 µm | s9 | hand-written | CC0 | 1 KB | make_assets.py |
| `check_inputs/sleeve4_check.dxf`, `fs_check.txt`, `check_points.csv` | unseen labels, CUT as LINEs, mountain fold (check-only) | s1, s2 checks | generated | CC0 | 9 KB | make_assets.py |
| `truth/s1_*` … `truth/s9_*`, `truth/truth.json` | hinge pairs, coordinates, first clash, profiles, bbox, pair status | s1-s10 | ccref.py | CC0 | 6 KB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
