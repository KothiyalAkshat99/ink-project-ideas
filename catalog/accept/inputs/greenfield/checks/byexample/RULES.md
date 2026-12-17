# byexample rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hand | s2 | Turn 3: rule files changed by hand, with his own comments and wrong numbers; a line that cannot be read is named. | s2.hand, s2.broken |
| R_forgive | s3 | Turn 4: `--forgive N` lets N examples be wrong, docs/FORGIVE.md. | s3.typo, s3.typo2 |
| R_fight | s8 | Turn 3: examples that contradict each other: say with which row the trouble begins. | s8.one, s8.two |
| R_row | s9 | Turn 3: `--row N` shows one cell on the terminal with the steps below it. | s9.row, s9.row_hand |
| R_recipe | s10 | Turn 3: `apply` takes several rules, and a later one can use what an earlier one has filled; a missing column is named. | s10.new_team, s10.missing |
