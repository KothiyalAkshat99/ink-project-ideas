# hivecell rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_energy | s2 | Last turn: --energy in the sim prints the energy of every wake and the total, from docs/energy_model.txt (she wants the numbers before the battery work). | — |
| R_brownout | s4 | Last turn: --brownout-at <kind>:<k> in the sim, as in docs/brownout_testing.txt (she wants it before the Takapau loggers come back). | — |

Specs per session: s1 6, s2 4, s3 4, s4 2, s5 8, s6 3, s7 4, s8 3, s9 4, s10 4 (total 42).
