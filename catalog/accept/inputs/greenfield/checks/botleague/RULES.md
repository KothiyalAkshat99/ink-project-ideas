# botleague rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_board | s1 | Turn 3: `botleague board GAME [--at N]` draws the board after a turn, as docs/RECORD.md says. | s1.board_middle, s1.board_end |
| R_human | s1 | Turn 4: `human` in place of a bot folder: he types the turns himself; a line that is not a legal turn is asked for again. | s1.human_plays, s1.human_typo |
| R_table | s2 | Turn 3: `botleague table SEASON` as in the second half of docs/SEASON.md, tie-breaks included. | s2.table_spring, s2.table_crowd |
| R_why | s2 | Turn 5: `botleague why SEASON A B` says in one line why one is above the other, as docs/WHY.md shows. | s2.why_head, s2.why_stones, s2.why_name, s2.why_points |
| R_resume | s5 | Turn 3: a run that was stopped goes on where it was; BOTLEAGUE_STOP_AFTER=k stops it after the k-th game. | s5.stopped_and_on, s5.stopped_results |
| R_board4 | s6 | Turn 3: `botleague board` draws arbaa games as docs/ARBAA.md shows. | s6.board_middle, s6.board_end |
| R_wrong | s6 | Turn 5: a bot in a season whose game it cannot play: the season does not start, and the bot is named. | s6.wrong_game |
| R_typo | s7 | Turn 4: a line that is not a result is refused with file and line, nothing is worked out. | s7.typo |
| R_withdraw | s8 | Turn 5: `botleague withdraw SEASON BOT`: the table is as if that bot had never entered, the files stay, nothing new is played for it. | s8.withdrawn |
| R_begun | s9 | Turn 4: a season that had begun with stones when the rule changed is played to its end with stones. | s9.begun_before |
| R_arbaa | s10 | Turn 4: the stage shows arbaa games as well. | s10.arbaa |
