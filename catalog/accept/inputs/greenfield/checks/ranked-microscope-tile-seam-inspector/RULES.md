# ranked-microscope-tile-seam-inspector rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_mosaic_size | s1 | Turn 3: the size of the whole mosaic in pixels and micrometres. | s1.mosaic |
| R_bad_file | s1 | Turn 4: a file in the folder that is not a 16-bit TIFF is reported and skipped. | s1.no_crash_readme |
| R_moved_tile | s2 | Turn 3: say which tile moved, not only which seams are off. | s2.moved |
| R_seam_csv | s2 | Turn 4: the seam table as CSV (pair, dx, dy, score). | s2.csv |
| R_side_by_side | s3 | Turn 3: clicking a seam shows both overlap strips side by side (screenshot with a seam selected). | s3.selected |
| R_tile_gain | s4 | Turn 3: one gain per tile relative to the first tile, not only per seam. | s4.tile_gain |
| R_changed_seams | s5 | Turn 3: list only the seams whose solved shift differs from the stage positions. | s5.changed |
| R_threshold | s6 | Turn 3: the ambiguity threshold is a setting, and the report shows each seam's peak ratio. | s6.ratio_shown |
| R_cosine | s7 | Turn 3: a cosine ramp as an option next to the linear one. | s7.cosine |
| R_hole_in_view | s8 | Turn 3: the stitched image shows the hole as zero, not stretched neighbours. | s8.hole |
| R_project_text | s9 | Turn 3: the project file is readable text (positions, gains, approved seams, blend). | s9.project_text |
| R_before_after | s10 | Turn 3: the export has a seam CSV with every seam before and after the correction. | s10.seam_csv |
| R_preview | s10 | Turn 4: the export has preview PNGs of the mosaic. | s10.preview |
| R_readme | s10 | Turn 7: a README for the other technicians (how to run, what the seam CSV columns mean). | s10.readme |

Specs per session: s1 7, s2 7, s3 5, s4 6, s5 6, s6 5, s7 7, s8 6, s9 6, s10 6 (total 61).
