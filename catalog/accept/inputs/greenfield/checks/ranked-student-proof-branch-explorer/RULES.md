# fitchmark rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_depends | s3 | Turn 4/5: which premises and open assumptions a line rests on. | s3.depends_inner, s3.depends_discharged, s3.depends_conclusion |
| R_weeks | s5 | Turn 1: rules allowed per week from course_plan.txt; derived rules before week 5 are refused. | s5.week3_4_1, s5.week3_4_3, s5.week3_4_6 |
| R_status_words | s6 | Turn 1: one status per pair: FIXED, STILL WRONG, NEW ERROR, BROKE EARLIER, UNCHANGED or NOW WRONG. | s6.fixed, s6.new_error_later, s6.broke_earlier, s6.not_fixed, s6.unchanged, s6.made_worse |
| R_feedback | s9 | Turn 5: one feedback file per submission, in the Moodle folder layout. | s9.feedback_count, s9.feedback_names_line |
| R_half_points | s9 | Turn 1/3: half points for exactly one bad line ending in the conclusion (1.5 on 3-point problems). | s9.half_point |

Specs per session: s1 5, s2 14, s3 6, s4 15, s5 9, s6 7, s7 12, s8 10, s9 7, s10 10
