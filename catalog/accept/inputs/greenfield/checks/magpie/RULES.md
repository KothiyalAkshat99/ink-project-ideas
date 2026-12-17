# magpie rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_not | s4 | Turn 3: `-word` and `-"a phrase"` leave notes out; only exclusions is refused. | s4.not |
| R_from | s4 | Turn 4: from: and in: as in docs/QUERY.md. | s4.from, s4.from_quoted, s4.in, s4.all, s4.from2 |
| R_recent | s4 | Turn 6: `magpie recent` shows the last twenty questions with their first three lines. | s4.recent |
| R_remember | s7 | Turn 4: `magpie remember` takes it back, and the next index brings the notes in again. | s7.remember |
| R_forget_all | s10 | Turn 3: who is forgotten in one of the stores is not shown from any that is asked with it. | s10.forgotten |
| R_missing | s10 | Turn 5: a store that is not there: the others answer, a line on stderr, exit code 3. | s10.missing |
