# blueroom rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_scale | s1 | Turn 1-3: scale is configurable from the start (default about 5M events per 30 days). | s1.scale, s1.scale_doubles |
| R_alerts | s4 | Turn 1-3: the generator writes alerts.csv with one alert per injected step. | s4.alerts |
| R_lookalikes | s5 | Turn 3: admins use the same tools legitimately from the jump host, with a noise control for how much. | s5.lookalikes |
| R_view_dump | s7 | Turn 4: the view also runs from a key script and dumps its screen as text, for the rule authors' tests. | s7.view_next_label |
| R_regen | s9 | Turn 2: regenerating one scenario leaves the background byte-identical. | s9.regen |
| R_pack_diff | s10 | Turn 3: show which rules gain or lose coverage between two packs. | s10.pack_diff |
