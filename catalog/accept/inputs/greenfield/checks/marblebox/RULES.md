# marblebox rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_names | s2 | Turn 3: names from the class list, the second part of docs/PAPER.md. | s2.names |
| R_problems | s3 | Turn 3: `problems FILE --count N|all`, the end of docs/SOLVE.md. | s3.all_window, s3.all_tight, s3.all_one, s3.all_edges, s3.too_many |
| R_paper | s5 | Turn 3: `choices` in a paper file. | s5.exam, s5.exam_hard |
| R_two | s7 | Turn 3: two mistakes at once, the last part of docs/TRACE.md. | s7.two |
| R_uses | s8 | Turn 3: `uses`, the end of docs/SHARED.md. | s8.who, s8.who_capital |
| R_gone | s9 | Turn 3: a kind that is gone or has a mistake: the last point of docs/BOX.md. | s9.gone |
| R_why | s10 | Turn 3: what `trace` says, after `No: `. | s10.why |
