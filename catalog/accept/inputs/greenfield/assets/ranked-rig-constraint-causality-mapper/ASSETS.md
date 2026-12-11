# popcheck assets (ranked-rig-constraint-causality-mapper): Ilse's rigs/, shots/, notes/, reference/, shotlists/

Everything is generated (own work, CC0). The studio, the series ("Pip and Moss"), the animators (Bram, Sanne) and the
junior TD (Jonas) are fictional. Rigs are written in the format of Ilse's own Blender exporter (`rigdump`), whose notes
(`samples/rigs/RIGDUMP_FORMAT.md`, copied from `gen/RIGDUMP_FORMAT.md`) define every convention the truth follows.

Regenerate everything (≈ 2–3 min, Python 3.10+ with numpy; deterministic, seeded):
```
python3 -I gen/make_assets.py --out .
```
`gen/rigref.py` is the reference evaluator (numpy): BVH reader, dependency order + cycle detection, Copy Rotation /
Limit Rotation / Damped Track / Child Of / two-bone IK, influence blending, pop finder (whole-shot and ±6-frame local
median), blame (first constraint in evaluation order whose muting clears the pop) and a margin check: the generator
re-seeds any shot where a bone-frame lies within 0.8–1.25× of the pop threshold, so no truth is borderline.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/rigs/RIGDUMP_FORMAT.md` | her exporter notes: matrix convention, units, BVH channel/location rules, evaluation order, constraint semantics, IK | s1+ | hand-written | CC0 | 5 KB | copied from gen/ |
| `samples/rigs/pip_arm.rig.json` | test arm (root, upperarm.L, forearm.L, hand.L), rigdump 1.2 parent-first | s1 | generated | CC0 | 3 KB | make_assets.py |
| `samples/shots/sh012_wave.bvh` | 120-frame wave; root moves 12 cm; hand channels X Y Z, others Z X Y | s1 | generated | CC0 | 12 KB | make_assets.py |
| `samples/rigs/pip_upper_v12.rig.json` | 18-bone upper body, rigdump 1.3 sorted by name, 14 constraints (one muted, one at influence 0) | s2–s4, s6–s7 | generated | CC0 | 15 KB | make_assets.py |
| `samples/shots/sh020_reach.bvh` | 96-frame clean shot | s2, s3 | generated | CC0 | 40 KB | make_assets.py |
| `samples/reference/blender_pose_sh020_f0041.csv` | her Blender pose table for frame 41 (5 decimals) | s2 | reference evaluator | CC0 | 2 KB | make_assets.py |
| `samples/reference/prototype_pose_sh020_f0041.csv` | the same frame from her old file-order prototype | s2 (legacy switch) | reference evaluator, legacy order | CC0 | 2 KB | make_assets.py |
| `samples/shots/sh040_cupgrab.bvh` + `notes/sh040_note.txt` | left forearm twist crosses 90° → Limit Rotation flip, hand.L pops at 212 (and 213); deliberate fast right-arm wave 95–115 | s3, s4, s7, s9 | generated | CC0 | 110 KB | make_assets.py |
| `samples/shots/sh044_cuptoss.bvh` | right forearm flip; cup.prop follows hand.R through Child Of (upstream blame) | s4 | generated (re-seeded until no borderline frame) | CC0 | 75 KB | make_assets.py |
| `samples/shots/sh051_lookdown.bvh` + `notes/sh051_note.txt` | ctrl_look passes under the head → Damped Track spin, ears pop at 134/135 | s3, s4 | generated | CC0 | 90 KB | make_assets.py |
| `samples/rigs/pip_full_v12.rig.json` | + legs: thigh/shin/foot, IK on shins with poles, Copy Rotation on feet (28 bones, 18 constraints) | s5, s7–s9 | generated | CC0 | 22 KB | make_assets.py |
| `samples/shots/sh063_run_kick.bvh` + `notes/sh063_note.txt` | 200-frame crouched run; the kick drives the foot target across the hip→pole line → knee flips at 131, back at 138 | s5 | generated | CC0 | 110 KB | make_assets.py |
| `samples/rigs/junior/pip_upper_jl_{cupswap,lookfix,shoulder,neck}.rig.json` | Child Of loop cup.prop↔hand.R; missing target ctrl_look.001; parent loop through shoulder.L…hand.L; a fine rig | s6 | generated | CC0 | 60 KB | make_assets.py |
| `samples/shots/ep07/*.bvh` (63) | episode 7, Kitsu Frame In 1001; 22 shots with planted flips/spins/knee flips, 41 clean | s7, s8 | generated, **not committed** (gen/UNCOMMITTED) | CC0 | ≈ 11 MB | make_assets.py |
| `samples/shotlists/ep07_kitsu_export.csv` | Kitsu-style shot export (Nb Frames, Frame In/Out, FPS, task statuses) + omitted SH0100 without a BVH | s7, s8 | generated | CC0 | 6 KB | make_assets.py |
| `samples/rigs/pip_full_v13.rig.json` | v13: forearm twist limits ±180°, knee poles moved | s9 | generated | CC0 | 22 KB | make_assets.py |
| `samples/shots/sh040_cupgrab_v2.bvh` | Bram's re-key of sh040 with a one-frame keyframe glitch on upperarm.R at frame 150 | s9 | generated | CC0 | 110 KB | make_assets.py |
| `samples/shotlists/rig_v13_review.csv` | 8 review shots (old/new BVH, frame_in) | s9 | generated | CC0 | 1 KB | make_assets.py |
| `check_inputs/sh012_wave_reordered.bvh` | the s1 arm with other channel orders per joint (never staged) | s1 check | generated | CC0 | 12 KB | make_assets.py |
| `check_inputs/pip_upper_three_loop.rig.json` | loop through the control ctrl_hand.L (never staged) | s6 check | generated | CC0 | 15 KB | make_assets.py |
| `truth/s1_pose_*.csv`, `s2_pose_*.csv`, `s2_legacy_*.csv`, `s5_pose_*.csv` | bone,head_x..tail_z (m) at chosen frames | s1, s2, s5, s10 | rigref.py | — | 15 KB | make_assets.py |
| `truth/pops_sh0{40,44,51,63}.csv`, `*_shot_median.csv`, `blame_*.csv` | pop lists (local-window rule; whole-shot median variant) and blame lists | s3–s5, s8, s10 | rigref.py | — | 5 KB | make_assets.py |
| `truth/s7_path_*.csv`, `s7_pops_ep07_example.csv` | joint paths as-is / muted; ep07 example with Kitsu frames | s7 | rigref.py | — | 6 KB | make_assets.py |
| `truth/s8_ep07_summary.csv` | shot,frame,bone,owner,constraint over episode 7 | s8 | rigref.py | — | 3 KB | make_assets.py |
| `truth/s9_rig_diff.csv`, `s9_revision_classes.csv` | semantic rig diff; per-shot change class | s9 | rigref.py | — | 1 KB | make_assets.py |
| `truth/truth.json` | pop speeds, blame details, ep07 shot kinds, s9 pop sets | all | rigref.py | — | 20 KB | make_assets.py |
