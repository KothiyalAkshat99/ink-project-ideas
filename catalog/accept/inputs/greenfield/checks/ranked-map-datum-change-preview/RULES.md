# datumshift rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_assume_gda94 | s1 | Turn 3: a layer that declares no CRS is assumed GDA94 / MGA zone 56 for now, and the info says it assumed. | s1.no_crs_assumed |
| R_heights | s2 | Turn 3: ellipsoidal heights go through the transformation too (3D), to the millimetre. | s2.mark_heights |
| R_zone_edge | s3 | Turn 3-5: points near the zone edge (about 3 degrees from the central meridian) also round-trip under 1 mm. | s3.zone_edge |
| R_mga_point | s3 | Turn 2: an MGA GDA94 point in, the MGA GDA2020 point out, in one command. | s3.mga94_point_helmert |
| R_areas | s4 | Turn 2: reservoir site areas before and after (planar MGA area, holes subtracted). | s4.reservoir_areas |
| R_agd66_check | s5 | Turn 2-4: a layer whose points sit about 200 m from the mains they connect to (the AGD66 offset) is paused, saying so. | s5.agd66_paused |
| R_outside_grid | s6 | Turn 3-5: a feature outside the grid is reported as outside, never silently given the Helmert result. | s6.outside_grid_reported |
| R_method_class | s7 | Turn 2-4: differences that match the conformal-only result are the trial using the wrong method, not moves. | s7.method_class |
| R_unknown_id | s8 | Turn 3-5: a note on an asset id that is not in the layer is refused. | s8.unknown_id_refused |
| R_bulk_time | s9 | Turn 4: the full 2.1 million-feature run finishes within a minute on the ETL box, memory under 1 GB. | s9.bulk_count, s9.bulk_time |
| R_reproducible | s9 | Turn 3: last month's comparison run again on the same inputs gives the same file, byte for byte. | s9.same_result_twice |
| R_exceptions | s10 | Turn 2: approved and rejected exceptions exported with both coordinate sets. | s10.exceptions_both_sets |
| R_no_default | s10 | Turn 3: the old "assume GDA94 if missing" default goes; a layer with no CRS is refused in single-layer reports too. | s10.no_crs_now_refused |

Specs per session: s1 4, s2 4, s3 4, s4 4, s5 4, s6 4, s7 4, s8 3, s9 4, s10 3 (total 38)
