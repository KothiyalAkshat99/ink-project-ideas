# linkpath rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_outside | s1 | Turn 4 (B?/hunt): a point outside the tiles she has is refused, naming the tile file that is missing. | s1.outside_named |
| R_azimuth | s1 | Turn 6 (add): the summary carries the azimuth each way (for the dish alignment sheet) and the highest ground on the path. | s1.L04_azimuth |
| R_profile | s1 | Turn 3 (add): the terrain profile between the two ends of a grant link, about every 30 m, with the highest point. | s1.L10_high_point |
| R_summary | s1 | Turn 5 (add): one summary table of the fourteen grant links with length and ground at each end. | s1.L04_length, s1.summary_all_links, s1.L08_valley_end |
| R_chart | s2 | Turn 5 (add): a profile picture per link (terrain, earth curve, line of sight, the 60 % F1 zone) as SVG for the PCN folder. | s2.chart_svg |
| R_point | s2 | Turn 4 (Q/T): the numbers at any distance along a path (ground, bulge, F1, line of sight, clearance), to compare with the desktop tool. | s2.bulge_and_f1_mid |
| R_void_report | s3 | Turn 3: say how much of a path ran over filled holes, so she knows which numbers to trust. | s3.void_share_reported |
| R_edge | s3 | Turn 7 (hunt): a site exactly on a tile edge (the Sparta pin on latitude 44, the Bangor tank on longitude -91). | s3.sparta_on_lat44, s3.bangor_on_lon91 |
| R_big_holes | s3 | Turn 3: a path with more than about 1 km of missing terrain data is flagged, not given a verdict. | s3.W05_big_hole_flagged |
| R_missing_tile | s3 | Turn 4: a link that needs a tile she lacks is named with that tile, and the rest of the batch still runs. | s3.W07_missing_tile_named |
| R_towers | s4 | Turn 4 (add+M): respect towers.csv (lowest free mount, highest mount allowed); say which end cannot go high enough and by how much. | s4.L10_cannot_reach, s4.L01_min_total_within_limits |
| R_governs | s4 | Turn 3 (Q then T): say which criterion set the height (normal or sub-refraction). | s4.L11_governing_named |
| R_colocated | s5 | Turn 4 (add): licensed gear already on or beside our towers (within 500 m), per site. | s5.colocated_ontario |
| R_messy | s5 | Turn 6 (outside, a colleague's older cut): a record broken over two lines and a location with no coordinates must not stop the import; say which licence was skipped. | s5.messy_cut |
| R_ci | s6 | Turn 4 (add): a rough C/I per co-channel hit from free-space loss, EIRP and gains (25 dB off the main beam), to rank them. | s6.L13_ci |
| R_direct | s7 | Turn 5 (add): where a point lands N km out on a bearing (for the crew scouting a repeater site). | s7.direct_point |
| R_moved | s7 | Turn 4: warn when the tower company's surveyed position differs from ours by more than 10 m, and by how much. | s7.towerco_moved |
| R_dms | s7 | Turn 4: the tower company's site export is imported, with its DMS styles and heights in feet. | s7.dms_forms |
| R_stable_order | s8 | Turn 5 (C?): two runs give byte-identical reports, so she can diff this week's run against last week's. | s8.stable_order |
| R_memory | s8 | Turn 6 (L): the office laptop has 8 GB and the run should stay well under 1 GB. | s8.memory |
| R_speed | s8 | Turn 2: the whole plan run finishes in well under a minute on the office laptop. | s8.plan_in_time |
| R_admin | s9 | Turn 3 (Q then T): renewals and paperwork-only updates (dates, contact changes) are listed separately and trigger no re-screen. | s9.renewals_quiet |
| R_next_week | s9 | Turn 7 (outside): the next Monday file arrives; run it on top and show what it changed for our links. | s9.next_monday |
| R_rescreen | s9 | Turn 4: only the planned links within reach of a technical change are re-screened, and links whose hits changed are shown. | s9.rescreen_only_near |
| R_ci_option_gone | s10 | Turn 3 (remove): asking for the C/I estimate explains it was removed and why, instead of failing silently or still printing it. | s10.ci_option_explained |
| R_banner | s10 | Turn 4 (M): every screen report and sheet says it is a screening aid, not a coordination study. | s10.banner |
| R_sheet | s10 | Turn 5 (add): the coordinator's data sheet per path (pcn_fields.txt): ends in DMS to 0.1 second, ground, heights, antenna, azimuths and ellipsoidal length, frequencies, emission designator, power and EIRP. | s10.sheet_geometry, s10.sheet_radio, s10.sheet_ground |

Specs per session: s1 8, s2 6, s3 8, s4 7, s5 6, s6 6, s7 7, s8 6, s9 4, s10 6 (total 64)
