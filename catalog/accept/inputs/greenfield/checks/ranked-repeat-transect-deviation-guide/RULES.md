# transectkit rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_direction | s4 | Turn 4: report the walking direction (forward / reverse). | s4.drift_reverse |
| R_review_screen | s7 | Turn 1: the terminal review screen (pick a transect, scroll segments, see flags). | s7.screen_shows_drift, s7.screen_quits_clean |
| R_comparable | s8 | Turn 4: quadrats comparable between years per the manual (within 5 m of stop and line). | s8.comparable_quadrats |
| R_season_fast | s9 | Turn 2: the whole season runs in a few seconds (8 at most) on the field laptop. | s9.season_fast |
| R_trouble_spots | s10 | Turn 1: trouble spots = 50 m stretches with drift in at least two of the three years. | s10.guide_T14_trouble, s10.guide_T04_trouble, s10.guide_T02_none |

Specs per session: s1 3, s2 3, s3 2, s4 4, s5 3, s6 2, s7 3, s8 2, s9 4, s10 5
