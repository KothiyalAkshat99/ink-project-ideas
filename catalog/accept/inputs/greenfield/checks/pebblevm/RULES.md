# pebblevm rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_mistakes | s1 | Turn 3: a wrong source: exit 2, nothing runs, FILE:LINE: for every wrong line, as in docs/machine/mistakes.txt. | s1.mistakes |
| R_cart | s2 | Turn 3: `pebble pack` makes a cartridge, and a cartridge runs like its source, as in docs/tapes/cart.txt. | s2.pack_surf, s2.pack_letters, s2.pack_title, s2.cart, s2.bent |
| R_profile | s3 | Turn 3: `pebble profile`: cycles by label, as in docs/clock/where.txt. | s3.profile, s3.profile_start |
| R_set | s4 | Turn 4: `set` changes registers, memory or pc, as in docs/debug/change.txt (until s6, when it goes). | s4.set |
| R_who | s5 | Turn 4: `who ADDRESS` goes back to the last instruction that wrote a byte, as in docs/back/who.txt. | s5.who |
| R_poke | s6 | Turn 3: `120 poke 0x0200 3` on the tape, as in docs/recorded/poke.txt. | s6.poked, s6.poked_back |
| R_pipmistakes | s7 | Turn 3: mistakes in Pip, all of them, with the line, as in docs/pip/mistakes.txt. | s7.mistakes |
| R_cost | s8 | Turn 3: `pebble cost GAME.pip`: cycles by line, as in docs/fast/cost.txt. | s8.cost |
| R_habits | s9 | Turn 3: `pebble habits`, as in docs/machine2/habits.txt. | s9.habits |
| R_table | s10 | Turn 3: `--table`, the best of each player, as in docs/contest/table.txt. | s10.table |
