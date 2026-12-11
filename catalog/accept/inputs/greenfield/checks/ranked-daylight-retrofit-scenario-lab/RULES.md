# ranked-daylight-retrofit-scenario-lab rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_no_windows | s1 | a room without windows | s1.no_windows |
| R_png | s4 | false-colour PNG of a grid | s4.png |
| R_tilt | s4 | TILT=NONE only | s4.tilt_include |
| R_pinned | s9 | saved scenarios pin their inputs | s9.input_changed |
| R_plain | s10 | plain files only | s10.no_html |

Specs per session: s1 6, s2 4, s3 3, s4 6, s5 3, s6 3, s7 3, s8 4, s9 4, s10 4 (total 40).
