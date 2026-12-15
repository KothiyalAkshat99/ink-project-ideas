# flamediff rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_top | s1 | Turn 4: the top table of notes/folded_and_top.txt for the same dump (function, self, self_pct, total, total_pct). | s1.top |
| R_isr | s2 | Turn 1: the option folding every isr sample into isr;[ISR] (live until s8). | s2.fold_isr |

Specs per session: s1 5, s2 5, s3 5, s4 4, s5 7, s6 6, s7 7, s8 4, s9 4, s10 7 (total 54).
