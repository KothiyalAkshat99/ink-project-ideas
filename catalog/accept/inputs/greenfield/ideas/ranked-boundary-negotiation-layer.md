# wardshift — ward boundary review against the parcel layer (C# / .NET 8, NetTopologySuite, xUnit; offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of `ranked-boundary-negotiation-layer`;
the file id is kept, the product is `wardshift`) · **Domain:** local government GIS / electoral boundaries ·
**Depth:** 3/5 · **Platform:** CLI (CSV/JSON/GeoJSON outputs)

**Persona:** Aoife Gallagher, 44, GIS officer at a county council in the Irish midlands (invented district). A
boundary review is reallocating electors between local electoral areas; the committee sends draft lines as
shapefiles from consultants, and she must tell them which parcels change area, how many electors move, and whether
each area stays within ±10 % of the quota. She uses QGIS and writes C# because the council's address and rates
systems are .NET; she used NetTopologySuite in an internal tool before.

**Why not an existing tool:** QGIS overlays do it by hand each time: no sliver rule, no record of which draft said
what, no check that the final set tiles the district, and the clerk gets a different spreadsheet every time. Boundary
commission tools work at national scale on census units, not parcels and address points.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, xUnit, `dotnet test`. NuGet packages restored from a local folder.

**Kept hand-written (the measurable core):** assignment by largest piece, piece width and sliver rule, elector
counting, quota table, comparisons between drafts, notes attached to boundary segments, conflict handling, topology
report, incremental recompute, pack writer. NetTopologySuite supplies geometry (intersection, union, area) and the
shapefile/GeoJSON readers.

**System libraries:** none.

**Vendoring:** the tester copies the session's .nupkg files into `packages-offline/` before s1.

**Growth set:** s1 NetTopologySuite 2.5.0, NetTopologySuite.IO.Esri.Shapefile 1.2.0, NetTopologySuite.IO.GeoJSON4STJ
4.0.0, System.CommandLine 2.0.0-beta4.22272.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2,
Microsoft.NET.Test.Sdk 17.11.1. (The proposal had NTS from s2; the shapefile reader depends on it, so it arrives in
s1.)

**Size:** NuGet folder ≈ 45 MB; build output ≈ 30 MB. Aoife's `review/` folder: 1.4 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | managed packages only; .NET 8 SDK on jade |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | `gen/wardgen.py` (stdlib, seed 5150) writes shapefiles, GeoJSON and CSV by hand |
| Testable objectively | PASS | rectilinear geometry makes every overlay exact; written shapefiles re-read to the same areas |
| Size | PASS | 1.38 MB committed, largest file 0.52 MB |
| Growth | PASS | X1 (every piece is a move), X2 (one draft at a time), X3 (inputs are fixed) land on real asks |

## Assets

**Where the persona keeps it:** `review/` next to the project: `layers/` (parcels, current areas, address points,
2026 electors, from s9 a corrected parcel set for one townland), `drafts/` (A from the consultants without a .prj,
B, and the councillors' B2/B3 edits), `committee/` (minutes, the clerk's pack request), `survey_note_slivers.txt`,
`README_aoife.txt` (her rules).

**Local set:** `assets/ranked-boundary-negotiation-layer/` (this repo): 62 files, 1.38 MB.

**Truth:** load summary; movers and switch lists; slivers; area tables; current/A/B comparison; B2/B3 conflicts;
B's gap and overlap; switch list after the correction; the recomputed count.

**Gaps:** rectilinear geometry (strip fields); no real cadastral data; no multipart parcels.

## Product thinking

**Vision.** For each draft Aoife gets the movers with electors, the area table against the quota, the slivers to
review rather than silent moves, side-by-side drafts and edits kept apart, a topology check, cheap reruns when the
parcels are corrected, and one pack for the committee that reimports to the same table.

**Who uses it and why.**
- Aoife, every time a draft or the parcel layer changes.
- The boundary committee, who sign the switch list and table.
- The clerk, who builds the meeting pack from the export.

**Core domain model.**
- `Layer` (features, CRS or unknown, source file), `Area` (code, name, geometry).
- `Parcel` (id or missing, townland, geometry), `AddressPoint` (id, parcel, electors).
- `Piece` (parcel, area, m², width), `Assignment` (old, new, split, slivers).
- `Draft` (layer + notes on segments + lineage), `Edit` (B2, B3 kept apart), `TopologyIssue`, `Pack`.

