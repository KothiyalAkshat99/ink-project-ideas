# stackr rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_deterministic | s1 | Turn 9: two runs of the same stack give byte-identical out.fits. | s1.deterministic |
| R_exclude | s1 | Stretch: --exclude to leave frames out. | s1.exclude_frames |
| R_preview_png | s1 | Turn 5: a stretched PNG preview of the result. | s1.preview_png |
| R_star_list | s1 | Turn 2: stackr stars FILE lists the stars of one frame with position and brightness as CSV. | s1.unsigned_bzero, s1.double_star_split |
| R_frame_info | s1 | Turn 2: stackr info FILE shows a frame's size, bit depth, exposure and date from the header. | s1.info_frame8 |
| R_master_library | s2 | Turn 4: keep master frames so they are not rebuilt every night. | - |
| R_linear_fit | s3 | Turn 6: linear-fit clipping as a third method. | s3.linear_fit |
| R_rejection_map | s3 | Turn 4: rejected pixels as an openable PNG image. | s3.rejection_map_png |
| R_regrade_idempotent | s4 | Turn 6: grading the whole night again (pipeline run) gives the same rows, no duplicates. | s4.regrade_no_duplicates |
| R_nights | s4 | Turn 6: stackr nights lists every graded night with frames total, used and left out. | s4.nights_counts |
| R_max_rms | s5 | Turn 4: per-frame residual and matched-star CSV with a --max-rms cut. | - |
| R_atomic_output | s6 | Turn 7: Ctrl-C must not leave a broken out.fits that looks complete. | s6.interrupt_atomic |
| R_dry_run | s6 | Turn 5: a dry run that estimates memory, disk and time first. | s6.dry_run_estimates |
| R_nobayer_override | s7 | Stretch: --bayer override for a header without BAYERPAT. | s7.nobayer_override |
| R_drizzle | s8 | Turn 3: drizzle tried on the undersampled frames. | s8.drizzle_size |
| R_bad_column | s8 | Turn 5: the bad sensor column is repaired too and named in the list of fixed pixels. | s8.bad_column |
| R_escape | s9 | Turn 6: a night folder named with / and * must not break the report table. | s9.markdown_escaping |
| R_report | s9 | Turn 3: a report.md next to the result: what happened to each frame, total exposure time, frames used, and a PNG contact sheet of labelled thumbnails; no web page. | s9.report_rows_and_time |
| R_winsorized_removed | s9 | Turn 5: the winsorized method is removed; asking for it gets a friendly message. | s9.winsorized_removed |
| R_int32 | s10 | Turn 2: 32-bit integer FITS are read; 8-bit ones are refused with a clear message. | s10.int32, s10.bitpix8_refused |
| R_one_frame | s10 | Turn 3: a folder with one frame must not crash. | s10.one_frame |
| R_doctor | s10 | Turn 5: a stackr doctor command that checks a folder before stacking. | s10.doctor_gain, s10.doctor_mixed_sizes, s10.doctor_clean_night |
| R_float64 | s10 | Turn 7: another member writes 64-bit float FITS. | s10.float64 |

Specs per session: s1 9, s2 6, s3 5, s4 5, s5 6, s6 4, s7 5, s8 3, s9 5, s10 9
