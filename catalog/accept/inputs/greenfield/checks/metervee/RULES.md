# metervee rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_flags | s1 | Turn 3: the day view shows each interval's quality flag. | s1.flags |
| R_interval | s2 | Turn 2: every result names the date and interval. | s2.spike |
| R_reason | s3 | Turn 2: every estimate records method and reason. | s3.like_day |
| R_side_by_side | s5 | Turn 1: original and every version side by side. | s5.export |
| R_per_method | s10 | Turn 2: accuracy statistics per method. | s10.stats |

Specs per session: s1 6, s2 8, s3 4, s4 5, s5 3, s6 5, s7 5, s8 4, s9 3, s10 3 (total 46).
