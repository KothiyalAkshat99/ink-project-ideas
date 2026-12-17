# swarmgrid rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_show | s1 | Turn 4: `swarmgrid show PLAN --at T` draws the floor, docs/SHOW.md. | s1.show |
| R_left | s2 | Turn 3: more orders than robots: everybody gets one, the cheapest choice, and the line `left:`. | s2.tuesday, s2.many |
| R_none | s3 | Turn 3: a robot that cannot reach its squares: exit code 2 and its name. | s3.wall |
| R_meets | s4 | Turn 3: `meets` lists closings and wrong ways too, as docs/CLOSED.md says. | s4.meets |
| R_two | s6 | Turn 3: two that are first and want the same square: the one named first in the file goes first. | s6.two |
| R_stuck | s7 | Turn 3: somebody who cannot get to his squares any more: exit code 3, the name, and no plan. | s7.stuck |
