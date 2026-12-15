"""Linh's notes, the field report and the session documents that depend on generated numbers."""


def write(w, T):
    w("notes/first_week.txt", """Notes, first week of March 2026 (Linh)

The visual-impact chapter of every wind-farm EIA we write still comes from the old desktop GIS: one layout per
night on the one licensed machine, and when the developer moves three turbines we wait another night. Minh wants
the counts at named receptors (villages, heritage sites, roads, the viewing towers) from the command line, from the
survey office's DEM tiles, so we can rerun whenever a layout arrives.

What I have now:
- docs/dem_tiles.txt, docs/visibility.txt (the rule the EIA team agreed, written so that anybody gets the same
  counts), docs/files.txt, docs/cli.txt
- dem/ridge_test/: the 18 x 9 km test block the survey office gave us; the east edge is sea (-32768)
- layouts/ridge_test_A.csv, receptors/ridge_test.csv

The receptor in the far north-west corner is more than 15 km from some turbines: those must simply not count.
The last receptor is a viewing tower (eye 12 m).

Rust, offline: the office machine has no internet; crates come from the vendored folder.
""")
    w("notes/district.txt", """Trường Gió wind farm, district study (Minh, 2026-03-20)

The developer's first two layout revisions are in layouts/ (revA, revB). The district DEM is dem/district/
(60 x 40 km, 96 tiles; the sea is on the east side). receptors/district.csv has the 60 receptors from the
scoping report.

For the report we need:
- the counts per receptor for each revision (as now),
- what changed between two revisions, receptor by receptor (docs/revisions.txt): this is what the commune
  meetings ask about,
- the ZVI figure at 500 m spacing (docs/zvi.txt),
- our 2024 impact score (docs/score.txt, weights in weights.csv).

revB moved T03, T09 (also a bigger model now) and T14, dropped T11 and added T19 and T20.
""")
    w("notes/mosaic.txt", """Regional mosaic (Linh, 2026-04-02)

The province asked us to screen five candidate areas at once. The survey office's regional mosaic is one DEM in
the usual format: 40,000 x 38,000 cells, 1,520 tiles of 1000 x 1000, about 3.0 GB. It lives on the office NAS; I
cannot attach it, but its index.txt is dem/regional_mosaic_index.txt.

Our tool currently reads the whole DEM into memory. The screening runs on the old workstation in the meeting
room, which has 8 GB and QGIS open all day; IT says our run must stay under 512 MB. The counts must be the same as
if everything were in memory.

To test without the NAS: copy the district tiles into a bigger fake mosaic, or write a small generator.
""")
    w("dem/regional_mosaic_index.txt", T["mosaic_index"])
    w("notes/hub_and_turbines.txt", """From Minh after the commune meeting in Đại Lộc (2026-04-15)

1. People see the blades moving long before they see the tower. The report needs both: the blade-tip counts we
   have, and the same counts for the hub (nacelle) height: --target hub (tip stays the default).
2. The developer wants to know which turbines cause the most visibility, to decide what to move:
     viewshed turbines --dem DIR --layout FILE --receptors FILE
   CSV turbine,receptors,heritage: for each turbine (sorted by id) how many receptors see its blade tip, and how
   many of those are heritage receptors.
""")
    w("notes/threads.txt", """The new server (Linh, 2026-05-04)

IT gave us a 16-core machine for the long runs. The ZVI for revC takes ages on one core. Every output must be
byte-for-byte the same whether it runs on 1 thread or 16 - the EIA team diffs our files between runs and a
reordered line is a "change" they have to explain to the province.

layouts/truong_gio_revC.csv is the new revision (T05 moved, T21-T23 added).
""")
    rid = T["s6"]["field_receptor"]
    unk = ", ".join(T["s6"]["field_unknown"])
    w("incidents/2026-05-lidar-patch/field_report.txt", f"""Field visit report, 2026-05-19 (Phát, survey liaison)

Area: the new LiDAR patch north of the district (dem/lidar_2026/, delivered last week; 12 tiles in the index,
11 delivered - r001_c002 is still being processed).

Our tool, run on the patch with layouts/patch_survey.csv and receptors/patch.csv, said that receptor {rid} sees
turbines {unk}. Standing there, they are behind a wooded hill: the LiDAR has holes over that forest, and on the
far side there is the missing tile. The tool printed no warning at all.

The survey office says -32767 is "void" and that they told us (docs/voids.txt). Nobody read it.
""")
    w("docs/stats.txt", """Run statistics (for the server logs and for checking that the optimisations do what they claim)

--stats prints at the end of a run, one per line, only the lines that apply to the command:

  stats: tiles recomputed N        (zvi with --cache)
  stats: tiles reused N            (zvi with --cache)
  stats: terrain tests N           (visibility, zvi, ...)

A terrain test is one comparison of a terrain height - one sample of visibility.txt, or one precomputed
maximum of a block of cells - against the line of sight. Reading a tile or computing D is not a test.
""")
    w("notes/move_turbine.txt", """Consultations (Linh, 2026-06-08)

In the consultation rounds the developer moves one turbine at a time and asks for the ZVI again, on the spot.
A full ZVI takes too long for that. docs/zvi_tiles.txt is what we agreed with Minh: cache per tile, recompute only
the tiles a change can reach; the result must be exactly the full run's.
""")
    w("notes/guidance_2026.txt", """The province's 2026 guidance (Minh, 2026-07-01)

The new guidance for visual impact (annex B) does not accept weighted scores any more: reports give counts, the
ZVI and the cumulative assessment, nothing else. Our 2024 score is out of every template. Take the score command
and the weights out of the tool so nobody uses it by accident.
""")
    w("notes/prefeasibility.txt", """Provincial pre-feasibility screening (Linh, 2026-07-20)

The province wants all 300 candidate positions from its wind atlas checked against every hamlet, heritage site
and road point in the district: layouts/prefeasibility_300.csv and receptors/province_2000.csv. That is 600,000
pairs and the run takes the whole night even on 16 threads; most of the time goes on walking lines of sight over
terrain that is nowhere near the line.

The visibility engine has grown piece by piece; it needs to be restructured so the hot path can skip what cannot
block (docs/stats.txt says how terrain tests are counted). Counts must not change.
""")
    w("notes/cumulative.txt", """Cumulative assessment (Minh, 2026-08-03)

Annex C of the guidance: for each receptor that would see the proposed farm, how many existing farms it already
sees. Two farms are built near the district: layouts/existing_deo_may.csv and layouts/existing_ban_la.csv; the
proposed farm is Trường Gió revC. docs/cumulative.txt has the format.
""")
