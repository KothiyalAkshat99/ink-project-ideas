# leadline rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_mm_units | s1 | Turn 3-5: the same cartoon saved with mm user units must give the same pieces. | s1.mm_units_same |
| R_lead_lengths | s2 | Turn 3-5: metres of lead per came type (by stroke width) and in total. | s2.lead_metres |
| R_min_size | s3 | Turn 3: pieces under 4 cm2 are flagged too (combine or foil). | s3.all_flags |
| R_foil | s4 | Turn 2: thin strokes are copper-foil seams with a 0.5 mm allowance. | s4.panel_cut_sizes |
| R_unknown_colour | s5 | Turn 3-5: colours not in the code table are reported with the piece, not guessed. | s5.unknown_grey |
| R_layers_by_code | s6 | Turn 3-5: one DXF layer per glass code. | s6.dxf_layers |
| R_came_order | s7 | Turn 3-5: the came order in 2 m lengths with 10 % extra, per preset. | s7.came_order_corridor |
| R_nest_check | s8 | Turn 3-5: check a nest he moved by hand in Inkscape (overlap, outside stock, grain). | s8.handedit_problems |
| R_colour_separate | s9 | Turn 2: colour changes listed separately from geometry changes. | s9.recolour_separate |
| R_readme | s10 | Turn 3: a README for the apprentice in the pack (measure the 100 mm check square first). | s10.readme |

Specs per session: s1 5, s2 4, s3 5, s4 3, s5 3, s6 4, s7 3, s8 3, s9 3, s10 4 (total 37)
