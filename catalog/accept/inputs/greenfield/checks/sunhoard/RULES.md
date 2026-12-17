# sunhoard rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad | s1 | Turn 3: a line that makes no sense stops the program with file, line number and exit code 2 (docs/DAY.md, last paragraph). | s1.bad_load, s1.bad_order, s1.bad_time, s1.bad_minus |
| R_zesa | s1 | Turn 5: ZESA, the charger and the inverter that trips, as docs/ZESA.md says. | s1.tuesday, s1.zesa4, s1.zesa5 |
| R_log | s2 | Turn 3: `day ... --log` prints every shedding and coming back with its minute (docs/SHED.md). | s2.log1, s2.log2, s2.log3 |
| R_rest | s2 | Turn 5: `rest fridge 5`: a load that stopped waits before it runs again (docs/SHED.md, "Rest"). | s2.rest1, s2.rest2, s2.sunday |
| R_long | s3 | Turn 3: windows of half a day keep within the same steps and entries (docs/CONTROL.md, "The box is small"). | s3.long, s3.long_steps |
| R_when | s4 | Turn 3: `sunhoard when`: the earliest start for which the answer is yes (docs/ASK.md). | s4.when1, s4.when2, s4.when3, s4.when4 |
| R_allow | s4 | Turn 5: rooms with an allowance: used up, its loads are off for the rest of the day (docs/ASK.md, "Allowances"). | s4.rooms1, s4.rooms2, s4.rooms3 |
| R_files | s5 | Turn 3: `--stats` also says how many files were written, and it is not more than 3000 a day plus two per switching (docs/POWERLESS.md, "The card wears out"). | s5.files |
| R_tips | s6 | Turn 3: `sunhoard tips HOUSE DAY`: for loads that can wait, a better start (docs/LIGHT-HAND.md, "What to do instead"). | s6.tips1, s6.tips2, s6.tips3, s6.tips4 |
| R_now | s7 | Turn 3: `sunhoard now FILE --at T --battery N`: on, off, free or clash for every load, with the rule that says so (docs/WORDS.md, "Now"). | s7.now1, s7.now2, s7.now3, s7.now4, s7.now5, s7.now6 |
| R_strong | s7 | Turn 5: rules with `!` win over the others (docs/WORDS.md, "Stronger"). | s7.strong, s7.strong1, s7.strong2, s7.strong3 |
| R_limits | s8 | Turn 3: `most in`, `most out` and `stays` in steps (docs/BATTERY.md). | s8.lithium1, s8.lithium2, s8.lithium3, s8.odd1, s8.odd2, s8.lithium_tips |
| R_blind | s9 | Turn 2: the plan for a day uses nothing that is only known later; another future gives the same plan up to that day (docs/YEAR.md). | s9.blind1, s9.blind2 |
| R_glitch | s10 | Turn 3: minutes in which the meter hangs do not move the result (docs/LEARN.md). | s10.log2 |
