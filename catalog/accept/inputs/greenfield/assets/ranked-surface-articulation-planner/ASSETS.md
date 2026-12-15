# flatpanel assets (card ranked-surface-articulation-planner) — Rhys's models/, patterns/ and materials/ folders

Everything is generated (own work, CC0). The shapes are parametric surfaces meshed the way Rhino meshes them: the
spray hood is an oblique cone (linear radius and centre height between the aft and fore sections) meshed along its
rulings, so every quad is planar and the cone panels are exactly developable; the back panel is planar; domes,
biminis and covers are paraboloid or spherical patches. OBJ files are written like a Rhino 8 export (`# Rhino`,
`mtllib`, one `o` object per panel with its own vertex block, `v//vn` faces, CRLF line ends). No real boat, customer
or company data.

Regenerate (from this folder):
```
python3 -I gen/build_all.py          # samples (stdlib) + truth (numpy 2.x on the QA side for LSCM)
python3 -I gen/build_all.py --big    # also the s9 yacht cover (15 MB, not committed)
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/models/s1/hood_v3.obj` | spray hood: SIDE_P, TOP, SIDE_S (cone strips, quads), BACK (planar fan), reference polyline SCAN_REF_GUNWALE (`l`), normals, CRLF | s1–s10 | generated | CC0 | 63 KB | `geom.hood_panels` |
| `samples/models/s1/hood_v3.mtl` | Rhino material file named by the OBJ | s1 | generated | CC0 | <1 KB | build_all |
| `samples/models/s1/jobsheet_hood_v3.txt` | job sheet: boat, scan, Rhino export settings, fabric, cutter | s1 | generated | CC0 | <1 KB | build_all |
| `samples/models/s1/three_panels.obj` | three flat flaps, triangles only, no normals, no mtllib | s1 | generated | CC0 | <1 KB | build_all |
| `samples/models/s2/winch_cover.obj` | 4 spherical gores (not developable, worst angle defect 1.34°) | s2 | generated | CC0 | 21 KB | `geom.cap_panels` |
| `samples/patterns/2019/hood_side_port.dxf` | the 2019 hand pattern of SIDE_P: R12 POLYLINE, 14 points, 0.4 % long, moved on the table | s2 | generated from the exact unroll | CC0 | 2 KB | build_all |
| `samples/models/s3/hood_v3_reexport.obj` | same hood: shuffled vertices and faces (seed 4107), `g` groups, SIDE_S winding reversed | s3 | generated | CC0 | 63 KB | build_all |
| `samples/models/s3/hood_v3_splittop.obj` | TOP split at the centre ruling into TOP_P / TOP_S | s3 | generated | CC0 | 64 KB | build_all |
| `samples/models/s4/hood_v4_dome.obj` | TOP with a 38 mm crown (triangles, diagonals mirrored), sides unchanged | s4 | generated | CC0 | 67 KB | build_all |
| `samples/patterns/seam_types.csv` | seam types and allowances (welded 25, sewn 15), free-edge hem 40, notch spacing 300 | s5 | generated | CC0 | <1 KB | build_all |
| `samples/models/s6/hood_*.obj` (5) + `README_scans.txt` | hole in TOP; 3 flipped faces in SIDE_P (seed 4108); fin triangle on SIDE_S; index 9999 in BACK; zero-area sliver in TOP | s6 | generated | CC0 | 314 KB | build_all |
| `samples/models/s7/bimini_4bow.obj` | bimini, 3 paraboloid panels (FWD, MID, AFT) | s7 | generated | CC0 | 45 KB | `geom.paraboloid_panels` |
| `samples/models/s8/cockpit_cover_{A,B}.obj`, `layout_note.txt` | the same cover split into 7 and 3 panels | s8 | generated | CC0 | 118 KB | build_all |
| `samples/materials/rolls.csv` | fabrics with roll width, selvedge, price | s8 | generated | CC0 | <1 KB | build_all |
| `samples/models/s9/yacht_cover_14m.obj` | 8 panels, 197 120 triangles (**committed: false**, gitignored) | s9 | generated | CC0 | 15 MB | `build_all.py --big` |
| `samples/models/s9/README_yacht_cover.txt` | job note | s9 | generated | CC0 | <1 KB | build_all |
| `truth/flatpanel.json` | per session: panel areas/perimeters, 3-D seam lengths, unrolled sizes, old-pattern deltas, LSCM area/strain/seam mismatch, allowance cut areas, notch counts, damaged-file faults and lines, bimini mismatches, layout strain/fabric/seam length, s9 totals | s1–s10 | generator + numpy LSCM (`gen/meshtruth.py`) | — | 6 KB | build_all |
| `check_inputs/dxfstat.py` | QA DXF measurer (layers, closed/open polylines, LINEs, TEXTs, perimeter, area); never staged | s2–s10 checks | own | CC0 | 4 KB | hand-written |
| `check_inputs/dxf_nudge.py` | QA tamper: moves one vertex 4 mm; never staged | s10 checks | own | CC0 | 1 KB | hand-written |

Totals: committed ≈ 0.9 MB (samples 0.85 MB, truth 6 KB, gen + check_inputs 25 KB); uncommitted 15 MB (s9 OBJ).

Truth notes: developable panels are exact (the written mesh's own 3-D lengths and areas). LSCM truth pins the two
farthest boundary vertices and scales the result to the 3-D area; LSCM is pin-independent up to similarity, so the
numbers do not depend on that choice, but they do depend on the triangulation, which is why doubly curved panels are
written as triangles. Allowance areas use a mitred offset of the exact outline (round or square corners differ by
well under the 0.4 % tolerance). Fabric metres follow the nesting rule written in the s8 ask (principal-axis extents,
shelf rows, two panels across when they fit inside the selvedges) and are checked with ±12 %.
