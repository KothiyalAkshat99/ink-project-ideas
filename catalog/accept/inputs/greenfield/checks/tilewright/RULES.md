# tilewright rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_list | s2 | Turn 3: `--list`, last paragraph of docs/COUNT.md. | s2.list, s2.list_turn |
| R_triangle | s4 | Turn 3: triangles, second half of docs/GRIDS.md. | s4.gem, s4.gem_count, s4.roof |
| R_broken | s7 | Turn 3: a state that is damaged or belongs to another puzzle. | s7.broken, s7.broken_hall |
| R_convert | s8 | Turn 3: `convert`, third point of docs/NOHINT.md. | s8.maisie, s8.stuck |
| R_hole | s10 | Turn 3: `--hole`, second half of docs/NEAREST.md. | s10.hole, s10.holes |
| R_map | s10 | Turn 4: `--holes`, the map. | s10.map, s10.map_hex |
