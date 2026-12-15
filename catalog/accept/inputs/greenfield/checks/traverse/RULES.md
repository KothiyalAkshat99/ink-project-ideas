# traverse rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_inverse | s1 | Turn 8: an inverse between any two points (bearing and horizontal distance), to check an old plan. | s1.inverse |
| R_face_check | s1 | Turn 3: a face-check report: collimation and index error per two-face shot, flagged over 10 mgon. | s1.face_check_flag, s1.face_check_clean |
| R_coords | s1 | Turn 7: a quick coordinate run from the first station (its coordinates, heights and backsight bearing given), coordinates per target. | s1.farm_coords |
| R_archive | s1 | Turn 5: all of last year's 140 jobs in one run, with a count of observations per job and in all. | s1.archive_totals |
| R_batch | s2 | a batch summary over a folder of traverses | s2.estate_batch |
| R_transit | s2 | the Transit rule as an option | s2.transit_differs |
| R_two_peg | s3 | Turn 7: the two-peg test of that morning reduced, with the collimation error and a pass or fail. | s3.two_peg |
| R_c_and_r | s3 | Turn 3: curvature and refraction as an option, for the long river sight. | s3.c_and_r |
| R_units | s4 | ha and acres | s4.acres |
| R_thirds | s4 | the remainder in thirds | s4.thirds |
| R_schedule | s4 | a boundary schedule | s4.perimeter |
| R_near | s5 | Turn 9: find points in the register by job, by frame or near a coordinate. | s5.near_query |
| R_register | s5 | Turn 5: one register for control and job points, old jobs included, every point labelled with its job and its frame. | s5.register_labels |
| R_redundancy | s6 | redundancy numbers per observation | s6.redundancy_sum |
| R_strict | s7 | Turn 7: a strict mode for court jobs that refuses any damaged file. | s7.strict_refuses |
| R_check | s7 | Turn 4: a check command that scans a folder and lists per file the format, lines used, lines skipped and every warning, without computing anything. | s7.damaged_line, s7.short_file, s7.nul_bytes |
| R_outlines | s8 | volumes split per outline | s8.split_volumes |
| R_spot | s8 | spot heights off the surface | s8.spot_height, s8.outside_hull |
| R_transit_gone | s9 | Turn 3: the Transit option is removed; an old job that says transit opens with a clear message. | s9.transit_removed |
| R_check_shots | s9 | Turn 4: for each check shot how far the peg is out, the bad ones flagged. | s9.check_shot_out |
| R_free_station | s9 | Turn 5: free station from three pegs | s9.free_station |
| R_offsets | s9 | Turn 6: offset pegs 2 m out | s9.offset_pegs |
| R_sheet | s9 | Turn 8: a printed PDF sheet with every corner, its angle and distance. | s9.pdf_sheet |
| R_county | s10 | Turn 5: the county's 200-station network adjusts on the new control within seconds, with a one-page summary. | s10.county_revised, s10.county_speed, s10.county_original |
| R_history | s10 | Turn 8: the full history of a control point in the register (versions, dates, shifts). | s10.history |

Specs per session: s1 9, s2 6, s3 5, s4 6, s5 6, s6 6, s7 6, s8 6, s9 7, s10 6 (total 63).
