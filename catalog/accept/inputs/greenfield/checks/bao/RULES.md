# bao rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_save | s1 | Turn 3: `--save FILE` with names, `replay FILE` and `--at N` (docs/BOARD.md, A game on paper). | s1.on_paper |
| R_moves | s2 | Turn 3: `moves GAME POSITION`. | s2.what_is_possible, s2.what_is_possible_2 |
| R_wrong | s2 | Turn 4: a wrong game file is refused with its line, exit 2. | s2.wrong_word, s2.wrong_rule, s2.wrong_action, s2.wrong_hole, s2.wrong_condition, s2.wrong_lonely |
| R_tell | s3 | Turn 3: `tell GAME POSITION MOVE` (docs/FOUR-ROWS.md, tell). | s3.tell_1, s3.tell_2, s3.tell_3, s3.tell_4, s3.tell_5 |
| R_game | s4 | Turn 3: the computer as a player, `--north computer --depth N`. | s4.against_itself_oware, s4.against_itself_kalah, s4.against_itself_bao, s4.against_her |
| R_easy | s4 | Turn 4: `--level easy`, every third move the worst. | s4.easy |
| R_all | s4 | Turn 5: `think --all`. | s4.every_move |
| R_more | s5 | Turn 3: too many seeds, and several positions in one file. | s5.too_many |
| R_none | s5 | Turn 4: no table for games that do not count. | s5.no_table |
| R_bao | s6 | Turn 3: the same for a game of bao, with hands and houses. | s6.bao_every_step |
| R_old | s8 | Turn 3: records with an easy computer are still shown and go on, without a thrown-away move. | s8.old_game |
| R_convert | s9 | Turn 3: `convert RECORD` (docs/EDITIONS.md). | s9.convert_kalah, s9.convert_bao, s9.converts |
| R_table | s9 | Turn 4: a table of another edition is refused. | s9.old_table |
| R_worst | s10 | Turn 3: `--worst N`. | s10.worst_three |
| R_puzzles | s10 | Turn 4: `--puzzles N`. | s10.oware_puzzles, s10.kalah_puzzles, s10.bao_puzzles |
