# kolamgrid rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_draw | s1 | Turn 3: `draw KOLAM --out FILE.svg`, the first part of docs/DRAW.md. | s1.draw, s1.draw_three |
| R_play | s2 | Turn 3: `play PUZZLE` with keys and the line under the picture (docs/PLAY.md). | s2.play, s2.play_six, s2.play_lines |
| R_solve | s3 | Turn 3: `solve FILE`: the solution, `no solution`, or `more than one:` with two of them (docs/MAKE.md). | s3.solve, s3.two_shown, s3.none |
| R_list | s3 | Turn 4: stars and `list FILE` (docs/MAKE.md). | s3.list |
| R_answers | s4 | Turn 3: `--answers`, the solutions behind the puzzles (docs/DRAW.md). | s4.answers |
| R_per | s4 | Turn 4: `--per-page` 1, 4 or 6. | s4.six_on_a_page, s4.one_big |
| R_big_make | s5 | Turn 4: puzzles of 10 x 10 made in one go. | s5.make_big |
| R_old_stars | s6 | Turn 3: in `list`, an old sheet says `old stars 3` at the end of its line. | s6.list |
| R_levels | s7 | Turn 3: `make --level`, and `level:` on every new puzzle (docs/STEPS.md). | s7.make_medium, s7.make_easy_and_hard, s7.easy_is_unique |
| R_refuse | s8 | Turn 3: rows that cannot stand under each other, and lonely dots, are refused with exit 2 (docs/PULLI.md). | s8.refused |
| R_print | s8 | Turn 4: other shapes on the printed sheet. | s8.sheet |
| R_again | s9 | Turn 3: a single sheet made again from what stands on it. | s9.again |
| R_plan | s9 | Turn 4: a plan with levels and with pulli rows. | s9.mixed_plan |
| R_turned | s10 | Turn 3: sheets that were held upside down or sideways (docs/MARK.md). | s10.turned, s10.turned_more |
