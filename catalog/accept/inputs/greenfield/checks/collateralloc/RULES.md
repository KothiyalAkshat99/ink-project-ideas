# collateralloc rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_sticky | s2 | Turn 3: with the sticky setting, yesterday's bonds stay where they are if still eligible; only short obligations are topped up. | s2.sticky, s4.sticky_day2 |
| R_tui_dump | s3 | Turn 2: the TUI also runs from a key script and dumps its screen as text, for the desk's tests. | s3.grid_pin, s3.explain_pane |

Specs per session: s1 8, s2 3, s3 5, s4 3, s5 4, s6 3, s7 3, s8 3, s9 3, s10 4 (total 39).