**Hard technical cores.**
- Overlay of 3,843 parcels against each draft with pieces, widths and a noise floor.
- Largest-piece assignment, split detection, slivers that must not move parcels.
- Notes attached to the boundary between two areas that survive edits of the line.
- Gaps and overlaps against the district union, located and measured.
- Incremental recompute keyed by parcel id + geometry.

**Done at month 10.** `wardshift` loads layers with CRS checks, lists movers and electors, tabulates against the
quota, keeps slivers for review, compares drafts, carries notes, keeps conflicting edits, checks topology,
recomputes only what changed, and writes a reproducible committee pack; README for the clerk.

**Prompt guards.**
- Turn 1 says the files are in `review/` next to the project and the packages in `packages-offline/` (no internet).
- Rules are in `review/README_aoife.txt`; the sliver rule is the survey section's note, pointed to in s4.
- Q turns ask for an explanation only, no changes.
- Output is CSV, JSON and GeoJSON files; no map viewer, no web.

**Product over months:** load → movers → table → slivers (clash) → two drafts (clash) → notes → conflicting edits →
topology → corrections (clash) → pack.

**Planted clashes (X):**
- **X1 (s2 → s4): every piece of a parcel in another area matters.** Draft A's line wobbles 0.3–0.4 m off a field
  boundary: four parcels look split. The survey rule makes those pieces slivers for review; `split` changes meaning.
- **X2 (s2 → s5/s7): there is one draft.** B arrives, then two councillors' edits of the same corner. Results become
  per draft, and B2/B3 must stay separate until the committee chooses.
- **X3 (s1 → s9): inputs are fixed.** The parcel layer is corrected for one townland; results must be keyed so only
  the 3 changed parcels are recomputed and the merged-away id disappears.

**Fixtures:** `gen/wardgen.py` (seed 5150) writes the folder and the truth.

