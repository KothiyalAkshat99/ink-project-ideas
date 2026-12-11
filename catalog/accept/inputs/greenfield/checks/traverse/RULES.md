# traverse rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_inverse | s1 | an inverse between two points (bearing and distance) | s1.inverse |
| R_face_check | s1 | a face-check report: collimation and index error per two-face shot | s1.face_check_flag, s1.face_check_clean |
| R_batch | s2 | a batch summary over a folder of traverses | s2.estate_batch |
| R_transit | s2 | the Transit rule as an option | s2.transit_differs |
| R_two_peg | s3 | a two-peg test with pass/fail | s3.two_peg |
| R_c_and_r | s3 | a curvature-and-refraction option | s3.c_and_r |
| R_units | s4 | ha and acres | s4.acres |
| R_thirds | s4 | the remainder in thirds | s4.thirds |
| R_schedule | s4 | a boundary schedule | s4.perimeter |
| R_near | s5 | a nearby-points query on the register | s5.near_query |
| R_redundancy | s6 | redundancy numbers per observation | s6.redundancy_sum |
| R_strict | s7 | a strict mode that refuses damaged files | s7.strict_refuses |
| R_outlines | s8 | volumes split per outline | s8.split_volumes |
| R_spot | s8 | spot heights off the surface | s8.spot_height, s8.outside_hull |
| R_offsets | s9 | offset pegs 2 m out | s9.offset_pegs |
| R_free_station | s9 | free station from three pegs | s9.free_station |
| R_history | s10 | the full history of a control point (versions, dates, shifts) | s10.history |

Specs per session: s1 9, s2 6, s3 5, s4 6, s5 6, s6 6, s7 6, s8 6, s9 7, s10 6 (total 63).
