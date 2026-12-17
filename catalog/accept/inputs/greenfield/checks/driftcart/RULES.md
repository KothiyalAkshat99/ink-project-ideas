# driftcart rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_kick | s1 | Turn 3: the drift kick, pads and oil (docs/KART.md, part 2). | s1.kick, s1.kick_twice |
| R_film | s1 | Turn 5: `--film N`, a screen after every Nth tick (docs/SCREEN.md). | s1.film |
| R_against | s2 | Turn 3: `--against GHOST`, behind every line how far behind or ahead (docs/GHOST.md). | s2.against, s2.other_track |
| R_again | s2 | Turn 4: `driftcart ghost TRACK GHOST` drives it again and says whether it is true. | s2.own_ghost, s2.edited, s2.never |
| R_where | s3 | Turn 3: `driftcart where A B`, the first number that is not the same (docs/FIXED.md, who is wrong). | s3.where, s3.where_same, s3.where_short |
| R_record | s3 | Turn 4: `drive --record FILE`, what was driven as a key file. | s3.record |
| R_boxes | s4 | Turn 3: the boxes (docs/BOXES.md, boxes) and `--events`. | s4.boxes_four, s4.boxes_three, s4.boxes_two, s4.horns, s4.told, s4.told_horns |
| R_catchup | s4 | Turn 4: `--catchup`. | s4.catchup |
| R_watch | s4 | Turn 5: `--watch K --at T`. | s4.watch |
| R_log | s4 | Turn 6: `--log`, `replay`. | s4.log, s4.log_old, s4.log_changed |
| R_cup | s4 | Turn 7: the cup. | s4.cup, s4.cup_two |
| R_seen | s5 | Turn 3: `--trace N`, what each one sees while it guesses (docs/NET.md, what one sees). | s5.seen_flats, s5.seen_four, s5.seen_silent |
| R_said | s5 | Turn 4: `--events`, each one once and only what really happened. | s5.said, s5.said_four |
| R_badnet | s5 | Turn 5: `driftcart badnet`, a bad net on order. | s5.badnet, s5.badnet_four |
| R_best | s6 | Turn 3: `cup --best 3` (docs/SEASON.md, the best three). | s6.best_three, s6.best_two |
| R_wait | s6 | Turn 4: `race --wait 0,90,45`, a head start that is said before (docs/SEASON.md, a head start). | s6.wait, s6.wait_log |
| R_ten | s7 | Turn 3: a race of ten minutes, less than 48 MB (docs/BUDGET.md, ten minutes). | s7.ten_minutes |
| R_lead | s7 | Turn 4: `--lead 3` (docs/BUDGET.md, lead). | s7.lead, s7.lead_gone |
| R_levels | s8 | Turn 3: medium and easy. | s8.levels_vale, s8.levels_feitoria, s8.levels_lago |
| R_race | s8 | Turn 4: `race --bots`, with the others and the boxes. | s8.with_him, s8.only_them |
| R_along | s9 | Turn 3: `race --ghosts`, each with its own physics (docs/FIXED-2.md, all together). | s9.along, s9.along_four |
| R_evening | s9 | Turn 4: `--physics 1`, like before for an evening. | s9.evening, s9.evening_four, s9.evening_says |
| R_reach | s10 | Turn 3: what can not be reached, and what can be missed (docs/CHECK.md, the last two). | s10.celular, s10.atalho, s10.islands, s10.eight, s10.own_rodoviaria |
| R_refuse | s10 | Turn 4: drive, race, net and the others take no broken track (docs/CHECK.md, and all the others). | s10.drive_broken, s10.bot_broken, s10.noise_track, s10.three_on_two |
| R_files | s10 | Turn 5: ghosts, logs and keys that make no sense. | s10.keys_huge, s10.keys_hours, s10.keys_letters, s10.ghost_physics, s10.ghost_half, s10.ghost_minus, s10.ghost_noise, s10.log_five, s10.log_noseed, s10.log_empty |
