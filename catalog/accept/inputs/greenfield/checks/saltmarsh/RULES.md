# saltmarsh rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dig | s1 | Turn 3: digging, the basket of fifty and the pot at the crib, as the "You" part of docs/MARSH.md says. | s1.trip, s1.long_day |
| R_end | s1 | Turn 4: the tide takes you, or the cold does (end of docs/MARSH.md). | s1.swept, s1.cold |
| R_birds | s2 | Turn 3: the tōrea of docs/CREATURES.md. | s2.other_marsh |
| R_fish | s2 | Turn 4: the pātiki of docs/CREATURES.md. | s2.all_three, s2.all_three_longer, s2.other_marsh_late |
| R_save | s3 | Turn 3: stop and go on, `--save`, `--load` and `census` (docs/SAVE.md). | s3.two_halves, s3.census, s3.cut_short |
| R_away | s3 | Turn 4: the marsh without you, `away` (docs/SAVE.md). | s3.away, s3.away_lagoon |
| R_hunger | s3 | Turn 6: hunger and the key `e` (docs/BIG.md). | s3.hungry, s3.eats |
| R_diary | s4 | Turn 6: `away --diary`, at every midnight, after that turn, a line `day 12 pāpaka 188 tōrea 7 pātiki 11`; the day is the turn divided by 288. | s4.diary |
| R_spear | s5 | Turn 3: the spear, key `s`, and the good nights (docs/MOON.md). | s5.spear |
| R_rahui | s5 | Turn 4: places that are closed, `--rahui` (docs/MOON.md). | s5.rahui |
| R_tasks | s5 | Turn 5: Nanny Roimata's list, `--tasks` (docs/MOON.md). | s5.nannys_list |
| R_broken | s6 | Turn 3: a save that is none is refused and left alone (docs/POWER.md). | s6.zero_bytes, s6.half_a_save |
| R_folder | s6 | Turn 4: `saltmarsh saves DIR` (docs/POWER.md). | s6.folder |
| R_fifty | s7 | Turn 3: fifty a day, not fifty a basket (docs/FIFTY.md). | s7.two_trips, s7.next_day, s7.day_in_the_save |
| R_kuaka | s8 | Turn 3: the kuaka come and go (docs/ECOLOGY-2.md). | s8.kuaka_come, s8.kuaka_go |
| R_unknown | s8 | Turn 4: a save from a version it does not know is refused, not guessed. | s8.version_9 |
| R_old_logs | s9 | Turn 3: logs from before Hana, `rules 1`, replay under the rules of then. | s9.hamish_1, s9.old_log_catlins, s9.old_log_moon, s9.three_builds_old |
| R_record | s9 | Turn 4: `play --record FILE`. | s9.record |
| R_cut | s9 | Turn 5: a log that was cut short is refused. | s9.cut_log |
| R_sizes | s10 | Turn 3: other sizes, up to a lagoon of 240 x 80. | s10.big_ones, s10.small_ones |
| R_play_new | s10 | Turn 4: the new marsh has animals and can be played at once. | s10.playable |
