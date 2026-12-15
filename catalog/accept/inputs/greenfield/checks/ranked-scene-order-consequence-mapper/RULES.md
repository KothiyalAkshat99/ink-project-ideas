# ranked-scene-order-consequence-mapper rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_never | s1 | Turn 3: facts declared in facts.yaml but never revealed in the chapter are listed as such. | s1.never_revealed |
| R_broken | s1 | Turn 4: fact ids missing from facts.yaml and scenes without their closing line are reported with the file, and the run goes on. | s1.broken_input |
| R_clean | s4 | a clean plan reports nothing | s4.clean_chapter |
| R_png | s8 | headless PNG render of the grid window | s8.png |
| R_speed | s9 | whole-game check time | s9.speed |

Specs per session: s1 5, s2 4, s3 3, s4 5, s5 4, s6 3, s7 2, s8 4, s9 4, s10 4 (total 38).