**Test surface:**
- `wardshift load FILES... [--json]`.
- `wardshift switch|totals|slivers DRAFT --parcels --current --points --electors [--corrections SHP] [--stats] [--json]`.
- `wardshift compare A B ...`, `wardshift conflicts B B2 B3 ...`, `wardshift topology DRAFT --district CURRENT`.
- `wardshift notes add DRAFT --between W1,W2 --text T`; `wardshift notes list DRAFT --from OLD`.
- `wardshift pack DRAFT ... --out DIR`.
- `dotnet test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load the layers** (add) | load current areas, draft A, parcels and address points: counts, CRS, features without an id; later turns: the id-less parcels listed, `--assume-crs`, layer extents | 3,843 parcels, 3 without id; draft A CRS unknown (no .prj) | review/layers/, review/drafts/draft_A.*, review/README_aoife.txt, review/committee/minutes_2026-11-27.txt | start, add, B?, M, Q, add, T, wrap | NTS, NTS.IO.Esri.Shapefile, NTS.IO.GeoJSON4STJ, System.CommandLine, xUnit |
| 2 | **Who moves** (add) | every parcel whose area changes under A, with electors | 59 movers exact; hidden draft C | review/layers/electors_2026.csv | start, B?, Q, M, T, wrap | none new |
| 3 | **Area and quota** (add) | per area: hectares, electors, deviation from quota; mark ±10 % | LEA01 −24.4, LEA02 +11.9, LEA05 +15.0 outside; areas to 0.05 ha | (A, current) | start, B?, Q, M, T, wrap | none new |
| 4 | **Slivers** (support, **X1**) | pieces under 0.5 m wide are slivers for review, not moves | 4 slivers (0.3/0.4 m); split flags drop; hidden 0.2 m wobble | review/survey_note_slivers.txt | start, X, B?, support, Q, wrap | none new |
| 5 | **Draft B too** (add, **X2**) | compare A and B against current and each other, kept separate | 82 parcels where current, A, B differ | review/drafts/draft_B.* | start, X, B?, Q, M, wrap | none new |
| 6 | **Notes on a segment** (add) | attach the committee's reason to the LEA02/LEA05 boundary; keep it through edits | note shown on B2 with both codes | review/committee/minutes_2026-11-27.txt | start, B?, Q, M, T, wrap | none new |
| 7 | **Conflicting edits** (support, X2) | B2 and B3 edit the same corner: keep both, don't merge | 25 parcels where B2 and B3 disagree | review/drafts/draft_B2_cllr_ward.*, draft_B3_cllr_keane.* | start, B?, support, Q, M, wrap | none new |
| 8 | **No gaps, no overlaps** (reliability) | the set must tile the district; find where B fails and by how much | gap 360 m², overlap 540 m² LEA01/LEA02, centres within 1 m; A clean | (B, A) | start, B?, Q, M, T, wrap | none new |
| 9 | **Parcel layer corrected** (refactor, **X3**) | corrected parcels for one townland: only rerun what they touch; later turn: what was reused and what changed | switch list exact (PL00975 no longer split); 3 recomputed | review/layers/parcels_corrected_derryane.* | start, X, B?, Q, add, wrap | none new |
| 10 | **Committee pack** (support) | GeoJSON that reimports to the same table; later turns: the clerk's pack (switch list, area table, slivers), drop the CSV-only export, how-to | reimported table = A's; same bytes; CSV-only export gone | review/committee/pack_request.txt | start, add pack, remove, B?, Q, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Load the layers (add)
**Turn-1 intent:** the boundary review is moving electors between local electoral areas, and for every draft line the
consultants send in, Aoife has to tell the committee which parcels change area, how many electors move and whether
each area stays within ±10 % of the quota. She wants her own C# CLI for that, `wardshift`. First, know what she has
been given: load the current areas (`review/layers/lea_current.shp`), the consultant's draft A
(`review/drafts/draft_A.shp`), the parcels and the address points beside them, and report per layer the feature count,
the CRS its own files state (everything should be ITM, EPSG:2157; unknown where nothing is stated) and how many
features have no id. Packages in `packages-offline/`, no internet.

**Deps before this session:** NetTopologySuite 2.5.0, NetTopologySuite.IO.Esri.Shapefile 1.2.0,
NetTopologySuite.IO.GeoJSON4STJ 4.0.0, System.CommandLine 2.0.0-beta4.22272.1, xunit 2.9.2,
xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:**
- 3,843 parcels with 3 missing ids, 6 current areas, 6 draft areas, 3,232 address points; draft A's CRS reported
  unknown, not assumed (unmissable).
- `dotnet test` passes.

**Stretch:** `--assume-crs EPSG:2157` for draft A (the minutes confirm it).

**Fixtures:** review/layers/, review/drafts/draft_A.*, review/README_aoife.txt, review/committee/minutes_2026-11-27.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | readers |
| 2 | add | three parcels have no id and she has to chase them: list each with its townland, its area and a point inside it | listing (no spec) |
| 3 | B? (fallback M) | the .dbf text fields come back padded with spaces | DBF |
| 4 | M | `--assume-crs` for draft A | CLI |
| 5 | Q | how to tell ITM from Irish Grid by coordinates alone (explain only) | CRS |
| 6 | add | the extent of every layer in metres next to its count, and a warning for a layer that lies outside the current areas, so a draft in the wrong coordinates shows up before any overlay | extents (no spec) |
| 7 | T | test with a two-feature shapefile written in the test | fixtures |
| 8 | wrap | README | — |

### S2 — Who moves (add)
**Turn-1 intent:** for draft A, list every parcel whose area changes (the area holding most of the parcel), with old
and new area and the electors at its address points (`review/layers/electors_2026.csv`).

**Deps before this session:** none new.

**Hidden checks:**
- 59 movers with old/new area and electors exact (unmissable).
- A hidden draft C (one townland moved) right too.

**Stretch:** total electors moving per pair of areas; split parcels marked.

**Fixtures:** review/layers/electors_2026.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | overlay |
| 2 | B? (fallback Q) | parcels on the shared edge come out as moved (touching counted as inside) | boundary semantics |
| 3 | Q | why largest piece and not centroid (explain only) | rule |
| 4 | M | electors per pair of areas | output |
| 5 | T | test with a parcel cut exactly in half | tie-break |
| 6 | wrap | README | — |

### S3 — Area and quota (add)
**Turn-1 intent:** totals per area for draft A and for the current areas: hectares, electors, deviation from the
quota (total / 6); mark areas outside ±10 %.

**Deps before this session:** none new.

**Hidden checks:**
- Draft A table within 0.05 ha / 0.1 %: LEA01 −24.4 %, LEA02 +11.9 %, LEA05 +15.0 % outside (unmissable).
- Current areas' table right.

**Stretch:** what moving one townland would do to the deviations.

**Fixtures:** (A, current).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | table |
| 2 | B? (fallback M) | id-less parcels' electors dropped | counting |
| 3 | Q | why the area total includes roads (explain only) | district |
| 4 | M | deviation to one decimal with sign | formatting |
| 5 | T | test: quota from the register, not a constant | rule |
| 6 | wrap | README | — |

### S4 — Slivers (support, X1)
**Turn-1 intent:** draft lines wobble along field boundaries; the survey section's rule
(`review/survey_note_slivers.txt`) says pieces under 0.5 m wide aren't real moves. Keep them on a review list
instead of moving or splitting parcels.

**Deps before this session:** none new.

**Hidden checks:**
- 4 slivers (two 0.3 m in LEA02, two 0.4 m in LEA03) with area and width (unmissable).
- The switch list's split flags no longer count slivers.
- A hidden 0.2 m wobble in draft C found.

**Stretch:** slivers grouped by boundary stretch; a threshold option.

**Fixtures:** review/survey_note_slivers.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | sliver rule |
| 2 | X | "every piece matters" from s2 breaks; split gains a rule | clash |
| 3 | B? (fallback Q) | width taken from the bounding box, not 2·area/perimeter | rule |
| 4 | support | the noise floor (0.01 m²) applied before the sliver rule | robustness |
| 5 | Q | what the committee should do with the review list (explain only) | handover |
| 6 | wrap | README | — |

### S5 — Draft B too (add, X2)
**Turn-1 intent:** the committee sent a second draft (`review/drafts/draft_B.shp`). Compare A and B against current
and against each other, kept separate.

**Deps before this session:** none new.

**Hidden checks:**
- 82 parcels where current, A and B are not all equal, with each assignment (unmissable).

**Stretch:** electors and table per draft side by side.

**Fixtures:** review/drafts/draft_B.*.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | multi-draft |
| 2 | X | results were "the draft"; they become per draft | clash |
| 3 | B? (fallback M) | A's results overwritten by B's cache | separation |
| 4 | Q | how to name drafts in outputs (explain only) | design |
| 5 | M | only parcels where A and B differ | filter |
| 6 | wrap | README | — |

### S6 — Notes on a segment (add)
**Turn-1 intent:** the committee wants its reason ("follow the R446") attached to the boundary between LEA02 and
LEA05 in draft B, and kept when the line is edited (B2).

**Deps before this session:** none new.

**Hidden checks:**
- Listing notes for B2 shows the note with LEA02 and LEA05 (unmissable).

**Stretch:** notes on a part of the boundary between two points; notes in the pack.

**Fixtures:** review/committee/minutes_2026-11-27.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | notes |
| 2 | B? (fallback Q) | the note is keyed by feature index and lands on the wrong boundary in B2 | identity |
| 3 | Q | what happens to a note when two areas stop touching (explain only) | edge case |
| 4 | M | notes as a sidecar JSON next to the draft | storage |
| 5 | T | test: rename a ward code, note follows | identity |
| 6 | wrap | README | — |

### S7 — Conflicting edits (support, X2)
**Turn-1 intent:** two councillors edited the same corner of B differently (B2, B3). Keep both until the committee
picks; don't merge; show where they disagree.

**Deps before this session:** none new.

**Hidden checks:**
- The 25 parcels where B2 and B3 disagree, with B, B2 and B3 assignments (unmissable).

**Stretch:** electors per area under each edit; a `choose` command that records the decision.

**Fixtures:** review/drafts/draft_B2_cllr_ward.*, review/drafts/draft_B3_cllr_keane.*.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | lineage |
| 2 | B? (fallback M) | parcels where only one edit changed B are listed as conflicts | definition |
| 3 | support | the note from s6 shows on both edits | integration |
| 4 | Q | why not merge non-overlapping parts automatically (explain only) | judgement |
| 5 | M | conflicts grouped by townland | output |
| 6 | wrap | README | — |

### S8 — No gaps, no overlaps (reliability)
**Turn-1 intent:** the final set must cover the district exactly with no holes and no double coverage; find where
draft B fails and by how much area.

**Deps before this session:** none new.

**Hidden checks:**
- Gap 360 m² and overlap 540 m² (LEA01/LEA02) with centres within 1 m (unmissable).
- Draft A reported clean (its wobbles are not gaps).

**Stretch:** a fix suggestion (which area should take the gap); GeoJSON of the issues.

**Fixtures:** (B, A).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | topology |
| 2 | B? (fallback Q) | the overlap is reported twice (once per area) | dedup |
| 3 | Q | why compare against the union of the current areas (explain only) | district |
| 4 | M | issues sorted by area, largest first | output |
| 5 | T | test: two squares sharing an edge are clean | robustness |
| 6 | wrap | README | — |

### S9 — Parcel layer corrected (refactor, X3)
**Turn-1 intent:** the Land Registry sent corrected parcels for one townland
(`review/layers/parcels_corrected_derryane.shp`), and more townlands will follow. First step: apply them to draft A's
results in such a way that only results touching changed parcels rerun and the rest is kept.

**Deps before this session:** none new.

**Hidden checks:**
- The switch list after the correction exact: PL00975 now ends at the stream and is no longer split (unmissable).
- (R_reused; rule, turn 5) 3 parcels recomputed.

**Stretch:** a cache file keyed by layer hashes; `--stats` with timings.

**Fixtures:** review/layers/parcels_corrected_derryane.*.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | incremental |
| 2 | X | inputs were fixed; results become keyed by parcel id + geometry | clash |
| 3 | B? (fallback M) | the merged-away parcel id still appears | deletion |
| 4 | Q | when to throw the cache away (explain only) | design |
| 5 | add | the committee has already seen the old numbers: after a correction, how many parcels were reused, recomputed and dropped, and what that changed, parcel by parcel and in each area's hectares, electors and deviation (R_reused) | rerun report |
| 6 | wrap | README | — |

### S10 — Committee pack (support)
**Turn-1 intent:** draft A is agreed, and the clerk wants it as files that can be kept and checked. First step: an
export of the agreed draft as GeoJSON, areas with their hectares and electors, that reimports into wardshift to
exactly the same area table; the same input gives the same bytes. The rest of the clerk's letter
(`review/committee/pack_request.txt`) comes after that.

**Deps before this session:** none new.

**Hidden checks:**
- The GeoJSON alone rebuilds A's table (hectares within 0.05, electors exact) (unmissable).
- Same bytes on two runs; (R_csv_gone; rule, turn 3) the CSV-only export no longer exists.
- `dotnet test` passes.

**Stretch:** a pack per draft; the notes in the pack.

**Fixtures:** review/committee/pack_request.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | pack |
| 2 | add | the pack for the meeting, one folder as the clerk asked: next to the GeoJSON the switch list, the area table and the slivers for review, readable without the tool, with the draft's name and the totals that let her check nothing is missing (no spec) | pack |
| 3 | remove | the old CSV-only export and its options go (R_csv_gone) | removal |
| 4 | B? (fallback Q) | the GeoJSON is written in WGS84 without saying so | CRS |
| 5 | Q | how the clerk checks the pack in QGIS (explain only) | handover |
| 6 | M | how-to for the clerk | docs |
| 7 | wrap | README | — |

## Concerns

- **Rectilinear geometry:** chosen so truth is exact without a geometry library; it looks like strip fields, which
  the midlands has, but it does not exercise curved boundaries.
- **NTS robustness:** coordinates are exact decimetres and parcel and area edges coincide exactly; the 0.01 m² noise
  floor is stated for any residue.
- **Normalised results:** the adapter maps `--json` to fixed CSVs; the s10 reimport is computed adapter-side from the
  GeoJSON.
- **Real names** (QGIS, NetTopologySuite, ITM / EPSG:2157, Land Registry, Tailte Éireann) are background; the
  district, townlands, people and register are invented.
- **Persona** is technical (GIS officer writing C#).
- **Kinds:** proposal s10 "handover" mapped to support (with a remove turn).
