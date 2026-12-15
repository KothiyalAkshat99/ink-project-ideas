# ranked-visual-inspection-alignment-notebook rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_legacy | s1 | Turn 2 (B?): the 2019 photo log uses the old element names (LegacyRef in the BMS export) and ; as separator. | s1.legacy_refs |
| R_unlinked | s1 | Turn 4 (B?): photos with no element (general views) are listed with an empty element, not dropped. | s1.general_views |
| R_residual | s2 | Turn 2: report the residual per target in pixels. | s2.residuals |
| R_same_frame | s2 | Turn 3 (B?): the warped image has the old photo's size, so the two can be flicked. | s2.warp_size |
| R_headless | s3 | Turn 4: a headless snapshot mode (Avalonia.Headless) that saves the view of a pair at a given blend as a PNG, without a screen. | s3.snapshot, s3.snapshot_ends |
| R_named | s4 | Turn 2 (X): found targets are named T1..T5 from the layout sheet, not by the order they were found. | s4.detect_p1n |
| R_name_target | s5 | Turn 3 (B?): say which target is bad (leave-one-out), not just that the fit is poor. | s5.names_t4 |
| R_never_silent | s5 | Turn 1: a fit with a bad target is refused (non-zero exit) unless he overrides it, never silently saved. | s5.refused |
| R_face_area | s6 | Turn 2 (B?): area on the element face from the target layout (a homography to millimetres), not photo pixels times a single scale. | s6.areas |
| R_authors | s7 | Turn 1: keep who wrote what; the same value from both is one entry with both authors. | s7.merged |
| R_conflict | s7 | Turn 2: two different edits from the same base are a conflict to list and ask about, not last-writer-wins. | s7.conflicts |
| R_ev | s8 | Turn 2 (M): exposure value from EXIF (aperture, shutter, ISO) for both photos, and the difference. | s8.exposure |
| R_face_frame | s9 | Turn 2 (X): regions are stored on the element face (mm from the targets), so they appear on any later photo. | s9.regions_on_followup |
| R_fields | s10 | Turn 2: column names exactly as report_fields.csv, so the Word template can pull them. | s10.region_table |

Specs per session: s1 4, s2 4, s3 4, s4 4, s5 4, s6 3, s7 3, s8 3, s9 3, s10 3
