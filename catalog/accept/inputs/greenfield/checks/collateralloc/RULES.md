# collateralloc rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_agreements | s1 | Turn 2: the Nordhavn and Kvarnby agreements as written in schedules/, haircut and value per bond for each obligation of the morning. | s1.covered_haircuts, s1.step3_sovereign |
| R_explain | s1 | Turn 4: explain ISIN names the rule behind every not eligible; the Eurosystem refuses the bank's own issue (close link) and bonds not in euro. | s1.reasons, s1.usd |
| R_capacity | s1 | Turn 6: per obligation the capacity if it had the whole free inventory to itself; pledged positions do not count. | s1.capacity, s1.impossible |
| R_sticky | s2 | Turn 3: with the sticky setting, yesterday's bonds stay where they are if still eligible; only short obligations are topped up. | s2.sticky, s4.sticky_day2 |
| R_tui_dump | s3 | Turn 4: the TUI also runs from a key script and dumps its screen as text, for the desk's tests. | s3.grid_pin, s3.explain_pane |
| R_pin | s3 | Turn 2: pin a bond to an obligation (or lock a line) and re-plan around it, in the TUI and with `plan --pin ISIN:OBLIGATION`. | s3.pin |
| R_limits | s6 | Turn 3: the concentration limits of both agreements are part of the optimiser (with a switch to plan without them); an infeasible plan names the limit and the obligation. | s6.objective |
| R_breach | s7 | Turn 3: a limits report for any plan, greedy ones included: share per issuer or type against each agreement's limit, breaches named. | s7.breach_report |
| R_migrate | s9 | Turn 2: old settings files and saved scenarios that name the greedy allocator or the sticky setting still load, with a warning, and plan with the optimiser. | s9.old_settings |

Specs per session: s1 8, s2 3, s3 5, s4 3, s5 4, s6 3, s7 3, s8 3, s9 3, s10 4 (total 39).
