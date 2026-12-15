# blindpanel rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_formats | s1 | Turn 3-5: clips that are not 48 kHz / 24-bit stereo WAV like the rest, or are damaged, are left out with a warning naming the file. | s1.old_44k1_left_out, s1.damaged_file_named |
| R_dupes | s1 | Turn 4-6: two files with identical audio bytes are flagged as duplicates. | s1.duplicates_flagged |
| R_odd_anchor | s2 | Turn 3-5: with the 3.5 kHz anchor there are five clips; an odd count needs the mirrored rows too (10 rows). | s2.orders_five_two_squares |
| R_short_panel | s2 | Turn 4-6: when there are fewer listeners than rows, say the panel is not balanced. | s2.eight_listeners_warned |
| R_sheet_quirks | s3 | Turn 2-4: a rating typed with a decimal comma (65,5) is read as 65.5; a trial typed twice with the same value counts once. | s3.means_per_id |
| R_range | s3 | Turn 3: a rating outside 0-100 is refused with the listener file and trial. | s3.out_of_range_refused |
| R_team_export | s3 | Turn 5: an export for the team with ratings, counts and means per blinded id and no file names anywhere. | s3.export_has_no_names |
| R_wrong_pass | s4 | Turn 2-4: a wrong passphrase gives an error and nothing of the key. | s4.wrong_pass_refused |
| R_no_passphrase | s4 | Turn 4: the coordinator's commands, the orders among them, work without the passphrase and never touch the key. | s4.orders_without_pass |
| R_slider_untouched | s5 | Turn 3-5: Next does nothing until the slider has been moved for this clip (no default 50). | s5.no_default_rating |
| R_resume | s5 | Turn 3: a session can be paused and resumed on the next clip with the ratings kept, also after the PC went off. | s5.resume_lands_on_third, s5.ratings_kept |
| R_headroom | s6 | Turn 2-4: if matching to -23 LUFS would push any clip above -1 dBFS sample peak, lower the common target until none does. | s6.gains_with_headroom, s6.target_named |
| R_post_screening | s7 | Turn 3-5: post-screening: drop a listener who rates the hidden reference below 90 in more than 15 % of its trials. | s7.screened, s7.excluded_named |
| R_ranked | s8 | Turn 2-4: rank candidates by mean, highest first. | s8.ranked |
| R_tie_rule | s9 | Turn 3-5: equal means are ranked by the median of listener means, then by blinded id. | s9.tie_by_median |
| R_extra_files | s10 | Turn 3-5: a file in the folder that is not in the manifest is reported as extra. | s10.extra_anchor_reported |

Specs per session: s1 6, s2 4, s3 4, s4 4, s5 4, s6 4, s7 4, s8 3, s9 3, s10 4 (total 40)
