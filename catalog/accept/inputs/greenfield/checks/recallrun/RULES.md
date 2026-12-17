# recallrun rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_day | s3 | Turn 3: `day`, the end of docs/DAY.md. | s3.day |
| R_windows | s4 | Turn 3: two windows at once, the last point of docs/FAST.md. | s4.windows |
| R_undo | s5 | Turn 3: `undo`, the last part of docs/SYNC.md. | s5.undo, s5.undo_late |
| R_compare | s8 | Turn 3: `compare`, the last part of docs/PLANS.md. | s8.compare |
| R_why | s9 | Turn 3: `why`, the last part of docs/BUILT-ON.md. | s9.why |
| R_enter | s10 | Turn 3: `enter`, the second part of docs/PAPER.md. | s10.enter |
