# ranked-rig-constraint-causality-mapper rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_frame_range | s1 | Turn 3 (B?): frame 0 or a frame past the end of the shot is refused with the valid range, never a crash or a silent clamp. | s1.frame_out_of_range |
| R_rig_info | s1 | Turn 4: an info command that lists bones with parent and deform flag. | s1.rig_info |
| R_legacy | s2 | Turn 5: a switch that evaluates in file order like her old Python prototype, to compare with old numbers. | s2.legacy_order |
| R_local_window | s3 | Turn 2 (B?): "usual speed" is the median speed over the 6 frames before and the 6 after, not the whole shot (Bram's fast wave at ~100 is on purpose). | s3.pops_sh040, s3.no_wave_decoy |
| R_second_shot | s3 | Turn 5: the same on Sanne's look-down shot sh051. | s3.pops_sh051 |
| R_upstream_first | s4 | Turn 2 (B?): when muting either of two constraints removes a pop, name the one evaluated first (the cause, not the bone that just follows). | s4.blame_upstream_cup |
| R_ik_blame | s5 | Turn 4: the knee flip shows up in pops and blame names the IK. | s5.pops_knee_flip, s5.blame_ik |
| R_pose_refuses | s6 | Turn 4: pose/pops on a broken rig stop with the same message as validate, never hang. | s6.pose_refuses_broken |
| R_kitsu_frames | s7 | Turn 4 (X): for episode 7 shots, frame numbers come from the Kitsu export (Frame In 1001), not the BVH row. | s7.kitsu_frames, s7.kitsu_path |
| R_path_csv | s7 | Turn 3: the before and after paths as CSV (frame, x, y, z) for a bone and frame range, with a named constraint muted. | s7.path_as_is, s7.path_muted |
| R_jobs | s8 | Turn 2: a --jobs N option for the farm nodes; same output whatever N is. | s8.jobs_same_result |
| R_missing_shot | s8 | Turn 5 (B?): SH0100 is in the Kitsu list but has no BVH (omitted in cut v3): say so and carry on. | s8.missing_shot_reported |
| R_minute | s8 | Turn 2: the whole episode in under a minute on a 4-core farm node, with --jobs workers. | s8.episode_under_a_minute |
| R_review | s9 | Turn 3: per shot in shotlists/rig_v13_review.csv, say whether the pops changed because of the rig, the animation, both, or not at all. | s9.review_classes |
| R_help | s10 | Turn 1: every subcommand has --help with an example the junior TD can copy. | s10.help_lists_commands |
| R_legacy_removed | s10 | Turn 2: --legacy-order is gone; using it says so instead of being ignored. | s10.legacy_flag_refused |

Specs per session: s1 7, s2 5, s3 5, s4 4, s5 6, s6 6, s7 5, s8 5, s9 4, s10 5
