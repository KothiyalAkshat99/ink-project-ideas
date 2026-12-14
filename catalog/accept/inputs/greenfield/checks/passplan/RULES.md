# passplan rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_wib | s1 | Turn 1: all times shown to the team in WIB (UTC+7). | s1.wib_not_utc |
| R_doppler | s1 | Turn 3: a Doppler table for a chosen pass, 435 MHz downlink, offsets in Hz. | s1.doppler_aos, s1.doppler_los |
| R_stats | s4 | Turn 3: --stats prints one line exactly 'stats: sgp4_calls=N'. | s4.stats_line |
| R_depth | s6 | Turn 2: the status line shows how many steps can be undone. | s6.undo_depth |

Specs per session: s1 7, s2 6, s3 7, s4 11, s5 5, s6 4, s7 4, s8 5, s9 3, s10 5 (total 57).
