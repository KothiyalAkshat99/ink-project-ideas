# inkrail rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_glyphs | s1 | Turn 3: a glyph dump for any string, in drawing order as notes/font_and_thai.txt describes. | s1.glyphs_1, s1.glyphs_2, s1.glyphs_3, s1.glyphs_4, s1.glyphs_5, s1.glyphs_6 |
| R_flip | s2 | Turn 1: platform panels alternate Thai and English every 20 seconds (flip 20), like the old LED signs (live until s8). | s2.flip_en |
| R_flip5 | s5 | Flip is still live in s5 (removed in s8). | s5.flip_equal |

Specs per session: s1 8, s2 7, s3 18, s4 4, s5 8, s6 16, s7 14, s8 6, s9 13, s10 6 (total 100).
