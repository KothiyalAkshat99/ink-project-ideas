# rulerproof rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_near | s4 | Turn 3: `near P` instead of left, right, first, second, second part of docs/WRONG.md. | s4.near, s4.near_all |
| R_tools | s8 | Turn 3: `near` inside tools, last point of docs/NONEAR.md. | s8.tool, s8.depends |
| R_rules | s10 | Turn 3: what a student may not do, with the line, and a result without the right name. | s10.name, s10.point, s10.tool |
