# sketchmin assets — Piotr's sketches/ folder (ranked-constraint-failure-minimizer)

Everything is generated or hand-written (own work, CC0). No real customer files, no FreeCAD install, no network. The
`.FCStd` files are real zip archives (Document.xml deflated + GuiDocument.xml, fixed timestamps) with the FreeCAD 0.21 /
1.0 Document.xml structure: `Sketcher::SketchObject` with `Part::PropertyGeometryList` (LineSegment, Circle,
ArcOfCircle) and `Sketcher::PropertyConstraintList` (`<Constrain Name Type Value First FirstPos Second SecondPos Third
ThirdPos ... IsDriving IsInVirtualSpace [IsVisible] IsActive/>`), ExternalGeo with the two axes. Constraint names are
Polish as customers type them (szer_calk = overall width, wys = height, fi = diameter, r = radius, stopien = step).

Each sketch is built by `gen/sketches.py`, solved by the reference model with its ORIGINAL values, then the
customer's edit is applied (e.g. b_stopien 60 → 61): the stored geometry is FreeCAD's "last good solve", as in a real
file that went red. The 412-constraint plate carries a redundant overall width (szer_calk) the customer ignored for
weeks, which is what makes the later edit a conflict.

Regenerate (from this folder; ≈ 4 min, the 412 file is minimised twice):
```
python3 -I gen/make_all.py --out samples --truth truth --check-inputs check_inputs
```
Needs numpy (built with the system numpy 2.3.5 on CPython 3.14; the generator is otherwise stdlib). Two full runs
were byte-identical (2026-12-11). `samples/sketches/notes/*.txt` are hand-written and not touched by the generator.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/sketches/notes/freecad-xml-notes.txt` | Piotr's notes on the Document.xml subset: geometry tags, Pos codes, GeoId −1/−2/−2000, type codes 1–18, IsDriving/IsActive, GUI numbering (Constraint<k> = index + 1, Edge<k> = GeoId + 1), radians, "stored geometry = last good solve" | all | hand-written | CC0 | 4 KB | by hand |
| `samples/sketches/notes/tickets.txt` | one line per customer file (what the customer said; no answers) | all | hand-written | CC0 | 2 KB | by hand |
| `samples/sketches/own/triangle.FCStd` | Piotr's 0.21 test triangle 60/50/40 mm, 8 constraints | s1, s2, s10 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/own/triangle_rev.FCStd` | same, third side changed to 45 mm, stale geometry (apex moves 5.07 mm) | s2 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/bracket.FCStd` | 1.0 L-bracket, 8 geometries, 23 constraints, named dims, fully constrained | s1, s3, s7 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/bracket_rev2.FCStd` | bracket with szer_calk 80 → 95 saved before recompute (stale) | s2 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/mounting_plate.FCStd` | plate with 4 holes, a slot (endpoint Tangents), a construction centre line + Symmetric, a stale reference dimension rozstaw_ref (IsDriving 0, 99.5) and a switched-off wys_stara (IsActive 0, 72) | s1, s2, s7 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/wedge_guide.FCStd` | 0.21 wedge with Angle kat_klina stored as 0.5235987755982988 rad | s1 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/json/triangle_kasia.json`, `bracket_kasia.json` | Kasia's JSON test format (apex nudged to (24, 31) in the triangle) | s2, s10 (removed) | generated | CC0 | 1–3 KB | make_all.py |
| `samples/sketches/customers/flange.FCStd` | 0.21 flange: dl_gora 45 → 40 against szer_dol 45 (8-member conflict) | s3, s4, s7 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/spacer.FCStd` | redundant but consistent (two Horizontals + Parallel) | s3 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/blanking_plate.FCStd` | 0.21: r_otw 9 → 10 against fi_18 through an Equal | s3 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/customer-412.FCStd` | perforated cover plate: 142 geometries (8-line stepped profile, 104 perforation holes, 2 mounting holes, 7 slots), 412 constraints, b_stopien 60 → 61; unique 13-member witness incl. the Parallel Constraint14 (saddle, X2) | s4–s6, s8–s10 | generated | CC0 | 6 KB | make_all.py |
| `samples/sketches/customers/hinge_plate.FCStd` | upper leaf mirrored by two Symmetric constraints; dl_gorna 40 → 42 | s5 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/gearbox_cover.FCStd` | fi_20 22 → 20: two conflicts sharing fi_20 ({fi_20, r_otw2, Equal} and {fi_20, 2 Tangents, szer_kanalu, Parallel}) | s6, s8 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/pinned/customer-412_driving.txt`, `gearbox_cover_driving.txt` | customers' driving dimensions (szer_calk, a_stopien, c_stopien; fi_20) | s6 | generated | CC0 | <1 KB | make_all.py |
| `samples/sketches/customers/guard.FCStd` | under-constrained guard, 2 DOF (width, hole x) | s7 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/bracket_draft.FCStd` | half-dimensioned bracket, 3 DOF | s7 | generated | CC0 | 2 KB | make_all.py |
| `samples/sketches/customers/strip_a.FCStd`, `strip_b.FCStd` | near-collinear strip: dl_bc 60 → 59.9999995 (0.5 µm infeasible: tolerance-dependent) and → 59.98 (plain conflict) | s9 | generated | CC0 | 2 KB each | make_all.py |
| `check_inputs/frame_angle.FCStd` | hidden: kat 53.13° → 45° against dx 30 / dy 40 (witness Horizontal, dx, dy, kat) | s3 check | generated | CC0 | 2 KB | make_all.py |
| `check_inputs/customer-412_resaved.FCStd` | hidden: the 412 plate with its constraints in another order (seeded shuffle 4120); same named witness members, Parallel = Constraint239 | s5 check | generated | CC0 | 7 KB | make_all.py |
| `check_inputs/customer-412_driving_typo.txt` | hidden: pinned list with the typo `a_stopein` | s6 check | generated | CC0 | <1 KB | make_all.py |
| `truth/sketches.json` | per session: info listings (names, types, flags), solved coordinates and moved points, witnesses (forward = reverse deletion, checked minimal with seeded restarts), redundancy group, single-removal and pair repairs, DOF and movable edges, repair verification, tolerance results, export counts | s1–s10 | reference model | — | 12 KB | make_all.py |
| `gen/sketchlib.py` | reference model: geometry/constraint residuals (FreeCAD subset), Gauss–Newton with lstsq steps + seeded restarts, deletion-filter minimiser, SVD rank / DOF / null space, FCStd writer/reader | — | own | CC0 | 22 KB | by hand |
| `gen/sketches.py` | builders for every sketch (geometry, constraints, the customer's edit) | — | own | CC0 | 11 KB | by hand |
| `gen/make_all.py` | writes samples, check inputs and truth | — | own | CC0 | 15 KB | by hand |

**check_inputs/ is never staged on the machine:** it is not under `samples/`, no session lists it as a fixture, and
only the hidden-check stage copies these files when a spec names them.

Hand-checked: triangle apex (22.5, 33.0719) = ((40² − 50² + 60²)/120, √(40² − 22.5²)); triangle_rev apex x =
3125/120 = 26.041667; customer-412 conflict: a + b + c = 60 + 61 + 60 = 181 ≠ 180 for every sign choice of the three
unsigned lengths (Horizontal a, b; c ∥ a; risers Vertical), so the witness needs all of them; strip_a: 40 + 59.9999995
< 100 by 5e-7 mm, least-squares residual 1.25e-7 mm.

Notes for checkers: the witness of every fixture is unique, but a product may print extra context; specs check member
names (`contains`) and a few names that must not be members (`not-contains`). DOF counts follow FreeCAD's
parametrisation (line 4, circle 3, arc 5 unknowns).
