# gpreflight rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_lint | s1 | Turn 4: a lint lists every block the reader cannot make sense of, with its file line (and N number), and exits non-zero when anything is listed. | s1.lint_edited_at_control, s1.lint_clean_post |
| R_groove | s1 | Turn 5: the cover's groove is cut with arcs in the XZ plane (G18), and its true depth is in the extents. | s1.cover_g18_groove |
| R_wcs_missing | s2 | Turn 4: the spacer job uses G55 for the second vise and the setter has not put G55 on the sheet; that must be an error naming G55 and the line, not a silent zero offset. | s2.missing_work_offset |
| R_post_rounding | s3 | Turn 4: the cam plate's half circles are 0.00004 in longer than 2R from the old post; within the 0.0005 in tolerance they must pass. | s3.post_rounding_accepted |
| R_refused_arcs | s3 | Turn 5: the lint also names every block the controls would refuse, such as a full circle written with R or a chord longer than 2R. | s3.refused_r_arcs |
| R_night_shift | s4 | Turn 6: a night-shift switch - SR-6 applies: no M0, and the whole program under 240 minutes. | s4.night_shift_too_long |
| R_time | s4 | Turn 5: gpreflight time estimates the cycle time in minutes, total and per tool, by the conventions in machines/README.txt. | s4.time_mold_base, s4.time_manifold, s4.time_doosan_bracket |
| R_limits | s4 | Turn 3: spindle speed, cutting feed and through-spindle coolant are checked against the machine's profile. | s4.feed_over_machine_max, s4.rpm_over_spindle, s4.tsc_on_vf2 |
| R_shop_rules | s4 | Turn 4: the shop rules SR-1 to SR-6 of rules/shop_rules.toml are reported with their ids and lines. | s4.shop_rules_gusset |
| R_hole_count | s5 | Turn 4: the setters want the number of holes per tool in the report. | s5.hole_count_per_tool |
| R_preview_summary | s5 | Turn 6: the preview prints the removed volume and the deepest point. | s5.preview_summary, s5.preview_deepest |
| R_preview | s5 | Turn 6: gpreflight preview writes a heightmap PGM of the stock after the program (cell size option, default 0.02 in / 0.5 mm). | s5.preview_image |
| R_tap_feed | s5 | Turn 5: a tap's feed must equal S x pitch from the crib, or it is an error. | s5.tap_feed_mismatch |
| R_chuck | s6 | Turn 3: the chuck's own rating from the profile caps the RPM as well as the spindle maximum, and a G96 before a G50 clamp is an error. | s6.g96_without_clamp, s6.rpm_over_chuck |
| R_css_time | s6 | Turn 5: gpreflight time works for the lathes, with the RPM climbing as the diameter falls. | s6.bushing_time_css |
| R_unknown_dialect | s7 | Turn 6: a profile naming a controller family the product does not know is refused, listing the ones it knows. | s7.unknown_dialect_refused |
| R_dialects | s7 | Turn 3: gpreflight dialects lists the controller families and what each covers. | s7.dialects_listed |
| R_sinumerik_rtp | s8 | Turn 4: the DMG's op 2 has its clamps drawn too; CYCLE81's RTP is the plane the drill moves at between holes. | s8.sinumerik_rtp_over_clamp |
| R_breakthrough | s9 | Turn 4: warn when a tool goes below the stock bottom, with how far and the line, unless the setup sheet says through_ok. | s9.breakthrough_warned, s9.parallels_no_warning |
| R_batch_repeatable | s10 | Turn 6: two nightly runs over the same folder must write the same summary (sorted, no time stamps in the rows). | s10.nightly_gate_repeatable |
| R_batch | s10 | Turn 4: gpreflight batch checks every program in dnc/outgoing against its machine, the crib and the shop rules, writes a PASS/FAIL summary CSV and exits non-zero if any fail. | s10.nightly_gate_fails_named, s10.nightly_gate_passes_good, s10.nightly_gate_fast |

Specs per session: s1 7, s2 7, s3 7, s4 10, s5 8, s6 6, s7 6, s8 5, s9 5, s10 8 (total 69)
