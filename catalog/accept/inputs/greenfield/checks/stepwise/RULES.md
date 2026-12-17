# stepwise rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dice | s4 | Turn 3: `dice(N)` and `--dice SEED`, the last part of docs/OWN.md. | s4.ludo, s4.ludo1 |
| R_backto | s5 | Turn 3: `back to NAME` in a tour goes to the last step that gave the name a value. | s5.back_to, s5.back_to_far |
| R_zeros | s6 | Turn 3: `zeros FILE --out NEW` writes the missing zeros into an old program. | s6.zeros_old1, s6.zeros_old2, s6.zeros_milk, s6.same_old1, s6.same_old2 |
| R_deeper | s7 | Turn 3: `--deeper N` explains what the value was made from, N levels. | s7.deeper, s7.deeper_milk |
| R_line | s7 | Turn 4: `why FILE line N` says why a line was not done. | s7.line10, s7.left4, s7.left9, s7.left14 |
| R_answers | s8 | Turn 2: `--answers` fills in the whole table, for her. | s8.milk_answers, s8.susu_answers, s8.trotro_answers |
| R_translate | s10 | Turn 3: `translate FILE --words W --out NEW` writes a program with other words. | s10.to_french, s10.to_french_steps, s10.to_ewe_runs, s10.to_english, s10.clash |
