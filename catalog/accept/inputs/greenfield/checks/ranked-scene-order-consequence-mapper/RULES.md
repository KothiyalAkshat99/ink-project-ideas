# ranked-scene-order-consequence-mapper rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_never | s1 | Turn 3: facts declared in facts.yaml but never revealed in the chapter are listed as such. | s1.never_revealed |
| R_broken | s1 | Turn 4: fact ids missing from facts.yaml and scenes without their closing line are reported with the file, and the run goes on. | s1.broken_input |
| R_changed | s3 | Turn 2: the new order compared with the shipped one: only the scenes that start with different knowledge, for whom and which facts | s3.changed_scenes, s3.study_unchanged |
| R_clean | s4 | a clean plan reports nothing | s4.clean_chapter |
| R_png | s8 | Turn 3: headless PNG render of the grid window | s8.png |
| R_new_slips | s8 | Turn 2: the slips one order adds or removes against the other | s8.new_slips |
| R_window | s8 | Turn 3: a window with the characters × scenes grid, dumped headless as JSON | s8.grid_dump |
| R_speed | s9 | Turn 2: whole-game check time under two seconds | s9.speed |
| R_lock | s10 | Turn 2: a locked plan file that reloads to the same sequence | s10.lock_reload |
| R_lock_edit | s10 | Turn 4: a locked plan says which scenes were edited since | s10.lock_detects_edit |

Specs per session: s1 5, s2 4, s3 3, s4 5, s5 4, s6 3, s7 2, s8 4, s9 4, s10 4 (total 38).
