# glasshouse (ranked-sunroom-geometry-puzzle) rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_validate | s1 | Turn 3 (add): validate a level file or a whole folder; every broken file is named with what is wrong and where, and the exit code is non-zero. | s1.validate_folder, s1.validate_good_file |
| R_convert_v2 | s1 | Turn 5 (add): convert the good prototypes to the v2 format in notes/level_format_v2.txt. | s1.convert_hours, s1.convert_bottom_left |
| R_sun_table | s3 | Turn 3 (add): a sun table for a date and latitude. | s3.sun_0900, s3.sun_1515 |
| R_editor_rules | s4 | Turn 5 (M): the editor refuses a plant on a wall and a quota with min > max. | s4.edit_refuses_plant_on_wall, s4.edit_refuses_bad_quota |
| R_render_png | s4 | Turn 4 (add): the view at a slider time saved as a PNG. | s4.render_w1_06, s4.render_w1_03 |
| R_panel_limits | s5 | Turn 3 (add): the loader and `validate` refuse panels that break the rules (not on a slot, odd rotation, two in one slot, over budget). | s5.refuse_not_slot, s5.refuse_rot45, s5.refuse_over_budget, s5.refuse_two_in_slot |
| R_latitude | s6 | Turn 4 (add): a level can give its latitude; without one it is 52°N. | s6.latitude_hidden |
| R_shade_runs | s7 | Turn 3 (add): for each failing plant the times it was shaded (or lit) as runs of clock times, and the thing that shaded it most. | s7.explain_w2_04, s7.explain_w2_03 |
| R_proto_removed | s10 | Turn 2 (remove): the prototype loader is removed. | s10.proto_removed |

Specs per session: s1 9, s2 9, s3 7, s4 7, s5 11, s6 8, s7 4, s8 11, s9 6, s10 5 (total 77)
