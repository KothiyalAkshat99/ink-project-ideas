# inkrail rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_glyphs | s1 | Turn 3: a glyph dump for any string, in drawing order as notes/font_and_thai.txt describes. | s1.glyphs_1, s1.glyphs_2, s1.glyphs_3, s1.glyphs_4, s1.glyphs_5, s1.glyphs_6 |
| R_flip | s2 | Turn 2: platform panels alternate Thai and English every 20 seconds (flip 20), like the old LED signs (live until s8). | s2.flip_en, s2.new_year |
| R_concourse | s2 | Turn 4: the tri-colour concourse panel, with the statuses drawn in red. | s2.concourse |
| R_tri | s4 | Turn 3: the operator logo dithered for the tri-colour panels. | s4.tri_logo |
| R_layout_image | s4 | Turn 4: image items in layouts are drawn, first the logo on the concourse board. | s4.concourse_logo |
| R_flip5 | s5 | Flip is still live in s5 (removed in s8). | s5.flip_equal |
| R_leading_tone | s6 | Turn 2: a tone mark at the very start of a notice, as in the second point of the field report. | s6.glyphs_3, s6.words_3, s6.lines_3 |
| R_double_tone | s6 | Turn 4: the same tone mark typed twice, as in the third point of the field report. | s6.glyphs_4, s6.words_4, s6.lines_4 |
| R_grey_partial | s10 | Turn 2: partial refresh on the 4-grey panel, with its own window alignment and cost model. | s10.grey_equal, s10.grey_aligned, s10.grey_cost |

Specs per session: s1 8, s2 7, s3 18, s4 4, s5 8, s6 16, s7 14, s8 6, s9 13, s10 6 (total 100).
