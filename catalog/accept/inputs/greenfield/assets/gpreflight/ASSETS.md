# gpreflight assets: Ines's shop/ folder

Everything is generated, by our own seeded, deterministic stdlib-Python generators. No file was downloaded. The shop,
its customers, job numbers and the setters' initials are made up. The machine models (Haas VF-2 and VF-4 on the
NGC control, Haas ST-20, Doosan DNM 4500 with a Fanuc 0i-MF, Doosan Puma 2600 with a Fanuc 0i-TF, DMG MORI DMC 635 V
with a Sinumerik 828D, a Bridgeport running LinuxCNC) are the real-world tools a CNC programmer would name. Their
travel, rate and tool-change figures are the shop's own profile values. They are plausible, not copied from vendor
data sheets. The G-code syntax follows the public NIST RS274/NGC v3 report, as the Haas and Fanuc controls use it.
The Sinumerik part is limited to what Ines wrote down in `dmg/SINUMERIK_NOTES.txt`: `;` comments, G70/G71, `T="name"`
with D1, SUPA, CR=, CYCLE81/82 and MCALL.

Regenerate (from this folder, stdlib only, Python >= 3.11 for `tomllib`):
```
python3 -I gen/make_samples.py --out .     # shop/ files + check_inputs/ (committed)
python3 -I gen/make_big.py --out .         # surfacing program (18 MB) + dnc/outgoing (300 programs) - gitignored
python3 -I gen/make_truth.py --root .      # truth/s1..s10.json via the QA reference interpreter gen/gref.py
```
`make_big.py` uses only + - * / on floats and `random.Random(77100)`, so its bytes are the same on any machine.
`make_truth.py` takes about 30 s, mostly on the 1.2-million-line program.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/shop/posts/1042-17_manifold_op1.nc` | Fusion-style Haas post, inch: a helical ramp into a circular pocket (full IJK circles) and an obround boss contour whose semicircles carry the X extremes (end points stop at 1.45 / 3.25, the toolpath reaches 0.45 / 4.0); `G53 G0 Y0.` at the end | s1, s2, s4, s5 preview, s9 | generated | CC0 (own work) | 2 KB | make_samples.py |
| `samples/shop/posts/2210-03_bracket_op1.nc` | Fanuc-style post for the Doosan, metric: face passes, R15 corner contour, a slot, and a deburr pass the setter typed in G91 at the control (Y min -10 only via the increments) | s1, s2, s4 | generated | CC0 | 1.5 KB | make_samples.py |
| `samples/shop/posts/1187-02_cover_op1.nc` | ball-mill groove cut as `G18 G2` semicircles in XZ (standard orientation goes down to Z-0.375; flipped it sticks up) | s1 | generated | CC0 | 1.5 KB | make_samples.py |
| `samples/shop/posts/edited_at_control/O0815_FIXTURE_PLATE.nc` | edited at the control: unclosed comment (line 2), G0+G1 (15), `Y` with no number (22), `X2..5` (24), IJK arc 0.06 off radius (26), `V` word (28) | s1 | hand-written in the generator | CC0 | 1 KB | make_samples.py |
| `samples/shop/posts/README_posting.txt` | how posts are named, line numbers = file lines | s1 | own | CC0 | <1 KB | make_samples.py |
| `samples/shop/machines/*.toml` (7) + `README.txt` | machine profiles in the shop's format: travel in machine coordinates of the gauge line, spindle/chuck limits, max cutting feed, rapid rates, tool change / turret index time, TSC, cycle parameters (G73 retract, G83 clearance, dwell P units, L vs K repeat word), number format (Doosans: no decimal point = 0.001 mm), arc tolerance; README states the conventions the time and travel numbers follow | s2 (mills), s6 (lathes), s7 (DMG, LinuxCNC) | generated | CC0 | 6 KB | make_samples.py |
| `samples/shop/setups/*.setup.toml` (23) | setup sheets: work offsets, measured tool lengths with H numbers (named tools on the DMG), stock block, `through_ok`; from s8 clamp boxes + clearance | s2-s10 | generated | CC0 | 12 KB | make_samples.py |
| `samples/shop/posts/3318-01_frame_op1.nc`, `4471-01_riser_op1.nc`, `4475-02_spacer_op1.nc`, `5560-01_plate_op1.nc` | VF-4 frame on the VF-2 (Y+ 2.425 in over, line 19); 7.25 in long-reach tool on a tall fixture (gauge line Z+ 0.35 over, line 31); G55 with no G55 on the sheet (line 24); G21 program on the inch VF-2 (X- 0.6496 in over, line 13) | s2 | generated | CC0 | 4 KB | make_samples.py |
| `samples/shop/library/O1207, O2231, O3050, O4410` + `LIBRARY_NOTES.txt` | old Mastercam/Doosan library: compact blocks, CRLF, R arcs with R<0 (long way), helical R half turns, G18/G19 R arcs, chord 0.00004 over 2R (rounding, must pass), Doosan decimal-less numbers, a full circle written with R (line 10) and R under half the chord (line 12) | s3 | generated | CC0 | 2.5 KB | make_samples.py |
| `samples/shop/tools/tool_library.csv` | tool crib export: 23 tools, inch and metric diameters, max RPM, TSC required, tap pitch; T21 deliberately absent | s4-s10 | generated | CC0 | 1.3 KB | make_samples.py |
| `samples/shop/rules/shop_rules.toml`, `NIGHT_SHIFT.txt` | the shop rules SR-1..SR-6 (safe-start codes, M6 at Z home, G28 only in G91, coolant before the first cut, M30, night shift: no M0 and under 240 min) | s4 | own | CC0 | 1.2 KB | make_samples.py |
| `samples/shop/posts/6120-01_housing_op1.nc`, `7002-01_mold_base_op1.nc`, `edited_at_control/O0816_GUSSET.nc` | F800 > 650 (line 21), S10000 > 8100 (30), G43 H5 with T4 (48), M88 on the VF-2 (60), T21 not in the crib (73); 274.6-min mould base with an M0 (line 389); gusset breaking SR-1 (4), SR-2 (15), SR-3 (24), SR-5 | s4 | generated | CC0 | 8 KB | make_samples.py |
| `samples/shop/posts/1042-17_manifold_op2.nc`, `2210-03_bracket_op2_DNM.nc`, `6120-01_housing_op2.nc` | canned cycles: G82 dwell, G83 pecks, G99 row with `G91 X.375 L4`, G84 tap at S x pitch; Doosan G73/G84/G83 with `K3`; a 5/16-18 tap at F25 instead of 27.78 (line 33) | s5, s9 | generated | CC0 | 3.5 KB | make_samples.py |
| `samples/shop/lathe/*.nc`, `O0301_SHAFT_G71.NC`, `LATHE_NOTES.txt` | ST-20 bushing (G96 650 SFM, G50 3000, facing past centre, G90 turning cycle, U/W, R fillet); 13 in flange on the ST-20 (X+ 0.5 radial over, line 10); Puma pin (G96 before G50 line 6, G97 S4000 over chuck/spindle line 17); hand-written G71/G70 (lines 9, 10, 16) | s6 | generated | CC0 | 4 KB | make_samples.py |
| `samples/shop/dmg/9104-01_HOUSING_OP1.MPF`, `SINUMERIK_NOTES.txt`, `toolroom/TR1_SOFT_JAW_BORE.ngc` | Sinumerik 828D program: `;` comments, G71 metric, named tools + D1, SUPA, CR= arcs, MCALL CYCLE81/CYCLE82 and a lone CYCLE81 with DPR; a LinuxCNC toolroom program for the stretch dialect | s7 | generated | CC0 | 3 KB | make_samples.py |
| `samples/shop/posts/5120-02_valve_body_op1_DNM{,_rev2}.nc`, `5121-01_yoke_op1.nc`, `dmg/9104-02_HOUSING_OP2.MPF`, `setups/NEAR_MISS_5120-02.txt` | clamps: G99 K-row passing over TOE-2 at R2 (22.5 mm into the clearance, line 30) vs the G98 revision (clean); finish pass in the vise jaw (line 18) and a stay-down rapid over a strap bolt (line 38); Sinumerik RTP 12 over an 18 mm clamp (8.5 mm, line 14); the setter's near-miss note | s8 | generated | CC0 | 4 KB | make_samples.py |
| `samples/shop/posts/6120-01_housing_op3.nc` + two setups | through holes: the 1/2 drill goes 0.15 below the 1.25 blank (line 32); the parallels setup says `through_ok` | s9 | generated | CC0 | 1 KB | make_samples.py |
| `samples/shop/surfacing/7710-01_insert_finish.nc` | 1,202,223-line 3D parallel finish of a mould core (polynomial dome + saddle, Z -0.47..-0.1), 18.4 MB; **gitignored**, made by make | s10 | generated | CC0 | 18.4 MB | make_big.py |
| `samples/shop/dnc/outgoing/<profile>/<program>.nc` + `.setup.toml` | the DNC outgoing folder: 300 programs for M03/M05/M08 with their setup sheets; 23 fail (overtravel, unknown tool, RPM, missing G55, H mismatch, tap feed, short R, M88 on the VF-2, clamp under G99); **gitignored**, made by make | s10 | generated (seed 77100) | CC0 | 0.5 MB (600 files) | make_big.py |
| `samples/shop/setups/7710-01_op1_M05.setup.toml` | the insert's setup on the VF-4 | s10 | generated | CC0 | <1 KB | make_samples.py |
| `check_inputs/haas_vf2_badctl.toml` | a copied profile with `dialect = "haas-classic"`, which must be refused with the known list; check-time only, never staged | s7 | generated | CC0 | <1 KB | make_samples.py |
| `truth/s1.json` .. `truth/s10.json` | extents, lint lines, overtravel (first line, worst), errors, warnings, minutes (total, per tool), hole counts, heightmap size/volume/deepest, lathe diameters, clamp hits with depth, deepest per tool, breakthrough, big-program numbers, DNC PASS/FAIL per program | checks | QA reference interpreter `gen/gref.py` | - | 83 KB | make_truth.py |
| `gen/gref.py`, `gen/post.py`, `gen/make_samples.py`, `gen/make_big.py`, `gen/make_truth.py` | generators and the QA reference interpreter (stdlib only) | - | own | CC0 | 95 KB | hand-written |

**Truth conventions** (the same ones `machines/README.txt` gives Ines):
- Extents count programmed values only: the end-point axes a block sets, arc extremes and cycle planes. Moves in
  machine coordinates (G53, G28, SUPA) are left out.
- Envelope: machine = program + work offset + measured length (under G43, or D1 on the DMG). Lathes: a radius, from
  diameter / 2.
- Time: each rapid axis at its own rate, and the move takes as long as the slowest axis. Feeds run at the programmed
  F (capped at max_cut) along the path. M6 adds change_s and a turret index adds index_s. G83 pecks return to R and
  rapid back to g83_clearance above the last depth; G73 backs off g73_retract. Dwell P is read per the profile's
  units. G96 is integrated along the path at RPM = V / (pi * D), capped by G50 and the chuck. Acceleration is
  ignored, so specs allow 4-8 %.
- Clamp check: the tool is a vertical cylinder of the crib radius above the tip. A hit is any sampled point closer
  than radius + clearance to the clamp box in XY while lower than its top + clearance. The depth reported is that
  vertical distance.
- Heightmap: cells whose centres fall inside the tool disc, sampled every half cell, never below the stock bottom.
  The removed volume is allowed 10 %.
