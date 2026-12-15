# wetplan rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_plan_errors | s1 | Turn 3-5: a zone the plan never defines, and an end time before the start, are errors naming the activity and line. | s1.unknown_zone_named, s1.end_before_start_refused |
| R_nowhere | s2 | Turn 3-5: list the activities that fit no room at all. | s2.market_fits_nowhere |
| R_indoor_busy | s2 | Turn 2-4: the foyer exhibition and the tea dance already use rooms; those rooms are busy then. | s2.choir_needs_sports_hall |
| R_outdoor_only_cancelled | s3 | Turn 3-5: things marked outdoor_only in a closed area are cancelled, not unplaced. | s3.light_plan |
| R_heavy_no_stairs | s4 | Turn 3-5: no piece over 25 kg goes to a stairs-only room (manual handling). | s4.no_heavy_kit_down_stairs |
| R_changeover | s4 | Turn 2-4: the centre wants 15 minutes between users of a room. | s4.light_plan_with_kit |
| R_centre_marshal | s5 | Turn 2-4: every occupied centre room also needs one person from the centre team (fire marshal). | s5.centre_marshals_short, s5.dry_day_centre_fine |
| R_changeover_full | s6 | Turn 1: the full-closure profile uses the same rooms, kit and changeover rules as light rain. | s6.light_unchanged_by_profiles |
| R_compare_table | s6 | Turn 1-3: light and full side by side, one row per activity. | s6.side_by_side |
| R_bad_lock | s7 | Turn 3-5: a lock that cannot work (too small, wrong power, booked) is refused with the reason. | s7.impossible_lock_refused |
| R_fixed_unreachable | s8 | Turn 3-5: flag activities already indoors that need step-free access but have no route this year. | s8.foyer_exhibition_flagged |
| R_min_change | s9 | Turn 1: re-plan against the confirmed plan with as few room changes as possible. | s9.sponsor_plan |
| R_change_list | s9 | Turn 4: list what changed against the confirmed plan, old and new room. | s9.changes_only_lanterns |
| R_unresolved | s10 | Turn 2-4: one list of everything unresolved (unplaced, cancelled, steward gaps). | s10.unresolved_list |

Specs per session: s1 7, s2 5, s3 5, s4 4, s5 5, s6 4, s7 4, s8 4, s9 4, s10 4
